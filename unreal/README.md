# DarLbida in Unreal Engine 5.8: how everything is rebuilt

Milestone 1: R2 medina alley. Open `Sbitar36Slice/Sbitar36Slice.uproject`; the level is `/Game/Maps/L_R2` and the camera bookmark is the actor named `R2`.

Needs Unreal 5.8, Blender 5.3 and Xcode with the Metal Toolchain (`xcodebuild -downloadComponent MetalToolchain`).

Rebuild from nothing:

1. `python3 unreal/scripts/fetch_textures.py` (CC0 photoscans from Poly Haven) and `python3 unreal/scripts/zellige.py`
2. `/Applications/Blender.app/Contents/MacOS/Blender -b -P unreal/blender/r2_kit.py` writes `unreal/kit/*.fbx` and `layout.json`
3. `unreal/scripts/ue.sh build` imports everything and builds the level (`ue.sh light` only redoes layout, light and camera)
4. `unreal/scripts/ue.sh render` writes `unreal/renders/ue/R2.png` through Movie Render Queue

`blender/r2_alley.py` is the first blockout, kept for reference.

## People (MetaHumans)
Needs the Launcher component "MetaHuman Creator Core Data" and one Epic sign-in (`Sign in to Epic.command`, saved for later runs). The men are described in `scripts/men.json`; `WHO=1|2|3` picks one.
1. `python3 scripts/wool.py` makes the woven wool textures.
2. `WHO=n MAN_STEPS=look,groom,cloud,build` with `scripts/ue_mh_man.py` (`-ExecutePythonScript`) shapes, rigs and assembles a man. After a skin change run `skin,tex,build`.
3. `WHO=n` with `scripts/ue_mh_export.py` colours the hair and exports the body and exact walk poses to `people/` (not committed: Epic's assets).
4. `blender -b --python blender/djellaba.py -- 2.4 <step from men.json> n` drapes the robe; `blender/djellaba_finish.py -- n` adds trim, knots, babouches and cap.
5. `R2_ONLY=people,light scripts/ue.sh build`, then `scripts/ue.sh render`. `R2_MEN`, `R2_EYE`, `R2_CAM` and `R2_OUT` move the men and the camera and name the picture; without them it is the R2 view.

## Real places in Casablanca

Each place is its own level, built at real scale (1 unit = 1 cm, origin = the place's centre) with collision, so the places can be joined into one city later. Map data © OpenStreetMap contributors (ODbL).

1. `python3 scripts/fetch_textures.py`, `python3 scripts/cirrus.py`, `python3 -m pip install --target .pydeps shapely` (once)
2. `Blender -b -P scripts/place_props.py` (once: shared cars, people, palms, street props)
3. `Blender -b -P blender/casa_layout.py -- nations_unies` (roads, pavements, facades, plus the landmarks in `blender/place_nations_unies.py`)
4. `PLACE=nations_unies PLACE_STEPS=tex,mat,shared,mesh,level scripts/ue.sh place`, then `scripts/render_place.sh nations_unies` (it also stops Unreal when it hangs on closing). Close-ups: `PLACE_SHOTS='[[[eye],[look],focal]]'` in scene metres with the `level` step, at most three at a time
5. Vehicles: `python3 scripts/car_decals.py`, `Blender -b -P blender/cars.py`, step `cars`. People (`scripts/men.json`): `ue_mh_man.py` and `ue_mh_export.py`, then per person `blender/streetwear.py`, `blender/clothes_fit.py`, `blender/scarf.py -- <who>`, steps `wear,trim` (`trim` cuts away the skin hidden under the clothes)
6. `casa_layout.py` prints `CHECK ... 0 wrong` when nothing stands in the road
7. `scripts/bench.sh nations_unies` measures frame times in a 1920x1080 window from the player start

`scripts/places.json` holds the centre, photo camera, sun, haze and roads missing from the map. In Place des Nations Unies 47 buildings stand on mapped footprints; the other 332 are infill whose shape is a guess. No real business names are used.

### Lkora Mall
1. `python3 scripts/mall_textures.py` (marble, starry ceiling, screens; once)
2. `Blender -b -P blender/mall.py` (inside; also runs `blender/mall_outside.py`). `PREVIEW=out/prefix SHOTS='{"name": [[eye], [look], focal]}'` adds quick clay pictures, `PREVIEW_COL=VERTEX` shows the shop goods in colour.
3. `PLACE=lkora_mall PLACE_STEPS=tex,mall,mallout,mesh,level scripts/ue.sh place`. The import saves every 40 pieces and skips unchanged ones, so it can be stopped and started again. The first one takes about 20 minutes.
4. `scripts/render_place.sh lkora_mall <log>`; `PLACE_VIEW=hall,gallery` on step 3 picks the cameras from `scripts/places.json`.

`blender/cloth_unspike.py -- 8 9` pulls stray points of a draped top back into the cloth (follow with step `wear`).

### CINEGRAMA
1. `python3 scripts/cinema_textures.py` (the eight film posters; once)
2. `Blender -b -P blender/cinema.py` (building and lobby; also runs `blender/cinema_outside.py`). Shared helpers are in `blender/place_kit.py`.
3. `PLACE=cinegrama PLACE_STEPS=tex,cine,mesh,level scripts/ue.sh place`
4. `scripts/render_place.sh cinegrama <log>`; cameras `photo,porch,lobby,wing` are in `scripts/places.json`.

### Marché Central
1. `python3 scripts/market_textures.py` (carved plaster, green tiles; once)
2. `Blender -b -P blender/market.py` (gate, arcades, shops; also runs `market_court.py` and `market_street.py`)
3. `PLACE=marche_central PLACE_STEPS=tex,market,mesh,level scripts/ue.sh place`
4. `scripts/render_place.sh marche_central <log>`; cameras `photo,stalls,gate,court` are in `scripts/places.json`.

### Bab Marrakech
1. `python3 scripts/market_textures.py` and `python3 scripts/gate_textures.py` (stone and carving; once)
2. `Blender -b -P blender/gate.py` (gate and rampart; also runs `gate_market.py` and `gate_street.py`, and borrows parts of the market scripts)
3. `PLACE=bab_marrakech PLACE_STEPS=tex,gate,mesh,level scripts/ue.sh place`. Build Marché Central first, its materials are shared.
4. `scripts/render_place.sh bab_marrakech <log>`; cameras `photo,market,inside,wall` are in `scripts/places.json`.

### Boulevard Mohammed V
1. `python3 scripts/market_textures.py` and `python3 scripts/avenue_textures.py` (white carving; once)
2. `Blender -b -P blender/avenue.py` (arcades and fronts; also runs `avenue_street.py` and `tram.py`, and borrows parts of the market scripts)
3. `PLACE=boulevard_mohammed_v PLACE_STEPS=tex,avenue,mesh,level scripts/ue.sh place`. Build Marché Central first, its materials are shared.
4. `scripts/render_place.sh boulevard_mohammed_v <log>`; cameras `photo,cafe,arcade,tram,ride,balconies` are in `scripts/places.json`.

The tram (`blender/tram.py`) is made of props around its own centre: body, inside, glass, steel, lights, and every door leaf apart so the game can open it.

### Rue Felix et Max Guedj (home)
1. `python3 scripts/home_textures.py` and `python3 scripts/room_textures.py` (tiles, wood, pictures of the rooms; once). The rooms come from `source/rooms/`, shared outside GitHub.
2. `Blender -b -P blender/home.py` (also runs `home_street.py` and `home_rooms.py`)
3. `PLACE=rue_guedj PLACE_STEPS=tex,mat,home,rooms,mesh,level scripts/ue.sh place`. Build Marché Central and the boulevard first, their materials are shared.
4. `scripts/render_place.sh rue_guedj <log>`. Use `PLACE_EV=10.8` for pictures inside the flat.

### The tram's surfaces
`python3 scripts/tram_textures.py` makes the metal, cloth, floor, plastic, rubber and lamp glass (once); step `tram` of the boulevard builds the materials.

## Source files
`source/` holds what the scripts start from: the street map (`osm/`, from OpenStreetMap, rebuilt with `scripts/osm_casa.py`), walking poses (`people/`), background cars (`traffic/`) and background people (`models/`, Microsoft Rocketbox). Street furniture and palms in `scripts/place_props.py` come from bought models that may not be published, so they are shared outside GitHub.

# Sbitar36 photoreal slice (Unreal Engine 5.8)

Milestone 1: R2 medina alley. Open `Sbitar36Slice/Sbitar36Slice.uproject`; the level is `/Game/Maps/L_R2` and the camera bookmark is the actor named `R2`.

Needs Unreal 5.8, Blender 5.3 and Xcode with the Metal Toolchain (`xcodebuild -downloadComponent MetalToolchain`).

Rebuild from nothing:

1. `python3 unreal/scripts/fetch_textures.py` (CC0 photoscans from Poly Haven) and `python3 unreal/scripts/zellige.py`
2. `/Applications/Blender.app/Contents/MacOS/Blender -b -P unreal/blender/r2_kit.py` writes `unreal/kit/*.fbx` and `layout.json`
3. `unreal/scripts/ue.sh build` imports everything and builds the level (`ue.sh light` only redoes layout, light and camera)
4. `unreal/scripts/ue.sh render` writes `unreal/renders/ue/R2.png` through Movie Render Queue

`blender/r2_alley.py` is the first blockout, kept for reference. The walking men are the web game's `ped3` character, frozen mid-stride.

## People (MetaHumans)
Needs the Launcher component "MetaHuman Creator Core Data" and one Epic sign-in (`Sign in to Epic.command`, saved for later runs).
1. `python3 scripts/wool.py` makes the woven wool textures.
2. `MAN_STEPS=look,groom,cloud,build` with `scripts/ue_mh_man.py` (`-ExecutePythonScript`) shapes, rigs and assembles the man. After a skin change run `skin,tex,build`.
3. `scripts/ue_mh_export.py` greys the hair and exports the body and exact walk poses to `people/` (not committed: Epic's assets).
4. `blender -b --python blender/djellaba.py -- 1.5 0.73 A` drapes the robe (cell cm, walk time s, name); `blender/djellaba_finish.py -- A` adds trim, knots and babouches.
5. `R2_ONLY=people,light scripts/ue.sh build`, then `scripts/ue.sh render`. `R2_EYE`, `R2_CAM` and `R2_OUT` move the camera and name the picture; without them it is the R2 view.

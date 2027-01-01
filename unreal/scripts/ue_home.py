# The home street's own materials; run by ue_place.py after ue_avenue.py (step `home`). The zellige star and the carved cedar are drawn by scripts/home_textures.py.
def home_materials():
    sm, fa = [ue.load_asset('/Game/Materials/' + n) for n in ('M_ScanMaster', 'M_Facade')]; tx = lambda n: dict(Color=n + '_diff', Normal=n + '_nor_dx', ARM=n + '_arm')
    inst('M_HomeWhite', fa, dict(Streaks=.50, StreakAt=.48, Gain=2.8), dict(White=(.86, .835, .77), Old=(.66, .61, .52), Dirt=(.44, .39, .32)))
    inst('M_HomeGround', fa, dict(Streaks=.55, StreakAt=.46, Gain=2.5), dict(White=(.66, .60, .50), Old=(.47, .41, .32), Dirt=(.27, .22, .17)))
    inst('M_HomeWall', fa, dict(Streaks=.75, StreakAt=.40, Gain=2.4), dict(White=(.66, .61, .53), Old=(.44, .39, .32), Dirt=(.22, .19, .155)))
    inst('M_HomeZellige', sm, dict(TileU=5.17, TileV=5.17, Desat=0, VarLo=.93, VarHi=1.07, MacroLo=.9, MacroHi=1.05, NormalAmt=.8, Spec=.45), dict(Tint=(.60, .56, .50)), tx('home_zellige'))
    inst('M_HomeLawn', sm, dict(TileU=.35, TileV=.35, Desat=.1, MacroLo=.6, MacroHi=1.15, VarLo=1, VarHi=1, NormalAmt=1.4), dict(Tint=(.30, .37, .19)), tx('leafy_grass'))
    inst('M_HomeDoor', sm, dict(TileU=1, TileV=1, Desat=0, VarLo=.95, VarHi=1.05, MacroLo=.9, MacroHi=1.1, NormalAmt=1.2, Spec=.35), dict(Tint=(1, 1, 1)), tx('home_cedar'))
def hanout_materials():      # the corner grocery (blender/hanout.py, scripts/hanout_textures.py)
    t = T('mkt_hanout_diff'); t.set_editor_property('never_stream', True); EAL.save_loaded_asset(t)      # labels sharp from the first picture
    lin = lambda m: (lambda p: (m.link(m.e('VertexColor'), p, 'Base'), p)[1])(m.e('Power', const_exponent=2.2)); k3 = lambda m, *v: m.e('Constant3Vector', constant=ue.LinearColor(*v, 1))
    m = Mat('M_Hanout', two=True); D = m.tex('Color', 'mkt_hanout_diff', m.e('TextureCoordinate')); w = m.tex('Dust', 'rough_plaster_broken_disp', m.uv(m.c(2.3))); m.out(m.mul(m.mul(D, lin(m)), m.lerp(.70, 1.0, m.sat(m.mul((w, 'R'), 1.7)))), 'BASE_COLOR'); m.out(m.lerp(.55, .26, (w, 'R')), 'ROUGHNESS'); m.out(m.c(.45), 'SPECULAR'); m.done()
    m = Mat('M_HanoutPaint', two=True); a, b = m.tex('Wear', 'rough_plaster_broken_disp', m.uv(m.c(1.4))), m.tex('Fine', 'rough_plasterbrick_05_disp', m.uv(m.c(6.))); m.out(m.mul(lin(m), m.mul(m.lerp(.62, 1.12, (a, 'R')), m.lerp(.82, 1.10, (b, 'R')))), 'BASE_COLOR'); m.out(m.lerp(.62, .34, (a, 'R')), 'ROUGHNESS'); m.out(m.c(.42), 'SPECULAR'); m.done()
    m = Mat('M_HanoutMetal', two=True); a = m.tex('Wear', 'rough_plaster_broken_disp', m.uv(m.c(3.1))); m.out(m.mul(lin(m), m.lerp(.7, 1.15, (a, 'R'))), 'BASE_COLOR'); m.out(m.c(.85), 'METALLIC'); m.out(m.lerp(.52, .24, (a, 'R')), 'ROUGHNESS'); m.done()
    m = Mat('M_HanoutTile', two=True); u = m.uv(m.c(2.1)); a, b = m.tex('Wear', 'rough_plaster_broken_disp', u), m.tex('Moss', 'rough_plasterbrick_05_disp', m.uv(m.c(1.3))); m.out(m.lerp(m.mul(lin(m), m.lerp(.55, 1.4, (a, 'R'))), k3(m, .050, .062, .022), m.sat(m.mul(m.sub((b, 'R'), .52), 2.6))), 'BASE_COLOR'); m.out(m.c(.86), 'ROUGHNESS'); m.done()
    m = Mat('M_HanoutLight', two=True); m.out(k3(m, .6, .6, .58), 'BASE_COLOR'); m.out(m.mul(k3(m, 1., .97, .90), m.sp('Nits', 9000.)), 'EMISSIVE_COLOR'); m.done()
    # water bottles: thin coloured plastic that lets the light through, denser where one looks along the wall
    m = Mat('M_PetBottle', two=False, blend=ue.BlendMode.BLEND_ALPHA_COMPOSITE); m.m.set_editor_property('translucency_lighting_mode', ue.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING); m.m.set_editor_property('screen_space_reflections', True); v = lin(m); fr = m.e('Fresnel', exponent=2.2, base_reflect_fraction=.0); o = m.lerp(.42, .92, fr); m.out(m.mul(v, o), 'BASE_COLOR'); m.out(m.mul(m.mul(v, v), m.mul(o, m.sp('Through', 420.))), 'EMISSIVE_COLOR'); m.out(o, 'OPACITY'); m.out(m.c(.07), 'ROUGHNESS'); m.out(m.c(.8), 'SPECULAR'); m.done()
if 'home' in STEPS: home_materials(); hanout_materials()
def room_materials():      # the flat and the garage: what home_rooms.py wrote down about each surface
    for k in (0, 1, 2):      # plain colour; picture; picture with relief
        m = Mat('M_Room' + ('Plain', 'Picture', 'Relief')[k], two=True); t = m.e('TextureCoordinate'); mc = m.mul(m.add(m.mul(m.desat(m.tex('Macro', 'white_plaster_02_diff', m.mul(t, m.sp('MacroTile', .23))), m.c(1.)), m.c(.45)), m.c(.72)), m.c(1.)) if k == 2 else None
        b = m.vp('Tint', (1, 1, 1)); b = m.mul(b, m.tex('Color', 'home_f_plaster_diff', t)) if k else b; m.out(m.mul(b, mc) if mc else b, 'BASE_COLOR'); m.out(m.sp('Rough', .5), 'ROUGHNESS'); m.out(m.sp('Metal', 0), 'METALLIC')
        if k == 2: m.out(m.nstr(m.tex('Normal', 'home_f_plaster_nor_dx', t), m.sp('NormalAmt', .8)), 'NORMAL')
        m.done()
    m = Mat('M_RoomGlow', two=True); v = m.vp('Tint', (1, 1, 1)); m.out(m.mul(v, m.c(.5)), 'BASE_COLOR'); m.out(m.mul(v, m.sp('Glow', 800)), 'EMISSIVE_COLOR'); m.done()
    M_ = {n: ue.load_asset('/Game/Materials/M_Room' + n) for n in ('Plain', 'Picture', 'Relief', 'Glow')}
    for n, q in json.load(open(KP + '/rooms.json')).items():
        if q['glow']: inst('M_Rm_' + n, M_['Glow'], dict(Glow={'f_opal': 900, 'f_warm': 900, 'f_day': 500, 'g_tube': 1500}.get(n, 300)), dict(Tint=q['tint'])); continue
        ve, sc = dict(Tint=q['tint']), dict(Rough=q['rough'], Metal=q['metal'])
        if not q['tex']: inst('M_Rm_' + n, M_['Plain'], sc, ve)
        elif q['nrm']: inst('M_Rm_' + n, M_['Relief'], sc, ve, dict(Color=q['tex'] + '_diff', Normal=q['tex'] + '_nor_dx'))
        else: inst('M_Rm_' + n, M_['Picture'], sc, ve, dict(Color=q['tex'] + '_diff'))
if 'rooms' in STEPS: room_materials()

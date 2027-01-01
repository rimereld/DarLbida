# The home street's own materials; run by ue_place.py after ue_avenue.py (step `home`). The zellige star and the carved cedar are drawn by scripts/home_textures.py.
def home_materials():
    sm, fa = [ue.load_asset('/Game/Materials/' + n) for n in ('M_ScanMaster', 'M_Facade')]; tx = lambda n: dict(Color=n + '_diff', Normal=n + '_nor_dx', ARM=n + '_arm')
    inst('M_HomeWhite', fa, dict(Streaks=.50, StreakAt=.48, Gain=2.8), dict(White=(.86, .835, .77), Old=(.66, .61, .52), Dirt=(.44, .39, .32)))
    inst('M_HomeGround', fa, dict(Streaks=.55, StreakAt=.46, Gain=2.5), dict(White=(.66, .60, .50), Old=(.47, .41, .32), Dirt=(.27, .22, .17)))
    inst('M_HomeWall', fa, dict(Streaks=.75, StreakAt=.40, Gain=2.4), dict(White=(.66, .61, .53), Old=(.44, .39, .32), Dirt=(.22, .19, .155)))
    inst('M_HomeZellige', sm, dict(TileU=5.17, TileV=5.17, Desat=0, VarLo=.93, VarHi=1.07, MacroLo=.9, MacroHi=1.05, NormalAmt=.8, Spec=.45), dict(Tint=(.60, .56, .50)), tx('home_zellige'))
    inst('M_HomeLawn', sm, dict(TileU=.35, TileV=.35, Desat=.1, MacroLo=.6, MacroHi=1.15, VarLo=1, VarHi=1, NormalAmt=1.4), dict(Tint=(.44, .56, .27)), tx('leafy_grass'))
    inst('M_HomeDoor', sm, dict(TileU=1, TileV=1, Desat=0, VarLo=.95, VarHi=1.05, MacroLo=.9, MacroHi=1.1, NormalAmt=1.2, Spec=.35), dict(Tint=(1, 1, 1)), tx('home_cedar'))
if 'home' in STEPS: home_materials()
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

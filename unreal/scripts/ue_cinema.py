# CINEGRAMA's own materials; run by ue_place.py after ue_mall.py (step `cine`).
def cinema_materials():
    sm = ue.load_asset('/Game/Materials/M_ScanMaster'); tx = lambda n: dict(Color=n + '_diff', Normal=n + '_nor_dx', ARM=n + '_arm')
    inst('M_CinePlaster', ue.load_asset('/Game/Materials/M_Facade'), dict(Streaks=.32, StreakAt=.55, Gain=2.9), dict(White=(1.0, .985, .945), Dirt=(.58, .53, .45)))
    inst('M_CinePave', sm, dict(TileU=.55, TileV=.55, Desat=.72, MacroLo=.66, MacroHi=1.18, VarLo=1, VarHi=1), dict(Tint=(1.12, 1.0, .86)), tx('square_concrete_pavers'))
    inst('M_CineBand', sm, dict(TileU=.5, TileV=.5, Desat=.6, MacroLo=.75, MacroHi=1.12, VarLo=1, VarHi=1), dict(Tint=(1.35, 1.20, 1.02)), tx('concrete_pavement'))
    inst('M_CineConcrete', sm, dict(TileU=.4, TileV=.4, Desat=.7, MacroLo=.7, MacroHi=1.12, VarLo=1, VarHi=1), dict(Tint=(1.25, 1.16, 1.02)), tx('concrete_pavement'))
    for n, t, q in (('M_CineGreen', (.022, .10, .072), dict(Rough=.42, VarLo=.9, VarHi=1.05)), ('M_CineGold', (.56, .37, .09), dict(Rough=.4, Metal=.35, VarLo=1, VarHi=1, MacroLo=.85))): inst(n, FM, q, dict(Tint=t))
    inst('M_CineGlass', ue.load_asset('/Game/Materials/M_Curtain'), dict(Metal=.25), dict(Tint=(.014, .060, .048)))
    inst('M_CineGlow', ue.load_asset('/Game/Materials/M_GlowVC'), dict(Nits=2600))
    inst('M_FanTrunk', sm, dict(TileU=1., TileV=5., Desat=.3, NormalAmt=1.5), dict(Tint=(2.6, 2.3, 2.0)), tx('palm_bark'))
    inst('M_CineFan', ue.load_asset('/Game/Materials/M_PalmLeaf'), {}, dict(Green=(.095, .135, .038), Dry=(.26, .19, .085)))
    m = Mat('M_Posters', two=True); D = m.tex('Color', 'cine_posters_diff', m.e('TextureCoordinate')); m.out(m.mul(D, m.c(.8)), 'BASE_COLOR'); m.out(m.mul(D, m.sp('Nits', 260)), 'EMISSIVE_COLOR'); m.out(m.c(.16), 'ROUGHNESS'); m.out(m.c(.5), 'SPECULAR'); m.done()
if 'cine' in STEPS: cinema_materials()

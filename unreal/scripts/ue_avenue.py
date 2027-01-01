# The boulevard's own materials; run by ue_place.py after ue_mall.py and ue_cinema.py (step `avenue`). The rest comes from ue_market.py.
def avenue_materials():
    sm, fa = [ue.load_asset('/Game/Materials/' + n) for n in ('M_ScanMaster', 'M_Facade')]; tx = lambda n: dict(Color=n + '_diff', Normal=n + '_nor_dx', ARM=n + '_arm')
    inst('M_AvStone', fa, dict(Streaks=.55, StreakAt=.46, Gain=2.5), dict(White=(.60, .53, .43), Old=(.42, .35, .26), Dirt=(.24, .19, .14)))
    inst('M_AvWhite', fa, dict(Streaks=.55, StreakAt=.48, Gain=2.7), dict(White=(.78, .745, .67), Old=(.60, .54, .45), Dirt=(.42, .37, .30)))
    inst('M_AvDark', sm, dict(TileU=.45, TileV=.45, Desat=.75, VarLo=.5, VarHi=1.1, MacroLo=.6, MacroHi=1.25, NormalAmt=1.1), dict(Tint=(.30, .255, .21)), tx('rough_plasterbrick_05'))
    inst('M_AvPanel', sm, dict(TileU=1.45, TileV=1.45, Desat=.80, VarLo=.95, VarHi=1.05, MacroLo=.8, MacroHi=1.1, NormalAmt=1.3, Spec=.3), dict(Tint=(.88, .85, .78)), tx('mkt_carvedwhite'))
    inst('M_AvPeel', sm, dict(TileU=.8, TileV=.8, Desat=.6, VarLo=.8, VarHi=1.1, NormalAmt=1.3), dict(Tint=(.80, .70, .57)), tx('rough_plasterbrick_05'))
    m = Mat('M_TramPaint', two=True); vc = m.e('VertexColor'); m.out((vc, ''), 'BASE_COLOR'); m.out(m.c(.16), 'ROUGHNESS'); m.done()
    m = Mat('M_TramLight', two=True); m.out(m.c(.8), 'BASE_COLOR'); m.out(m.mul(m.e('Constant3Vector', constant=ue.LinearColor(1, .96, .88, 1)), m.c(9000.)), 'EMISSIVE_COLOR'); m.done()
if 'avenue' in STEPS: avenue_materials()

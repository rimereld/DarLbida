# Bab Marrakech's own materials; run by ue_place.py after ue_mall.py and ue_cinema.py (step `gate`). Fruit, cloth, leaves and tiles are the ones of ue_market.py.
def gate_materials():
    sm, fa = [ue.load_asset('/Game/Materials/' + n) for n in ('M_ScanMaster', 'M_Facade')]; tx = lambda n: dict(Color=n + '_diff', Normal=n + '_nor_dx', ARM=n + '_arm')
    for n, t, w, h, tint, na in (('Stone', 'mkt_babstone', 3.2, 3.2, (1.50, 1.62, 1.88), 1.1), ('Lozenge', 'mkt_bablozenge', .50, .56, (1.45, 1.52, 1.72), 1.3), ('Frieze', 'mkt_babfrieze', .62, 1., (1.45, 1.52, 1.72), 1.3), ('Star', 'mkt_babstar', .90, .90, (1.45, 1.52, 1.72), 1.3), ('Carved', 'mkt_carved', .85, .85, (1.05, .97, .84), 1.4)):
        inst('M_Bab' + n, sm, dict(TileU=1 / w, TileV=1 / h, Desat=.24, VarLo=.95, VarHi=1.05, MacroLo=.88, MacroHi=1.08, NormalAmt=na, Spec=.3), dict(Tint=tint), tx(t))
    inst('M_BabPlaster', fa, dict(Streaks=.55, StreakAt=.47, Gain=2.6), dict(White=(.78, .52, .28), Old=(.56, .33, .16), Dirt=(.34, .19, .09)))
    inst('M_BabPeel', sm, dict(TileU=.6, TileV=.6, Desat=.15, VarLo=.8, VarHi=1.1, NormalAmt=1.3), dict(Tint=(1.05, .70, .40)), tx('rough_plasterbrick_05'))
if 'gate' in STEPS: gate_materials()

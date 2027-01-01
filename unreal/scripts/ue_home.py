# The home street's own materials; run by ue_place.py after ue_avenue.py (step `home`). The zellige star and the carved cedar are drawn by scripts/home_textures.py.
def home_materials():
    sm, fa = [ue.load_asset('/Game/Materials/' + n) for n in ('M_ScanMaster', 'M_Facade')]; tx = lambda n: dict(Color=n + '_diff', Normal=n + '_nor_dx', ARM=n + '_arm')
    inst('M_HomeWhite', fa, dict(Streaks=.50, StreakAt=.48, Gain=2.8), dict(White=(.86, .835, .77), Old=(.66, .61, .52), Dirt=(.44, .39, .32)))
    inst('M_HomeGround', fa, dict(Streaks=.55, StreakAt=.46, Gain=2.5), dict(White=(.66, .60, .50), Old=(.47, .41, .32), Dirt=(.27, .22, .17)))
    inst('M_HomeWall', fa, dict(Streaks=.75, StreakAt=.40, Gain=2.4), dict(White=(.66, .61, .53), Old=(.44, .39, .32), Dirt=(.22, .19, .155)))
    inst('M_HomeZellige', sm, dict(TileU=3.45, TileV=3.45, Desat=0, VarLo=.93, VarHi=1.07, MacroLo=.9, MacroHi=1.05, NormalAmt=.8, Spec=.55), dict(Tint=(1, 1, 1)), tx('home_zellige'))
    inst('M_HomeDoor', sm, dict(TileU=1, TileV=1, Desat=0, VarLo=.95, VarHi=1.05, MacroLo=.9, MacroHi=1.1, NormalAmt=1.2, Spec=.35), dict(Tint=(1, 1, 1)), tx('home_cedar'))
if 'home' in STEPS: home_materials()

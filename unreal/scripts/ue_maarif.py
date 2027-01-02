# Maarif's own materials; run by ue_place.py after ue_home.py (step `maarif`)
def maarif_materials():
    sm, fa = [ue.load_asset('/Game/Materials/' + n) for n in ('M_ScanMaster', 'M_Facade')]; tx = lambda n: dict(Color=n + '_diff', Normal=n + '_nor_dx', ARM=n + '_arm')
    inst('M_TwinStone', fa, dict(Streaks=.34, StreakAt=.52, Gain=2.8), dict(White=(.93, .90, .835), Old=(.79, .75, .68), Dirt=(.50, .455, .385)))
    inst('M_TwinPave', sm, dict(TileU=.5, TileV=.5, Desat=.6, MacroLo=.68, MacroHi=1.12, VarLo=1, VarHi=1), dict(Tint=(1.15, 1.02, .88)), tx('square_concrete_pavers'))
    k3 = lambda m, *v: m.e('Constant3Vector', constant=ue.LinearColor(*v, 1))
    # office glass: blue-grey mirror, every pane a little different, one in six with a blind down, rain marks on all
    m = Mat('M_TwinGlass', two=True); vc = m.e('VertexColor'); w = m.tex('Dust', 'rough_plaster_broken_disp', m.uv(m.c(.35))); bl = m.sat(m.mul(m.sub((vc, 'B'), .84), 60.)); d = m.sat(m.mul(m.sub((w, 'R'), .35), 1.5))
    m.out(m.lerp(m.mul(k3(m, .040, .058, .070), m.lerp(.55, 1.5, (vc, 'B'))), k3(m, .30, .285, .25), m.mul(bl, .75)), 'BASE_COLOR'); m.out(m.lerp(.45, .08, bl), 'METALLIC'); m.out(m.add(m.lerp(.05, .11, (vc, 'B')), m.mul(d, .07)), 'ROUGHNESS'); m.out(m.c(.8), 'SPECULAR'); m.done()
    m = Mat('M_TwinSign', two=True); vc = m.e('VertexColor'); m.out((vc, ''), 'BASE_COLOR'); m.out(m.mul((vc, ''), m.sp('Nits', 1500)), 'EMISSIVE_COLOR'); m.out(m.c(.4), 'ROUGHNESS'); m.done()
if 'maarif' in STEPS: maarif_materials()

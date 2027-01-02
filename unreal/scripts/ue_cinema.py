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
# Inside: the street's wear does not belong here. Textures are laid from three sides, so nothing stretches on round cushions and columns; the colour comes from the model.
def cinema_inside_materials():
    def frame(m, W_):
        vc, wp, nr = m.e('VertexColor'), m.e('WorldPosition'), m.e('VertexNormalWS')
        def mask(a, **k): x = m.e('ComponentMask', **{**dict(r=False, g=False, b=False), **k}); m.link(a, x, ''); return x
        ab = m.e('Abs'); m.link(nr, ab, ''); q = m.mul(m.mul(ab, ab), m.mul(ab, ab)); wx, wy, wz = mask(q, r=True), mask(q, g=True), mask(q, b=True); s = m.add(m.add(wx, wy), m.add(wz, .0001)); d = m.e('Divide'); m.link(m.c(1.), d, 'A'); m.link(s, d, 'B'); wx, wy, wz = [m.mul(a, d) for a in (wx, wy, wz)]
        pz, py, px = mask(wp, r=True, g=True), mask(wp, r=True, b=True), mask(wp, g=True, b=True); n_ = [0]
        def tri(t, size, ch='R'): n_[0] += 1; a, b, c = [m.tex(f'{t[:6]}{n_[0]}{k}', t, m.mul(p, 1 / size)) for k, p in (('z', pz), ('y', py), ('x', px))]; return m.add(m.add(m.mul((a, ch), wz), m.mul((b, ch), wy)), m.mul((c, ch), wx)), (a, b, c)
        def bump(t, size, k):
            _, (a, b, c) = tri(t, size); X, Y, Z = k3(m, 1, 0, 0), k3(m, 0, 1, 0), k3(m, 0, 0, 1); pl = lambda n, T_, B_, w: m.mul(m.add(m.mul(T_, (n, 'R')), m.mul(B_, (n, 'G'))), w)
            v = m.add(m.add(pl(a, X, Y, wz), pl(b, X, Z, wy)), pl(c, Y, Z, wx)); n = m.e('Normalize'); m.link(m.add(nr, m.mul(v, k)), n, 'VectorInput'); m.m.set_editor_property('tangent_space_normal', False); m.out(n, 'NORMAL')
        return vc, tri, bump
    for name, tb, sb, kb, tf, sf, lo, hi, r0, r1, spec in (('M_CineRoom', 'white_plaster_02_nor_dx', 140., .22, 'rough_plasterbrick_05_disp', 210., .84, 1.08, .62, .86, .3), ('M_CineCarpet', 'wool_nor_dx', 9., .9, 'rough_plasterbrick_05_disp', 95., .68, 1.22, .92, 1., .12), ('M_CineLeather', 'tram_plastic_nor_dx', 13., .9, 'rough_plasterbrick_05_disp', 70., .72, 1.05, .40, .54, .32), ('M_CineVelvet', 'caban_nor_dx', 14., .55, 'rough_plasterbrick_05_disp', 60., .78, 1.16, .84, .97, .2)):
        m = Mat(name, two=True); vc, tri, bump = frame(m, 0); f, _ = tri(tf, sf); f = m.sat(m.add(m.mul(m.sub(f, .5), 1.6), .5)); col = m.mul((vc, ''), m.lerp(lo, hi, f))
        if name == 'M_CineCarpet': w, _ = tri('wool_diff', 9.); col = m.mul(col, m.lerp(.55, 1.45, w))
        if name == 'M_CineVelvet': fr = m.e('Fresnel', exponent=3., base_reflect_fraction=.0); col = m.mul(col, m.lerp(1., 1.9, fr))      # pile catches light at its edges
        m.out(col, 'BASE_COLOR'); m.out(m.lerp(r0, r1, f), 'ROUGHNESS'); m.out(m.c(spec), 'SPECULAR'); bump(tb, sb, kb); m.done()
if 'cine' in STEPS: cinema_inside_materials()

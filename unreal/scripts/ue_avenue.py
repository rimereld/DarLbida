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
def tram_materials():      # surfaces of the tram; pictures from tram_textures.py are neutral and take the colour of each part (alpha = share of bare metal)
    def surface(name, tx, size, bump, rough=1., spec=.5, lift=2., fuzz=0., big=0., metal=False):
        m = Mat(name, two=True, shading=ue.MaterialShadingModel.MSM_CLEAR_COAT if metal else None); vc = m.e('VertexColor'); u = m.uv(m.c(1 / size)); D, N, A_ = [m.tex(k, f'tram_{tx}_{e}', u) for k, e in (('Color', 'diff'), ('Normal', 'nor_dx'), ('ARM', 'arm'))]
        k = m.mul((vc, ''), m.mul(D, m.sp('Lift', lift))); r_ = m.mul((A_, 'G'), m.sp('Rough', rough))
        if big: mac = m.tex('Macro', 'rough_plasterbrick_05_disp', m.uv(m.c(1 / big))); k = m.mul(k, m.lerp(.82, 1.10, (mac, 'R')))
        if fuzz: k = m.add(k, m.mul(m.mul((vc, ''), m.e('Fresnel', exponent=3., base_reflect_fraction=0.)), m.c(fuzz)))      # the nap of the cloth catches light from the side
        if metal:      # brush lines only where metal shows; black glass and enamel stay smooth; clear varnish on top with the engine's default values
            a = (vc, 'A'); k = m.mul((vc, ''), m.lerp(1., m.mul(m.mul(D, m.sp('Lift', lift)), 1.25), a)); m.out(a, 'METALLIC'); r_ = m.lerp(m.mul(r_, .22), r_, a)
        m.out(k, 'BASE_COLOR'); m.out(r_, 'ROUGHNESS'); m.out(m.nstr(N, m.mul((vc, 'A'), m.sp('Bump', bump)) if metal else m.sp('Bump', bump)), 'NORMAL'); m.out(m.c(spec), 'SPECULAR')
        if not metal: m.out((A_, 'R'), 'AMBIENT_OCCLUSION')
        m.done()
    surface('M_TramMetal', 'metal2', 1.5, .30, metal=True); surface('M_TramCloth', 'cloth3', .30, 1., spec=.25, fuzz=1.5, lift=1.5); surface('M_TramFloor', 'floor2', 1.2, .7, big=4.3); surface('M_TramPlastic', 'plastic', .6, .28); surface('M_TramRubber', 'rubber', .4, 1.)
    m = Mat('M_LampChrome', two=True); vc = m.e('VertexColor'); m.out(m.mul((vc, ''), m.c(1.75)), 'BASE_COLOR'); m.out(m.c(1.), 'METALLIC'); m.out(m.c(.09), 'ROUGHNESS'); m.done()
    for n, t, q in (('M_LampBulb', (1., .93, .80), 42000), ('M_LampLed', (1., .03, .02), 9000)): inst(n, ue.load_asset('/Game/Materials/M_Glow'), dict(Nits=q), dict(Tint=t))
    for n, t, op, hi in (('M_LampGlass', (.80, .86, .88), .05, .50), ('M_LampRed', (.45, .008, .008), .62, .85)):      # moulded glass: ribs and water marks change how much one sees through
        m = Mat(n, two=True, blend=TL); m.m.set_editor_property('translucency_lighting_mode', ue.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING); t_ = m.e('TextureCoordinate'); D, N = m.tex('Ribs', 'tram_lens_disp', t_), m.tex('Normal', 'tram_lens_nor_dx', t_); fr = m.e('Fresnel', exponent=4., base_reflect_fraction=0.)
        m.out(k3(m, *t), 'BASE_COLOR'); m.out(m.sat(m.add(m.lerp(op, hi, fr), m.mul((D, 'R'), .20))), 'OPACITY'); m.out(m.add(.03, m.mul((D, 'G'), .25)), 'ROUGHNESS'); m.out(N, 'NORMAL'); m.out(m.c(.7), 'SPECULAR'); m.done()
    # windscreen and cab windows: dark tint, a little see-through, the street mirrored in them, dust where the wipers do not reach
    m = Mat('M_TramWindow', two=True, blend=ue.BlendMode.BLEND_ALPHA_COMPOSITE); m.m.set_editor_property('translucency_lighting_mode', ue.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING); w = m.tex('Dirt', 'rough_plaster_broken_disp', m.uv(m.c(.9))); f = m.tex('Fine', 'rough_plasterbrick_05_disp', m.uv(m.c(5.))); du = m.sat(m.mul(m.mul((w, 'R'), (f, 'R')), m.sp('Dust', .28))); fr = m.e('Fresnel', exponent=4., base_reflect_fraction=.03)
    m.out(m.add(m.mul(k3(m, .28, .25, .21), du), k3(m, .003, .005, .005)), 'BASE_COLOR'); m.out(m.sat(m.add(m.add(m.sp('Tint', .66), m.mul(du, .4)), m.mul(fr, .3))), 'OPACITY'); m.out(m.add(.02, m.mul(du, .5)), 'ROUGHNESS'); m.out(m.c(.9), 'SPECULAR'); m.done()
    for n, glow in (('M_StopPrint', 0), ('M_StopGlow', 1)):      # printed signs (a little faded and dusty) and lit screens of the guichet
        m = Mat(n, two=True); D = m.tex('Color', 'tram_prints_diff', m.e('TextureCoordinate')); w = m.tex('Dirt', 'rough_plaster_broken_disp', m.mul(m.e('TextureCoordinate'), m.c(5.))); k = m.mul(D, m.lerp(.62, 1.02, m.sat(m.mul((w, 'R'), 1.6)))); m.out(m.mul(k, .15 if glow else .9), 'BASE_COLOR'); m.out(m.lerp(.50, .28, (w, 'R')) if not glow else m.c(.12), 'ROUGHNESS'); glow and m.out(m.mul(m.mul(D, D), m.sp('Nits', 2600.)), 'EMISSIVE_COLOR'); m.done()
if 'avenue' in STEPS: avenue_materials()
if 'avenue' in STEPS or 'tram' in STEPS: tram_materials()

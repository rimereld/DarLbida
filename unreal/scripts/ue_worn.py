# Years of use on everything plain: painted plaster, painted metal, house fronts, roller shutters. Run by ue_mall.py (step `mat`). Pictures from worn_textures.py; the rounded edges made by place_kit.worn() carry 0 in the vertex alpha: there paint and plaster come off first.
# The wear lies on the surface in world centimetres (wall: along x height), so it never stretches and never stops at the joint of two pieces; relief is added to the normal in world space because many small pieces have no useful UVs.
def worn_frame(m):
    vc = m.e('VertexColor'); wp, nr = m.e('WorldPosition'), m.e('VertexNormalWS'); mask = lambda a, **k: (lambda x: (m.link(a, x, ''), x)[1])(m.e('ComponentMask', **{**dict(r=False, g=False, b=False), **k})); z = mask(wp, b=True)
    def two(cls, a, b): n = m.e(cls); m.link(a, n, 'A'); m.link(b, n, 'B'); return n
    cr = two('CrossProduct', nr, k3(m, 0, 0, 1)); dt = two('DotProduct', wp, cr); ap = two('AppendVector', dt, m.mul(z, -1.)); ab = m.e('Abs'); m.link(mask(nr, b=True), ab, ''); flat_ = m.sat(m.mul(m.sub(ab, .7), 20.)); P_ = m.lerp(ap, mask(wp, r=True, g=True), flat_)
    T_, B_ = m.lerp(cr, k3(m, 1, 0, 0), flat_), m.lerp(k3(m, 0, 0, -1), k3(m, 0, 1, 0), flat_)
    def relief(parts, extra=None):      # parts = [(normal picture, strength)]
        v = extra
        for N, a in parts: q = m.mul(m.add(m.mul(T_, (N, 'R')), m.mul(B_, (N, 'G'))), a); v = m.add(v, q) if v else q
        n = m.e('Normalize'); m.link(m.add(nr, v), n, 'VectorInput'); m.m.set_editor_property('tangent_space_normal', False); m.out(n, 'NORMAL')
    soft = lambda a, k=1.5: m.sat(m.add(m.mul(m.sub(a, .5), k), .5)); edge = m.sub(1., (vc, 'A'))
    w1, w2 = m.tex('Age', 'street_age_disp', m.mul(P_, 1 / 260.)), m.tex('Age2', 'street_age_disp', m.add(m.mul(P_, 1 / 97.), .37)); loose = m.add(m.mul((w1, 'R'), .62), m.mul((w2, 'R'), .38))
    off = lambda at, e, low, k=22.: m.sat(m.mul(m.sub(m.add(loose, m.add(m.mul(edge, e), low)), at), k))
    return vc, z, ap, flat_, P_, relief, soft, edge, w1, w2, off
def painted():
    for n, metal, far in (('M_VCMatte', 0, 0.), ('M_VCSatin', 1, 0.), ('M_ShopFrame', 1, .13)):      # far: newer paint, chips only here and there
        m = Mat(n, two=True); vc, z, ap, flat_, P_, relief, soft, edge, w1, w2, off = worn_frame(m); ro, am = (.42, .55) if metal else (.82, 1.)
        big, fine, str_ = m.tex('Big', 'rough_plasterbrick_05_disp', m.mul(P_, 1 / 290.)), m.tex('Fine', 'rough_plaster_broken_disp', m.mul(P_, 1 / 62.)), m.tex('Streaks', 'rough_plaster_broken_disp', m.mul(ap, k2(m, 1 / 75., 1 / 900.)))
        g_, f_ = soft((big, 'R')), soft((fine, 'R'), 1.6); low = m.mul(m.mul(m.sat(m.sub(1., m.mul(z, 1 / 75.))), m.sat(m.mul(m.add(z, 40.), .05))), m.lerp(.25, 1., g_)); k = m.mul(m.lerp(1 - .20 * am, 1 + .10 * am, g_), m.lerp(1 - .14 * am, 1 + .08 * am, f_)); run = m.mul(m.sat(m.mul(m.sub(.40, (str_, 'R')), 3.)), m.sub(1., flat_)); k = m.mul(k, m.sub(1., m.mul(run, .18 * am)))
        chip = m.mul(off((.94 if metal else .92) + far, .46 if metal else .40, m.mul(low, .08)), m.sp('Chips', .9)); k = m.mul(k, m.lerp(1., .74, (w1, 'B'))); col = m.mul((vc, ''), k)
        if metal:      # dust film on dark paint, rust where it has come off, a rusty run below
            rust = m.lerp(k3(m, .050, .020, .009), k3(m, .175, .070, .024), f_); col = m.lerp(col, k3(m, .175, .150, .118), m.mul((w2, 'B'), m.sp('DustFilm', .17))); col = m.lerp(col, rust, m.mul(run, .22)); under = m.lerp(rust, k3(m, .26, .25, .235), m.mul(edge, soft((w2, 'R'), 3.)))
        else: under = m.lerp((vc, ''), k3(m, .300, .262, .215), .72); col = m.mul(col, m.sub(1., m.mul((w1, 'G'), .55)))
        col = m.lerp(col, m.mul(under, m.lerp(.8, 1.15, f_)), chip); m.out(m.lerp(col, k3(m, .105, .085, .062), m.mul(low, .42 * am)), 'BASE_COLOR')
        r_ = m.sat(m.add(ro - .08, m.add(m.mul(f_, .12), m.mul(low, .2)))); r_ = m.add(r_, m.mul((w2, 'B'), .22)) if metal else r_; m.out(m.sat(m.lerp(r_, .84, chip)), 'ROUGHNESS')
        relief([(m.tex('Relief', 'street_agemetal_nor_dx' if metal else 'street_agewall_nor_dx', m.mul(P_, 1 / 260.)), m.sp('Bump', .75 if metal else .8))]); m.done()
    # house fronts: lime paint on render; names of the numbers as before, the places set their own
    m = Mat('M_Facade'); vc, z, ap, flat_, P_, relief, soft, edge, w1, w2, off = worn_frame(m); u = m.mul(P_, .0034); D, N, R_ = m.tex('Color', 'white_plaster_02_diff', u), m.tex('Normal', 'white_plaster_02_nor_dx', u), m.tex('ARM', 'white_plaster_02_arm', u)
    st = m.tex('Streak', 'rough_plaster_broken_disp', m.mul(ap, k2(m, .0042, .00035))); st2 = m.tex('Streak2', 'rough_plasterbrick_05_disp', m.mul(ap, k2(m, .0021, .0002))); mac, fine = m.tex('Macro', 'rough_plasterbrick_05_disp', m.mul(P_, .0006)), m.tex('Fine', 'rough_plaster_broken_disp', m.mul(P_, 1 / 62.))
    base = m.lerp(m.vp('Old', (.40, .33, .245)), m.vp('White', (.86, .84, .79)), m.sat(m.mul((vc, 'B'), 1.1))); g = m.mul(m.sat(m.mul(m.sub((st, 'R'), m.sp('StreakAt', .50)), 3.2)), m.sat(m.mul(m.sub((st2, 'R'), .35), 3.))); d = m.mul(m.desat(D, m.c(.9)), m.sp('Gain', 2.35)); col = m.mul(m.mul(base, m.lerp(1., d, .75)), m.lerp(.80, 1.10, (mac, 'R'))); dirt = m.vp('Dirt', (.46, .42, .36)); col = m.lerp(col, m.mul(col, dirt), m.mul(g, m.sp('Streaks', .38)))
    low = m.mul(m.sat(m.sub(1., m.mul(z, 1 / 115.))), m.lerp(.35, 1., soft((mac, 'R'), 2.))); col = m.mul(col, m.lerp(1., .78, (w1, 'B'))); col = m.mul(col, m.sub(1., m.mul((w1, 'G'), .60)))
    chip = m.mul(off(.885, .40, m.mul(low, .10), 30.), m.sp('Chips', .95)); under = m.mul(k3(m, .330, .275, .210), m.lerp(.62, 1.20, (fine, 'R'))); col = m.lerp(col, under, chip); col = m.lerp(col, m.mul(col, k3(m, .46, .40, .33)), m.mul(low, .75))
    m.out(col, 'BASE_COLOR'); m.out(m.lerp(m.lerp((R_, 'G'), .9, .5), .95, chip), 'ROUGHNESS'); m.out(m.c(.3), 'SPECULAR'); relief([(N, .7), (m.tex('Relief', 'street_agewall_nor_dx', m.mul(P_, 1 / 260.)), m.sp('Bump', .9))]); m.done()
    # roller shutters, pulled down: slats of 8 cm, dents, rust from the bottom up; grey, cream, blue or green by the number of the shop (vertex B)
    m = Mat('M_RollShutter', two=True); vc, z, ap, flat_, P_, relief, soft, edge, w1, w2, off = worn_frame(m); fr = m.e('Frac'); m.link(m.mul(z, 1 / 8.), fr, ''); fine, str_ = m.tex('Fine', 'rough_plaster_broken_disp', m.mul(P_, 1 / 62.)), m.tex('Streaks', 'rough_plaster_broken_disp', m.mul(ap, k2(m, 1 / 60., 1 / 700.))); step = lambda a: m.sat(m.mul(m.sub((vc, 'B'), a), 80.)); f_ = soft((fine, 'R'), 1.6)
    col = m.lerp(m.lerp(m.lerp(k3(m, .40, .385, .35), k3(m, .065, .135, .215), step(.34)), k3(m, .33, .33, .325), step(.52)), k3(m, .085, .165, .115), step(.84)); groove = m.sat(m.mul(m.sub(.10, fr), 14.)); low = m.sat(m.sub(1., m.mul(z, 1 / 90.))); run = m.sat(m.mul(m.sub(.42, (str_, 'R')), 3.)); rust = m.lerp(k3(m, .055, .022, .010), k3(m, .175, .072, .026), f_)
    col = m.mul(m.mul(col, m.lerp(.80, 1.08, f_)), m.lerp(1., .70, (w1, 'B'))); col = m.lerp(col, rust, m.mul(run, m.lerp(.10, .40, low))); chip = off(.90, .40, m.mul(low, .13)); col = m.lerp(col, rust, chip); col = m.mul(col, m.lerp(1., .30, groove)); m.out(m.lerp(col, k3(m, .105, .085, .062), m.mul(low, .35)), 'BASE_COLOR'); m.out(m.lerp(m.lerp(.46, .66, (w2, 'B')), .88, chip), 'ROUGHNESS'); m.out(m.lerp(.35, 0., chip), 'METALLIC')
    relief([(m.tex('Relief', 'street_agemetal_nor_dx', m.mul(P_, 1 / 260.)), 1.2)], m.mul(k3(m, 0, 0, 1), m.mul(m.mul(m.sub(fr, .5), 1.1), m.sub(1., flat_)))); m.done()

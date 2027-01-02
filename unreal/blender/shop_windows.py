# Lit shop windows one can look into: vitrine(S, a, b, z0, z1, d, kind) hangs behind an opening of the wall S. Borrowed by street scripts; needs Buf, Side, lathe, tube. Buffers: VW plain colours, VS shiny goods, VG clear glass, VL lamps.
VW, VS, VG, VL = [Buf() for _ in range(4)]; gv = np.random.default_rng(55); KINDS_V = ('clothes', 'shoes', 'phones', 'perfume', 'bags', 'sweets', 'books'); CV = [(.42, .05, .05), (.05, .11, .26), (.62, .58, .50), (.10, .22, .14), (.50, .30, .08), (.03, .03, .035), (.45, .22, .26), (.16, .28, .32), (.60, .44, .30), (.30, .28, .26)]
VT = []
def vitrine(S, a, b, z0, z1, d, kind, deep=1.7):      # d = where the glass stands, behind the wall face
    q_ = S.p((a + b) / 2, 1.6)[:2]; VT.append((kind, *[round(float(v), 1) for v in q_], *[round(float(v), 2) for v in S.n[:2]])); col = lambda: tuple(np.array(CV[int(gv.integers(len(CV)))]) * gv.uniform(.8, 1.1)); wall_ = tuple(np.array([(.50, .47, .42), (.34, .30, .26), (.46, .42, .44), (.20, .24, .25), (.52, .50, .46)][int(gv.integers(5))]))
    P_ = lambda x, z, e: S.p(x, z, -d - e); O2 = lambda x, e: np.array(P_(x, 0, e)[:2])
    VW.poly([P_(a, z0, deep), P_(b, z0, deep), P_(b, z1, deep), P_(a, z1, deep)], [(a, z0), (b, z0), (b, z1), (a, z1)], wall_)
    for x, o in ((a, 1), (b, -1)): VW.poly([P_(x, z0, 0), P_(x, z0, deep), P_(x, z1, deep), P_(x, z1, 0)][::o], [(0, 0), (1, 0), (1, 1), (0, 1)][::o], tuple(v * .9 for v in wall_))
    VW.poly([P_(a, z0, 0), P_(b, z0, 0), P_(b, z0, deep), P_(a, z0, deep)], [(a, 0), (b, 0), (b, 1), (a, 1)], (.30, .24, .18)); VW.poly([P_(a, z1, deep), P_(b, z1, deep), P_(b, z1, 0), P_(a, z1, 0)], [(a, 0), (b, 0), (b, 1), (a, 1)], (.45, .44, .42))
    for x in np.arange(a + .45, b - .2, .95): VL.poly([P_(x - .09, z1 - .015, .62), P_(x + .09, z1 - .015, .62), P_(x + .09, z1 - .015, .44), P_(x - .09, z1 - .015, .44)], [(0, 0)] * 4, (1., .86, .66))
    VG.poly([P_(a, z0, 0), P_(b, z0, 0), P_(b, z1, 0), P_(a, z1, 0)], [(a, z0), (b, z0), (b, z1), (a, z1)], (1, 0, .5))
    def block(B, x0, x1, h0, h1, e0, e1, c): S.box(B, x0, x1, h0, h1, -d - e1, -d - e0, c)
    w = b - a; c_ = col()
    if kind in ('clothes', 'shoes', 'bags', 'watches', 'glasses', 'cafe', 'lobby'):      # framed poster on the back wall: an eight-pointed star on a plain ground
        l_ = tuple(min(.8, v * 1.5 + .05) for v in c_); block(VW, a + w * .3, b - w * .3, z0 + 1.3, z0 + 2.3, deep - .04, deep, c_); block(VW, a + w * .3 + .06, b - w * .3 - .06, z0 + 1.36, z0 + 2.24, deep - .05, deep - .04, l_)
        for r_, e, cc in ((.34, .054, c_), (.20, .058, l_), (.11, .062, c_)):
            for o in (0, math.pi / 4): VW.poly([P_((a + b) / 2 + r_ * math.cos(o + k * math.pi / 2), z0 + 1.8 + r_ * math.sin(o + k * math.pi / 2), deep - e - o * .002) for k in range(4)], [(0, 0), (1, 0), (1, 1), (0, 1)], cc)
    if kind == 'clothes':
        for x in np.arange(a + .5, b - .35, .78):      # tailor's busts in tunics, coats and caftans
            e = float(gv.uniform(.45, .85)); c = col(); q = O2(x + gv.uniform(-.08, .08), e); long_ = gv.random() < .55; lathe(VS, q, [(.16, z0), (.16, z0 + .02), (.018, z0 + .05), (.018, z0 + .80)], 12, (.25, .24, .22)); h = z0 + .10
            lathe(VW, q, [(.24 if long_ else .17, h + (.16 if long_ else .68)), (.19, h + .72), (.155, h + .92), (.125, h + 1.02), (.165, h + 1.24), (.17, h + 1.34), (.06, h + 1.43), (.045, h + 1.50), (0, h + 1.51)], 18, c, .05, 9)
            for s in (-1, 1): p = S.t * s; o = np.array((*q, h + 1.34)); tube(VW, [o + np.array((*(p * .15), .0)), o + np.array((*(p * .215), -.22)), o + np.array((*(p * .225), -.52))], [.055, .048, .040], 8, c)
            tube(VW, [(*(q + S.n * .17), h + 1.30), (*(q + S.n * .165), h + .74)], .012, 5, (.55, .42, .14) if long_ else tuple(v * .5 for v in c))
    elif kind in ('shoes', 'bags'):
        for i in range(3):
            e = .35 + i * .38; z = z0 + .12 + i * .34; block(VW, a + .12, b - .12, z0, z, e, e + .36, (.55, .52, .47)); x = a + .28
            while x < b - .4:
                c = col()
                if kind == 'shoes':
                    for k in (0, .12): block(VS, x + k, x + k + .085, z, z + .055, e + .05, e + .31, tuple(v * .6 for v in c)); block(VS, x + k + .005, x + k + .08, z + .055, z + .115, e + .17, e + .31, c); block(VS, x + k + .01, x + k + .075, z + .055, z + .080, e + .06, e + .17, c)
                    x += float(gv.uniform(.32, .46))
                else: bw, bh = gv.uniform(.24, .36), gv.uniform(.18, .28); block(VS, x, x + bw, z, z + bh, e + .10, e + .24, c); block(VS, x + bw * .44, x + bw * .56, z + bh * .55, z + bh * .68, e + .09, e + .10, (.55, .42, .16)); tube(VS, [P_(x + bw * (.22 + .56 * t), z + bh + .13 * math.sin(math.pi * t), e + .17) for t in np.linspace(0, 1, 9)], .010, 5, tuple(v * .6 for v in c)); x += float(bw + gv.uniform(.12, .25))
    elif kind == 'phones':
        for z in (z0 + .75, z0 + 1.15, z0 + 1.55, z0 + 1.95):
            block(VW, a + .15, b - .15, z - .03, z, .30, .55, (.60, .59, .57))
            for x in np.arange(a + .25, b - .3, .19):
                if gv.random() < .85: c = col(); block(VS, x, x + .078, z, z + .155, .40, .412, (.02, .02, .022)); block(VL if gv.random() < .5 else VS, x + .005, x + .073, z + .008, z + .147, .398, .40, tuple(v * .5 for v in c))
        block(VW, a + .15, b - .15, z0, z0 + .6, .25, .75, (.10, .16, .28))
    elif kind in ('watches', 'glasses'):      # sloping trays, each with a row of small things
        for i in range(4):
            e, z = .30 + i * .24, z0 + .45 + i * .24; block(VW, a + .12, b - .12, z0, z, e, e + .24, (.10, .09, .09) if kind == 'watches' else (.60, .58, .55))
            for x in np.arange(a + .24, b - .24, .13 if kind == 'watches' else .24):
                if gv.random() < .12: continue
                c = col()
                if kind == 'watches': o = np.array(P_(x, z + .05, e + .10)); lathe(VW, O2(x, e + .10), [(.030, z), (.030, z + .06), (0, z + .06)], 10, (.45, .42, .38)); tube(VS, [P_(x + .034 * math.cos(h), z + .062 + .006 * math.sin(h), e + .10 + .034 * math.sin(h)) for h in np.linspace(0, 2 * math.pi, 13)], .006, 5, tuple(v * .5 for v in c)); lathe(VS, O2(x, e + .10), [(.019, z + .060), (.019, z + .070), (0, z + .070)], 14, (.62, .58, .48) if gv.random() < .5 else (.55, .40, .14))
                else:
                    for k in (-.033, .033): tube(VS, [P_(x + k + .025 * math.cos(h), z + .045 + .020 * math.sin(h), e + .06) for h in np.linspace(0, 2 * math.pi, 13)], .0035, 5, tuple(v * .4 for v in c)); tube(VS, [P_(x + k * 1.75, z + .05, e + .06), P_(x + k * 1.75, z + .045, e + .19)], .003, 4, tuple(v * .4 for v in c))
                    S.box(VS, x - .008, x + .008, z + .048, z + .054, -d - e - .064, -d - e - .056, tuple(v * .4 for v in c))
    elif kind in ('cafe', 'lobby'):
        block(VW, a + w * .30, b - .1, z0, z0 + .72, deep - .55, deep - .05, (.24, .13, .06)); block(VS, a + w * .28, b - .08, z0 + .72, z0 + .76, deep - .58, deep - .03, (.52, .50, .46))
        if kind == 'cafe':
            x = b - .75; block(VS, x - .30, x + .30, z0 + .80, z0 + 1.18, deep - .45, deep - .12, (.45, .44, .43)); block(VS, x - .32, x + .32, z0 + 1.18, z0 + 1.22, deep - .48, deep - .10, (.30, .04, .03)); [lathe(VS, O2(x + k, deep - .42), [(.025, z0 + .94), (.025, z0 + .99), (0, z0 + .99)], 10, (.05, .05, .05)) for k in (-.14, .14)]
            for x in np.arange(a + w * .30 + .15, b - 1.2, .26): lathe(VW, O2(x, deep - .32), [(.10, z0 + .77), (.11, z0 + .785), (.085, z0 + .785), (.08, z0 + .85), (0, z0 + .87)], 16, [(.45, .25, .09), (.20, .09, .04), (.62, .50, .32), (.50, .10, .08)][int(gv.integers(4))])
            for x in np.arange(a + .6, b - .4, 1.25):
                q = O2(x, .55); lathe(VS, q, [(.20, z0), (.20, z0 + .02), (.03, z0 + .04), (.03, z0 + .66), (.30, z0 + .67), (.30, z0 + .70), (0, z0 + .70)], 20, (.30, .17, .08)); lathe(VS, q + S.t * .08, [(.06, z0 + .70), (.065, z0 + .71), (.030, z0 + .71), (.038, z0 + .76), (.032, z0 + .76), (0, z0 + .72)], 14, (.68, .66, .62))
                for s in (-1, 1): r_ = q + S.t * s * .43; lathe(VW, r_, [(.17, z0 + .38), (.18, z0 + .42), (0, z0 + .43)], 16, (.40, .05, .04)); [tube(VS, [(*(r_ + S.t * .10 * i + S.n * .10 * j), z0 + .38), (*(r_ + S.t * .15 * i + S.n * .15 * j), z0)], .010, 5, (.06, .06, .06)) for i in (-1, 1) for j in (-1, 1)]
        else:
            m = a + w * .30; c = (.50, .17, .03); block(VW, m - .85, m + .85, z0 + .12, z0 + .40, .45, 1.10, c); block(VW, m - .85, m + .85, z0 + .40, z0 + .74, .92, 1.10, c); [block(VW, m + s - .09, m + s + .09, z0 + .10, z0 + .56, .42, 1.12, c) for s in (-.85, .85)]; [block(VW, m - .74 + k, m - .04 + k, z0 + .40, z0 + .49, .46, .92, tuple(v * 1.12 for v in c)) for k in (0, .76)]
            q = O2(b - .5, .5); lathe(VW, q, [(.15, z0), (.19, z0 + .38), (.17, z0 + .38), (0, z0 + .35)], 18, (.56, .54, .50))
            for k in range(14):
                h = k * 2.4; l = gv.uniform(.5, .95); v = np.array([math.cos(h), math.sin(h)]) * .24; o = np.array((*q, z0 + .34)); L = [o + np.array((*(v * t ** 1.6), l * t * (1 - .15 * t))) for t in (0, .35, .7, 1)]; n_ = np.array([-v[1], v[0]]) / .24
                for i in range(3): r0, r1 = (.012, .035, .030, .002)[i], (.012, .035, .030, .002)[i + 1]; f = [(*(L[i][:2] - n_ * r0), L[i][2]), (*(L[i][:2] + n_ * r0), L[i][2]), (*(L[i + 1][:2] + n_ * r1), L[i + 1][2]), (*(L[i + 1][:2] - n_ * r1), L[i + 1][2])]; gc = (.05, gv.uniform(.13, .20), .04); VW.poly(f, [(0, 0), (1, 0), (1, 1), (0, 1)], gc); VW.poly(f[::-1], [(0, 0), (1, 0), (1, 1), (0, 1)], gc)
    else:      # perfume, sweets, books: shelves set out in rows of the same thing
        for i, z in enumerate(np.arange(z0 + .25, z1 - .45, .42)):
            block(VW, a + .1, b - .1, z - .025, z, .55, .95, (.50, .47, .42)); x = a + .18
            while x < b - .3:
                c = col(); n = int(gv.integers(2, 6)); bw, bh = (gv.uniform(.05, .09), gv.uniform(.10, .2)) if kind == 'perfume' else (gv.uniform(.14, .22), gv.uniform(.08, .16)) if kind == 'sweets' else (gv.uniform(.025, .05), gv.uniform(.2, .28))
                for _ in range(n):
                    if x + bw > b - .15: break
                    block(VS, x, x + bw, z, z + bh, .60, .60 + (.05 if kind == 'perfume' else .15), c if kind != 'books' else col()); kind == 'perfume' and block(VS, x + bw * .3, x + bw * .7, z + bh, z + bh + .035, .61, .64, (.55, .44, .18)); x += bw + (.025 if kind != 'books' else .002)
                x += float(gv.uniform(.03, .12))
def vitrines_done(ext):
    print('SHOP WINDOWS', len(VT), VT)
    for n, b, m in (('ShopInside', VW, 'M_VCMatte'), ('ShopThings', VS, 'M_VCSatin'), ('ShopLamps', VL, 'M_CineGlow')): ext(n, b, m)
    emit('ShopGlassV', VG, 'M_ShopGlass'); VG.f and pieces('ShopGlassV', ['ShopGlassV'], 40., False)

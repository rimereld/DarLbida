# Hanout Lhaj, the corner grocery after mimi's two photos (references/epicerie_inside.png, epicerie_outside.png): tiled roof with a cut white board, rolled-up shutter, red fridge with torn stickers, water and sodas on cardboard,
# crates and snack boxes, and inside a stone counter over gold-framed fridges, breads, eggs, biscuits, sweets and full shelves. Labels: scripts/hanout_textures.py (8 x 8 cells). Run by home.py; hanout(S, a, b) fills one bay.
HS, HV, HP, HL, HG, HM, HT = [Buf() for _ in range(7)]      # printed | painted | clear bottles | lit | fridge glass | bright metal | roof tiles
def hanout(S, a, b):
    g = np.random.default_rng(361); Z = .15; W1 = (1, 1, 1); w = b - a; A, B = a + .35, b - .35; DEP_ = 3.0; lin = lambda *v: v
    cuv = lambda r, c, u, v: ((c + .012 + .976 * u) / 8, 1 - (r + .988 - .976 * v) / 8)
    def pic(S, x0, x1, z0, z1, d, r, c, k=W1, B=None, uv=(0, 0, 1, 1)): (B or HS).poly([S.p(x0, z0, d), S.p(x1, z0, d), S.p(x1, z1, d), S.p(x0, z1, d)], [cuv(r, c, *q) for q in ((uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3]))], k)
    def carton(S, x0, x1, z0, z1, d0, d1, r, c, side=None, k=W1, open_=False):      # printed box: front, both ends and top
        E = [Side(S.p(x1, 0, d1)[:2], S.p(x1, 0, d0)[:2]), Side(S.p(x0, 0, d0)[:2], S.p(x0, 0, d1)[:2])]; kk = tuple(v * .9 for v in k); pic(S, x0, x1, z0, z1, d1, r, c, k); r2, c2 = side or (r, c)
        for e in E: pic(e, 0, e.l, z0, z1, 0, r2, c2, kk)
        q = [S.p(x0, z1, d1), S.p(x1, z1, d1), S.p(x1, z1, d0), S.p(x0, z1, d0)]; HS.poly(q, [cuv(7, 3, *u) for u in ((0, 0), (1, 0), (1, .6), (0, .6))], k)
    def turned(B, x, y, prof, n, c, cell=None, ph=0., reps=1, rib=0., nr=10):      # ring profile [(r, z)], label wrapped round when a cell is given
        zs = [p[1] for p in prof]; z0, z1 = min(zs), max(zs); n_ = n
        for (r0, a0), (r1, a1) in zip(prof, prof[1:]):
            for i in range(n_):
                t0, t1 = [2 * math.pi * (i + e) / n_ for e in (0, 1)]; f = lambda t, r: (x + r * (1 + rib * math.cos(nr * t)) * math.cos(t), y + r * (1 + rib * math.cos(nr * t)) * math.sin(t)); u0 = ((i / n_ + ph) * reps) % 1; u1 = min(1, u0 + reps / n_); uv = [(0, 0)] * 4 if cell is None else [cuv(*cell, u, (z - z0) / max(1e-4, z1 - z0)) for u, z in ((u0, a0), (u1, a0), (u1, a1), (u0, a1))]
                B.poly([(*f(t0, r0), a0), (*f(t1, r0), a0), (*f(t1, r1), a1), (*f(t0, r1), a1)], uv, c)
    def bottle(x, y, z, big, k=0):      # big = 5 litres with a handle, otherwise 1.5 litres; k = label; sodas are filled with colour
        ph = float(g.uniform(0, 1)); sod = k >= 3; fill = {3: (.62, .16, .008), 4: (.10, .30, .05), 5: (.022, .007, .004), 6: (.42, .42, .05), 7: (.10, .24, .36)}.get(k)
        if big:
            col = (.045, .16, .42) if k == 0 else (.20, .44, .62); P_ = [(.02, .004), (.066, .0), (.078, .014), (.080, .05), (.076, .062), (.080, .075), (.080, .105), (.0765, .115), (.0765, .205), (.080, .215), (.080, .235), (.074, .262), (.055, .292), (.030, .312), (.022, .320), (.022, .338)]; turned(HP, x, y, [(r, z + h) for r, h in P_], 26, col); turned(HS, x, y, [(.0775, z + .118), (.0775, z + .202)], 26, W1, (1, k), ph, 2); turned(HV, x, y, [(.0235, z + .334), (.0235, z + .356), (.0, z + .357)], 14, (.02, .08, .36) if k != 2 else (.5, .02, .02)); q = ph * 6.28; tube(HP, [(x + math.cos(q) * r, y + math.sin(q) * r, z + h) for r, h in ((.026, .322), (.060, .330), (.074, .318), (.073, .290), (.066, .272))], .0065, 6, col)
        else:
            P_ = [(.012, .006), (.030, .0), (.041, .012), (.043, .03), (.0405, .045), (.043, .058), (.0405, .072), (.043, .085), (.0412, .10), (.0412, .175), (.043, .185), (.0425, .205), (.034, .245), (.020, .282), (.0135, .298), (.0135, .312)]; col = (.34, .60, .76)
            turned(HV if sod else HP, x, y, [(r, z + h) for r, h in P_], 18, fill if sod else col); turned(HS, x, y, [(.0425, z + .102), (.0425, z + .172)], 18, W1, (1, k), ph, 2); turned(HV, x, y, [(.0155, z + .306), (.0155, z + .326), (0, z + .327)], 12, {3: (.60, .10, .01), 4: (.02, .22, .05), 5: (.5, .02, .015), 6: (.03, .25, .05)}.get(k, (.03, .12, .45) if k != 2 else (.5, .02, .02)))
    def board(x0, x1, z, d0, d1, t=.012): q = np.array([S.p(x0, 0, d1)[:2], S.p(x1, 0, d1)[:2], S.p(x1, 0, d0)[:2], S.p(x0, 0, d0)[:2]]) + g.normal(0, .012, (4, 2)); HS.poly([(*p, z + t) for p in q], [cuv(7, 3, *u) for u in ((0, 0), (1, 0), (1, 1), (0, 1))], W1); [HS.poly([(*p, z), (*r, z), (*r, z + t), (*p, z + t)], [cuv(7, 3, *u) for u in ((0, 0), (1, 0), (1, .03), (0, .03))], (.8, .8, .8)) for p, r in zip(q, np.roll(q, -1, 0))]
    def khobz(x, y, z, r=.105, lean=(0, 0)):      # round loaf
        ph = float(g.uniform(0, 6.28)); P_ = [(.97, .0), (1.0, .010), (.985, .022), (.90, .034), (.70, .043), (.40, .048), (0, .049)]; n = 22; zz = lambda px, py, h: z + h + lean[0] * (px - x) + lean[1] * (py - y); U = lambda px, py: cuv(7, 0, .5 + .47 * (math.cos(ph) * (px - x) - math.sin(ph) * (py - y)) / r, .5 + .47 * (math.sin(ph) * (px - x) + math.cos(ph) * (py - y)) / r)
        for (r0, h0), (r1, h1) in zip(P_, P_[1:]):
            for i in range(n): q = [(x + r * k_ * (1 + .02 * math.sin(3 * t_ + ph)) * math.cos(t_), y + r * k_ * (1 + .02 * math.sin(3 * t_ + ph)) * math.sin(t_), h_) for k_, h_, t_ in ((r0, h0, 6.2832 * i / n), (r0, h0, 6.2832 * (i + 1) / n), (r1, h1, 6.2832 * (i + 1) / n), (r1, h1, 6.2832 * i / n))]; HS.poly([(px, py, zz(px, py, h)) for px, py, h in q], [U(px, py) for px, py, h in q], W1)
        HS.poly([(x + r * .97 * math.cos(6.2832 * i / n), y + r * .97 * math.sin(6.2832 * i / n), z) for i in range(n)][::-1], [cuv(7, 0, .5, .5)] * n, (.7, .7, .7))
    def pot(q, x, z, d, c, k=None):      # yoghurt pot, or with k a cup of juice or jelly
        p = q.p(x, 0, d)
        if k is None: turned(HS, p[0], p[1], [(.027, z), (.033, z + .070)], 14, W1, (0, c), float(g.uniform(0, 1)), 2); turned(HV, p[0], p[1], [(.033, z + .070), (.036, z + .072), (.036, z + .075), (0, z + .076)], 14, (.50, .51, .53))
        else: turned(HV, p[0], p[1], [(.026, z), (.034, z + .105), (.037, z + .107), (.037, z + .110)], 14, k); turned(HV, p[0], p[1], [(.037, z + .110), (.0, z + .111)], 14, (.55, .56, .57))
    # ---------------- the shell: tiled walls, ceiling, floor, shelves full of packets
    pane(S, HV, sbox(a, 0, b, 5.0).difference(sbox(A, 0, B, 3.0)), 0, (.50, .485, .44)); BLUE = (.018, .075, .22); [S.box(HV, *q, -.10, .025, BLUE) for q in ((A, A + .07, 0, 3.0), (B - .07, B, 0, 3.0), (A, B, 2.72, 3.0))]
    L1, L2, BK = Side(S.p(A, 0, 0)[:2], S.p(A, 0, -DEP_)[:2]), Side(S.p(B, 0, -DEP_)[:2], S.p(B, 0, 0)[:2]), Side(S.p(A, 0, -DEP_)[:2], S.p(B, 0, -DEP_)[:2]); WD = (.19, .095, .042)
    for q in (L1, L2, BK):
        q.quad(HV, 0, q.l, 0, 3.17, 0, (.44, .43, .39))
        for z in (.30, .72, 1.12, 1.50, 1.88, 2.26, 2.62):
            l0, l1 = (1.75, q.l - .02) if q is L1 else (.02, 1.2) if q is L2 else (.02, q.l - .02); q.box(HV, l0, l1, z - .022, z, 0, .30, WD); x = l0 + .03
            while x < l1 - .12:
                kd = 0 if g.random() < .5 else 1 if g.random() < .6 else 2; pw = float(g.uniform(.10, .20) if kd == 0 else g.uniform(.07, .10)); hh = float(g.uniform(.15, .30) if kd != 1 else g.uniform(.09, .17)); sd = int(g.integers(1 << 30))
                if g.random() < .30: pw = float(g.uniform(.17, .25)); c_ = int(g.integers(16)); x + pw < l1 and carton(q, x, x + pw, z, z + min(.33, pw * 1.15), .04, .27, 2 + c_ // 8, c_ % 8); x += pw + .01; continue
                for i in range(int(g.integers(2, 6))):
                    if x + pw > l1: break
                    pack(q, x, z, pw * .96, hh, kind=kd, seed=sd); x += pw
                x += .01
        for l_ in np.arange(.02, q.l, 1.0): q is BK and q.box(HV, l_, l_ + .03, 0, 2.95, .0, .30, WD)
    q = [S.p(A, 3.0, 0), S.p(A, 3.0, -DEP_), S.p(B, 3.0, -DEP_), S.p(B, 3.0, 0)]; HV.poly(q[::-1], [(0, 0)] * 4, (.46, .45, .42)); FLR.poly([S.p(A, .01, 0), S.p(B, .01, 0), S.p(B, .01, -DEP_), S.p(A, .01, -DEP_)], [(A, 0), (B, 0), (B, DEP_), (A, DEP_)]); S.box(HV, A, B, -.02, .012, -.14, .06, (.20, .18, .165))
    for d_ in (-.55, -1.9): S.box(HV, (A + B) / 2 - .62, (A + B) / 2 + .62, 2.94, 3.0, d_ - .05, d_ + .05, (.5, .5, .48)); S.box(HL, (A + B) / 2 - .6, (A + B) / 2 + .6, 2.915, 2.94, d_ - .015, d_ + .015, W1)
    # ---------------- counter: speckled stone over two fridges with gold frames, a panel of burl wood at the end
    F0, F1 = -1.55, -.95; C0, C1 = A + .05, B - .62; GOLD = (.62, .40, .10); CT = Side(S.p(C0, 0, F1)[:2], S.p(C1, 0, F1)[:2]); cl = CT.l; pw = .60; fw = (cl - pw) / 2
    for i in range(int(cl / .30) + 1):      # stone slab, 30 cm of pattern each
        x0, x1 = i * .30, min(cl + .03, i * .30 + .30)
        if x1 <= x0: continue
        f = (x1 - x0) / .30; HS.poly([CT.p(x0, .975, .05), CT.p(x1, .975, .05), CT.p(x1, .975, -.60), CT.p(x0, .975, -.60)], [cuv(7, 1, *u) for u in ((0, 0), (f, 0), (f, 1), (0, 1))], W1); pic(CT, x0, x1, .935, .975, .05, 7, 1, W1, uv=(0, 0, f, .13))
    CT.box(HV, 0, cl, .0, .08, -.55, -.03, (.03, .03, .03)); CT.box(HV, 0, cl, .90, .935, -.58, .0, (.10, .095, .09)); [Side(*e).quad(HV, 0, .58, .0, .935, 0, (.34, .33, .31)) for e in ((CT.p(cl, 0, 0)[:2], CT.p(cl, 0, -.58)[:2]), (CT.p(0, 0, -.58)[:2], CT.p(0, 0, 0)[:2]))]; BC = Side(CT.p(cl, 0, -.58)[:2], CT.p(0, 0, -.58)[:2]); BC.quad(HV, 0, cl, 0, .935, 0, (.34, .33, .31))
    JU = [(.72, .28, .012), (.80, .42, .03), (.62, .05, .12), (.70, .06, .22), (.16, .46, .07), (.46, .10, .04), (.22, .05, .03)]
    for k in range(2):
        x0, x1 = k * fw, (k + 1) * fw; [CT.box(HM, *q, -.02, .022, GOLD) for q in ((x0, x0 + .05, .08, .90), (x1 - .05, x1, .08, .90), (x0, x1, .855, .905), (x0, x1, .08, .125))]; CT.quad(HV, x0, x1, .1, .88, -.34, (.30, .31, .32)); CT.quad(HG, x0 + .05, x1 - .05, .125, .855, .004, (.5, .5, .5)); CT.box(HL, x0 + .06, x1 - .06, .838, .850, -.05, -.03, W1)
        for z in (.13, .385, .625):
            CT.box(HM, x0 + .05, x1 - .05, z - .010, z - .002, -.33, -.03, (.5, .5, .5)); x = x0 + .095
            while x < x1 - .10:
                n_ = int(g.integers(1, 4)); cup = z > .3 and g.random() < .34; c_ = int(g.integers(8)); ju = JU[int(g.integers(len(JU)))]
                for _ in range(n_):
                    if x > x1 - .085: break
                    for lv in range(2):
                        for d_ in (-.075, -.155): pot(CT, x, z + lv * (.112 if cup else .0775), d_, c_, ju if cup else None)
                    x += .077
                x += .006
    x0 = 2 * fw; [CT.box(HM, *q, -.02, .022, GOLD) for q in ((x0 + .01, x0 + .06, .02, .90), (cl - .05, cl, .02, .90), (x0 + .01, cl, .85, .90), (x0 + .01, cl, .02, .07))]; pic(CT, x0 + .06, cl - .05, .07, .85, .004, 7, 2, uv=(0, 0, .6, 1)); pic(CT, x0 + .17, cl - .14, .18, .18 + cl - .14 - x0 - .17, .006, 6, 3)
    # ---------------- on the counter: biscuit case with boxes on top, breads, eggs, glasses, sweets rack
    FR = (.60, .60, .58); zc = .976
    def case(x0, x1, z0, z1, d0, d1):
        for x in (x0, x1 - .018): [CT.box(HV, x, x + .018, z0, z1, d, d + .018, FR) for d in (d0, d1 - .018)]
        for z in (z0, z1 - .018): CT.box(HV, x0, x1, z, z + .018, d1 - .018, d1, FR); CT.box(HV, x0, x1, z, z + .018, d0, d0 + .018, FR); [CT.box(HV, x, x + .018, z, z + .018, d0, d1, FR) for x in (x0, x1 - .018)]
        CT.box(HV, x0, x1, z1 - .004, z1 + .004, d0, d1, FR); CT.quad(HG, x0, x1, z0, z1, d1 - .006, (.5, .5, .5))
    case(.10, .66, zc, zc + .33, -.48, -.10)
    for i in range(34):      # biscuits heaped in the case
        x, d_ = float(g.uniform(.17, .59)), float(g.uniform(-.40, -.17)); p = CT.p(x, 0, d_); h_ = zc + .02 + .035 * (i // 9) + float(g.uniform(0, .01)); r_ = .042; tl = g.normal(0, .25, 2); n = 14; HS.poly([(p[0] + r_ * math.cos(t), p[1] + r_ * math.sin(t), h_ + .012 + r_ * (tl[0] * math.cos(t) + tl[1] * math.sin(t))) for t in np.linspace(0, 6.2832, n + 1)[:-1]], [cuv(7, 7, .5 + .46 * math.cos(t), .5 + .46 * math.sin(t)) for t in np.linspace(0, 6.2832, n + 1)[:-1]], W1); [HS.poly([(p[0] + r_ * math.cos(t), p[1] + r_ * math.sin(t), h_ + o + r_ * (tl[0] * math.cos(t) + tl[1] * math.sin(t))) for t, o in ((t0, 0), (t1, 0), (t1, .012), (t0, .012))], [cuv(7, 7, .1, .1)] * 4, (.8, .75, .7)) for t0, t1 in zip(np.linspace(0, 6.2832, n + 1), np.linspace(0, 6.2832, n + 1)[1:])]
    carton(CT, .12, .40, zc + .335, zc + .56, -.42, -.14, 3, 1); carton(CT, .41, .64, zc + .335, zc + .53, -.42, -.16, 2, 6); carton(CT, .14, .37, zc + .56, zc + .76, -.40, -.16, 2, 0); carton(CT, .42, .62, zc + .53, zc + .72, -.40, -.18, 3, 7)
    for x, d_, n_ in ((.80, -.12, 4), (.98, -.10, 3), (.90, -.28, 5), (1.13, -.24, 3)): p = CT.p(x, 0, d_); [khobz(p[0] + float(g.normal(0, .008)), p[1] + float(g.normal(0, .008)), zc + .046 * i, float(g.uniform(.085, .10)), tuple(g.normal(0, .05, 2))) for i in range(n_)]
    ex = 1.27; CT.box(HV, ex, ex + .30, zc, zc + .045, -.34, -.04, (.36, .34, .31))
    for i in range(5):
        for j in range(5):
            for lv in range(2 if 0 < i < 4 and 0 < j < 4 else 1): p = CT.p(ex + .035 + .0575 * i, 0, -.31 + .0575 * j); e_ = zc + .030 + .046 * lv; cc = tuple(np.array((.60, .34, .19)) * g.uniform(.85, 1.2)); turned(HV, p[0], p[1], [(.001, e_), (.013, e_ + .004), (.021, e_ + .016), (.0222, e_ + .026), (.019, e_ + .040), (.011, e_ + .052), (.0005, e_ + .056)], 12, cc)
    for x in (1.64, 1.72): p = CT.p(x, 0, -.14); turned(HG, p[0], p[1], [(.026, zc), (.034, zc + .14)], 16, (.5, .5, .5))
    p = CT.p(1.70, 0, -.34); turned(HV, p[0], p[1], [(.065, zc), (.065, zc + .26), (.068, zc + .262), (.068, zc + .285), (0, zc + .287)], 20, (.25, .48, .10)); [pot(CT, 1.60 + .08 * i, zc, -.27, c_) for i, c_ in enumerate((0, 5))] if 0 else None
    R0, R1 = cl - .86, cl - .02; zt = zc + .76; case(R0, R1, zc, zt, -.34, -.06); CT.box(HV, R0, R1, zc + .37, zc + .382, -.32, -.08, FR); CT.quad(HV, R0, R1, zc, zt, -.33, (.50, .49, .46)); m_ = 5; bw = (R1 - R0 - .05) / m_
    for i in range(m_):
        x0 = R0 + .025 + i * bw; c_ = (0, 3, 1, 2, 6)[i]; pic(CT, x0 + .004, x0 + bw - .004, zc + .39, zc + .39 + .165, -.11, 4, c_); pic(CT, x0 + .004, x0 + bw - .004, zc + .558, zc + .558 + .165, -.12, 4, c_)
        for s_ in range(9): c2 = (i * 3 + s_ % 2) % 8; zz = zc + .025 + s_ * .036; t_ = float(g.normal(0, .005)); CT.box(HV, x0 + .006, x0 + bw - .006, zz, zz + .030, -.20, -.102 + t_, tuple(np.array([(.50, .02, .02), (.02, .20, .50), (.55, .34, .02), (.03, .30, .10), (.50, .50, .50), (.42, .06, .25), (.10, .36, .42), (.30, .08, .02)][c2]))); pic(CT, x0 + .010, x0 + bw - .010, zz + .001, zz + .029, -.1012 + t_, 4, c2, uv=(0, .76, 1, .99))
    for i, c_ in enumerate((3, 9, 0, 10)): carton(CT, R0 + .01 + i * .205, R0 + .205 + i * .205, zt + .004, zt + .15, -.34, -.08, 2 + c_ // 8, c_ % 8); i % 2 and carton(CT, R0 + .02 + i * .205, R0 + .20 + i * .205, zt + .152, zt + .29, -.33, -.09, 2 + (c_ + 3) % 16 // 8, (c_ + 3) % 8)
    # ---------------- bags of crisps on strings in the mouth of the shop, bread box by the door
    for x, n_ in ((A + .24, 5), (A + .47, 4), (B - .24, 5)):
        for i in range(n_):
            z = 2.50 - i * .245; c_ = int(g.integers(8)); t = float(g.normal(0, .10)); K = Side(*[np.array(S.p(x, 0, -.22)[:2]) + np.array([math.cos(t), math.sin(t)]) * e * .10 * np.sign(S.t[0]) for e in (-1, 1)]); m = 6; bulge = lambda u, v: .035 * (1 - (2 * u - 1) ** 2) ** .7 * (1 - (2 * v - 1) ** 2) ** .6
            for sg in (1, -1):
                for iu in range(m):
                    for iv in range(m): q = [(iu / m, iv / m), ((iu + 1) / m, iv / m), ((iu + 1) / m, (iv + 1) / m), (iu / m, (iv + 1) / m)]; HS.poly([K.p(u * .20, z + v * .235, sg * bulge(u, v)) for u, v in q][::sg], [cuv(5, c_, u if sg > 0 else 1 - u, v) for u, v in q][::sg], W1)
        tube(HV, [S.p(x, 2.50 - (n_ - 1) * .245, -.19), S.p(x, 2.99, -.19)], .003, 5, (.05, .05, .05))
    # ---------------- front: drum of the rolled shutter, roof of old tiles on two curved brackets, cut white board, name
    S.box(HV, A - .02, B + .02, 2.98, 3.06, .0, .30, (.10, .11, .12)); n = 18; prof = [(.19 + .17 * math.cos(t), 3.10 + .19 * math.sin(t)) for t in np.linspace(-2.2, 2.2, n)]
    for (d0, z0), (d1, z1) in zip(prof, prof[1:]): HM.poly([S.p(A - .03, z0, d0), S.p(B + .03, z0, d0), S.p(B + .03, z1, d1), S.p(A - .03, z1, d1)], [(0, 0)] * 4, (.17, .175, .185))
    for s_ in (A - .03, B + .03): HM.poly([S.p(s_, z, d) for d, z in prof][::1 if s_ < 1 else -1], [(0, 0)] * n, (.12, .12, .125))
    S.box(HV, A, B, 2.90, 2.97, -.02, .05, (.14, .145, .15)); [tube(HM, [S.p(x, 2.9, .05), S.p(x, 2.82, .07), S.p(x + .10, 2.82, .07), S.p(x + .10, 2.9, .05)], .006, 6, (.3, .3, .3)) for x in ((A + B) / 2 - .5, (A + B) / 2 + .4)]
    RO, ZA, ZB = 1.10, 3.98, 3.50; WT = (.62, .605, .56)
    for s0 in (a + .02, b - .16):      # brackets cut in a double curve
        c_ = [(0, 3.02), (.10, 3.02), (.16, 3.12), (.22, 3.24), (.36, 3.28), (.52, 3.27), (.66, 3.31), (.80, 3.38), (.98, 3.40), (1.04, 3.44), (1.04, ZB + .02), (0, ZA - .04)]
        for s_, o in ((s0, 1), (s0 + .14, -1)): HV.poly([S.p(s_, z, d) for d, z in c_][::o], [(0, 0)] * len(c_), WT)
        for (d0, z0), (d1, z1) in zip(c_, c_[1:]): HV.poly([S.p(s0, z0, d0), S.p(s0, z1, d1), S.p(s0 + .14, z1, d1), S.p(s0 + .14, z0, d0)][::-1], [(0, 0)] * 4, WT)
    HV.poly([S.p(a, ZA - .03, 0), S.p(a, ZB - .01, RO), S.p(b, ZB - .01, RO), S.p(b, ZA - .03, 0)], [(0, 0)] * 4, (.50, .48, .43)); nt = int(w / .11)
    sc = [(a, ZB + .03)] + [(a + (i + k / 6) * w / nt, ZB - .15 - .050 * math.sin(math.pi * k / 6)) for i in range(nt) for k in range(6)] + [(b, ZB - .15), (b, ZB + .03)]; sc = Polygon(sc).difference(unary_union([Point(a + (i + .5) * w / nt, ZB - .125).buffer(.014, quad_segs=4) for i in range(nt)])); pane(S, HV, sc, RO + .012, WT); pane(Side(S.p(S.l, 0)[:2], S.p(0, 0)[:2]), HV, shapely.affinity.scale(sc, -1, 1, origin=(S.l / 2, 0)), -(RO - .004), (.52, .50, .46)); S.box(HV, a, b, ZB + .005, ZB + .035, RO - .02, RO + .035, WT)
    nr = int(w / .155); tw = w / nr; sl = math.hypot(RO + .07, ZA - ZB); rows = 4; PT_ = lambda s, v, h: S.p(s, ZA - (ZA - ZB) * v * 1.05 + h, (RO + .09) * v)
    for i in range(nr + 1):
        for r_ in range(rows):      # barrel tiles, each a little askew, moss in the joints
            v0, v1 = r_ / rows, min(1.02, (r_ + 1.16) / rows); cc = np.array((.30, .105, .050)) * g.uniform(.65, 1.15) if g.random() > .30 else np.array((.085, .125, .055)) * g.uniform(.7, 1.2); j_ = float(g.normal(0, .006)); x = a + i * tw + j_; n = 8; h_ = .012 * (rows - r_) / rows
            for k in range(n): t0, t1 = [math.pi * (k + e) / n for e in (0, 1)]; f = lambda t, v, rr: PT_(x - rr * math.cos(t), v, .03 + rr * .75 * math.sin(t) + (.016 if v == v1 else .0)); HT.poly([f(t0, v1, .070), f(t1, v1, .070), f(t1, v0, .058), f(t0, v0, .058)], [(x + .07 * t0, v1), (x + .07 * t1, v1), (x + .07 * t1, v0), (x + .07 * t0, v0)], tuple(cc)); v1 > 1 and HT.poly([f(t0, v1, .070), f(t0, v1, .056), f(t1, v1, .056), f(t1, v1, .070)], [(0, 0)] * 4, tuple(cc * .5))
    HT.poly([PT_(a, 1.02, .02), PT_(b, 1.02, .02), PT_(b, 0, .02), PT_(a, 0, .02)], [(a, 1), (b, 1), (b, 0), (a, 0)], (.11, .05, .028)); S.box(HV, a + .3, b - .3, 4.06, 4.44, 0, .03, (.016, .070, .21)); [S.box(HV, *q, 0, .045, (.55, .53, .47)) for q in ((a + .27, b - .27, 4.03, 4.06), (a + .27, b - .27, 4.44, 4.47), (a + .27, a + .30, 4.03, 4.47), (b - .30, b - .27, 4.03, 4.47))]; write(SIGN, S, 'HANOUT LHAJ', (a + b) / 2, 4.27 - 0, .215, .034, (.66, .62, .50), 0, 2.6); [pic(S, *q, .004, 6, c_) for q, c_ in (((a + .05, a + .31, 1.35, 1.61), 7), ((b - .31, b - .05, 1.55, 1.81), 5), ((b - .30, b - .07, 1.25, 1.48), 6))]
    # ---------------- on the pavement, left: the red fridge, old and covered with stickers
    f0, f1, e0, e1 = a - .10, a + .66, .06, .80; FD = Side(S.p(f0, 0, e1)[:2], S.p(f1, 0, e1)[:2]); R1_ = Side(S.p(f1, 0, e1)[:2], S.p(f1, 0, e0)[:2]); R2_ = Side(S.p(f0, 0, e0)[:2], S.p(f0, 0, e1)[:2]); RC = (.34, .018, .016); H = 1.98
    for q in (FD, R1_, R2_): pic(q, 0, q.l, .30, H, 0, 7, 4, W1, uv=(0, 0, min(1, q.l / 1.2), 1)); q.box(HV, 0, q.l, .02, .30, -.03, .0, (.022, .018, .017)); [q.box(HV, .04, q.l - .04, z, z + .012, 0, .006, (.07, .045, .04)) for z in np.arange(.05, .28, .026)]; [q.box(HV, x, x + .022, .02, H, -.01, .008, (.10, .020, .018)) for x in (0, q.l - .022)]; q.box(HV, 0, q.l, H - .02, H + .02, -.02, .010, (.17, .020, .018))
    HV.poly([S.p(f0, H + .02, e0), S.p(f0, H + .02, e1), S.p(f1, H + .02, e1), S.p(f1, H + .02, e0)][::-1], [(0, 0)] * 4, (.12, .04, .034)); pic(FD, .05, FD.l - .05, .95, 1.60, .002, 6, 2); pic(FD, .12, .46, 1.52, 1.90, .004, 6, 0); pic(R1_, .10, .44, 1.36, 1.74, .003, 6, 1); pic(R1_, .30, .58, .92, 1.22, .004, 6, 4); pic(R2_, .12, .62, .9, 1.5, .002, 6, 2); pic(R2_, .20, .52, 1.55, 1.88, .003, 6, 0); tube(HM, [FD.p(.06, 1.02, .0), FD.p(.06, 1.02, .05), FD.p(.06, 1.42, .05), FD.p(.06, 1.42, .0)], .012, 8, (.35, .35, .36))
    for i in range(7):
        for j in range(3): p = S.p(f0 + .09 + .095 * i, 0, e1 - .09 - .10 * j); bottle(p[0], p[1], H + .02, False, 4 if i < 2 else 3 if i < 5 else 6)
    def tiers(x0, d0, T):      # water on cardboard, tier by tier
        z = .0
        for nx, nd, big, labs in T:
            st = .172 if big else .091; h = .358 if big else .33; board(x0 - .09, x0 + nx * st - .07, z, d0 - .09, d0 + (nd - 1) * st + .09)
            for i in range(nx):
                for j in range(nd): p = S.p(x0 + i * st + float(g.normal(0, .003)), 0, d0 + j * st + float(g.normal(0, .003))); bottle(p[0], p[1], z + .013, big, labs[i % len(labs)])
            z += h + .012
        return z
    tiers(f0 + .10, e1 + .14, [(5, 2, True, (0, 1, 2, 1, 0)), (5, 1, True, (1, 1, 0, 0, 0)), (4, 1, True, (0, 0, 0, 0))])
    # ---------------- right: sodas, packs of water, snack boxes, crates of glass bottles, bin and sack
    x0 = B - .94; zt = tiers(x0, .16, [(11, 3, False, (5, 5, 5, 2, 2, 1, 1, 1, 7, 7, 7)), (11, 3, False, (3, 3, 6, 6, 1, 1, 1, 1, 2, 2, 2)), (7, 3, False, (1,)), (7, 3, False, (1, 1, 1, 2, 2, 2, 2))])
    for k in range(2): zz = zt - (k + 1) * .342 + .013; K_ = S; [HP.poly([S.p(u, zz + h0, v), S.p(u2, zz + h0, v2), S.p(u2, zz + h1, v2), S.p(u, zz + h1, v)], [(0, 0)] * 4, (.55, .62, .66)) for (u, v), (u2, v2) in (((x0 - .05, .395), (x0 + .595, .395)), ((x0 + .595, .395), (x0 + .595, .115)), ((x0 - .05, .115), (x0 - .05, .395))) for h0, h1 in ((.03, .24),)]      # shrink film
    for i in range(3): carton(S, x0 - .06, x0 + .33, zt + i * .215, zt + .21 + i * .215, .10, .38, 2 + (i * 5 + 2) % 16 // 8, (i * 5 + 2) % 8); carton(S, x0 + .335, x0 + .62, zt + i * .185, zt + .18 + i * .185, .10, .38, 3, (i * 3 + 1) % 8)
    cx = x0 + 1.0
    for i in range(3):      # red crates with bottles
        z = .005 + i * .295; cw, cd = .36, .30; c0, c1 = cx, cx + cw; CRD = (.42, .016, .018)
        for (u0, v0), (u1, v1) in zip(((c0, .46), (c1, .46), (c1, .16), (c0, .16)), ((c1, .46), (c1, .16), (c0, .16), (c0, .46))):
            K = Side(S.p(u0, 0, v0)[:2], S.p(u1, 0, v1)[:2]); m = K.l / 2; g_ = sbox(0, z, K.l, z + .285).difference(unary_union([sbox(m - .06, z + .215, m + .06, z + .25), *[sbox(.03 + e * (K.l - .06) / 3 + .01, z + .05, .03 + (e + 1) * (K.l - .06) / 3 - .01, z + .17) for e in range(3)]])); pane(K, HV, g_, 0, CRD); pane(Side(K.p(K.l, 0)[:2], K.p(0, 0)[:2]), HV, shapely.affinity.scale(g_, -1, 1, origin=(K.l / 2, 0)), -.008, tuple(v * .6 for v in CRD)); K.box(HV, 0, K.l, z + .262, z + .285, 0, .008, CRD); K.box(HV, 0, K.l, z, z + .022, 0, .008, CRD)
        HV.poly([S.p(c0, z + .01, .16), S.p(c1, z + .01, .16), S.p(c1, z + .01, .46), S.p(c0, z + .01, .46)], [(0, 0)] * 4, (.10, .01, .01))
        for p_ in range(4):
            for q_ in range(3): p = S.p(c0 + .05 + .087 * p_, 0, .21 + .10 * q_); g.random() < .9 and turned(HV, p[0], p[1], [(.030, z + .012), (.030, z + .16), (.014, z + .225), (.013, z + .262), (.015, z + .264), (.015, z + .272), (0, z + .273)], 10, (.045, .016, .008) if p_ % 3 else (.03, .10, .03))
    p = S.p(f0 - .30, 0, .36); turned(HV, p[0], p[1], [(.20, .0), (.235, .60), (.245, .605), (.245, .63), (.225, .655), (.10, .69), (0, .695)], 30, (.125, .13, .13)); tube(HV, [(p[0] + .06 * math.cos(t), p[1], .69 + .035 * math.sin(t)) for t in np.linspace(0, 3.14, 9)], .008, 6, (.1, .1, .1)); [turned(HV, p[0], p[1], [(.243, z), (.249, z + .01), (.243, z + .02)], 30, (.10, .105, .105)) for z in (.20, .42)] if 0 else None
    p = S.p(cx + .12, 0, .74); n, m = 26, 12      # sack of flour, slumped
    V = [[(lambda r, t, v: (p[0] + r * math.cos(t) * 1.15, p[1] + r * math.sin(t), v))(.20 * math.sin(math.pi * min(.93, .12 + .80 * k / m)) ** .55 * (1 + .07 * math.sin(3 * 6.283 * i / n + k * .5) + .04 * math.sin(7 * 6.283 * i / n - k)) * (1 - .35 * max(0, k / m - .72) / .28), 6.283 * i / n, .005 + .46 * (k / m) ** .9 + .018 * math.sin(2 * 6.283 * i / n) * (k / m)) for i in range(n)] for k in range(m + 1)]
    for k in range(m):
        for i in range(n): j = (i + 1) % n; HS.poly([V[k][i], V[k][j], V[k + 1][j], V[k + 1][i]], [cuv(7, 5, (i * 2 / n) % 1, k / m), cuv(7, 5, min(1, (i * 2 / n) % 1 + 2 / n), k / m), cuv(7, 5, min(1, (i * 2 / n) % 1 + 2 / n), (k + 1) / m), cuv(7, 5, (i * 2 / n) % 1, (k + 1) / m)], W1)
    HS.poly(V[m], [cuv(7, 5, .1, .1)] * n, (.8, .8, .8)); q = S.p((A + B) / 2, 2.6, -.9); HANOUT_LAMPS.append((q[0], q[1], 2.72)); HANOUT_AT.append([S.p(x, .15, d)[:2] for x, d in (((A + B) / 2, 3.0), ((A + B) / 2 - .2, -2.1), (A + .2, .8))])
HANOUT_LAMPS, HANOUT_AT = [], []
def hanout_out():
    for n_, b_, m_, s_ in (('HanoutPrint', HS, 'M_Hanout', .9), ('HanoutPaint', HV, 'M_HanoutPaint', .7), ('HanoutBottles', HP, 'M_PetBottle', .9), ('HanoutLight', HL, 'M_HanoutLight', 0), ('HanoutGlass', HG, 'M_ShopGlass', 0), ('HanoutMetal', HM, 'M_HanoutMetal', .7), ('HanoutTiles', HT, 'M_HanoutTile', .9)): ext(n_, b_, m_, s_) if 0 else emit(n_, b_, m_, s_)
    [lamp(x, y, z, 900., 6, (1, .95, .86)) for x, y, z in HANOUT_LAMPS]; print('HANOUT', HANOUT_AT, {k: len(b.f) for k, b in dict(print_=HS, paint=HV, bottles=HP, metal=HM, tiles=HT).items()})

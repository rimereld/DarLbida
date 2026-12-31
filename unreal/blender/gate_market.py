# The street market in front of Bab Marrakech; run by gate.py. Parasols, tables of fruit, a canopy shop, slippers, sacks, buckets and the blue three-wheeler, after mimi's photo C6.
g = np.random.default_rng(55); PRO, LEAF, CRT, SKIRT = Buf(), Buf(), Buf(), Buf(); exec(part('market_court.py', '# ------------------------------------------------ goods: crates on a slope', 'SETS = [['))
O0 = np.array([0., 0.]); WOOD = (.10, .055, .025)
def three(n):      # crates, fruit and leaves of one stall as three meshes
    global PRO, LEAF, CRT
    for e, b, m, s in (('', CRT, 'M_VCMatte', 0), ('_Fruit', PRO, 'M_Produce', 1.2), ('_Leaf', LEAF, 'M_ProduceLeaf', 1.2)): emit(n + e, b, m, s, world=True)
    PRO, LEAF, CRT = Buf(), Buf(), Buf()
def table(B, w, d, h, c, skirt=None):
    for x in (-w / 2 + .05, w / 2 - .05):
        for y in (-d / 2 + .05, d / 2 - .05): box(B, np.array([x, y]), .05, .05, 0, h, col=WOOD)
    box(B, O0, w, d, h, h + .03, col=c); B.flat([np.array([(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)])], h - .001, c)
    if skirt:
        B = SKIRT
        for a, b in (((w / 2, d / 2), (-w / 2, d / 2)), ((-w / 2, d / 2), (-w / 2, -d / 2)), ((w / 2, -d / 2), (w / 2, d / 2))):      # cloth falling in folds
            S = Side(a, b); n = int(S.l / .035); f = lambda i: .018 + .020 * math.sin(i * .62 + math.sin(i * .11) * 2) + .008 * math.sin(i * .23); [B.poly([S.p(i * S.l / n, .16 + .012 * math.sin(i * .5), f(i) * 1.8), S.p((i + 1) * S.l / n, .16 + .012 * math.sin(i * .5 + .5), f(i + 1) * 1.8), S.p((i + 1) * S.l / n, h + .03, .005), S.p(i * S.l / n, h + .03, .005)], [(i * .035, 0), (i * .035 + .035, 0), (i * .035 + .035, h), (i * .035, h)], skirt) for i in range(n)]
FR = [[['orange', 'mandarin', 'lemon', 'apple'], ['melon', 'golden', 'orange', 'mandarin'], ['potato', 'onion', 'tomato']], [['tomato', 'pepper', 'greenpep', 'carrot'], ['aubergine', 'courgette', 'lettuce', 'herbs'], ['potato', 'onion', 'cabbage']], [['golden', 'apple', 'melon', 'lemon'], ['herbs', 'leek', 'chard', 'radish'], ['orange', 'beet', 'sweet']]]
for k, (a, b, c) in enumerate(FR):
    table(CRT, 2.55, 1.15, .68, WOOD, ((.020, .045, .12), (.13, .018, .02), (.02, .07, .04))[k])
    for i, kd in enumerate(a): crate(((i - 1.5) * .63, .30, .74), .22, kd)
    for i, kd in enumerate(b): crate(((i - 1.5) * .63, -.18, .86), .28, kd)
    for i, kd in enumerate(c): crate(((i - 1) * .74 + g.uniform(-.05, .05), 1.02 + g.uniform(-.05, .05), .02), .06, kd)
    three(f'P_Table{k}'); emit(f'P_Table{k}_Cloth', SKIRT, 'M_MktCloth', 1.2, world=True); SKIRT = Buf()
for k, cc in enumerate(((.60, .47, .27), (.52, .40, .20), (.62, .55, .42), (.18, .14, .19))):      # parasols: eight ribs, cloth sagging between them, fringe
    B, M_ = Buf(), Buf(); R_, z0, z1 = 1.55, 2.12, 2.72; A8 = np.arange(8) * math.pi / 4; c2 = (.50, .42, .26) if k == 3 else tuple(v * .93 for v in cc)
    for i, a in enumerate(A8):
        b = a + math.pi / 4; c = cc if i % 2 else c2; tip = lambda t, u: ((R_ * t) * ((1 - u) * math.cos(a) + u * math.cos(b)), (R_ * t) * ((1 - u) * math.sin(a) + u * math.sin(b)), z1 - (z1 - z0) * t ** 1.35 - .10 * t * math.sin(math.pi * u))
        for j in range(6):
            for q in range(6): B.poly([tip(j / 6, q / 6), tip((j + 1) / 6, q / 6), tip((j + 1) / 6, (q + 1) / 6), tip(j / 6, (q + 1) / 6)], [(q * .2, j * .25), (q * .2, j * .25 + .25), (q * .2 + .2, j * .25 + .25), (q * .2 + .2, j * .25)], c)
        for q in range(10): p0, p1 = tip(1, q / 10), tip(1, (q + 1) / 10); w = .17; B.poly([(p0[0], p0[1], p0[2] - w + .02 * math.sin(q * 2.)), (p1[0], p1[1], p1[2] - w + .02 * math.sin(q * 2 + 2)), p1, p0], [(q * .1, 0), (q * .1 + .1, 0), (q * .1 + .1, .17), (q * .1, .17)], tuple(v * .9 for v in c))
        for q in range(26): p0 = tip(1, (q + .5) / 26); B.poly([(p0[0] - .006, p0[1], p0[2] - .17), (p0[0] + .006, p0[1], p0[2] - .17), (p0[0] + .003, p0[1], p0[2] - .25 - g.uniform(0, .02))], [(0, 0)] * 3, (.60, .54, .40))
        tube(M_, [(0, 0, z1 - .03), (R_ * .5 * math.cos(a), R_ * .5 * math.sin(a), z1 - .27), (R_ * .98 * math.cos(a), R_ * .98 * math.sin(a), z0 + .02)], .007, 5, (.35, .33, .30))
    tube(M_, [(0, 0, 0), (0, 0, z1 + .10)], .022, 10, (.42, .38, .32)); lathe(M_, O0, [(0, .16), (.20, .16), (.24, .10), (.25, 0)], 14, (.33, .31, .28)); emit(f'P_Parasol{k}', B, 'M_MktCloth', .7, world=True); emit(f'P_Parasol{k}_Pole', M_, 'M_VCMatte', .8, world=True)
def slipper(B, p, a, c, s=1.):      # pointed babouche
    n, k = 9, 8; X_, Y_ = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0]); R_ = []
    for i in range(n): t = i / (n - 1); w = .045 * (.72 + .5 * math.sin(math.pi * min(1, t * 1.15)) - .95 * max(0, t - .72) / .28 * .9); h = (.030 + .035 * math.sin(math.pi * min(1, max(0, t * 1.5 - .45)))) * (1 - .55 * max(0, t - .75) / .25); R_.append([np.asarray(p) + s * (X_ * (.26 * t) + Y_ * max(w, .006) * math.cos(h_) + np.array([0, 0, 1.]) * (h * max(0, math.sin(h_)) + .02 * max(0, t - .85) / .15)) for h_ in np.linspace(0, math.pi, k)])
    for i in range(n - 1):
        for j in range(k - 1): B.poly([R_[i][j], R_[i + 1][j], R_[i + 1][j + 1], R_[i][j + 1]], [(0, 0)] * 4, c if i > 2 or j in (0, k - 2) else tuple(v * .35 for v in c))
B = Buf(); table(B, 2.3, 1.2, .55, WOOD, (.09, .035, .02)); emit('P_BabCloth', SKIRT, 'M_MktCloth', 1.2, world=True); SLP = [(.42, .27, .03), (.42, .38, .29), (.17, .015, .015), (.025, .03, .08), (.30, .20, .10), (.17, .07, .025), (.10, .045, .02), (.012, .011, .010)]
for i in range(9):
    for j in range(4): c = SLP[(i + 2 * j) % 8]; x, y, z = -1.02 + i * .25, -.42 + j * .27, .585; [slipper(B, (x + e, y - .06, z), math.pi / 2 + g.uniform(-.07, .07), rj(c, .1)) for e in (0, .10)]
for x in (-1.1, 1.1): box(B, np.array([x, -.55]), .04, .04, 0, 2.0, col=WOOD)
for z in (1.05, 1.45, 1.85):
    box(B, np.array([0, -.55]), 2.24, .02, z, z + .03, col=WOOD); [slipper(B, (-1.0 + i * .185, -.52, z + .03), math.pi / 2, rj(SLP[int(g.integers(8))], .1), .95) for i in range(11)]
emit('P_Babouches', B, 'M_VCMatte', .9, world=True)
B = Buf()      # open sacks of spices, lentils and olives
for i, c in enumerate([(.50, .13, .02), (.58, .36, .03), (.23, .09, .03), (.42, .30, .13), (.09, .12, .03), (.10, .02, .03), (.55, .46, .28), (.30, .20, .08)]):
    q = np.array([(i % 4 - 1.5) * .56, .25 - (i // 4) * .56]) + g.uniform(-.03, .03, 2); h = .42 + .16 * (i // 4); k = rj((.46, .37, .23), .1); lathe(B, q, [(0, 0), (.20, 0), (.25, .10), (.255, h * .7), (.235, h - .05), (.265, h), (.275, h - .05), (.27, h - .09)], 16, k); lathe(B, q, [(.236, h - .06), (.16, h + .04), (.06, h + .13), (0, h + .15)], 16, c); box(B, q + (0, .02), .10, .004, h + .10, h + .26, col=(.62, .58, .48))
emit('P_Sacks', B, 'M_VCMatte', .7, world=True)
B = Buf()      # plastic ware: buckets, basins, crates to sit on
for i in range(12):
    q = np.array([(i % 5 - 2) * .42, (i // 5) * -.42]) + g.uniform(-.05, .05, 2); c = [(.02, .10, .42), (.50, .03, .04), (.55, .40, .04), (.05, .28, .12), (.50, .12, .25), (.55, .54, .50)][int(g.integers(6))]; n = int(g.integers(1, 5))
    for j in range(n): lathe(B, q, [(.11, j * .07), (.155, j * .07 + .27), (.17, j * .07 + .28), (.15, j * .07 + .27), (.11, j * .07 + .03), (0, j * .07 + .03)], 16, c)
emit('P_Buckets', B, 'M_VCMatte', .8, world=True)
def stool(name, c):
    B = Buf(); [B.poly(f, [(0, 0)] * 4, c) for f in [[(.13 * sx, .13 * sy, .42) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]]]
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)): tube(B, [(.16 * sx, .16 * sy, 0), (.12 * sx, .12 * sy, .41)], .022, 6, c)
    box(B, O0, .30, .30, .39, .43, col=c); emit(name, B, 'M_VCMatte', world=True)
stool('P_StoolBlue', (.012, .045, .15)); stool('P_StoolWhite', (.42, .40, .35))
# canopy shop against the wall: shelves, packets, bags hanging from the front bar
B, C_ = Buf(), Buf(); S = Side((1.9, .1), (-1.9, .1)); WL2 = S.l; cc = (.52, .43, .28); n = 14
f = lambda i, k: S.p(WL2 * i / n, 2.75 - .42 * k / 6 - .06 * math.sin(math.pi * k / 6) * (1 + .4 * math.sin(i * 1.9)), 2.0 * k / 6)
for i in range(n):
    for k in range(6): C_.poly([f(i, k), f(i, k + 1), f(i + 1, k + 1), f(i + 1, k)], [(i * .27, k * .33), (i * .27, k * .33 + .33), (i * .27 + .27, k * .33 + .33), (i * .27 + .27, k * .33)], cc)
    a, b = S.p(WL2 * i / n, 2.33, 2.0), S.p(WL2 * (i + 1) / n, 2.33, 2.0); C_.poly([(a[0], a[1] + .02, 2.33 - .22 - .02 * (i % 2)), (b[0], b[1] + .02, 2.33 - .22 - .02 * ((i + 1) % 2)), b, a], [(0, 0), (.27, 0), (.27, .22), (0, .22)], tuple(v * .9 for v in cc))
[tube(B, [S.p(x, 0, d), S.p(x, 2.33 if d else 2.75, d)], .024, 8, (.30, .28, .25)) for x in (.03, WL2 - .03) for d in (0.02, 1.98)]; tube(B, [S.p(0, 2.31, 1.98), S.p(WL2, 2.31, 1.98)], .02, 8, (.30, .28, .25)); PK = [(.55, .06, .05), (.62, .42, .06), (.05, .24, .11), (.06, .13, .32), (.66, .60, .48), (.40, .16, .06), (.55, .25, .30), (.10, .30, .33), (.70, .66, .60)]
for lv, z in enumerate((.42, .85, 1.28, 1.71, 2.14)):
    S.box(B, .1, WL2 - .1, z - .03, z, .02, .42, WOOD); x = .15
    while x < WL2 - .4: w = g.uniform(.10, .30); k = tuple(.45 * v for v in rj(PK[int(g.integers(9))], .2)); hh = g.uniform(.14, .34); S.box(B, x, x + w * .92, z, z + hh, .08, .38, k); S.quad(B, x + w * .2, x + w * .7, z + hh * .3, z + hh * .65, .383, (.78, .74, .64)); x += w + g.uniform(0, .03)
for i in range(2):      # counter stepping down to the street, small things in rows
    z, d0 = .80 - i * .30, .95 + i * .48; S.box(B, .25, WL2 - .25, 0, z, d0, d0 + .46, (.24, .20, .15)); x = .30
    while x < WL2 - .45: w = g.uniform(.09, .22); k = tuple(.45 * v for v in rj(PK[int(g.integers(9))], .2)); S.box(B, x, x + w * .9, z, z + g.uniform(.05, .16), d0 + .05, d0 + .40, k); x += w + .015
for i in range(13):      # bags, nets and balls on hooks
    x = .15 + i * .29; p = np.array(S.p(x, 0, 1.98)); z = 2.28; k = rj([(.40, .26, .03), (.02, .10, .04), (.17, .03, .09), (.03, .05, .15), (.42, .40, .34), (.22, .03, .02)][i % 6], .15); L_ = g.uniform(.30, .55); w = g.uniform(.10, .16); tube(B, [p + (0, 0, z), p + (0, 0, z - .12)], .004, 4, (.1, .1, .1)); lathe(B, p[:2], [(0, z - .12), (w * .35, z - .15), (w, z - .12 - L_ * .55), (w * .85, z - .12 - L_ * .9), (0, z - .12 - L_)], 9, k)
emit('P_Canopy', C_, 'M_MktCloth', .7, world=True); emit('P_CanopyGoods', B, 'M_VCMatte', .7, world=True)
# ------------------------------------------------ three-wheeler with a blue bed, seen from behind in the photo; +y = its front
B, T_ = Buf(), Buf(); BL, BK_, GY_ = (.010, .040, .13), (.025, .025, .028), (.30, .30, .30)
S = Side((-.62, -1.50), (.62, -1.50)); bed = [Side(a, b) for a, b in (((-.62, -1.50), (.62, -1.50)), ((.62, -1.50), (.62, .25)), ((.62, .25), (-.62, .25)), ((-.62, .25), (-.62, -1.50)))]
box(B, np.array([0, -.625]), 1.24, 1.75, .58, .64, col=BL); B.flat([np.array([(-.62, -1.5), (.62, -1.5), (.62, .25), (-.62, .25)])], .575, BL)
for S in bed:
    n = max(2, round(S.l / .42))
    for z0, z1, d in ((.60, .70, .02), (.70, .98, .0), (.98, 1.06, .025)): S.box(B, 0, S.l, z0, z1, -.03, d, BL)
    [S.box(B, i * S.l / n - .02 if i else 0, i * S.l / n + .03, .60, 1.06, 0, .03, tuple(v * .85 for v in BL)) for i in range(n + 1)]; T2 = Side(S.p(S.l, 0, -.03)[:2], S.p(0, 0, -.03)[:2]); T2.quad(B, 0, S.l, .60, 1.06, 0, tuple(v * .8 for v in BL))
S = bed[0]; S.box(B, .36, .88, .62, .74, .02, .035, (.40, .38, .33)); [S.box(B, x, x + .12, .44, .52, .0, .04, c) for x, c in ((.05, (.16, .008, .008)), (1.07, (.16, .008, .008)), (.20, (.25, .08, .008)), (.92, (.25, .08, .008)))]
def wheel(c, r=.27, w=.13):
    c = np.array(c, float); A_ = np.linspace(0, 2 * math.pi, 25); f = lambda rr, a, x: (c[0] + x, c[1] + rr * math.cos(a), c[2] + rr * math.sin(a))
    for r0, x0, r1, x1, k in ((r * .58, -w / 2 + .02, r * .93, -w / 2, BK_), (r * .93, -w / 2, r, -w * .3, BK_), (r, -w * .3, r, w * .3, BK_), (r, w * .3, r * .93, w / 2, BK_), (r * .93, w / 2, r * .58, w / 2 - .02, BK_), (.0, -w * .2, r * .58, -w / 2 + .02, GY_), (r * .58, w / 2 - .02, .0, w * .2, GY_)): [T_.poly([f(r0, a, x0), f(r1, a, x1), f(r1, b, x1), f(r0, b, x0)], [(0, 0)] * 4, k) for a, b in zip(A_, A_[1:])]
wheel((-.52, -.95, .27)); wheel((.52, -.95, .27)); wheel((0, 1.32, .27), w=.10); tube(T_, [(-.52, -.95, .27), (.52, -.95, .27)], .04, 8, BK_); [tube(T_, [(x, -1.5, .54), (x, .35, .54), (x * .4, .9, .50)], .03, 8, BK_) for x in (-.35, .35)]
tube(T_, [(0, .3, .50), (0, .95, .50), (0, 1.12, .92)], .045, 8, BK_); [tube(T_, [(x, 1.32, .27), (x, 1.12, .98)], .022, 8, GY_) for x in (-.08, .08)]; tube(T_, [(-.36, .90, 1.10), (-.18, 1.05, 1.08), (.18, 1.05, 1.08), (.36, .90, 1.10)], .016, 8, BK_); box(T_, np.array([0, .42]), .42, .56, .72, .80, col=BK_); box(T_, np.array([0, .72]), .30, .44, .40, .70, col=GY_); box(B, np.array([0, .86]), .26, .34, .72, .90, col=BL); blob(T_, (0, 1.20, 1.00), .10, (.55, .55, .5), .9)
C_ = Buf(); f = lambda t, y: (.66 * math.cos(t), y, 1.62 + .26 * math.sin(t)); A_ = np.linspace(0, math.pi, 9); [C_.poly([f(a, .05), f(a, 1.10), f(b, 1.10), f(b, .05)][::-1], [(a, 0), (a, 1), (b, 1), (b, 0)], (.03, .03, .035)) for a, b in zip(A_, A_[1:])]; [tube(T_, [(.64, y, 1.62), (.60, y, 1.0)], .014, 6, BK_) or tube(T_, [(-.64, y, 1.62), (-.60, y, 1.0)], .014, 6, BK_) for y in (.12, 1.05)]
for x, y, w, h in ((-.25, -.4, .5, .42), (.3, -.55, .42, .30), (.1, -1.1, .6, .36), (-.35, -1.15, .34, .5)): box(T_, np.array([x, y]), w, w * .8, .65, .65 + h, g.uniform(-.2, .2), rj((.20, .13, .07), .2))
emit('P_Trike', B, 'M_VCMatte', world=True); emit('P_TrikeDark', T_, 'M_VCMatte', .7, world=True); emit('P_TrikeHood', C_, 'M_MktCloth', .8, world=True); [put(n, -.75, 4.6, 0, 176) for n in ('P_Trike', 'P_TrikeDark', 'P_TrikeHood')]
# ------------------------------------------------ where everything stands
OCC = []
def at(n, x, y, a=0, r=1.3, z=0): [put(q, x, y, z, a) for q in ([n] if isinstance(n, str) else n)]; OCC.append(Point(x, y).buffer(r))
fruit = lambda k: [f'P_Table{k}', f'P_Table{k}_Cloth', f'P_Table{k}_Fruit', f'P_Table{k}_Leaf']; sun_ = lambda k: [f'P_Parasol{k}', f'P_Parasol{k}_Pole']; shop_ = ['P_Canopy', 'P_CanopyGoods']
at(fruit(0), -7.6, 4.7, -4, 1.6); at(sun_(0), -7.9, 4.2, 10, .1); at(shop_, -11.6, .35, 0, 2.6); at(fruit(2), -10.3, 4.2, 8, 1.5); at(fruit(1), -14.2, 4.6, -6, 1.6); at(sun_(2), -14.4, 4.2, 30, .1); at('P_Sacks', -4.6, 4.5, 0, 1.2); at(sun_(1), -4.3, 4.3, 25, .1); at('P_Buckets', -17.6, 4.4, 0, 1.2)
at(('P_Babouches', 'P_BabCloth'), 4.6, 4.6, 0, 1.4); at(sun_(2), 5.0, 4.3, 5, .1); at(sun_(3), 9.8, 9.6, 12, 1.4); at(fruit(1), 9.9, 9.2, 160, 1.5); at('P_Sacks', 7.4, 4.5, 0, 1.2)
for i, (x, n) in enumerate(((-21.5, 0), (-26.6, 3), (-29.8, 1), (-34.6, 2), (-38.6, 0), (-42.5, 4), (21.5, 3), (25.4, 1), (29.4, 0), (33.6, 4), (38.0, 2), (-55.6, 1), (-60., 0), (45.5, 2), (56., 0))):
    y = 4.4 if any(b - 1 < x < b + 9 for b in BAST) else 1.3; at(shop_ if n == 3 else (fruit(n) if n < 3 else ('P_Babouches', 'P_BabCloth')), x, .35 if n == 3 else y, float(g.uniform(-6, 6)) if n != 3 else 0, 2.0); n != 3 and at(sun_(i % 4), x + .3, y - .4, float(g.uniform(0, 45)), .1)
[at(('P_StoolBlue', 'P_StoolWhite')[i % 2], x, y, float(g.uniform(0, 90)), .3) for i, (x, y) in enumerate(((-5.9, 5.6), (-6.0, 4.2), (-9.0, 5.4), (6.2, 5.4), (-12.6, 5.0), (3.2, 5.6), (-15.8, 5.6)))]
# ------------------------------------------------ climbing hedge behind a railing, two leaning palms
IV = Buf(); cg = [(.030, .10, .018), (.05, .15, .025), (.07, .17, .04)]
for i in range(6800):
    x = g.uniform(8.15, 15.4); top = 2.5 + .5 * math.sin(x * 1.7) + .35 * math.sin(x * 4.1 + 1); z = top * g.uniform(0, 1) ** .8; d = .25 + .75 * math.sin(math.pi * min(1, z / top * .8 + .15)) * g.uniform(.75, 1.05); a = g.uniform(-1.2, 1.2); leaf(IV, (x, d, z), (math.sin(a), .5 + g.uniform(0, .5), g.uniform(-.5, .6)), (0, .3, 1.), g.uniform(.09, .17), g.uniform(.035, .06), rj(cg[int(g.integers(3))], .25), .1, 2)
IVD = Buf(); hz = lambda x: .70 * (2.5 + .5 * math.sin(x * 1.7) + .35 * math.sin(x * 4.1 + 1)); [IVD.poly([(x + .2, .34, 0), (x, .34, 0), (x, .12, hz(x)), (x + .2, .12, hz(x + .2))], [(0, 0)] * 4, (.004, .010, .003)) for x in np.arange(8.1, 15.4, .2)]
pass
FN = Buf(); S = Side((15.5, 1.75), (8.05, 1.75)); [S.box(FN, 0, S.l, z, z + .035, -.02, .02) for z in (.12, 1.05)]; [tube(FN, [S.p(x, .0), S.p(x, 1.18)], .010, 6) for x in np.arange(.06, S.l, .13)]; S.box(ST, 0, S.l, 0, .12, -.12, .12, (1, 0, .7)); emit_, emit = emit, (lambda n, b, m, *a: raw(n, b, m)); feather('P_Queen', 5, 8.6, .125, 26, 3.0, 1.30, 1.75, .58, .020, boots=False); feather('P_QueenB', 9, 7.7, .135, 24, 2.8, 1.25, 1.7, .56, .020, boots=False); emit = emit_
[put(n + e, x, y, 0, a) for n, x, y, a in (('P_Queen', 10.9, 1.3, 170), ('P_QueenB', 13.3, 1.2, 20), ('P_QueenB', 48.5, 13.5, 80), ('P_Queen', 62., 13.5, 200), ('P_Queen', -47., 13.5, 0), ('P_QueenB', -61., 13.5, 130)) for e in ('_Leaves', '_Trunk')]

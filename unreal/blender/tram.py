# The tram mimi wants to ride, and its stop on Boulevard Mohammed V; run by avenue.py after avenue_street.py.
# Size from public data on the city's trams (32 m units in pairs, 2.65 m wide, low floor); colours follow mimi's photo references/tram.jpg, without the maker's or the operator's logo.
# Everything is a prop at its own origin (x along the tram, rail top = 0), the door leaves apart so that the game can open them. TRAM_DOORS lists them.
HW, FLZ, WZ0, WZ1, DZ1 = 1.325, .35, 1.02, 2.50, 2.44; TB, TI, TG, TS, TL, TW = [Buf() for _ in range(6)]
WHT, RED, BLK, GRY, LIN, DGR = (.62, .60, .55), (.36, .018, .016), (.008, .009, .010), (.045, .047, .050), (.42, .41, .385), (.085, .083, .084)
MODS = [(-16.2, -9.35, 'end'), (-9.0, -2.35, 'mid'), (-2.0, 2.0, 'bog'), (2.35, 9.0, 'mid'), (9.35, 16.2, 'end')]; NB = 13.55
DOORS = [(s * c, w) for s in (-1, 1) for c, w in ((3.55, 1.3), (7.8, 1.3), (12.75, .84))]
WINS = [(-1.72, -.06), (.06, 1.72)] + [tuple(sorted((s * a, s * b))) for s in (-1, 1) for a, b in ((4.42, 5.62), (5.73, 6.93), (9.62, 10.84), (10.95, 12.12))]
def star(c, z, r): return [(c + r * (1 if k % 2 == 0 else .72) * math.cos(k * math.pi / 8 + math.pi / 8 * 0), z + r * (1 if k % 2 == 0 else .72) * math.sin(k * math.pi / 8)) for k in range(16)]
ROOF = [(HW, 2.93), (1.31, 3.02), (1.24, 3.13), (1.10, 3.21), (.85, 3.255), (0, 3.28)]
for sd in (1, -1):      # the two long sides: outer skin, lining, windows
    S = Side((20, HW), (-20, HW)) if sd > 0 else Side((-20, -HW), (20, -HW)); sx = lambda x: 20 - x if sd > 0 else 20 + x
    bx = lambda a, b, z0, z1: sbox(min(sx(a), sx(b)), z0, max(sx(a), sx(b)), z1)
    dh = [bx(c - w / 2, c + w / 2, FLZ, DZ1) for c, w in DOORS]; wh = [bx(a, b, WZ0 + .06, WZ1 - .06).buffer(-.07).buffer(.07) for a, b in WINS]; cut = unary_union(dh + wh)
    for a, b, k in MODS:
        a, b = max(a, -NB), min(b, NB)
        for z0, z1, c in ((.17, .34, GRY), (.34, .46, RED), (.46, .96, DGR), (.96, 2.58, BLK), (2.58, 2.78, DGR), (2.78, 2.93, RED)): pane(S, TB, bx(a, b, z0, z1).difference(cut), 0, c)
        pane(S, TI, bx(a, b, FLZ, 2.42).difference(cut), -.085, LIN)
        for (y0, z0), (y1, z1) in zip(ROOF, ROOF[1:]): TB.poly([(a, sd * y0, z0), (b, sd * y0, z0), (b, sd * y1, z1), (a, sd * y1, z1)], [(0, 0)] * 4, RED if z0 < 3.1 else DGR)
        for x in np.arange(a + 1.15, b - .5, 1.15): pane(S, TB, bx(x - .006, x + .006, .47, .95).difference(cut), .002, GRY)      # panel joints
    for h, w in [(h, 1) for h in wh] + [(h, 0) for h in dh]: r_ = list(h.exterior.coords); reveal(S, TI, r_, 0, -.085, BLK if w else GRY)
    for h in wh: pane(S, TG, h, -.03, (.5, .5, .5))
    for c, w in DOORS: S.box(TI, sx(c) - w / 2 - .05, sx(c) + w / 2 + .05, DZ1 + .02, 2.56, -.20, -.086, LIN); S.box(TS, sx(c) - w / 2, sx(c) + w / 2, FLZ - .03, FLZ + .002, -.10, .035, (.3, .3, .3)); S.box(TW, sx(c) - w / 2 + .05, sx(c) + w / 2 - .05, DZ1 + .025, DZ1 + .035, -.206, -.20, (.25, .22, .15))
# floor, ceiling, light, module ends, bellows
OUTL = Polygon([(-1.30, .36), (1.30, .36), (1.325, .6), (1.325, 2.93), (1.24, 3.13), (.85, 3.25), (-.85, 3.25), (-1.24, 3.13), (-1.325, 2.93), (-1.325, .6)]); GATE = sbox(-.72, FLZ, .72, 2.32)
def cross(B, x, g_, c):      # upright sheet across the tram
    for q in rings(g_): n0 = len(B.v); B.flat([np.array(q.exterior.coords)[:-1]] + [np.array(h.coords)[:-1] for h in q.interiors], 0, c); B.v[n0:] = [(x, v[0], v[1]) for v in B.v[n0:]]
for a, b, k in MODS:
    a, b = max(a, -NB), min(b, NB); TI.poly([(a, -1.24, FLZ), (b, -1.24, FLZ), (b, 1.24, FLZ), (a, 1.24, FLZ)], [(0, 0)] * 4, (.055, .057, .062)); TI.poly([(a, -1.0, 2.50), (a, 1.0, 2.50), (b, 1.0, 2.50), (b, -1.0, 2.50)], [(0, 0)] * 4, (.50, .49, .46))
    for s in (-1, 1): TI.poly([(a, s * 1.0, 2.50), (b, s * 1.0, 2.50), (b, s * 1.24, 2.38), (a, s * 1.24, 2.38)], [(0, 0)] * 4, (.50, .49, .46)); box(TL, ((a + b) / 2, s * .52), b - a - .3, .11, 2.485, 2.497, 0, (1, 0, .5)); box(TI, ((a + b) / 2, s * .9), b - a, .9, .10, .30, 0, (.012, .012, .013))
    for x in (a, b):
        if abs(x) < NB - .01: cross(TB, x, OUTL.difference(GATE), GRY); cross(TI, x + (.03 if x == a else -.03), sbox(-1.24, FLZ, 1.24, 2.5).difference(GATE), LIN)
        else: cross(TI, x - .02 * np.sign(x), sbox(-1.24, FLZ, 1.24, 2.5), LIN); cross(TI, x - .03 * np.sign(x), sbox(-.36, FLZ, .36, 2.3), (.12, .12, .125)); cross(TG, x - .035 * np.sign(x), sbox(-.25, 1.25, .25, 2.1), (.5, .5, .5))
    L_ = b - a; box(TB, ((a + b) / 2, 0), L_ - .7, 1.9, 3.24, 3.52, 0, (.30, .30, .29)); [box(TB, (x, 0), .05, 1.94, 3.24, 3.54, 0, GRY) for x in np.arange(a + .8, b - .6, .9)]
for x0, x1 in ((-9.35, -9.0), (-2.35, -2.0), (2.0, 2.35), (9.0, 9.35)):
    n = 10; ri = [(x0 + (x1 - x0) * i / n, .985 if i % 2 else .935) for i in range(n + 1)]; o_ = np.array(OUTL.exterior.coords)
    for (xa, ka), (xb, kb) in zip(ri, ri[1:]):
        for p, q in zip(o_, o_[1:]): f = lambda u, k: (u[0] * k, 1.8 + (u[1] - 1.8) * k); TI.poly([(xa, *f(p, ka)), (xa, *f(q, ka)), (xb, *f(q, kb)), (xb, *f(p, kb))], [(0, 0)] * 4, (.022, .022, .024))
        ga, gb = .80 + (ka - .935) * .8, .80 + (kb - .935) * .8; [TI.poly([(xa, s * ga, FLZ), (xb, s * gb, FLZ), (xb, s * gb, 2.34), (xa, s * ga, 2.34)], [(0, 0)] * 4, (.10, .10, .105)) for s in (-1, 1)]; TI.poly([(xa, -.9, 2.33), (xb, -.9, 2.33), (xb, .9, 2.33), (xa, .9, 2.33)], [(0, 0)] * 4, (.10, .10, .105))
    box(TS, ((x0 + x1) / 2, 0), x1 - x0 + .12, 1.5, FLZ - .01, FLZ + .008, 0, (.3, .3, .3))
# the two rounded noses: one skin for paint and windscreen
NZ = [.17, .36, .36, .70, 1.0, 1.0, 1.35, 1.8, 2.25, 2.66, 2.66, 2.85, 2.95, 3.06, 3.17, 3.25]; NF = [15.98, 16.10, 16.10, 16.20, 16.19, 16.19, 16.12, 15.94, 15.70, 15.42, 15.42, 15.26, 15.12, 14.92, 14.6, 14.1]; NW = [1.28, 1.315, 1.315, HW, HW, HW, HW, HW, HW, HW, HW, HW, 1.32, 1.27, 1.17, .95]
TH = np.linspace(-90, 90, 61); e_ = 2 / 3.3
def nose(t, i): t = math.radians(t); return np.array([NB + (NF[i] - NB) * abs(math.cos(t)) ** e_, NW[i] * math.copysign(abs(math.sin(t)) ** e_, t), NZ[i]])
def nz(t, z): i = next(i for i in range(len(NZ) - 1) if NZ[i] <= z <= NZ[i + 1] and NZ[i + 1] > NZ[i]); k = (z - NZ[i]) / (NZ[i + 1] - NZ[i]); return nose(t, i) * (1 - k) + nose(t, i + 1) * k
def patch(B, t0, t1, z0, z1, off, c, sg, n=6):
    for i in range(n):
        a, b = t0 + (t1 - t0) * i / n, t0 + (t1 - t0) * (i + 1) / n; q = [nz(a, z0), nz(b, z0), nz(b, z1), nz(a, z1)]; nn = np.cross(q[1] - q[0], q[3] - q[0]); nn /= np.linalg.norm(nn); nn *= 1 if nn[0] > 0 else -1; B.poly([(sg * (v + nn * off)[0], (v + nn * off)[1], v[2]) for v in q], [(0, 0)] * 4, c)
for sg in (1, -1):
    for i in range(len(NZ) - 1):
        if NZ[i] == NZ[i + 1]: continue
        for a, b in zip(TH, TH[1:]):
            m = (NZ[i] + NZ[i + 1]) / 2; q = [nose(a, i), nose(b, i), nose(b, i + 1), nose(a, i + 1)]; t_ = abs(a + b) / 2; c = GRY if m < .36 else BLK if 1.0 < m < 2.66 and t_ < 47 else BLK if 1.0 < m < 2.66 and t_ > 63 else DGR if .36 < m < 1.0 and (t_ < 47 or t_ > 63) else DGR if 2.66 < m < 2.95 and t_ < 40 else RED; q = [(sg * v[0], v[1], v[2]) for v in q]; TB.poly(q if sg > 0 else q[::-1], [(0, 0)] * 4, c)
    top_ = [nose(a, len(NZ) - 1) for a in TH]; TB.poly([(sg * v[0], v[1], v[2]) for v in (top_ if sg > 0 else top_[::-1])], [(0, 0)] * len(top_), RED)
    for s in (-1, 1):
        t0, t1 = sorted((s * 20, s * 52)); patch(TB, t0, t1, .60, .84, .004, BLK, sg); a0, a1 = sorted((s * 23, s * 36)); patch(TW, a0, a1, .65, .79, .010, (1.6, 1.55, 1.4), sg); a0, a1 = sorted((s * 39, s * 49)); patch(TW, a0, a1, .67, .77, .010, (.55, .02, .015), sg)
        M_ = np.array([sg * 14.25, s * 1.36]); tube(TI, [(sg * 14.0, s * 1.30, 2.35), (*M_, 2.30)], .018, 6, GRY); box(TI, M_, .07, .17, 1.95, 2.32, 0, GRY)      # mirrors
    for x, r_ in ((.05, 1), (-.05, -1)): tube(TI, [tuple((lambda v: (sg * (v[0] + .02), v[1], v[2]))(nz(x * 20 + 6 * r_, z))) for z in (1.06, 1.4, 1.85)], .010, 5, (.01, .01, .01))      # wipers
    V, F, w_, hh = letters('LCORNICHE', 1); k = .15 / hh; c0 = nz(0, 2.47); up = (nz(0, 2.6) - nz(0, 2.4)) / np.linalg.norm(nz(0, 2.6) - nz(0, 2.4)); [TW.poly([(sg * (c0 + up * V[a][1] * k)[0] + sg * .03, sg * V[a][0] * k, (c0 + up * V[a][1] * k)[2]) for a in f], [(0, 0)] * len(f), (1.5, .62, .05)) for f in F]
    box(TI, (sg * 14.5, 0), 1.8, 1.5, .10, .30, 0, (.012, .012, .013)); tube(TI, [(sg * 16.0, 0, .30), (sg * 16.5, 0, .30)], .05, 8, GRY)
for bx_ in (-11.1, 0, 11.1):      # wheels and frames
    for dx in (-.9, .9): [lathe_ for lathe_ in [tube(TI, [(bx_ + dx, s * .67, .30), (bx_ + dx, s * .80, .30)], .30, 18, (.05, .048, .045)) for s in (-1, 1)]]
# pantograph up to the wire
P0 = (.75, 0, 3.62); PK = (-.85, 0, 4.95); PH = (.55, 0, 6.42); [tube(TS, [(P0[0], s * .30, P0[2]), (PK[0], s * .10, PK[2])], .030, 7, (.3, .3, .3)) for s in (-1, 1)]; [tube(TS, [(PK[0], s * .10, PK[2]), (PH[0], s * .38, PH[2])], .020, 6, (.3, .3, .3)) for s in (-1, 1)]; [tube(TS, [(PH[0] + e, -.82, 6.36), (PH[0] + e, -.62, 6.47), (PH[0] + e, .62, 6.47), (PH[0] + e, .82, 6.36)], .022, 6, (.2, .2, .2)) for e in (-.14, .14)]; box(TS, (.2, 0), 1.6, .9, 3.52, 3.62, 0, (.2, .2, .2))
# seats, poles, rails with straps, ticket readers, line map
FAB, SHL = (.24, .020, .022), (.20, .205, .21)
def seat(x, y, s, w=.415):      # s = way the sitter looks (+1/-1 along x); shell and cushion follow one bent line, narrower at the top
    box(TI, (x + s * .02, y), .30, w * .6, FLZ, .68, 0, SHL); L_ = [(-.262, 1.515, .62), (-.262, 1.505, .80), (-.258, 1.475, .93), (-.25, 1.43, 1.), (-.19, 1.02, 1.), (-.165, .86, 1.), (-.14, .805, 1.), (-.09, .785, 1.), (.02, .78, 1.), (.17, .795, 1.), (.215, .79, .97), (.24, .765, .90)]; P2 = np.array([q[:2] for q in L_]); t = np.gradient(P2, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; N2 = np.c_[-t[:, 1], t[:, 0]]      # towards the sitter
    rows = lambda off, k0, k1=None: [[(x + s * (p[0] + n[0] * off), y + e * w / 2 * q[2] * k0, p[1] + n[1] * off) for e in (-1, 1)] for p, n, q in zip(P2, N2, L_)]
    def strip(R_, c, ix=None):
        for a, b in zip(R_, R_[1:]): TI.poly([a[0], a[1], b[1], b[0]], [(0, 0)] * 4, c)
    f0, b0, c0, c1 = rows(0, 1), rows(-.035, 1), rows(.0, .90), rows(.028, .86); strip(f0, SHL); strip(b0, SHL); strip(c1[1:-1], FAB)
    for A_, B2, c, n0 in ((f0, b0, SHL, 0), (c0, c1, FAB, 1)):
        R1, R2_ = (A_, B2) if not n0 else (A_[1:-1], B2[1:-1])
        for k in (0, 1): [TI.poly([a[k], b[k], d[k], e[k]], [(0, 0)] * 4, c) for a, b, d, e in zip(R1, R1[1:], R2_[1:], R2_)]
        for k in (0, -1): TI.poly([R1[k][0], R1[k][1], R2_[k][1], R2_[k][0]], [(0, 0)] * 4, c)
    a, b = c1[3], c1[4]; m = lambda u, v: tuple(np.array(a[0]) * (1 - u) * (1 - v) + np.array(a[1]) * u * (1 - v) + np.array(b[0]) * (1 - u) * v + np.array(b[1]) * u * v + np.array((s * .003, 0, .001)))
    for cu in (.25, .5, .75): o_ = star(0, 0, .030); H_ = b[0][2] - a[0][2]; W_ = abs(a[1][1] - a[0][1]); TI.poly([m(cu + p / W_, .22 + q / H_) for p, q in o_], [(0, 0)] * 16, (.42, .33, .20))
    tube(TS, [(x - s * .285, y - w * .33, 1.47), (x - s * .315, y - w * .33, 1.56), (x - s * .315, y + w * .33, 1.56), (x - s * .285, y + w * .33, 1.47)], .012, 7, (.4, .4, .4))
for s in (-1, 1):
    for y in (.60, 1.02):
        for x, d in ((-1.55, 1), (-.28, -1), (.28, 1), (1.55, -1)): seat(x, s * y, d)
        for m in (-1, 1): seat(m * 9.95, s * y, m); seat(m * 11.35, s * y, -m); seat(m * 11.92, s * y, m) if 0 else None; (s * m > 0) and (seat(m * 4.95, s * y, m), seat(m * 6.35, s * y, -m))
pole = lambda x, y, z0=FLZ, z1=2.5: tube(TS, [(x, y, z0), (x, y, z1)], .0175, 10, (.4, .4, .4))
for c, w in DOORS: [pole(c + e * (w / 2 + .12), s * .98) for e in (-1, 1) for s in (-1, 1)]; w > 1 and [pole(c, 0), *[box(TI, (c + e * (w / 2 + .12), .93 * s), .10, .13, 1.18, 1.42, 0, (.40, .25, .02)) for e, s in ((1, 1), (-1, -1))]]
def hoop_(x, y, z, r=.052, q=.0065):      # grab ring
    f = lambda i, j: (x + (r + q * math.cos(j * 1.0472)) * math.sin(i * .2618), y + q * math.sin(j * 1.0472), z + (r + q * math.cos(j * 1.0472)) * math.cos(i * .2618)); [TI.poly([f(i, j), f(i + 1, j), f(i + 1, j + 1), f(i, j + 1)], [(0, 0)] * 4, (.03, .03, .03)) for i in range(24) for j in range(6)]
for s in (-1, 1):
    for a, b, k in MODS:
        a, b = max(a, -NB) + .25, min(b, NB) - .25; tube(TS, [(a, s * .50, 2.5), (a + .04, s * .50, 2.10), (b - .04, s * .50, 2.10), (b, s * .50, 2.5)], .0165, 9, (.4, .4, .4))
        for x in np.arange(a + .5, b - .4, .62): TI.poly([(x - .012, s * .50, 2.10), (x + .012, s * .50, 2.10), (x + .012, s * .50, 1.93), (x - .012, s * .50, 1.93)], [(0, 0)] * 4, (.02, .02, .02)); hoop_(x, s * .50, 1.878)
    for m in (-1, 1):      # standing room with a leaning rail
        if s * m < 0: tube(TS, [(m * 4.5, s * 1.17, .95), (m * 6.85, s * 1.17, .95)], .018, 8, (.4, .4, .4)); [box(TI, (m * x, s * 1.20), .9, .05, .86, 1.0, 0, FAB) for x in (5.05, 6.3)]
STOPS = ['LMARCHE', 'PLACE', 'LMEDINA', 'LGARE', 'DERB', 'PHARE', 'LCORNICHE']
def linemap(x0, x1, sd):      # the stops of the line, on the slope between ceiling and windows
    m = lambda u, v, o=.004: (u, sd * (1.03 + .18 * v), 2.4856 - .09 * v - o); q = lambda u0, u1, v0, v1, c, o: TI.poly([m(u0, v0, o), m(u1, v0, o), m(u1, v1, o), m(u0, v1, o)], [(0, 0)] * 4, c); q(x0, x1, .0, 1., (.60, .58, .53), .004); q(x0 + .12, x1 - .12, .66, .74, (.36, .018, .016), .006); n = len(STOPS)
    for i, t in enumerate(STOPS):
        u = x0 + .25 + (x1 - x0 - .5) * i / (n - 1); TI.poly([m(u + .020 * math.cos(a), .70 + .020 / .2 * math.sin(a), .008) for a in np.linspace(0, 6.283, 13)[:-1]], [(0, 0)] * 12, (.01, .01, .01)); V, F, w_, hh = letters(t, 1); k = .030 / hh; [TI.poly([m(u + sd * V[a][0] * k, .32 - V[a][1] * k / .2, .008) for a in f], [(0, 0)] * len(f), (.01, .01, .01)) for f in F]
for sd in (-1, 1): [linemap(a, b, sd) for a, b in ((-1.7, 1.7), (-7.1, -4.25), (4.25, 7.1))]
for a, b, k in MODS:      # ceiling joints and an air grille down the middle
    a, b = max(a, -NB), min(b, NB); box(TI, ((a + b) / 2, 0), b - a - .5, .26, 2.488, 2.499, 0, (.16, .16, .16)); [box(TI, ((a + b) / 2, y), b - a - .5, .012, 2.484, 2.489, 0, (.45, .44, .41)) for y in np.arange(-.10, .11, .04)]; [box(TI, (x, 0), .006, 1.9, 2.497, 2.4995, 0, (.10, .10, .10)) for x in np.arange(a + 1.2, b - .4, 1.2)]
for n, b, m, sm in (('P_TramBody', TB, 'M_TramPaint', .6), ('P_TramInside', TI, 'M_VCSatin', .6), ('P_TramGlass', TG, 'M_ShopGlass', 0), ('P_TramSteel', TS, 'M_TramPaint', .7), ('P_TramLight', TL, 'M_TramLight', 0), ('P_TramGlow', TW, 'M_GlowVC', 0)): emit(n, b, m, sm, world=True)
# one door leaf: origin at the foot of its middle, looking towards +y
for nm, w in (('A', .65), ('B', .42)):
    D, G_ = Buf(), Buf(); S = Side((w / 2, 0), (-w / 2, 0)); o_ = sbox(.004, .0, w - .004, DZ1 - FLZ); h_ = sbox(.085, .42, w - .085, DZ1 - FLZ - .12).buffer(-.05).buffer(.05); pane(S, D, o_.difference(h_), .0, DGR); pane(S, D, o_.difference(h_), -.045, LIN); reveal(S, D, list(o_.exterior.coords)[::-1], 0, -.045, GRY); reveal(S, D, list(h_.exterior.coords), 0, -.045, BLK); pane(S, G_, h_, -.02, (.5, .5, .5)); S.box(D, w * .5 - .02, w * .5 + .02, .9, 1.02, 0, .006, (.35, .25, .02)) if 0 else None
    emit(f'P_TramDoor{nm}', D, 'M_TramPaint', world=True); emit(f'P_TramDoor{nm}Glass', G_, 'M_ShopGlass', world=True)
TRAM_DOORS = []
def tram(x, y, open_=0):      # open_ = side whose doors stand open (+1 = +y)
    for n in ('Body', 'Inside', 'Glass', 'Steel', 'Light', 'Glow'): put('P_Tram' + n, x, y, 0)
    for s in (-1, 1):
        for c, w in DOORS:
            for e in (-1, 1): k = 'A' if w > 1 else 'B'; o = s == open_; q = (x + c + e * (w / 4 + (w / 2 + .01) * o), y + s * (HW + .002 + .075 * o)); [put(f'P_TramDoor{k}{g_}', *q, FLZ, 0 if s > 0 else 180) for g_ in ('', 'Glass')]; TRAM_DOORS.append([*q, s, e])
    for c in (-11, -5.6, 0, 5.6, 11): lamp(x + c, y, 2.3, 700, 4.5, (1, .95, .87))
TY = 10.45; tram(-103.5, TY, 1); tram(-136.5, TY, 1)
person(3, -95.7, 13.2, -92, .32); person(8, -107.05, 12.75, 88, .32); person(4, -112.5, 13.5, 185, .32)
# ------------------------------------------------ the stop: low platform with ramps, shelters, bench, ticket machine
PE, PX0, PX1, PZ = TY + HW + .11, -156., -86., .32; SP, SE, SV, SG, SS, SW = [Buf() for _ in range(6)]; yb = 15.34
for a in np.arange(PX0, PX1 - .1, 10): SP.poly([(a, PE + .62, PZ), (a + 10, PE + .62, PZ), (a + 10, yb, PZ), (a, yb, PZ)], [(a, PE), (a + 10, PE), (a + 10, yb), (a, yb)])
SE.poly([(PX0, PE, PZ), (PX1, PE, PZ), (PX1, PE + .30, PZ), (PX0, PE + .30, PZ)], [(PX0, 0), (PX1, 0), (PX1, .3), (PX0, .3)])
for xa, xb in ((PX0, PX1),): SE.poly([(xa, PE, 0), (xb, PE, 0), (xb, PE, PZ), (xa, PE, PZ)], [(xa, 0), (xb, 0), (xb, .3), (xa, .3)]); SE.poly([(xb, yb, 0), (xa, yb, 0), (xa, yb, PZ), (xb, yb, PZ)], [(xa, 0), (xb, 0), (xb, .3), (xa, .3)])
SV.poly([(PX0, PE + .30, PZ), (PX1, PE + .30, PZ), (PX1, PE + .62, PZ), (PX0, PE + .62, PZ)], [(0, 0)] * 4, (.42, .30, .07)); [SV.poly([(x - .02, y - .02, PZ + .006), (x + .02, y - .02, PZ + .006), (x + .02, y + .02, PZ + .006), (x - .02, y + .02, PZ + .006)], [(0, 0)] * 4, (.52, .38, .10)) for x in np.arange(PX0 + .05, PX1, .1) for y in np.arange(PE + .34, PE + .61, .08)]
for x, s in ((PX0, -1), (PX1, 1)):
    q = [(x, PE, PZ), (x + s * 3.4, PE, .01), (x + s * 3.4, yb, .01), (x, yb, PZ)]; SP.poly(q[::s], [(v[0], v[1]) for v in q][::s])
    for y, o in ((PE, s), (yb, -s)): SE.poly([(x, y, 0), (x + s * 3.4, y, 0), (x + s * 3.4, y, .01), (x, y, PZ)][::o], [(0, 0), (3.4, 0), (3.4, .01), (0, .3)][::o])
for xc in (-97., -143.):
    S = Side((xc + 3.2, 14.75), (xc - 3.2, 14.75)); ST_ = (.05, .052, .055)
    for x in (.1, 2.2, 4.2, 6.3): S.box(SV, x - .04, x + .04, PZ, 2.75, -.04, .04, ST_)
    for a, b in ((.14, 2.16), (2.24, 4.16), (4.24, 6.26)): S.quad(SG, a, b, PZ + .25, 2.45, 0, (.5, .5, .5)); S.box(SV, a, b, 2.45, 2.50, -.02, .02, ST_); S.box(SV, a, b, PZ + .21, PZ + .25, -.02, .02, ST_)
    box(SV, (xc, 14.05), 6.9, 2.0, 2.75, 2.87, 0, (.30, .016, .014)); box(SV, (xc, 14.05), 6.7, 1.8, 2.735, 2.75, 0, (.42, .41, .38))
    N = Side((xc - 1.1, 13.3), (xc + 1.1, 13.3)); N.box(SV, .0, 2.2, 2.40, 2.70, -.03, .03, (.30, .016, .014)); [N.box(SV, x, x + .03, 2.70, 2.74, -.015, .015, ST_) for x in (.3, 1.87)]; write(SW, N, 'LMARCHE', 1.1, 2.55, .17, .002, (.60, .58, .53), 1); N2 = Side(N.p(2.2, 0)[:2], N.p(0, 0)[:2]); N2.quad(SV, 0, 2.2, 2.40, 2.70, .03, (.30, .016, .014)); write(SW, N2, 'LMARCHE', 1.1, 2.55, .17, .002, (.60, .58, .53), 1)
    M4 = Side((xc + 7.5, 14.9), (xc + 6.9, 14.9)); M4.box(SV, .22, .38, PZ, 3.3, -.05, .05, ST_); M4.box(SV, -.25, .85, 2.75, 3.2, -.05, .05, (.30, .016, .014)); write(SW, M4, 'LMARCHE', .3, 2.97, .15, .022, (.60, .58, .53), 1, .95); M5 = Side((xc + 6.9, 14.9), (xc + 7.5, 14.9)); M5.quad(SV, -.25, .85, 2.75, 3.2, .05, (.30, .016, .014)); M5.quad(SV, .22, .38, PZ, 3.3, .05, ST_); write(SW, M5, 'LMARCHE', .3, 2.97, .15, .022, (.60, .58, .53), 1, .95)
    S.box(SV, .8, 3.0, PZ + .42, PZ + .47, .12, .52, (.16, .075, .028)); [S.box(SV, x - .03, x + .03, PZ, PZ + .42, .2, .45, ST_) for x in (1.1, 2.7)]
    S.box(SV, 4.5, 5.9, 1.05, 2.15, .03, .07, (.03, .03, .032)); [S.box(SV, 4.7, 5.7, z, z + .018, .07, .074, (.45, .30, .05)) for z in (1.35, 1.6, 1.85)]
B_ = np.array([-118., 14.5]); box(SV, B_, .75, .5, PZ, 1.95, 0, (.10, .105, .11)); box(SV, B_ - (0, .26), .6, .02, 1.25, 1.75, 0, (.02, .05, .09)); box(SV, B_, .8, .55, 1.95, 2.02, 0, (.30, .016, .014)); K4 = Side(B_ + (-.35, -.25), B_ + (.35, -.25)); K4.box(SV, .12, .58, 1.34, 1.66, .012, .03, (.20, .34, .40)); [K4.box(SV, .14 + .15 * i, .26 + .15 * i, 1.38, 1.46, .03, .036, (.36, .25, .03)) for i in range(3)]; K4.box(SV, .12, .32, .98, 1.10, 0, .02, (.36, .25, .03)); K4.box(SV, .14, .30, 1.035, 1.045, .02, .022, (.01, .01, .01)); K4.box(SV, .40, .60, .62, .80, 0, .02, (.01, .01, .01)); N = Side(B_ + (-.35, -.27), B_ + (.35, -.27)); write(SW, N, 'TICKETS W CARTE', .35, 1.84, .075, .0, (.55, .53, .48), 1, .6)
for n, b, m in (('StopFloor', SP, 'M_Paving'), ('StopEdge', SE, 'M_CineConcrete'), ('StopThings', SV, 'M_VCSatin'), ('StopGlass', SG, 'M_ShopGlass'), ('StopText', SW, 'M_VCMatte')): ext('Ext' + n, b, m)

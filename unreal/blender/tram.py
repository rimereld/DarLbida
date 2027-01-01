# The tram mimi wants to ride, and its stop on Boulevard Mohammed V; run by avenue.py after avenue_street.py.
# Size from public data on the city's trams (32 m units in pairs, 2.65 m wide, low floor); shape and colours follow mimi's photos (references/tram.jpg, references/tram/; the first, rounded type; the nose mainly after tram/nose.jpg and close.png), without the maker's or the operator's logo.
# Everything is a prop at its own origin (x along the tram, rail top = 0), the door leaves apart so that the game can open them. TRAM_DOORS lists them.
HW, FLZ, WZ0, WZ1, DZ1 = 1.325, .35, 1.02, 2.50, 2.44; TB, TI, TG, TS, TL, TW, TC, TH, TK, TRG, TWG = [Buf() for _ in range(11)]
WHT, RED, BLK, GRY, LIN, DGR = (.62, .60, .55), (.56, .058, .024), (.008, .009, .010), (.045, .047, .050), (.58, .57, .545), (.135, .129, .122)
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
        for z0, z1, c in ((.17, .52, RED), (.52, 2.70, DGR), (2.70, 2.93, RED)): pane(S, TB, bx(a, b, z0, z1).difference(cut), 0, c)
        pane(S, TB, unary_union([h.buffer(.045) for h in wh]).intersection(bx(a, b, .6, 2.7)).difference(cut), .003, BLK); S.box(TB, min(sx(a), sx(b)), max(sx(a), sx(b)), .515, .53, 0, .006, GRY) if 0 else None
        pane(S, TI, bx(a, b, FLZ, 2.42).difference(cut), -.085, LIN)
        for (y0, z0), (y1, z1) in zip(ROOF, ROOF[1:]): TB.poly([(a, sd * y0, z0), (b, sd * y0, z0), (b, sd * y1, z1), (a, sd * y1, z1)], [(0, 0)] * 4, RED if z0 < 3.19 else DGR)
        for x in np.arange(a + 1.15, b - .5, 1.15): pane(S, TB, bx(x - .006, x + .006, .53, .95).difference(cut), .002, GRY)      # panel joints
    for h, w in [(h, 1) for h in wh] + [(h, 0) for h in dh]: r_ = list(h.exterior.coords); reveal(S, TI, r_, 0, -.085, BLK if w else GRY)
    for h in wh: pane(S, TG, h, -.03, (.5, .5, .5))
    for c, w in DOORS: S.box(TI, sx(c) - w / 2 - .05, sx(c) + w / 2 + .05, DZ1 + .02, 2.56, -.20, -.086, LIN); S.box(TS, sx(c) - w / 2, sx(c) + w / 2, FLZ - .03, FLZ + .002, -.10, .035, (.3, .3, .3)); S.box(TW, sx(c) - w / 2 + .05, sx(c) + w / 2 - .05, DZ1 + .025, DZ1 + .035, -.206, -.20, (.25, .22, .15))
# floor, ceiling, light, module ends, bellows
OUTL = Polygon([(-1.30, .36), (1.30, .36), (1.325, .6), (1.325, 2.93), (1.24, 3.13), (.85, 3.25), (-.85, 3.25), (-1.24, 3.13), (-1.325, 2.93), (-1.325, .6)]); GATE = Polygon([(-.66, FLZ), (.66, FLZ), (1.05, 1.10), (1.05, 2.12), (.93, 2.32), (-.93, 2.32), (-1.05, 2.12), (-1.05, 1.10)]); LIM = (.150, .185, .012)      # wide passage between cars, green poles (references/tram/inside.jpg and inside2.png)
def cross(B, x, g_, c):      # upright sheet across the tram
    for q in rings(g_): n0 = len(B.v); B.flat([np.array(q.exterior.coords)[:-1]] + [np.array(h.coords)[:-1] for h in q.interiors], 0, c); B.v[n0:] = [(x, v[0], v[1]) for v in B.v[n0:]]
for a, b, k in MODS:
    a, b = max(a, -NB), min(b, NB); TI.poly([(a, -1.24, FLZ), (b, -1.24, FLZ), (b, 1.24, FLZ), (a, 1.24, FLZ)], [(0, 0)] * 4, (.055, .057, .062)); TI.poly([(a, -1.0, 2.50), (a, 1.0, 2.50), (b, 1.0, 2.50), (b, -1.0, 2.50)], [(0, 0)] * 4, (.64, .63, .605))
    for s in (-1, 1): TI.poly([(a, s * 1.0, 2.50), (b, s * 1.0, 2.50), (b, s * 1.24, 2.38), (a, s * 1.24, 2.38)], [(0, 0)] * 4, (.64, .63, .605)); box(TL, ((a + b) / 2, s * .89), b - a - .3, .10, 2.485, 2.497, 0, (1, 0, .5)); box(TI, ((a + b) / 2, s * .9), b - a, .9, .10, .30, 0, (.012, .012, .013))
    for x in (a, b):
        if abs(x) < NB - .01: cross(TB, x, OUTL.difference(GATE), GRY); cross(TI, x + (.03 if x == a else -.03), sbox(-1.24, FLZ, 1.24, 2.5).difference(GATE), LIN)
        else: cross(TI, x - .02 * np.sign(x), sbox(-1.24, FLZ, 1.24, 2.5), LIN); cross(TI, x - .03 * np.sign(x), sbox(-.36, FLZ, .36, 2.3), (.12, .12, .125)); cross(TG, x - .035 * np.sign(x), sbox(-.25, 1.25, .25, 2.1), (.5, .5, .5))
    L_ = b - a; box(TB, ((a + b) / 2, 0), L_ - .7, 1.9, 3.24, 3.52, 0, (.30, .30, .29)); [box(TB, (x, 0), .05, 1.94, 3.24, 3.54, 0, GRY) for x in np.arange(a + .8, b - .6, .9)]
for x0, x1 in ((-9.35, -9.0), (-2.35, -2.0), (2.0, 2.35), (9.0, 9.35)):
    n = 10; ri = [(x0 + (x1 - x0) * i / n, .985 if i % 2 else .935) for i in range(n + 1)]; o_ = np.array(OUTL.exterior.coords)
    for (xa, ka), (xb, kb) in zip(ri, ri[1:]):
        for p, q in zip(o_, o_[1:]): f = lambda u, k: (u[0] * k, 1.8 + (u[1] - 1.8) * k); TI.poly([(xa, *f(p, ka)), (xa, *f(q, ka)), (xb, *f(q, kb)), (xb, *f(p, kb))], [(0, 0)] * 4, (.022, .022, .024))
        gp = lambda k: [(y * (1 + (k - .935) * 1.4), z + (.02 if z > 2 else 0) + (k - .935) * .5 * (z > 2)) for y, z in list(GATE.exterior.coords)[1:8] + [(-.66, FLZ)]]; A5, B5 = gp(ka), gp(kb); [TI.poly([(xa, *p), (xb, *u), (xb, *v), (xa, *q)], [(0, 0)] * 4, (.016, .016, .017)) for p, q, u, v in zip(A5, A5[1:], B5, B5[1:])]
    box(TS, ((x0 + x1) / 2, 0), x1 - x0 + .12, 1.5, FLZ - .01, FLZ + .008, 0, (.3, .3, .3))
# the two rounded noses: one skin, cut along the lines of the paint, so that the red band, the windscreen and the cab windows have clean curved edges
ZP = [.17, .36, .55, .75, 1.0, 1.35, 1.8, 2.25, 2.66, 2.93, 3.02, 3.13, 3.21, 3.255]; XP = [15.95, 16.18, 16.27, 16.28, 16.23, 16.10, 15.80, 15.42, 14.95, 14.54, 14.36, 14.10, 13.86, 13.66]; YP = [1.28, 1.315, HW, HW, HW, HW, HW, HW, HW, HW, 1.31, 1.24, 1.10, .85]
ZR = np.unique(np.r_[np.linspace(.17, 2.93, 64), np.linspace(2.93, 3.255, 12)]); fx_ = np.interp(ZR, ZP, XP); [fx_.__setitem__(slice(1, -1), (fx_[:-2] + 2 * fx_[1:-1] + fx_[2:]) / 4) for _ in range(12)]; NK = 120
def ring_n(f, w):      # one level of the nose, points evenly spaced from one side round the front to the other
    t = np.radians(np.linspace(-90, 90, 721)); q = np.c_[NB + (f - NB) * np.abs(np.cos(t)) ** .74, w * np.sign(t) * np.abs(np.sin(t)) ** .80]; d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; e = np.linspace(0, d[-1], NK + 1); return np.c_[np.interp(e, d, q[:, 0]), np.interp(e, d, q[:, 1])]
GN = np.array([np.c_[ring_n(f, np.interp(z, ZP, YP)), np.full(NK + 1, z)] for z, f in zip(ZR, fx_)])
def surf(y, z, off=0.):      # point of the skin in front view
    i = min(len(ZR) - 2, max(0, int(np.searchsorted(ZR, z)) - 1)); k = (z - ZR[i]) / (ZR[i + 1] - ZR[i]); R_ = GN[i] * (1 - k) + GN[i + 1] * k; return np.array([np.interp(y, R_[:, 1], R_[:, 0]) + off, y, z])
se = lambda a, b, n: 1 - abs(a) ** n - abs(b) ** n
wd = lambda z: .88 + .09 * min(1, max(0, (z - 1.15) / .8)) - .10 * max(0, z - 2.1)
ws_ = lambda p, k=0.: se(p[1] / (wd(p[2]) - k), (p[2] - 1.95 + .07 * (1 - (p[1] / .9) ** 2)) / ((.84 if p[2] > 1.95 else .80) - k), (6. if p[2] > 1.95 else 3.6))      # windscreen with its black surround
LY, LZ, LR = .43, .90, .080; hole_ = lambda p: (LR - math.hypot(abs(p[1]) - LY, p[2] - LZ)) * 4 if p[0] > 14.5 else -1      # the round openings of the headlights
chin = lambda p, k=0.: min(se(p[1] / (.84 - k), (p[2] - 1.28) / (.74 - k), 2.3), (1.28 - p[2]) * 4)
cap_ = lambda p: min((.78 - .12 * max(0, p[2] - 2.7) / .4 - abs(p[1])) * 4, (3.16 - p[2]) * 4, (p[2] - 2.5) * 4)      # grey panel over the windscreen      # silver shield under it
cab = lambda p, k=0.: min(se(max(0, p[0] - 13.62) / (1.92 - k), max(0, p[2] - .98) / (1.66 - k), 2.1), (p[2] - .98 - k) * 3, (abs(p[1]) - .93) * 4, (p[0] - 13.62 - k) * 3)      # curved side window of the cab
grey = lambda p: min(se(max(0, p[0] - 13.55) / 2.06, (p[2] - 1.06) / (1.70 if p[2] > 1.06 else .58), 2.1), (abs(p[1]) - .90) * 4)
def tri(p, k=0.):      # red lamp at each corner of the shield: a clean wedge in the skin itself
    T = ((.545, .74), (.815, 1.17), (.560, 1.05)); y, z = abs(p[1]), p[2]; return min(((b[0] - a[0]) * (z - a[1]) - (b[1] - a[1]) * (y - a[0])) / math.hypot(b[0] - a[0], b[1] - a[1]) - k for a, b in zip(T, T[1:] + T[:1])) * 4
ZONES = [(hole_, None), (lambda p: tri(p, .022) if p[0] > 14.5 else -1, (.30, .012, .014)), (lambda p: tri(p) if p[0] > 14.5 else -1, (.06, .006, .008)), (lambda p: .33 - p[2], GRY if 0 else RED), (lambda p: ws_(p, .05), (.016, .026, .028)), (ws_, BLK), (lambda p: ws_(p, -.018), (.24, .24, .24)), (cap_, (.115, .111, .107)), (chin, (.155, .152, .150)), (lambda p: cab(p, .03), (.010, .015, .016)), (cab, BLK), (grey, DGR)]
def split(P_, f):      # the parts of a polygon where f > 0 and where not
    v = [f(p) for p in P_]
    if min(v) >= 0: return P_, None
    if max(v) <= 0: return None, P_
    I_, O2 = [], []
    for a, b, p, q in zip(v, v[1:] + v[:1], P_, P_[1:] + P_[:1]):
        (I_ if a >= 0 else O2).append(p)
        if a * b < 0: m = p + (q - p) * (a / (a - b)); I_.append(m); O2.append(m)
    return I_ if len(I_) > 2 else None, O2 if len(O2) > 2 else None
def lay(B, P_, c, sg): B.poly([(sg * p[0], p[1], p[2]) for p in (P_ if sg > 0 else P_[::-1])], [(0, 0)] * len(P_), c)
def decal(B, o, c, sg, off, mir=1):      # flat figure (y, z) laid on the curved skin
    lay(B, [surf(mir * y, z, off) for y, z in (o if mir > 0 else o[::-1])], c, sg)
def oval(cy, cz, a, b, rot, n=22): return [(cy + a * math.cos(t) * math.cos(rot) - b * math.sin(t) * math.sin(rot), cz + a * math.cos(t) * math.sin(rot) + b * math.sin(t) * math.cos(rot)) for t in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
def ring_(sg, B, ra, rb, n, c, uv=None):      # band between two circles; each circle is a function: angle -> (x, y, z)
    for k in range(n):
        h0, h1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; q = [ra(h0), ra(h1), rb(h1), rb(h0)]; u = [uv(0, h0), uv(0, h1), uv(1, h1), uv(1, h0)] if uv else [(0, 0)] * 4; o = 1 if sg > 0 else -1; B.poly([(sg * v[0], v[1], v[2]) for v in q][::o], u[::o], c)
def disc(B, sg, x, y, z, r_, c, n=16): B.poly([(sg * x, y + r_ * math.cos(t) * sg, z + r_ * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n + 1)[:-1]], [(0, 0)] * n, c)
def headlight(sg, m):      # a real lamp: steel rim on the skin, mirror bowl with flutes, bulb in its holder, ring of small day lights, domed glass
    y0, n = m * LY, 64; x0 = surf(y0, LZ)[0] - .003; gy_, gz_ = (surf(y0 + .07, LZ)[0] - surf(y0 - .07, LZ)[0]) / .14, (surf(y0, LZ + .07)[0] - surf(y0, LZ - .07)[0]) / .14; G_ = [(B, len(B.v)) for B in (TC, TH, TN)]; C = lambda r_, f: (lambda h: (f(h) if callable(f) else f, y0 + r_ * math.cos(h), LZ + r_ * math.sin(h)))
    S_ = (.36, .36, .355)
    flat_ = lambda r_, f: (lambda h: (surf(y0 + r_ * math.cos(h), LZ + r_ * math.sin(h))[0] + f - gy_ * r_ * math.cos(h) - gz_ * r_ * math.sin(h), y0 + r_ * math.cos(h), LZ + r_ * math.sin(h)))
    for a, b in zip(R_ := [flat_(.097, .0), flat_(.096, .007), flat_(.092, .012), flat_(.084, .013), flat_(.078, .010), C(.075, x0 + .004), C(.0735, x0 - .012)], R_[1:]): ring_(sg, TC, a, b, n, S_)
    ring_(sg, TC, C(.0735, x0 - .012), C(.0625, x0 - .014), n, (.02, .02, .021)); P8 = [(.0625, .014), (.0625, .020), (.058, .034), (.050, .050), (.040, .063), (.028, .073), (.017, .078)]
    for (ra, da), (rb, db) in zip(P8, P8[1:]):      # the bowl: 32 flutes catch the light
        f = lambda r_, d: (lambda h: (x0 - d - .0016 * (1 + math.cos(32 * h)) * (r_ / .0625), y0 + r_ * math.cos(h), LZ + r_ * math.sin(h))); ring_(sg, TC, f(ra, da), f(rb, db), 128, (.5, .5, .5))
    disc(TC, sg, x0 - .078, y0, LZ, .0175, (.03, .03, .03)); tube(TC, [(sg * (x0 - .080), y0, LZ), (sg * (x0 - .060), y0, LZ)], .010, 16, (.40, .40, .39))
    B7 = [(.0085, .060), (.0115, .054), (.0125, .046), (.0115, .038), (.0080, .032), (.0028, .0295)]      # the bulb
    for (ra, da), (rb, db) in zip(B7, B7[1:]): ring_(sg, TH, C(ra, x0 - da), C(rb, x0 - db), 20, (.5, .5, .5))
    disc(TH, sg, x0 - .0295, y0, LZ, .003, (.5, .5, .5), 8)
    for k in range(20): h = 2 * math.pi * k / 20; disc(TH, sg, x0 - .0115, y0 + .068 * math.cos(h), LZ + .068 * math.sin(h), .0036, (.5, .5, .5), 8)
    D8 = [(.0745, .003), (.066, .0095), (.054, .0155), (.038, .0200), (.020, .0225), (.006, .0232)]; uv = lambda i: (lambda e, h: (.5 + .5 * (D8[i + e][0] / .0745) * math.cos(h), .5 + .5 * (D8[i + e][0] / .0745) * math.sin(h)))
    for i, ((ra, da), (rb, db)) in enumerate(zip(D8, D8[1:])): ring_(sg, TK if 0 else TN, C(ra, x0 + da), C(rb, x0 + db), 48, (.5, .5, .5), uv(i))
    TN.poly([(sg * (x0 + .0232), y0 + .006 * math.cos(t) * sg, LZ + .006 * math.sin(t)) for t in np.linspace(0, 6.2832, 17)[:-1]], [(.5 + .04 * math.cos(t), .5 + .04 * math.sin(t)) for t in np.linspace(0, 6.2832, 17)[:-1]], (.5, .5, .5))
    for B, n0 in G_: B.v[n0:] = [(v[0] + sg * (gy_ * (v[1] - y0) + gz_ * (v[2] - LZ)), v[1], v[2]) for v in B.v[n0:]]      # leans back with the skin
TN = Buf()
def lin_(P_, sg):      # the nose seen from inside the cab: dark lining three centimetres behind the skin
    if P_[0][2] > .5: TI.poly([(sg * (p[0] - .035), p[1] * .97, p[2] - .03 * (p[2] > 2.9)) for p in (P_[::-1] if sg > 0 else P_)], [(0, 0)] * len(P_), (.040, .041, .043))
def drivers_cab(sg):      # what shows faintly behind the tinted windscreen: floor, desk with screens and keys, drive lever, roller blind, seat
    X = lambda P_: [(sg * x, y, z) for x, y, z in P_]; pl = lambda B, P_, c: [B.poly(X(q), [(0, 0)] * len(q), c) for q in (P_, P_[::-1])]; GR2, DK = (.085, .087, .092), (.028, .029, .031); i = int(np.searchsorted(ZR, .62)); fl = [(q[0] - .05, q[1] * .96, .62) for q in GN[i]]; pl(TI, fl, DK); pl(TI, [(13.60, -1.2, .62), (13.60, 1.2, .62), (13.60, 1.2, FLZ), (13.60, -1.2, FLZ)], DK)
    Y = np.linspace(-1.12, 1.12, 25); out, inn = [surf(y, 1.10, -.06) for y in Y], [np.array((15.46 - .42 * (y / 1.12) ** 2, y, 1.02)) for y in Y]
    for a, b, c, d in zip(out, out[1:], inn, inn[1:]): pl(TI, [a, b, d, c], GR2); pl(TI, [c, d, d - (.05, 0, .09), c - (.05, 0, .09)], DK); pl(TI, [c - (.05, 0, .09), d - (.05, 0, .09), d + (.12, 0, -.40), c + (.12, 0, -.40)], GR2)
    for y, w, h, c in ((-.34, .26, .17, (.10, .30, .42)), (.0, .30, .19, (.16, .34, .30)), (.34, .26, .17, (.42, .30, .10))):      # three screens under a hood, leaning back
        o = np.array((15.62, y, 1.05)); u, v, n = np.array((0, 1., 0)), np.array((.35, 0, .94)), np.array((-.94, 0, .35)); q = lambda a, b, e=0.: tuple(o + u * a + v * b + n * e); pl(TI, [q(-w / 2 - .02, 0), q(w / 2 + .02, 0), q(w / 2 + .02, h + .04), q(-w / 2 - .02, h + .04)], DK); pl(TW, [q(-w / 2, .02, .004), q(w / 2, .02, .004), q(w / 2, .02 + h, .004), q(-w / 2, .02 + h, .004)], tuple(.30 * k for k in c)); [pl(TI, [q(-w / 2 - .02, h + .04), q(w / 2 + .02, h + .04), q(w / 2 + .02, h + .03, .10), q(-w / 2 - .02, h + .03, .10)], DK)]
        for k in range(4): pl(TW, [q(-w / 2 + .03, .05 + k * .03, .006), q(-w / 2 + .05 + .04 * ((k * 7) % 4), .05 + k * .03, .006), q(-w / 2 + .05 + .04 * ((k * 7) % 4), .06 + k * .03, .006), q(-w / 2 + .03, .06 + k * .03, .006)], (.9, .9, .85))
    for k in range(16): y = -.60 + k * .08; box(TI, (sg * (15.52 - .42 * (y / 1.12) ** 2), y), .028, .028, 1.022, 1.036, 0, ((.45, .05, .03), (.06, .06, .065), (.42, .34, .05), (.05, .30, .12), (.50, .50, .48))[(k * 3) % 5])
    for y in (-.62, .62): tube(TS, X([(15.25, y, 1.03), (15.22, y, 1.15)]), .011, 10, (.4, .4, .4)); tube(TI, X([(15.22, y, 1.14), (15.215, y, 1.17), (15.21, y, 1.20)]), [.022, .030, .016], 12, DK)
    bl = [[surf(y, z, -.07) for y in np.linspace(-.80, .80, 21)] for z in (2.30, 2.36)]; [pl(TI, [a, b, d, c], (.20, .20, .195)) for a, b, c, d in zip(bl[0], bl[0][1:], bl[1], bl[1][1:])]; tube(TI, X([bl[0][0], *bl[0][1:-1], bl[0][-1]]), .014, 8, (.25, .25, .25))
    n0 = [len(B.v) for B in (TI, TS)]; seat(sg * 14.62, 0, sg, .50)
    for B, n in zip((TI, TS), n0): B.v[n:] = [(v[0], v[1], v[2] + .26) for v in B.v[n:]]
    pl(TI, [surf(y, z, -.10) for y, z in ((-.70, 2.37), (.70, 2.37), (.66, 2.66), (-.66, 2.66))], (.012, .012, .013))      # dark case behind the line number
for sg in (1, -1):
    for i in range(len(ZR) - 1):
        for k in range(NK):
            q = [GN[i][k], GN[i][k + 1], GN[i + 1][k + 1], GN[i + 1][k]]
            for f, c in ZONES:
                a, q = split(q, f); GL_ = c in ((.016, .026, .028), (.010, .015, .016)); a and c and lay(TWG if GL_ else TB, a, c, sg); a and c and not GL_ and lin_(a, sg); a and c == (.30, .012, .014) and lay(TRG, [np.array(v) + (.014, 0, 0) for v in a], (.5, .02, .02), sg)      # red glass over the corner lamps
                if not q: break
            if q: lay(TB, q, RED, sg); lin_(q, sg)
    lay(TB, list(GN[-1]), RED, sg)
    for m in (-1, 1):      # round lamps in the shield, red lamps running up at its sides, the joint of the bumper
        headlight(sg, m)
        for y, z in ((.592, .885), (.605, .955), (.640, 1.010), (.690, 1.055)): a = surf(m * y, z); [disc(B_, sg, a[0] + o, m * y, z, r_, c, 12) for B_, o, r_, c in ((TC, .002, .015, (.5, .5, .5)), (TK, .006, .008, (.5, .02, .02)))]
        jt = [(.66, .72), (.78, .58), (.90, .40), (.98, .20)]; decal(TB, jt + [(y + .012, z + .006) for y, z in jt[::-1]], (.03, .006, .005), sg, .002, m)
    for y0, m_ in ((.12, 1), (-.12, -1)):      # two big wipers: bowed arm with its second rod, blade standing upright on the glass
        W_ = lambda y, z, o: (lambda v: (sg * v[0], v[1], v[2]))(surf(m_ * y, z, o)); arm = [(.12, 1.13, .035), (.16, 1.24, .060), (.27, 1.46, .055), (.40, 1.68, .034)]; tube(TI, [W_(*q) for q in arm], [.016, .012, .011, .008], 8, (.012, .012, .013)); tube(TI, [W_(y + .045, z - .01, o) for y, z, o in arm], .006, 6, (.012, .012, .013)); tube(TI, [W_(.12, 1.13, -.01), W_(.12, 1.13, .05)], .030, 14, (.02, .02, .021))
        bl_ = [(.36 + .03 * k / 12, 1.28 + .84 * k / 12) for k in range(13)]; [tube(TI, [W_(y, z, o) for y, z in bl_], r_, 6, (.008, .008, .009)) for o, r_ in ((.026, .0075), (.016, .0045), (.008, .0030))]
    V, F, w_, hh = letters('T1  LCORNICHE', 1); k = min(.15 / hh, 1.10 / w_)
    for f in F: lay(TW, [surf(V[a][0] * k * 1., 2.46 + V[a][1] * k, -.05) for a in f] if sg > 0 else [surf(-V[a][0] * k, 2.46 + V[a][1] * k, -.05) for a in f][::-1], (3.2, 1.3, .10), sg)
    box(TI, (sg * 14.5, 0), 1.8, 1.5, .10, .30, 0, (.012, .012, .013)); tube(TI, [(sg * 15.9, 0, .28), (sg * 16.22, 0, .28)], .05, 8, GRY)
for bx_ in (-11.1, 0, 11.1):      # wheels and frames
    for dx in (-.9, .9): [lathe_ for lathe_ in [tube(TI, [(bx_ + dx, s * .67, .30), (bx_ + dx, s * .80, .30)], .30, 18, (.05, .048, .045)) for s in (-1, 1)]]
# pantograph up to the wire
P0 = (.75, 0, 3.62); PK = (-.85, 0, 4.95); PH = (.55, 0, 6.42); [tube(TS, [(P0[0], s * .30, P0[2]), (PK[0], s * .10, PK[2])], .030, 7, (.3, .3, .3)) for s in (-1, 1)]; [tube(TS, [(PK[0], s * .10, PK[2]), (PH[0], s * .38, PH[2])], .020, 6, (.3, .3, .3)) for s in (-1, 1)]; [tube(TS, [(PH[0] + e, -.82, 6.36), (PH[0] + e, -.62, 6.47), (PH[0] + e, .62, 6.47), (PH[0] + e, .82, 6.36)], .022, 6, (.2, .2, .2)) for e in (-.14, .14)]; box(TS, (.2, 0), 1.6, .9, 3.52, 3.62, 0, (.2, .2, .2))
# seats, poles, rails with straps, ticket readers, line map
FAB, SHL = (.016, .021, .050), (.40, .40, .395)
def seat(x, y, s, w=.415):      # s = way the sitter looks (+1/-1 along x); shell and cushion follow one bent line, narrower at the top
    box(TI, (x + s * .0, y), .40, w * .98, FLZ, .74, 0, (.060, .063, .070)); L_ = [(-.262, 1.515, .62), (-.262, 1.505, .80), (-.258, 1.475, .93), (-.25, 1.43, 1.), (-.19, 1.02, 1.), (-.165, .86, 1.), (-.14, .805, 1.), (-.09, .785, 1.), (.02, .78, 1.), (.17, .795, 1.), (.215, .79, .97), (.24, .765, .90)]; P2 = np.array([q[:2] for q in L_]); t = np.gradient(P2, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; N2 = np.c_[-t[:, 1], t[:, 0]]      # towards the sitter
    rows = lambda off, k0, k1=None: [[(x + s * (p[0] + n[0] * off), y + e * w / 2 * q[2] * k0, p[1] + n[1] * off) for e in (-1, 1)] for p, n, q in zip(P2, N2, L_)]
    def strip(R_, c, ix=None):
        for a, b in zip(R_, R_[1:]): TI.poly([a[0], a[1], b[1], b[0]], [(0, 0)] * 4, c)
    f0, b0, c0, c1 = rows(0, 1), rows(-.035, 1), rows(.0, .90), rows(.028, .86); strip(f0, SHL); strip(b0, SHL); strip(c1[1:-1], FAB)
    for A_, B2, c, n0 in ((f0, b0, SHL, 0), (c0, c1, FAB, 1)):
        R1, R2_ = (A_, B2) if not n0 else (A_[1:-1], B2[1:-1])
        for k in (0, 1): [TI.poly([a[k], b[k], d[k], e[k]], [(0, 0)] * 4, c) for a, b, d, e in zip(R1, R1[1:], R2_[1:], R2_)]
        for k in (0, -1): TI.poly([R1[k][0], R1[k][1], R2_[k][1], R2_[k][0]], [(0, 0)] * 4, c)
    tube(TS, [(x - s * .285, y - w * .33, 1.47), (x - s * .315, y - w * .33, 1.56), (x - s * .315, y + w * .33, 1.56), (x - s * .285, y + w * .33, 1.47)], .012, 7, (.4, .4, .4))
[drivers_cab(e) for e in (1, -1)]
for s in (-1, 1):
    for y in (.60, 1.02):
        for x, d in ((-1.55, 1), (-.28, -1), (.28, 1), (1.55, -1)): seat(x, s * y, d)
        for m in (-1, 1): seat(m * 9.95, s * y, m); seat(m * 11.35, s * y, -m); seat(m * 11.92, s * y, m) if 0 else None; (s * m > 0) and (seat(m * 4.95, s * y, m), seat(m * 6.35, s * y, -m))
def validator(x, y, s):      # card reader on the pole by the door: yellow case with a bevel, dark screen, green light, reading spot
    k = lambda a, b, d: (x + a, y + s * d, b); YL = (.40, .25, .02); O_ = [(-.050, 1.18), (.050, 1.18), (.058, 1.20), (.058, 1.40), (.050, 1.42), (-.050, 1.42), (-.058, 1.40), (-.058, 1.20)]; lay_ = lambda o, d, c: TI.poly([k(a, b, d) for a, b in (o if s < 0 else o[::-1])], [(0, 0)] * len(o), c); sh = [(a * .88, 1.30 + (b - 1.30) * .93) for a, b in O_]
    lay_(sh, .070, YL); [TI.poly([k(*p, .055), k(*q, .055), k(*q2, .070), k(*p2, .070)], [(0, 0)] * 4, YL) for p, q, p2, q2 in zip(O_, O_[1:] + O_[:1], sh, sh[1:] + sh[:1])]; [TI.poly([k(*p, -.05), k(*q, -.05), k(*q, .055), k(*p, .055)], [(0, 0)] * 4, (.05, .05, .052)) for p, q in zip(O_, O_[1:] + O_[:1])]; lay_(O_, -.05, (.05, .05, .052))
    lay_([(-.038, 1.325), (.038, 1.325), (.038, 1.392), (-.038, 1.392)], .0715, (.010, .012, .014)); lay_([(.032 * math.cos(t), 1.255 + .032 * math.sin(t)) for t in np.linspace(0, 6.283, 21)[:-1]], .0715, (.03, .03, .032)); lay_([(.020 * math.cos(t), 1.255 + .020 * math.sin(t)) for t in np.linspace(0, 6.283, 17)[:-1]], .0725, (.36, .36, .35))
    TW.poly([k(a, b, .0725) for a, b in ([(-.028, 1.345), (.028, 1.345), (.028, 1.372), (-.028, 1.372)] if s < 0 else [(-.028, 1.372), (.028, 1.372), (.028, 1.345), (-.028, 1.345)])], [(0, 0)] * 4, (.05, .9, .25))
pole = lambda x, y, z0=FLZ, z1=2.5: tube(TS, [(x, y, z0), (x, y, z1)], .0185, 10, LIM)
def loop(x):      # the tall hoop to hold on to, in the middle of the doorway
    tube(TS, [(x, 0, FLZ), (x, 0, .98)], .0195, 10, LIM); tube(TS, [(x, .115 * math.sin(t) * (1 - .25 * (math.cos(t) > 0) * math.cos(t)), 1.28 - .33 * np.sign(math.cos(t)) * abs(math.cos(t)) ** .8) for t in np.linspace(math.pi / 2, 2.5 * math.pi, 49)], .0165, 9, LIM)
for m_, s_ in [(a, b) for a in (-1, 1) for b in (-1, 1)]:      # curved poles beside the passages between the cars
    for x_ in (2.52, 8.83): tube(TS, [(m_ * x_, s_ * .70, FLZ), (m_ * x_, s_ * .70, 1.45), *[(m_ * x_, s_ * (.70 + .22 * u * u * (3 - 2 * u)), 1.45 + .75 * u) for u in (.15, .3, .45, .6, .75, .9, 1)], (m_ * x_, s_ * .92, 2.5)], .0185, 10, LIM)
for c_, w_ in DOORS: [box(TI, (c_ + e * (w_ / 2 + .15), s_ * 1.13), .24, .20, FLZ, .68, 0, (.085, .088, .094)) for e in (-1, 1) for s_ in (-1, 1)]
for c, w in DOORS: [pole(c + e * (w / 2 + .12), s * .98) for e in (-1, 1) for s in (-1, 1)]; w > 1 and [loop(c), *[validator(c + e * (w / 2 + .12), .93 * s, -s) for e, s in ((1, 1), (-1, -1))]]
def hoop_(x, y, z, r=.052, q=.0065):      # grab ring
    f = lambda i, j: (x + (r + q * math.cos(j * 1.0472)) * math.sin(i * .2618), y + q * math.sin(j * 1.0472), z + (r + q * math.cos(j * 1.0472)) * math.cos(i * .2618)); [TI.poly([f(i, j), f(i + 1, j), f(i + 1, j + 1), f(i, j + 1)], [(0, 0)] * 4, (.03, .03, .03)) for i in range(24) for j in range(6)]
for s in (-1, 1):
    for a, b, k in MODS:
        a, b = max(a, -NB) + .25, min(b, NB) - .25; tube(TS, [(a, s * .50, 2.5), (a + .04, s * .50, 2.10), (b - .04, s * .50, 2.10), (b, s * .50, 2.5)], .0165, 9, LIM)
        for x in np.arange(a + .5, b - .4, .62): TI.poly([(x - .012, s * .50, 2.10), (x + .012, s * .50, 2.10), (x + .012, s * .50, 1.93), (x - .012, s * .50, 1.93)], [(0, 0)] * 4, (.02, .02, .02)); hoop_(x, s * .50, 1.878)
    for m in (-1, 1):      # standing room with a leaning rail
        if s * m < 0: tube(TS, [(m * 4.5, s * 1.17, .95), (m * 6.85, s * 1.17, .95)], .018, 8, LIM); [box(TI, (m * x, s * 1.20), .9, .05, .86, 1.0, 0, FAB) for x in (5.05, 6.3)]
STOPS = ['LMARCHE', 'PLACE', 'LMEDINA', 'LGARE', 'DERB', 'PHARE', 'LCORNICHE']
def linemap(x0, x1, sd):      # the stops of the line, on the slope between ceiling and windows
    m = lambda u, v, o=.004: (u, sd * (1.03 + .18 * v), 2.4856 - .09 * v - o); q = lambda u0, u1, v0, v1, c, o: TI.poly([m(u0, v0, o), m(u1, v0, o), m(u1, v1, o), m(u0, v1, o)], [(0, 0)] * 4, c); q(x0, x1, .0, 1., (.60, .58, .53), .004); q(x0 + .12, x1 - .12, .66, .74, (.36, .018, .016), .006); n = len(STOPS); TI.poly([m(x1 - .07 + .045 * math.cos(a), .22 + .018 / .2 * math.sin(a) * 1.6, .007) for a in np.linspace(0, 6.283, 17)[:-1]], [(0, 0)] * 16, (.42, .36, .012))
    for i, t in enumerate(STOPS):
        u = x0 + .25 + (x1 - x0 - .5) * i / (n - 1); TI.poly([m(u + .020 * math.cos(a), .70 + .020 / .2 * math.sin(a), .008) for a in np.linspace(0, 6.283, 13)[:-1]], [(0, 0)] * 12, (.01, .01, .01)); V, F, w_, hh = letters(t, 1); k = .030 / hh; [TI.poly([m(u + sd * V[a][0] * k, .32 - V[a][1] * k / .2, .008) for a in f], [(0, 0)] * len(f), (.01, .01, .01)) for f in F]
for sd in (-1, 1): [linemap(a, b, sd) for a, b in ((-1.7, 1.7), (-7.1, -4.25), (4.25, 7.1))]
for a, b, k in MODS:      # ceiling joints
    a, b = max(a, -NB), min(b, NB); [box(TI, (x, 0), .006, 1.66, 2.497, 2.4995, 0, (.14, .14, .14)) for x in np.arange(a + .55, b - .4, 2.0)]
for c in (-7.8, -3.55, 0, 3.55, 7.8):      # the sun of small holes in the ceiling
    for j in range(10): R_, d = .13 + .066 * j, .0095 + .0016 * j; [TI.poly([(c + R_ * math.cos(t) + d * math.cos(h), R_ * math.sin(t) + d * math.sin(h), 2.4965) for h in np.linspace(0, 2 * math.pi, 7)[:-1]], [(0, 0)] * 6, (.17, .17, .175)) for t in np.arange(26) * 2 * math.pi / 26 + (j % 2) * math.pi / 26]
def metres(B):      # picture coordinates in metres, taken from the side a face looks to
    V_ = np.array(B.v, float); uv = np.array(B.uv, float)
    for f in B.f: f = list(f); p = V_[f]; n = np.abs(np.cross(p, np.roll(p, -1, 0)).sum(0)) if len(p) < 3 else np.abs(sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1))); uv[f] = p[:, (1, 2)] if n[0] >= max(n[1], n[2]) else p[:, (0, 2)] if n[1] >= n[2] else p[:, (0, 1)]
    B.uv = uv.tolist(); return B
def shiny(B):      # how much bare metal shows in each colour, kept in the fourth colour channel: grey paint with metal flakes, red a little less, black and green enamel none
    def k(c): hi, lo = max(c[:3]), min(c[:3]); return 0. if hi < .05 else (.55 if c[0] > 3 * c[2] and c[0] > 2 * c[1] else 0.) if hi - lo > .5 * hi else (0. if .5 < hi < .6 and hi - lo > .03 else .85)
    B.c = [(*c[:3], k(c)) for c in B.c]; return metres(B)
def some(B, ok):      # the faces whose colour passes
    O = Buf()
    for f in B.f:
        if ok(tuple(B.c[f[0]][:3])): O.poly([B.v[i] for i in f], [B.uv[i] for i in f], B.c[f[0]][:3])
    return O
metres(TI); near = lambda *cs: (lambda c: any(max(abs(a - b) for a, b in zip(c, q)) < 1e-4 for q in cs)); CLOTH, FLOOR, RUBB = near(FAB), near((.055, .057, .062)), near((.022, .022, .024), (.016, .016, .017), (.03, .03, .03), (.02, .02, .02))
for n, b, m, sm in (('P_TramBody', shiny(TB), 'M_TramMetal', .6), ('P_TramInside', some(TI, lambda c: not (CLOTH(c) or FLOOR(c) or RUBB(c))), 'M_TramPlastic', .6), ('P_TramCloth', some(TI, CLOTH), 'M_TramCloth', .9), ('P_TramFloor', some(TI, FLOOR), 'M_TramFloor', 0), ('P_TramRubber', some(TI, RUBB), 'M_TramRubber', .6), ('P_TramGlass', TG, 'M_ShopGlass', 0), ('P_TramWindow', metres(TWG), 'M_TramWindow', .9), ('P_TramSteel', shiny(TS), 'M_TramMetal', .7), ('P_TramLight', TL, 'M_TramLight', 0), ('P_TramGlow', TW, 'M_GlowVC', 0), ('P_TramChrome', TC, 'M_LampChrome', .7), ('P_TramBulbs', TH, 'M_LampBulb', .7), ('P_TramLens', TN, 'M_LampGlass', .7), ('P_TramRedGlass', TRG, 'M_LampRed', .6), ('P_TramRedLeds', TK, 'M_LampLed', 0)): emit(n, b, m, sm, world=True)
# one door leaf: origin at the foot of its middle, looking towards +y
for nm, w in (('A', .65), ('B', .42)):
    D, G_ = Buf(), Buf(); S = Side((w / 2, 0), (-w / 2, 0)); o_ = sbox(.004, .0, w - .004, DZ1 - FLZ); h_ = sbox(.07, .20, w - .07, DZ1 - FLZ - .10).buffer(-.05).buffer(.05); pane(S, D, o_.difference(h_), .0, DGR); pane(S, D, o_.difference(h_), -.045, LIN); pane(S, D, sbox(.06, .66, w - .06, .78), -.044, LIN); reveal(S, D, list(o_.exterior.coords)[::-1], 0, -.045, GRY); reveal(S, D, list(h_.exterior.coords), 0, -.045, BLK); pane(S, G_, h_, -.02, (.5, .5, .5)); S.box(D, w * .5 - .02, w * .5 + .02, .9, 1.02, 0, .006, (.35, .25, .02)) if 0 else None
    emit(f'P_TramDoor{nm}', shiny(D), 'M_TramMetal', world=True); emit(f'P_TramDoor{nm}Glass', G_, 'M_ShopGlass', world=True)
TRAM_DOORS = []
def tram(x, y, open_=0):      # open_ = side whose doors stand open (+1 = +y)
    for n in ('Body', 'Inside', 'Cloth', 'Floor', 'Rubber', 'Glass', 'Window', 'Steel', 'Light', 'Glow', 'Chrome', 'Bulbs', 'Lens', 'RedGlass', 'RedLeds'): put('P_Tram' + n, x, y, 0)
    for s in (-1, 1):
        for c, w in DOORS:
            for e in (-1, 1): k = 'A' if w > 1 else 'B'; o = s == open_; q = (x + c + e * (w / 4 + (w / 2 + .01) * o), y + s * (HW + .002 + .075 * o)); [put(f'P_TramDoor{k}{g_}', *q, FLZ, 0 if s > 0 else 180) for g_ in ('', 'Glass')]; TRAM_DOORS.append([*q, s, e])
    for c in (-11, -5.6, 0, 5.6, 11): lamp(x + c, y, 2.3, 1500, 4.5, (1, .95, .87))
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
def screen(S, a, b, z0, z1):      # cut metal screen like the one in mimi's photo of the stop
    gs = np.random.default_rng(7); nx, nz_ = 16, 26; dx, dz = (b - a) / nx, (z1 - z0) / nz_; C_ = (.055, .050, .046)
    for i in range(nx + 1): S.box(SV, a + i * dx - .008, a + i * dx + .008, z0, z1, -.012, .012, C_)
    for j in range(nz_ + 1): S.box(SV, a, b, z0 + j * dz - .007, z0 + j * dz + .007, -.012, .012, C_)
    for i in range(nx):
        for j in range(nz_): gs.random() < .46 and S.box(SV, a + i * dx, a + (i + 1) * dx, z0 + j * dz, z0 + (j + 1) * dz, -.010, .010, C_)
LT = Buf()
for x in (-150., -130., -110., -90.): box(SV, (x, 15.05), .15, .15, PZ, 3.3, 0, (.045, .043, .042)); box(LT, (x, 15.05), .13, .13, 3.3, 4.9, 0, (1, 0, .5)); box(SV, (x, 15.05), .16, .16, 4.9, 5.0, 0, (.045, .043, .042)); box(SV, (x, 15.05), .30, .30, PZ, PZ + .03, 0, (.045, .043, .042))      # lamp columns
ext('ExtStopColumns', LT, 'M_TramLight')
for xa, xb in ((-138., -124.), (-112., -102.)):      # railing at the back of the platform
    R2 = Side((xb, 15.2), (xa, 15.2)); gs = np.random.default_rng(3); [R2.box(SV, x - .03, x + .03, PZ, PZ + 1.05, -.03, .03, (.045, .043, .042)) for x in np.arange(0, R2.l + .1, 2.0)]; [R2.box(SV, 0, R2.l, z, z + .05, -.025, .025, (.045, .043, .042)) for z in (PZ + .12, PZ + 1.0)]; [R2.box(SV, x - .012, x + .012, PZ + .15, PZ + 1.0, -.012, .012, (.045, .043, .042)) for x in np.arange(.12, R2.l, .125) if x % 2 > .05]; [R2.box(SV, x, x + .125, z, z + .02, -.01, .01, (.045, .043, .042)) for x in np.arange(.12, R2.l - .2, .125) for z in (PZ + .15 + gs.random(2) * .8)]
for xc in (-97., -143.):
    S = Side((xc + 3.2, 14.75), (xc - 3.2, 14.75)); ST_ = (.05, .052, .055)
    for x in (.1, 2.2, 4.2, 6.3): S.box(SV, x - .04, x + .04, PZ, 2.75, -.04, .04, ST_)
    for a, b in ((.14, 2.16), (2.24, 4.16), (4.24, 6.26)):
        S.quad(SG, a, b, PZ + .25, 2.45, 0, (.5, .5, .5)) if a > 4 or a < 1 else screen(S, a, b, PZ + .25, 2.45); S.box(SV, a, b, 2.45, 2.50, -.02, .02, ST_); S.box(SV, a, b, PZ + .21, PZ + .25, -.02, .02, ST_)
    box(SV, (xc, 14.05), 6.9, 2.0, 2.75, 2.87, 0, (.050, .046, .043)); box(SV, (xc, 14.05), 6.7, 1.8, 2.735, 2.75, 0, (.42, .41, .38))
    N = Side((xc - 1.1, 13.3), (xc + 1.1, 13.3)); N.box(SV, .0, 2.2, 2.40, 2.70, -.03, .03, (.050, .046, .043)); [N.box(SV, x, x + .03, 2.70, 2.74, -.015, .015, ST_) for x in (.3, 1.87)]; write(SW, N, 'LMARCHE', 1.1, 2.55, .17, .002, (.60, .58, .53), 1); N2 = Side(N.p(2.2, 0)[:2], N.p(0, 0)[:2]); N2.quad(SV, 0, 2.2, 2.40, 2.70, .03, (.050, .046, .043)); write(SW, N2, 'LMARCHE', 1.1, 2.55, .17, .002, (.60, .58, .53), 1)
    M4 = Side((xc + 7.5, 14.9), (xc + 6.9, 14.9)); M4.box(SV, .22, .38, PZ, 3.3, -.05, .05, ST_); M4.box(SV, -.25, .85, 2.75, 3.2, -.05, .05, (.050, .046, .043)); write(SW, M4, 'LMARCHE', .3, 2.97, .15, .022, (.60, .58, .53), 1, .95); M5 = Side((xc + 6.9, 14.9), (xc + 7.5, 14.9)); M5.quad(SV, -.25, .85, 2.75, 3.2, .05, (.050, .046, .043)); M5.quad(SV, .22, .38, PZ, 3.3, .05, ST_); write(SW, M5, 'LMARCHE', .3, 2.97, .15, .022, (.60, .58, .53), 1, .95)
    S.box(SV, .8, 3.0, PZ + .42, PZ + .47, .12, .52, (.16, .075, .028)); [S.box(SV, x - .03, x + .03, PZ, PZ + .42, .2, .45, ST_) for x in (1.1, 2.7)]
    S.box(SV, 4.5, 5.9, 1.05, 2.15, .03, .07, (.03, .03, .032)); [S.box(SV, 4.7, 5.7, z, z + .018, .07, .074, (.45, .30, .05)) for z in (1.35, 1.6, 1.85)]
exec(open(ROOT + '/blender/tram_gates.py').read())
for n, b, m in (('StopFloor', SP, 'M_Paving'), ('StopEdge', SE, 'M_CineConcrete'), ('StopThings', SV, 'M_VCSatin'), ('StopGlass', SG, 'M_ShopGlass'), ('StopText', SW, 'M_VCMatte')): ext('Ext' + n, b, m)

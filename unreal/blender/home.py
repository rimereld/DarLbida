"""Rue Felix et Max Guedj, the home street by the Parc de l'Hypercentre: Simo's building with the zellige door, the block with the colonnade, the rounded corner building, the street and the park.
/Applications/Blender.app/Contents/MacOS/Blender -b -P blender/home.py
Real: the street with its bend, the side streets, the park and the mapped houses (OpenStreetMap, maps/rue_guedj.json). Typical of the area, measured on mimi's picture references/C4.jpg: the fronts, the door, the park wall, red and white kerbs. Invented: shop names.
Local frame: x = along the street to the east, y = north, towards the park, z up; 0 = joint between Simo's building (x > 0) and the next one, on the building line. Written to kit/places/rue_guedj."""
import json, os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); PLACE = 'rue_guedj'; P = json.load(open(ROOT + '/scripts/places.json'))[PLACE]; OUT = f'{ROOT}/kit/places/{PLACE}'; os.makedirs(OUT, exist_ok=True)
exec(open(f'{ROOT}/blender/place_lib.py').read()); exec(open(f'{ROOT}/blender/place_kit.py').read()); TOP = 40.
g = np.random.default_rng(16); MAP = json.load(open(ROOT + '/maps/rue_guedj.json')); MAPS = MAP['ways']; way = {w['id']: np.array([loc(p) for p in w['pts']]) for w in MAPS}
def ccw(p): p = np.asarray(p, float); p = p[:-1] if np.hypot(*(p[0] - p[-1])) < .01 else p; return p if area(p) > 0 else p[::-1]
def part(f, a, b): s = open(f'{ROOT}/blender/{f}').read(); i = s.index(a); return s[i:s.index(b, i)]
ST, WH, DK, PN, PEEL, W, MET, LB, SH, SIGN, LIT, FLR, DARK, CLO, ZEL, WOOD, PLT, TIL = [Buf() for _ in range(18)]; wc = lambda: (1, 0, float(g.uniform(.8, 1)))
exec(part('market.py', '# ------------------------------------------------ drawing on a wall plane', '# ------------------------------------------------ one bay of the arcades')); exec(part('market.py', '# ------------------------------------------------ shops behind the arcades', '# ------------------------------------------------ the four outer sides')); mshop = shop
NAMES = [("KHODRA D DERB", 2), ("TAPISSERIE ZINA", 4), ("COIFFEUR CHEZ MIMO", 3), ("LMAKTABA", 2), ("PRESSING NQI", 7), ("SNACK BOCADILLO", 1), ("QUINCAILLERIE LKHIR", 5), ("LKHOBZ W LHLIB", 1), ("TELEBOUTIQUE", 3)]
KERB = .15; exec(open(f'{ROOT}/blender/casa_facades.py').read()); rr = random.Random(4)
exec(part('avenue.py', '# ------------------------------------------------ parts of a facade', '# ------------------------------------------------ what the arcades of all blocks share')); exec(part('avenue.py', 'def shell(', '# ------------------------------------------------ the weathered stone block'))
DEP = 0.; FH = 3.5; G1 = 5.3; fz = lambda f: G1 + (f - 1) * FH      # floor levels: fz(1) = first floor
# ------------------------------------------------ things on the fronts
def leafs(p, r, h, n, droop=0.):      # a pot plant: small leaves in a loose ball
    for _ in range(n):
        a, q = g.uniform(0, 6.28), g.random(3); k = r * q[0] ** .5; o = np.array([p[0] + k * math.cos(a), p[1] + k * math.sin(a), p[2] + h * q[1] - droop * q[2]]); d = np.array([math.cos(a) * .7, math.sin(a) * .7, g.uniform(-.4, .9)]); w = np.array([-math.sin(a), math.cos(a), 0]) * g.uniform(.02, .04); l = g.uniform(.08, .20); PLT.poly([o, o + d * l * .5 + w, o + d * l, o + d * l * .5 - w], [(0, 0), (1, 0), (1, 1), (0, 1)], tuple(np.array((.045, .085, .018)) * g.uniform(.6, 1.7)))
def pot(S, s, d, z, k=1.):
    q = S.p(s, z, d); c = (.30, .11, .05) if g.random() < .7 else (.34, .32, .28); lathe(SH, q[:2], [(0, z), (.10 * k, z), (.15 * k, z + .26 * k), (.16 * k, z + .30 * k), (.13 * k, z + .28 * k), (0, z + .27 * k)], 12, c); leafs((q[0], q[1], z + .28 * k), .22 * k, g.uniform(.3, .9) * k, int(150 * k), .12)
def shutters(S, x0, x1, z0, z1, d, c=(.17, .19, .20)):      # a pair of open louvred shutters against the wall
    w = (x1 - x0) / 2
    for a, b in ((x0 - w, x0 - .02), (x1 + .02, x1 + w)):
        S.box(SH, a, b, z0, z1, d, d + .035, c); [S.box(SH, a + .06, b - .06, z, z + .035, d + .035, d + .05, tuple(v * .8 for v in c)) for z in np.arange(z0 + .08, z1 - .08, .065)]
def roller(S, x0, x1, z0, z1, d, drop, c=(.36, .34, .29)):      # roller shutter of slats, drop = share that is down
    n = int((z1 - z0) * drop / .055); [S.box(SH, x0, x1, z1 - .055 * (i + 1), z1 - .055 * i - .008, d, d + .02, tuple(v * (1 - .12 * (i % 2)) for v in c)) for i in range(n)]
def rail2(S, pts, z0, z1, B=None):      # iron balustrade: straight bars, a row of rings under the handrail, scrolls in some fields
    B = B or MET; ln = LineString(pts); L_ = ln.length; at_ = lambda t: ln.interpolate(min(max(t, 0), L_)).coords[0]; W3 = lambda t, z: (lambda p: S.p(p[0], z, p[1]))(at_(t)); ts = sorted({0., L_, *[ln.project(Point(*p)) for p in pts]}); [tube(B, [W3(t, z) for t in ts], r_, 6) for z, r_ in ((z0 + .07, .012), (z1 - .17, .009), (z1, .020))]; n = max(3, int(L_ / .115)); st = L_ / n
    for i in range(n + 1): tube(B, [W3(i * st, z0), W3(i * st, z1)], .0065, 5)
    for i in range(n): c_ = (i + .5) * st; tube(B, [W3(c_ + st * .40 * math.cos(a), z1 - .085 + .06 * math.sin(a)) for a in np.linspace(0, 6.283, 9)], .005, 4)
    for i in range(2, n - 1, 5): c_ = i * st; [tube(B, [W3(c_ + sg * (.02 + .085 * (1 - math.cos(a)) * .5), zc + .09 * math.sin(a) * k) for a in np.linspace(-1.5, 3.6, 9)], .006, 4) for sg in (-1, 1) for zc, k in ((z0 + .30, 1), (z0 + .52, -1))]
def awning(S, a, b, z, out, drop, c, val=.22):      # shop awning with folding arms and a scalloped edge
    n = max(4, int((b - a) / .35)); m = 5; sg_ = lambda i, k: S.p(a + (b - a) * i / n, z - drop * k / m - .05 * math.sin(math.pi * k / m) - .012 * (i % 2) * k / m, .03 + out * k / m)
    for i in range(n):
        for k in range(m): CLO.poly([sg_(i, k + 1), sg_(i + 1, k + 1), sg_(i + 1, k), sg_(i, k)], [(i * .35, k * .3), (i * .35 + .35, k * .3), (i * .35 + .35, k * .3 + .3), (i * .35, k * .3 + .3)], tuple(v * (1 - .10 * (i % 2)) for v in c))
    w = (b - a) / (n * 2)
    for i in range(n * 2): x = a + i * w; CLO.poly([S.p(x + w * (.5 - .5 * math.cos(t)), z - drop - val - .05 * math.sin(t), .03 + out) for t in np.linspace(0, math.pi, 6)] + [S.p(x + w, z - drop, .03 + out), S.p(x, z - drop, .03 + out)], [(0, 0)] * 8, tuple(v * .86 for v in c))
    for x in (a + .1, b - .1): CLO.poly([S.p(x, z - .02, .03), S.p(x, z - drop, .03 + out), S.p(x, z - drop - val * .6, .03 + out), S.p(x, z - drop * .8, .03)], [(0, 0)] * 4, tuple(v * .9 for v in c)); tube(SH, [S.p(x, z - drop - .5, .03), S.p(x, z - drop * .9 - .05, out * .9)], .014, 6, (.20, .20, .19))
    tube(SH, [S.p(a, z - drop, .03 + out), S.p(b, z - drop, .03 + out)], .022, 7, (.32, .31, .29)); S.box(SH, a, b, z - .02, z + .12, 0, .14, (.30, .29, .27))
def grid(S, x0, x1, z0, z1, d, c=(.42, .42, .40)):      # folding security grille: crossed bars
    st = .13; x = x0 - (z1 - z0)
    while x < x1:
        for sg in (1, -1):
            p0, p1 = (x, z0), (x + (z1 - z0), z1); p0, p1 = (p0, p1) if sg > 0 else ((x, z1), (x + (z1 - z0), z0)); q = LineString([p0, p1]).intersection(sbox(x0, z0, x1, z1))
            if q.geom_type == 'LineString' and q.length > .05: u, v = q.coords[0], q.coords[-1]; tube(SH, [S.p(*u, d), S.p(*v, d)], .0055, 4, c)
        x += st
def bow(S, B, s0, s1, D, r, z0, z1, ho, c, dep=.28):      # bay that stands out D with rounded corners of width r, windows in the flat middle
    for a, b in ((s0, s0 + r), (s1, s1 - r)):
        q = [(a + (b - a) * (1 - math.cos(t)), D * math.sin(t)) for t in np.linspace(0, math.pi / 2, 9)]; q = q if b > a else q[::-1]; skirt_(S, B, q, z0, z1, c)
    plane(S, B, s0 + r, s1 - r, z0, z1, D, ho, dep, c)
def bowplan(s0, s1, D, r): q = [(s0 + r * (1 - math.cos(t)), D * math.sin(t)) for t in np.linspace(0, math.pi / 2, 7)]; return q + [(s0 + s1 - a, b) for a, b in q[::-1]]
def edge(S, B, pts, z0, z1, c): skirt_(S, B, pts, z0, z1, c); q = [(pts[0][0], -.05), *pts, (pts[-1][0], -.05)]; cap(S, B, q, z1, True, c); cap(S, B, q, z0, False, c)      # slab following a plan line
# ------------------------------------------------ Simo's building (x 0 to 34): rounded bays, long iron balconies between them
def home(x1, x0):
    S = Side((x1, 0), (x0, 0)); L = S.l; c = (1, 0, .95); N = 5; ZT = fz(N + 1); BAY = [(-.0, 3.0, 'bow'), (3.0, 12.6, 'rec'), (12.6, 19.4, 'bow'), (19.4, 26.3, 'rec'), (26.3, 30.3, 'bow'), (30.3, 34., 'strip')]; D = .85; plan = []
    for a, b, k in BAY: plan += bowplan(a, b, D + .12, .95) if k == 'bow' else [(a + .02, .95), (b - .02, .95)] if k == 'rec' else [(a + .02, .30), (b, .30)]
    edge(S, WH, plan, fz(1) - .14, fz(1) + .04, c); cv = [(1 - .97 * (1 - math.cos(t)), -.14 - .50 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 10)]      # smooth hollow curve under the first floor
    for (s0, d0), (s1, d1) in zip(plan, plan[1:]):
        for (k0, z0), (k1, z1) in zip(cv, cv[1:]): s1 - s0 > -1 and WH.poly([S.p(s0, fz(1) + z1, d0 * k1 * .96), S.p(s1, fz(1) + z1, d1 * k1 * .96), S.p(s1, fz(1) + z0, d1 * k0 * .96), S.p(s0, fz(1) + z0, d0 * k0 * .96)], [(s0, z1), (s1, z1), (s1, z0), (s0, z0)], c)
    for a, b, kd in BAY:
        m = (a + b) / 2
        if kd == 'bow':
            ho = []
            for f in range(1, N + 1):
                z = fz(f) + .95; ws = [(m, 1.15 if b - a > 5 else .62)]
                for q, hw in ws: ho.append(rect(q - hw, q + hw, z, z + 1.75)); window(S, q - hw, q + hw, z, z + 1.75, -D + .24, rr, 0, 4 if hw > 1 else 2); roller(S, q - hw + .02, q + hw - .02, z, z + 1.75, D - .16, float(g.choice((.35, .78, .55, .15, .9)))); S.box(WH, q - hw - .14, q + hw + .14, z - .12, z, D - .1, D + .12, c)
                z = fz(f + 1); pl = bowplan(a, b, D + .10, .95); f < N and edge(S, WH, pl, z - .10, z + .02, c)
            bow(S, WH, a, b, D, .9, fz(1), ZT, ho, c)
        elif kd == 'rec':
            R_ = 1.25; K = Side(S.p(a, 0, -R_)[:2], S.p(b, 0, -R_)[:2]); w = b - a; nd = 2 if w < 8 else 3; ho = []
            for f in range(1, N + 1):
                z = fz(f) + .06
                if f == 4 and a == 19.4: ho += [rect(3.95, 5.45, z, z + 2.35), rect(1.45, 2.85, z + .98, z + 2.35)]; shutters(K, 3.95, 5.45, z + .02, z + 2.33, .01)      # Simo's flat: real rooms behind, see home_rooms.py
                for i in range(nd if not (f == 4 and a == 19.4) else 0):
                    q = w * (i + .5) / nd; ho.append(rect(q - .55, q + .55, z, z + 2.45)); window(K, q - .55, q + .55, z, z + 2.45, .2, rr, 0, 2); k = (i + f) % 3
                    if k < 2: shutters(K, q - .55, q + .55, z + .02, z + 2.43, .01)
                    else: [K.box(SH, q + e - .26, q + e + .26, z + .02, z + 2.43, -.16, -.12, (.19, .20, .20)) for e in (-.28, .28)]; [K.box(SH, q + e - .20, q + e + .20, zz, zz + .035, -.12, -.10, (.14, .15, .15)) for e in (-.28, .28) for zz in np.arange(z + .1, z + 2.35, .07)]
                sl = [(a + .02, .92), (b - .02, .92)] if f > 1 else None
                if sl: edge(S, WH, sl, z - .22, z - .02, c); edge(S, WH, [(s, .60) for s, d in sl], z - .34, z - .22, c)
                S.quad(FLR, a, b, 0, 0, 0) if 0 else FLR.poly([S.p(a, z - .01, .9), S.p(b, z - .01, .9), S.p(b, z - .01, -R_), S.p(a, z - .01, -R_)], [(a, 0), (b, 0), (b, 2), (a, 2)]); rail2(S, [(a + .05, .05), (a + .05, .86), (b - .05, .86), (b - .05, .05)] if 0 else [(a + .05, .86), (b - .05, .86)], z, z + .98)
                if f < N: q = [S.p(a, fz(f + 1) - .2, -R_), S.p(a, fz(f + 1) - .2, 0), S.p(b, fz(f + 1) - .2, 0), S.p(b, fz(f + 1) - .2, -R_)]; WH.poly(q, [(0, 0), (0, 1), (1, 1), (1, 0)], c)
                if f % 2: e = a + w * .52; S.box(SH, e, e + .05, z, z + 1.9, -R_ + .05, .80, (.50, .50, .47))      # screen between two flats
                for i in range(int(g.integers(3, 6))): pot(S, float(g.uniform(a + .4, b - .4)), float(g.uniform(.45, .68)), z, float(g.uniform(.7, 1.3)))
                if g.random() < .5: s_ = float(g.uniform(a + .5, b - 2)); [tube(SH, [S.p(s_, z + 1.25 + .0 * e, .5 + e), S.p(s_ + 1.5, z + 1.25, .5 + e)], .004, 4, (.5, .5, .5)) for e in (0, .12)]; [canvas(S, CLO, s_ + .1 + j * .45, s_ + .48 + j * .45, z + .62, z + 1.25, .5, .01, [(.35, .07, .06), (.08, .14, .30), (.5, .48, .42), (.42, .30, .08)][int(g.integers(4))], 4, 4) for j in range(3)]
            plane(K, WH, 0, w, fz(1), ZT, 0, ho, .22, c)
            for s_, o in ((a, 1), (b, -1)): q = [S.p(s_, fz(1), -R_), S.p(s_, fz(1), 0), S.p(s_, ZT, 0), S.p(s_, ZT, -R_)]; WH.poly(q[::o], [(0, 0), (R_, 0), (R_, 17), (0, 17)][::o], c)
            q = [S.p(a, ZT - .2, -R_), S.p(a, ZT - .2, 0), S.p(b, ZT - .2, 0), S.p(b, ZT - .2, -R_)]; WH.poly(q, [(0, 0), (0, 1), (1, 1), (1, 0)], c); S.quad(WH, a, b, ZT - .35, ZT, 0, c)
        else:
            ho = []
            for f in range(1, N + 1):
                z = fz(f) + .1; ho.append(rect(m - .45, m + .45, z, z + 2.35)); window(S, m - .45, m + .45, z, z + 2.35, .22, rr, .2, 2); shutters(S, m - .45, m + .45, z + .02, z + 2.33, .01); q = [(m - .95, .0), (m - .95, .55), (m + .95, .55), (m + .95, .0)]; f > 1 and (edge(S, WH, [(m - 1.05, .62), (m + 1.05, .62)], z - .16, z, c), edge(S, WH, [(m - .85, .40), (m + .85, .40)], z - .30, z - .16, c)); rail2(S, q, z, z + .95); g.random() < .7 and pot(S, m + .5, .3, z, .9)
            plane(S, WH, a, b, fz(1), ZT, 0, ho, .24, c); S.box(WH, b - .28, b, fz(1), ZT, 0, .14, c)
    S.box(WH, 0, L, ZT - .02, ZT + .18, -.3, 1.15, c); S.box(WH, 0, L, ZT + .18, ZT + 1.1, -.3, .0, c); S.box(WH, 0, L, ZT + 1.1, ZT + 1.2, -.36, .08, c)
    # ground floor: shutters and shops with awnings, the zellige door
    DR = (20.15, 23.35); SHOPS = [(.3, 4.6, 'open'), (4.9, 9.4, 'garage'), (9.7, 14.2, 'open'), (15.2, 19.5, 'shut'), (24.1, 28.0, 'open'), (28.3, 30.9, 'shut'), (31.0, 33.8, 'open')]; op = [sbox(a + .35, .15, b - .35, 3.35) for a, b, k in SHOPS]; T_ = lambda s: S.p(s, 0)
    gw = sbox(0, 0, L, G1).difference(unary_union([*[sbox(a, 0, b, 4.55) for a, b, k in SHOPS], sbox(DR[0], 0, DR[1], 4.6)])); pane(S, ST, gw, 0, c); Z_ = Side(S.p(0, 0, 0)[:2], S.p(L, 0, 0)[:2])
    for (a, b, k), (out, col) in zip(SHOPS, ((1.5, (.30, .20, .12)), (1.3, (.12, .11, .10)), (1.5, (.34, .27, .18)), (.95, (.36, .30, .21)), (2.0, (.40, .31, .20)), (1.7, (.38, .30, .20)), (1.5, (.13, .12, .11)))):
        if k == 'garage':      # way down to the garage: rolled-up gate, steel guides, worn corner guards
            [S.box(ST, *e, -.42, .0, c) for e in ((a - .3, a + .12, .0, 4.9), (b - .12, b + .3, .0, 4.9), (a, b, 3.75, G1))]; S.box(SH, a + .12, b - .12, 3.38, 3.75, -.40, -.08, (.16, .165, .17)); [S.box(SH, a + .12, b - .12, 3.08 + .06 * i, 3.133 + .06 * i, -.26, -.24, (.19, .195, .20)) for i in range(5)]; S.box(SH, a + .12, b - .12, 3.0, 3.08, -.28, -.22, (.10, .10, .11)); [S.box(SH, *e, .15, 3.4, -.30, -.20, (.10, .10, .105)) for e in ((a + .12, a + .18), (b - .18, b - .12))]
            for e in ((a + .10, a + .16), (b - .16, b - .10)): [S.box(SH, e[0], e[1], .15 + i * .16, .31 + i * .16, -.10, .012, (.42, .28, .012) if i % 2 else (.02, .02, .02)) for i in range(7)]
            S.box(SH, a + .9, b - .9, 3.95, 4.50, .0, .06, (.012, .055, .19)); write(SIGN, S, 'LGARAGE DYAL SSOKKAN', (a + b) / 2, 4.225, .19, .066, (.55, .54, .50), 0, 2.3); continue
        U = Buf(); n0 = len(SH.f); S_ = Side(S.p(0, 0)[:2], S.p(L, 0)[:2]); k_ = {'shut': 'shut', 'open': 'open', None: None}[k]; kz = len(S_.p(0, 0)); S2 = type('Z', (Side,), {'p': lambda s, x, z, d=0.: Side.p(s, x, z + .15, d)})(S.p(0, 0)[:2], S.p(L, 0)[:2]); (hanout(S2, a, b) if a == .3 else mshop(S2, a, b, 3.2, 3.2, k != 'shut', k_)); S.box(ST, a, b, 4.5, G1, -.1, .0, c); a == .3 or awning(S, a + .15, b - .15, 3.95 if k != 'shut' else 4.0, out, .95 if out > 1.2 else .55, col)
        if k == 'shut': grid(S, a + .36, b - .36, .18, 2.45, .02)
    a, b = DR; zt = 4.55; fw = .58; H2 = 3.62      # door: band of tiles, blue edges, a step back, carved leaves
    pane(S, TIL, sbox(a, .62, b, zt).difference(sbox(a + fw, 0, b - fw, H2)), .09, c); [S.box(ZEL, *q, 0, .125, (.014, .045, .115)) for q in ((a - .05, a + .04, .15, zt + .05), (b - .04, b + .05, .15, zt + .05), (a - .05, b + .05, zt, zt + .09), (a + fw - .04, a + fw + .03, .15, H2), (b - fw - .03, b - fw + .04, .15, H2), (a + fw - .04, b - fw + .04, H2 - .03, H2 + .04))]; [S.box(ZEL, *q, .15, .62, 0, .115, (.016, .050, .125)) for q in ((a, a + fw), (b - fw, b))]
    i0, i1 = a + fw, b - fw; D_ = -.45; [Side(*e).quad(TIL, 0, .54, .15, H2, 0, c) for e in ((S.p(i0, 0, .09)[:2], S.p(i0, 0, D_)[:2]), (S.p(i1, 0, D_)[:2], S.p(i1, 0, .09)[:2]))]; TIL.poly([S.p(i0, H2, .09), S.p(i0, H2, D_), S.p(i1, H2, D_), S.p(i1, H2, .09)], [(0, 0), (0, .5), (2, .5), (2, 0)], c); S.box(ST, a - .1, b + .1, .0, .17, -.6, .22, c)
    K = Side(S.p(i0, 0, D_)[:2], S.p(i1, 0, D_)[:2]); w = K.l; K.box(WOOD, 0, .10, .17, H2, -.05, .06); K.box(WOOD, w - .10, w, .17, H2, -.05, .06); K.box(WOOD, 0, w, H2 - .12, H2, -.05, .06); K.box(WOOD, .1, w - .1, 2.72, 2.82, -.05, .05); K.quad(DARK, 0, w, .15, H2, -.06)
    for x0, x1 in ((.11, w / 2 - .01), (w / 2 + .01, w - .11)):
        q = (x0 + x1) / 2; hw = (x1 - x0) / 2; K.box(WOOD, x0, x1, .17, 2.72, -.05, .0); [K.box(WOOD, *e, .0, .035) for e in ((x0, x0 + .09, .17, 2.72), (x1 - .09, x1, .17, 2.72), (x0, x1, .17, .34), (x0, x1, 2.58, 2.72), (x0, x1, 1.00, 1.14))]
        ar = [(q + u * (hw - .15), z) for u, z in ((-1, 1.14), (-1, 1.85), (-.96, 2.06), (-.80, 2.24), (-.5, 2.38), (-.18, 2.47), (0, 2.56), (.18, 2.47), (.5, 2.38), (.80, 2.24), (.96, 2.06), (1, 1.85), (1, 1.14))]; band(K, WOOD, ar, .045, 0, .045)
        for cz, r_ in ((1.72, .20), (.67, .17)):      # carved stars
            for rot in (0, math.pi / 4): p_ = [(q + r_ * math.cos(rot + k * math.pi / 2 + math.pi / 4) * 1.1, cz + r_ * math.sin(rot + k * math.pi / 2 + math.pi / 4) * 1.1) for k in range(4)]; pane(K, WOOD, Polygon(p_).exterior.buffer(.013), .022 + .006 * (rot > 0)); tube(WOOD, [K.p(*v, .018) for v in p_ + p_[:1]], .011, 5)
            pane(K, WOOD, Point(q, cz).buffer(.055), .03); tube(WOOD, [K.p(q + (r_ + .06) * math.cos(t), cz + (r_ + .06) * math.sin(t), .012) for t in np.linspace(0, 6.283, 25)], .010, 5)
        for zz in np.arange(1.22, 2.5, .09):      # fine relief in the corners of the arch
            for xx in np.arange(x0 + .12, x1 - .10, .09):
                if Polygon(ar).buffer(-.03).contains(Point(xx, zz)) and math.hypot(xx - q, zz - 1.72) > .30: tube(WOOD, [K.p(xx - .028, zz, .006), K.p(xx, zz + .028, .014), K.p(xx + .028, zz, .006), K.p(xx, zz - .028, .014), K.p(xx - .028, zz, .006)], .005, 4)
        K.box(WOOD, x0, x1, 2.84, H2 - .13, -.05, -.02); [tube(WOOD, [K.p(xx, zz, .0), K.p(xx + sg * .10, zz + .10, .0)], .008, 5) for xx in np.arange(x0 + .1, x1 - .06, .10) for zz in np.arange(2.90, H2 - .26, .10) for sg in (-1, 1)]; [K.box(WOOD, *e, -.03, .03) for e in ((x0, x0 + .07, 2.82, H2 - .12), (x1 - .07, x1, 2.82, H2 - .12))]
        kx = x1 - .17 if x0 < .2 else x0 + .17; tube(MET, [K.p(kx + .05 * math.cos(t), 1.30 + .065 * math.sin(t), .055) for t in np.linspace(0, 6.283, 17)], .010, 6); lathe(MET, K.p(kx, 0, .045)[:2], [(0, 1.345), (.022, 1.345), (.022, 1.385), (0, 1.385)], 8)
        for nx in (x0 + .045, x1 - .045): [tube(MET, [K.p(nx, z_, .034), K.p(nx, z_, .048)], .012, 6) for z_ in np.arange(.3, 2.6, .19)]
    S.box(SH, b + .18, b + .32, 1.45, 1.85, 0, .03, (.35, .34, .31)); [S.box(SH, b + .21, b + .29, z, z + .03, .03, .04, (.06, .06, .06)) for z in (1.52, 1.6, 1.68, 1.76)]; S.box(SH, a - .62, a - .30, .55, 1.05, 0, .05, (.38, .37, .33)); S.box(SH, a - .35, a - .18, 3.9, 4.15, 0, .12, (.36, .35, .32))
    off_ = unary_union([sbox(q - .1, 0, r + .1, 5) for q, r, k in SHOPS] + [sbox(a - .2, 0, b + .2, 5)]); peel(S, 0, L, .2, 4.9, 46, .0, off_); swag(DARK, S.p(.3, 4.72, .03), S.p(a - .3, 4.9, .03), .12, .010, 14); swag(DARK, S.p(b + .2, 4.85, .03), S.p(L - .2, 4.75, .03), .15, .010, 14); tube(DARK, [S.p(b + .55, 0, .03), S.p(b + .55, G1, .03)], .03, 7); ac(S, 31.0, fz(2) + .2, .0); ac(S, 31.0, fz(4) + .2, .0); dish(S, 33.4, fz(1) + 1.2, .5, .42); shell_(x1, x0, ZT + 1.1); return S
def shell_(x1, x0, zt): globals().__setitem__('_sh', shell(x1, x0, zt, WH)); [WH.poly([(x, -16.8 if o > 0 else 0, 0), (x, 0 if o > 0 else -16.8, 0), (x, 0 if o > 0 else -16.8, 5.05), (x, -16.8 if o > 0 else 0, 5.05)], [(0, 0), (16.8, 0), (16.8, 5), (0, 5)], wc()) for x, o in ((x1, 1), (x0, -1))]
# ------------------------------------------------ the second block (x -27 to 0): stone balcony, pilasters, arches, a colonnade with a pergola on top
def colonnade(x1, x0):
    S = Side((x1, 0), (x0, 0)); L = S.l; c = (1, 0, .9); n = 8; w = L / n; Z5 = fz(5); ZT = Z5 + 3.9; ho = []; cols = [w * (i + .5) for i in range(n)]
    for i, m in enumerate(cols):
        for f in range(1, 5):
            z = fz(f) + (.45 if f == 1 else .1); ar = f == 4 and i % 2 == 0 or f == 3 and i % 4 == 1; h = arched(m, .55, z, z + 1.95, 12) if ar else rect(m - .5, m + .5, z, z + (2.0 if f == 1 else 2.35)); ho.append(h); window(S, m - .55, m + .55, z, z + 2.55, .24, rr, .35, 2)
            if not ar: f > 1 and g.random() < .45 and shutters(S, m - .5, m + .5, z + .02, z + 2.33, .01)
            else: band(S, WH, h, .12, 0, .07, c)
            if f > 1 and (i + f) % 5: edge(S, WH, [(m - .98, .66), (m + .98, .66)], z - .15, z + .02, c); [S.box(WH, m + e - .08, m + e + .08, z - .52, z - .15, 0, .42, c) for e in (-.7, .7)]; rail2(S, [(m - .92, .0), (m - .92, .60), (m + .92, .60), (m + .92, .0)], z + .02, z + .98); g.random() < .5 and [pot(S, m + float(e), .34, z + .02, .9) for e in g.uniform(-.6, .6, 2)]
            elif f > 1: S.box(WH, m - .62, m + .62, z - .12, z, 0, .12, c)
    plane(S, WH, 0, L, fz(1), Z5, 0, ho, .26, c)
    for i in range(0, n + 1, 2): a = min(max(i * w - .30, 0), L - .60); S.box(WH, a, a + .60, fz(1) + 1.2, Z5 - .5, 0, .26, c); [S.box(WH, a + .08 + .17 * k, a + .16 + .17 * k, fz(1) + 1.8, Z5 - .9, .26, .30, c) for k in range(3)]; S.box(WH, a - .08, a + .68, Z5 - .55, Z5 - .25, 0, .36, c); S.box(WH, a - .05, a + .65, fz(1) + 1.1, fz(1) + 1.5, 0, .33, c)
    edge(S, WH, [(0, .98), (L, .98)], G1 - .16, G1 + .08, c); edge(S, WH, [(0, .72), (L, .72)], G1 - .32, G1 - .16, c); edge(S, WH, [(0, .42), (L, .42)], G1 - .50, G1 - .32, c)
    def stone_rail(z, d, st=w):
        S.box(WH, 0, L, z + .84, z + .98, d - .24, d + .02, c); S.box(WH, 0, L, z, z + .12, d - .22, d, c); k = int(round(L / st))
        for i in range(k + 1): a = min(max(L * i / k - .16, 0), L - .32); S.box(WH, a, a + .32, z, z + 1.02, d - .26, d + .04, c); i < k and balusters(S, WH, a + .36, min(a + L / k - .04, L), z + .12, d - .11, c, .72, .19)
    stone_rail(G1 + .08, .94); S.box(WH, 0, L, Z5 - .25, Z5 - .05, -.1, .42, c); edge(S, WH, [(0, .85), (L, .85)], Z5 - .05, Z5 + .14, c); nb_ = int(L / .55); [S.box(WH, L * (i + .3) / nb_, L * (i + .7) / nb_, Z5 - .25, Z5 - .05, .42, .74, c) for i in range(nb_)]; stone_rail(Z5 + .14, .78)
    R_ = 1.9; K = Side(S.p(0, 0, -R_)[:2], S.p(L, 0, -R_)[:2]); hh = [rect(m - .7, m + .7, Z5 + .2, Z5 + 2.6) for m in cols]; plane(K, WH, 0, L, Z5, ZT, 0, hh, .2, c); [window(K, m - .7, m + .7, Z5 + .2, Z5 + 2.6, .18, rr, .4, 2) for m in cols]; FLR.poly([S.p(0, Z5 + .1, .8), S.p(L, Z5 + .1, .8), S.p(L, Z5 + .1, -R_), S.p(0, Z5 + .1, -R_)], [(0, 0), (L, 0), (L, 2), (0, 2)])
    for i in range(0, n + 1):      # columns in pairs, beams, slats of the pergola
        for e in (-.26, .26) if 0 < i < n else ((.3,) if i == 0 else (-.3,)): q = S.p(i * w + e, 0, .12)[:2]; box(WH, q, .40, .40, Z5 + .1, Z5 + .34, 0, c); lathe(WH, q, [(.17, Z5 + .34), (.19, Z5 + .40), (.155, Z5 + .48), (.13, Z5 + 2.75), (.16, Z5 + 2.82), (.21, Z5 + 2.95), (.21, Z5 + 3.02)], 14, c)
    S.box(WH, 0, L, Z5 + 3.0, Z5 + 3.34, -.08, .34, c); ns = int(L / .62); [S.box(WH, L * i / ns, L * i / ns + .16, Z5 + 3.34, Z5 + 3.56, -R_ - .1, .95, c) for i in range(ns)]; [S.box(WH, 0, L, Z5 + 3.56, Z5 + 3.64, d, d + .10, c) for d in (-1.2, -.3, .55)]; S.box(WH, 0, L, ZT - .1, ZT + .5, -R_ - .3, -R_ + .05, c)
    SHOPS = [(.2 + i * 3.84, 3.9 + i * 3.84) for i in range(7)]; pane(S, ST, sbox(0, 0, L, G1).difference(unary_union([sbox(a, 0, b, 4.55) for a, b in SHOPS])), 0, c)
    for i, (a, b) in enumerate(SHOPS): S2 = type('Z', (Side,), {'p': lambda s, x, z, d=0.: Side.p(s, x, z + .15, d)})(S.p(0, 0)[:2], S.p(L, 0)[:2]); mshop(S2, a, b, 3.2, 3.2, True, (None, 'open')[i < 3]); S.box(ST, a, b, 4.5, G1, -.1, 0, c); i not in (4, 6) and awning(S, a + .1, b - .1, 3.95, (1.9, 1.7, 1.8, 2.1, 1.6, 1.5, 1.7)[i], .8, ((.045, .045, .045), (.06, .06, .058), (.10, .075, .05), (.085, .06, .04), (.2, .05, .04), (.05, .10, .07), (.3, .24, .16))[i])
    for i in range(5): ac(S, float(cols[int(g.integers(n))]) + .62, fz(int(g.integers(1, 5))) + .5, .0)
    dish(S, cols[1] + 1.2, fz(1) + 1.2, .8, .45); dish(S, cols[5] + 1.1, fz(3) + 1.0, .5, .4); shell_(x1, x0, ZT - .3); return S
# ------------------------------------------------ the rounded corner building (x -55.5 to -33.5): bands of windows round the corner, a drum on top
def corner(x0, x1, yb=-20., R_=5.2):
    a = np.linspace(0, math.pi / 2, 11); arc = [(x1 - R_ + R_ * math.cos(t), -R_ + R_ * math.sin(t)) for t in a]; p = np.array([(x0, yb), (x1, yb), *arc, (x0, 0)]); c = (1, 0, .97); N = 5; ZT = fz(N + 1)
    def ring_(d, z0, z1, B=WH, cc=c, q0=p): q = offset(q0, -d) if d else q0; B.wall(q, z0, z1, cc); B.flat([q], z1, cc); n0 = len(B.f); B.flat([q], z0, cc); B.f[n0:] = [f[::-1] for f in B.f[n0:]]
    ring_(1.25, 4.72, 4.96); ring_(1.05, 4.96, 5.3)
    for i, (u, v) in enumerate(zip(p, np.roll(p, -1, 0))):
        S = Side(u, v); cur = 1 < i < 12
        if i in (0, 1, 13 - 1 + 1): pass
        if cur:
            for f in range(1, N + 1): z = fz(f); S.hole(WH, 0, S.l, z, z + FH, .07 if (i - 2) % 3 else .22, S.l - .07, z + 1.0, z + 2.55, .24, c); window(S, .07 if (i - 2) % 3 else .22, S.l - .07, z + 1.0, z + 2.55, .22, rr, 0, 1); roller(S, .22, S.l - .07, z + 1.0, z + 2.55, -.17, float((.0, .42, .3, 1., .15)[(f + (i - 2) // 3) % 5]), (.44, .42, .36)); S.box(WH, 0, S.l, z + .88, z + 1.0, -.05, .14, c); S.box(WH, 0, S.l, z + 2.55, z + 2.68, -.05, .14, c)
            S.quad(ST, 0, S.l, 0, 4.72, 0, c); S.quad(FB['Glass'], .08, S.l - .08, .9, 3.7, .02, (1, 0, .5)); S.box(SH, 0, S.l, 3.75, 4.35, 0, .08, (.03, .06, .16)); continue
        n = max(1, round(S.l / 3.1)); w = S.l / n
        for f in range(1, N + 1):
            z = fz(f)
            for k in range(n):
                a0, a1 = k * w, (k + 1) * w; dr = k % 3 == 1; S.hole(WH, a0, a1, z, z + FH, a0 + .5, a1 - .5, z + (.08 if dr else 1.0), z + 2.55, .24, c); window(S, a0 + .5, a1 - .5, z + (.08 if dr else 1.0), z + 2.55, .22, rr, .5, 3)
                if dr: edge(S, WH, [(a0 + .1, 1.0), (a1 - .1, 1.0)], z - .14, z + .03, c); S.box(WH, a0 + .1, a1 - .1, z + .03, z + .62, .88, 1.0, c); rail2(S, [(a0 + .15, .94), (a1 - .15, .94)], z + .62, z + 1.05)
                else: S.box(WH, a0 + .4, a1 - .4, z + .9, z + 1.0, 0, .12, c)
        if S.n[1] > .5 or S.n[0] > .5:
            for k in range(n): a0, a1 = k * w + .1, (k + 1) * w - .1; S2 = type('Z', (Side,), {'p': lambda s, x, z, d=0.: Side.p(s, x, z + .15, d)})(u, v); mshop(S2, a0, a1, 2.8, 3.1, S.n[1] > .5, None); S.box(WH, k * w, k * w + .1, 0, 4.72, -.1, 0, c); S.box(WH, (k + 1) * w - .1, (k + 1) * w, 0, 4.72, -.1, 0, c); S.n[1] > .5 and awning(S, a0 + .1, a1 - .1, 3.6, 1.5, .7, ((.30, .03, .025), (.32, .26, .17), (.05, .05, .05))[k % 3])
        else: S.quad(WH, 0, S.l, 0, 4.72, 0, c)
    ring_(.55, ZT - .1, ZT + .12); q = offset(p, .1); WH.wall(q, ZT + .12, ZT + 1.0, c); WH.wall(offset(q, .2)[::-1], ZT + .12, ZT + 1.0, c); ring_(.0, ZT + 1.0, ZT + 1.06); q = offset(p, 2.6)
    for u, v in zip(q, np.roll(q, -1, 0)):
        S = Side(u, v)
        if S.l < .2: continue
        n = max(1, round(S.l / 2.6)); [(S.hole(WH, k * S.l / n, (k + 1) * S.l / n, ZT, ZT + 3.1, k * S.l / n + .25, (k + 1) * S.l / n - .25, ZT + .9, ZT + 2.4, .2, c), window(S, k * S.l / n + .25, (k + 1) * S.l / n - .25, ZT + .9, ZT + 2.4, .18, rr, .4, 2)) for k in range(n)]
    ring_(.45, ZT + 3.1, ZT + 3.3, q0=q); q2 = offset(p, 5.2); ring_(0, ZT + 3.3, ZT + 5.6, q0=q2); roofjunk(q2, ZT + 5.6, rr, 5); [leafs((*(q[i] + (p[i] - q[i]) * .45), ZT + 1.0), .5, .7, 170) for i in range(2, 13, 2)]
exec(open(f'{ROOT}/blender/hanout.py').read()); home(34., 0.); hanout_out(); colonnade(0., -27.); corner(-55.5, -33.5)
exec(open(f'{ROOT}/blender/home_rooms.py').read()); exec(open(f'{ROOT}/blender/home_street.py').read())
for n_, b, m_, s_ in (('White', WH, 'M_HomeWhite', 0), ('Ground', ST, 'M_HomeGround', 0), ('Panel', PN, 'M_AvPanel', 0), ('Peel', PEEL, 'M_AvPeel', 0), ('PeelEdge', W, 'M_HomeGround', 0), ('Metal', MET, 'M_FencePaint', .8), ('Shops', SH, 'M_VCMatte', 0), ('Packs', PKS, 'M_Packs', 0), ('ShopLight', LIT, 'M_CineGlow', 0), ('Floor', FLR, 'M_CineConcrete', 0), ('Cables', DARK, 'M_Cable', 0), ('Cloth', CLO, 'M_MktCloth', .8), ('SignText', SIGN, 'M_VCMatte', 0), ('Tiles', TIL, 'M_HomeZellige', 0), ('Glaze', ZEL, 'M_TramPaint', 0), ('Door', WOOD, 'M_HomeDoor', .7), ('Plants', PLT, 'M_ProduceLeaf', 0), ('LampGlass', LB, 'M_LampLens', 0)): emit(n_, b, m_, s_)
pieces('Hs', ['White', 'Ground', 'Panel', 'Peel', 'PeelEdge', 'Metal', 'Shops', 'ShopLight', 'Floor', 'Cables', 'Cloth', 'Tiles', 'Glaze', 'Door', 'Plants', 'LampGlass'], 17., False); pieces('Town', TOWN, 40., False); pieces('Ext', EXT, 50., False)
finish()

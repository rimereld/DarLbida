"""Marché Central on Boulevard Mohammed V: the tiled gate, the arcades, the court with its stalls.
/Applications/Blender.app/Contents/MacOS/Blender -b -P blender/market.py
Real: the outline, streets, tram and buildings (OpenStreetMap, maps/marche_central.json); gate, arches and stalls measured on mimi's photos references/C5.jpg and C7.jpg. Invented: shop names and the plan of the court.
Local frame: x = along the boulevard front (towards the left as you look at it), y = towards the boulevard, z up, 0 = middle of the gate. Written to kit/places/marche_central."""
import json, os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); PLACE = 'marche_central'; P = json.load(open(ROOT + '/scripts/places.json'))[PLACE]; OUT = f'{ROOT}/kit/places/{PLACE}'; os.makedirs(OUT, exist_ok=True)
exec(open(f'{ROOT}/blender/place_lib.py').read()); exec(open(f'{ROOT}/blender/place_kit.py').read()); TOP = 40.
g = np.random.default_rng(6); MAP = json.load(open(ROOT + '/maps/marche_central.json')); MAPS = MAP['ways']; way = {w['id']: np.array([loc(p) for p in w['pts']]) for w in MAPS}
def ccw(p): p = np.asarray(p, float); p = p[:-1] if np.hypot(*(p[0] - p[-1])) < .01 else p; return p if area(p) > 0 else p[::-1]
W, DADO, PEEL, STONE, SEB, GRN, CARV, TILE, ROOF, DARK, SH, SIGN, CLO, MET, LIT, FLR = [Buf() for _ in range(16)]
wc = lambda: (1, 0, float(g.uniform(.8, 1)))
# ------------------------------------------------ drawing on a wall plane
def pane(S, B, q, d, c=(1, 0, .9)):      # any flat outline (s, z) on the wall
    for q in rings(q):
        if q.geom_type != 'Polygon' or q.area < 1e-4: continue
        R_ = [np.array(q.exterior.coords)[:-1]] + [np.array(h.coords)[:-1] for h in q.interiors]; al = np.concatenate(R_)
        for t in tessellate_polygon([[Vector((*p, 0)) for p in r] for r in R_]):
            p = al[list(t)]; p = p if area(p) > 0 else p[::-1]
            if abs(area(p)) > 1e-7: B.poly([S.p(*a, d) for a in p], p, c)
def reveal(S, B, line, d0, d1, c=(1, 0, .85)):      # the thickness of an opening, outline from the left foot over the top to the right foot
    u = 0
    for a, b in zip(line, line[1:]):
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        if l > 1e-4: B.poly([S.p(*a, d0), S.p(*a, d1), S.p(*b, d1), S.p(*b, d0)], [(0, u), (d0 - d1, u), (d0 - d1, u + l), (0, u + l)], c)
        u += l
def horseshoe(c, j, R_, zc, foot=20, point=.12, n=26):      # jambs j apart from the middle, then a bracket, then the round
    A_ = np.radians(np.linspace(180 + foot, -foot, n)); arc = [(c + R_ * math.cos(a), zc + R_ * math.sin(a) + point * max(0, math.sin(a)) ** 6) for a in A_]; z = arc[0][1]; e = c - arc[0][0]
    cb = [(c - j, 0), (c - j, z - .34), (c - (j + e) / 2 - .02, z - .10), (c - e, z - .06)] if j > e + .02 else [(c - e, 0)]
    return cb + arc + [(2 * c - x, y) for x, y in cb[::-1]]
def band(S, B, line, w, d0, d1, c=(1, 0, .8), under=True):      # moulding of width w outside a line, standing out from d0 to d1
    pl = Polygon(line).buffer(0); o = pl.buffer(w, join_style=2, mitre_limit=2).difference(pl).intersection(sbox(-999, min(p[1] for p in line), 999, 99)); pane(S, B, o, d1, c); q = [np.array(r.exterior.coords) for r in rings(pl.buffer(w, join_style=2, mitre_limit=2).intersection(sbox(-999, min(p[1] for p in line), 999, 99)))]
    for r in q:
        r = r if r[0][0] is None else r; r = r[::-1] if Polygon(r).exterior.is_ccw else r
        for a, b in zip(r, r[1:]): B.poly([S.p(*b, d0), S.p(*b, d1), S.p(*a, d1), S.p(*a, d0)][::-1], [(0, 0), (d1 - d0, 0), (d1 - d0, 1), (0, 1)][::-1], c)
    reveal(S, B, line, d1, d0, c)
def peel(S, s0, s1, z0, z1, n, d, off=None):      # places where the plaster has come off
    n *= 2; lim = sbox(s0, z0 - .2, s1, z1 + .1).difference(off.buffer(.03)) if off is not None else sbox(s0, z0 - .2, s1, z1 + .1)
    for _ in range(n):
        c = (g.uniform(s0, s1), g.uniform(z0, z1)); w = g.uniform(.05, .36) * g.uniform(.4, 1); a = np.linspace(0, 6.28, 17)[:-1]; k = g.uniform(.35, .8); r = 1 + .35 * np.sin(a * 2 + g.uniform(0, 6)) + g.uniform(-.28, .28, 16); q = Polygon([(c[0] + w * q_ * math.cos(h), c[1] + w * k * q_ * math.sin(h)) for q_, h in zip(r, a)]).buffer(0)
        pane(S, PEEL, q.intersection(lim), d + .004, (1, 0, float(g.uniform(.4, 1)))); pane(S, W, q.buffer(.012).difference(q).intersection(lim), d + .007, (1, 0, .75))
def swag(B, a, b, s, r=.012, n=12, col=(1, 0, .5)): a, b = np.array(a, float), np.array(b, float); tube(B, [a + (b - a) * t - np.array([0, 0, 4 * s * t * (1 - t)]) for t in np.linspace(0, 1, n)], r, 5, col)
CB = [(.055, .15, .22), (.10, .22, .30), (.16, .24, .27), (.04, .13, .12)]      # tired blue and green canvas
def canvas(S, B, x0, x1, z0, z1, d, out, c, n=10, m=7):      # hanging cloth, blown out a little, with folds
    ph = g.uniform(0, 6); f = lambda i, k: S.p(x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * k / m, d + out * math.sin(math.pi * k / m) ** .8 * (.7 + .3 * math.sin(ph + i * 1.7)) + .02 * math.sin(i * 2.9 + ph))
    for i in range(n):
        for k in range(m): B.poly([f(i, k), f(i + 1, k), f(i + 1, k + 1), f(i, k + 1)], [(i * .3, k * .3), (i * .3 + .3, k * .3), (i * .3 + .3, k * .3 + .3), (i * .3, k * .3 + .3)], c)
def cloth_in(S, line, z0, d, c):      # canvas filling the top of an arch
    q = Polygon(line).buffer(-.02).intersection(sbox(-999, z0, 999, 99)); x0, zz, x1, z1 = q.bounds; ph = g.uniform(0, 6); H = lambda x, z: d + .16 * math.sin(math.pi * min(1, (z - z0) / (z1 - z0))) * (.8 + .2 * math.sin(x * 2.1 + ph)) + .012 * math.sin(x * 9 + ph)
    for i in range(12):
        for k in range(6):
            a, b, e, f = x0 + (x1 - x0) * i / 12, x0 + (x1 - x0) * (i + 1) / 12, z0 + (z1 - z0) * k / 6, z0 + (z1 - z0) * (k + 1) / 6
            for r in rings(q.intersection(sbox(a, e, b, f))):
                if r.geom_type == 'Polygon' and r.area > 1e-4: r = np.array(shapely.geometry.polygon.orient(r).exterior.coords)[:-1]; CLO.poly([S.p(x, z, H(x, z)) for x, z in r], r, tuple(v * (1 - .25 * (k == 0)) for v in c))
    for i in range(14):      # loose hem
        a, b = x0 + (x1 - x0) * i / 14, x0 + (x1 - x0) * (i + 1) / 14; e = lambda x: z0 - .10 - .06 * abs(math.sin(x * 4 + ph)); CLO.poly([S.p(a, e(a), H(a, z0) + .02), S.p(b, e(b), H(b, z0) + .02), S.p(b, z0, H(b, z0)), S.p(a, z0, H(a, z0))], [(a, 0), (b, 0), (b, .2), (a, .2)], tuple(v * .8 for v in c))
def tilerow(S, s0, s1, z, d, run=.55, rise=.30, th=.19):      # green glazed roof tiles: a row of half-round tiles on a small slope
    S.quad(ROOF, s0, s1, z - .16, z, d + run - .05, (1, 0, .9)); q = [S.p(s0, z - .16, d + run - .05), S.p(s0, z - .16, d), S.p(s1, z - .16, d), S.p(s1, z - .16, d + run - .05)]; ROOF.poly(q, [(0, 0), (1, 0), (1, 1), (0, 1)], (1, 0, .8)); q = [S.p(s0, z - .02, d + run), S.p(s1, z - .02, d + run), S.p(s1, z + rise - .02, d), S.p(s0, z + rise - .02, d)]; TILE.poly(q, [(0, 0), (1, 0), (1, 1), (0, 1)], (1, 0, .1))
    n = max(1, round((s1 - s0) / th)); w = (s1 - s0) / n
    for i in range(n):
        x = s0 + (i + .5) * w; j = g.uniform(-.012, .012, 2); c = float(g.uniform(.1, 1))
        for k in range(2):      # two courses, the upper one lapping over
            t0, t1 = k * .5, k * .5 + .54; A_ = np.linspace(0, math.pi, 7); f = lambda t, a, up: S.p(x + j[0] + w * .47 * math.cos(a) * (1 - .1 * t), z + rise * t + w * .42 * math.sin(a) + up, d + run * (1 - t) + .02)
            for a, b in zip(A_, A_[1:]): TILE.poly([f(t0, a, k * .015), f(t1, a, k * .015), f(t1, b, k * .015), f(t0, b, k * .015)][::-1], [(0, 0), (.5, 0), (.5, .1), (0, .1)], (1, 0, c))
            TILE.poly([f(t0, a, k * .015) for a in A_], [(0, 0)] * 7, (1, 0, c * .5))
# ------------------------------------------------ one bay of the arcades
ZW, ZE = 6.55, 5.95      # top of the parapet, eaves
def bay(S, s0, s1, small=False, dressed=True, z_top=ZW, n_peel=2, tone=None):
    c = tone or wc(); m, w = (s0 + s1) / 2, s1 - s0; j = min(2.0, w / 2 - .46) if not small else .62; R_ = j + .03; zc = 3.02 if not small else 3.42; L_ = horseshoe(m, j, R_, zc) if not small else horseshoe(m, j, R_, 3.45, 18, .16); P_ = Polygon(L_)
    z1 = 5.42 if not small else 4.75; x0, x1 = m - j - .22, m + j + .22; pan = sbox(x0, 2.35, x1, z1); pane(S, W, sbox(s0, 1.62, s1, z_top).difference(pan).difference(P_.buffer(1e-4)), 0, c); pane(S, W, pan.difference(P_), -.09, c)
    for a, b in ((s0, m - j), (m + j, s1)): S.quad(DADO, a, b, 0, 1.62, .015, c); S.quad(DADO, a, b, 0, .22, .04, c); B = DADO; B.poly([S.p(a, 1.62, .015), S.p(b, 1.62, .015), S.p(b, 1.66, 0), S.p(a, 1.66, 0)], [(a, 0), (b, 0), (b, .05), (a, .05)], c)
    for q in ([S.p(x0, 2.35, 0), S.p(x0, 2.35, -.09), S.p(x0, z1, -.09), S.p(x0, z1, 0)], [S.p(x1, 2.35, -.09), S.p(x1, 2.35, 0), S.p(x1, z1, 0), S.p(x1, z1, -.09)], [S.p(x0, z1, -.09), S.p(x1, z1, -.09), S.p(x1, z1, 0), S.p(x0, z1, 0)]): W.poly(q, [(0, 0), (.09, 0), (.09, 3), (0, 3)], c)
    lo = [p for p in L_ if p[1] <= 1.62]; reveal(S, W, L_, -.09, -.62, c); [S.quad(W, *q, 1.62, 2.35, 0, c) for q in ((m - j - .22, m - j), (m + j, m + j + .22)) if 0]
    for x, sg in ((m - j, 1), (m + j, -1)): q = [S.p(x, 0, .015), S.p(x, 0, -.62), S.p(x, 1.62, -.62), S.p(x, 1.62, .015)]; q = [(p[0] + S.t[0] * .006 * sg, p[1] + S.t[1] * .006 * sg, p[2]) for p in q]; DADO.poly(q if sg > 0 else q[::-1], [(0, 0), (.6, 0), (.6, 1.6), (0, 1.6)][::sg], c); q = [S.p(x, 1.62, 0), S.p(x, 1.62, -.09), S.p(x, 2.35, -.09), S.p(x, 2.35, 0)]; W.poly(q if sg > 0 else q[::-1], [(0, 0), (.09, 0), (.09, .7), (0, .7)][::sg], c)
    bk = Side(S.p(s1, 0, -.62)[:2], S.p(s0, 0, -.62)[:2]); pane(bk, W, sbox(0, 0, w, 5.0).difference(shapely.affinity.translate(shapely.affinity.scale(P_, -1, 1, origin=(0, 0)), s1, 0)), 0, c)
    S.quad(W, m - .11, m + .11, 0, 0, 0, c) if 0 else None
    peel(S, s0 + .1, s1 - .1, 2.2, z_top - .2, n_peel, .0, P_.union(pan))
    return L_, m, j
import shapely.affinity
def cornice(S, s0, s1, z_top=ZW):
    S.box(W, s0, s1, 5.62, 5.72, 0, .07, (1, 0, .9)); S.box(W, s0, s1, 5.72, 5.84, 0, .15, (1, 0, .9)); tilerow(S, s0, s1, ZE, 0); S.quad(W, s0, s1, ZE, z_top, .001, (1, 0, .95)); S.box(W, s0, s1, z_top, z_top + .10, -.35, .06, (1, 0, .9)); n = max(2, int((s1 - s0) / 1.6))
    xs = np.linspace(s0, s1, n); [swag(DARK, S.p(a, z_top + .19, .0), S.p(b, z_top + .19, .0), g.uniform(.02, .06), .011, 6) for a, b in zip(xs, xs[1:])]; [S.box(DARK, x - .015, x + .015, z_top + .1, z_top + .2, -.02, .02) for x in xs]
# ------------------------------------------------ shops behind the arcades
PKS = Buf(); G_PK = np.random.default_rng(77)
def pack(q, x, z, w, h, dz=.14, d1=.27, kind=None, seed=None):      # one thing on a shelf: box or packet, tin, jar or bottle, with a printed label (textures/mkt_packs)
    g = np.random.default_rng(seed if seed is not None else int(G_PK.integers(1 << 30)))
    k = kind if kind is not None else (0 if g.random() < .6 else 1 if g.random() < .6 else 2); uv = lambda i, j, a, b: ((j + .03 + .94 * a) / 8, 1 - (i + .97 - .94 * b) / 8); W1 = (1, 1, 1); j = int(g.integers(8))
    if k == 0:
        i = int(g.integers(4)); t = float(g.normal(0, .010)); x1 = x + w; P4 = [q.p(x, z, d1 + t), q.p(x1, z, d1 - t), q.p(x1, z + h, d1 - t), q.p(x, z + h, d1 + t)]; PKS.poly(P4, [uv(i, j, *u) for u in ((0, 0), (1, 0), (1, 1), (0, 1))], W1); E = lambda a, b: uv(7, (i * 3 + j) % 8, a, b)
        PKS.poly([q.p(x, z + h, d1 + t), q.p(x1, z + h, d1 - t), q.p(x1, z + h, d1 - dz), q.p(x, z + h, d1 - dz)], [E(0, 0), E(1, 0), E(1, 1), E(0, 1)], W1); [PKS.poly(p, [E(0, 0), E(1, 0), E(1, 1), E(0, 1)], W1) for p in ([q.p(x, z, d1 - dz), q.p(x, z, d1 + t), q.p(x, z + h, d1 + t), q.p(x, z + h, d1 - dz)], [q.p(x1, z, d1 - t), q.p(x1, z, d1 - dz), q.p(x1, z + h, d1 - dz), q.p(x1, z + h, d1 - t)])]
    else:
        r_ = min(w, .12) / 2; cx, cd = x + w / 2, d1 - r_; n = 12; ph = float(g.uniform(0, 1)); i = 4 + int(g.integers(2)) if k == 1 else 6; C = lambda a, r, zz: q.p(cx + r * math.sin(a), zz, cd + r * math.cos(a)); h = min(h, r_ * 2.6) if k == 1 else h
        PR = [(r_, 0, 0), (r_, h, 1)] if k == 1 else [(r_, 0, .0), (r_, h * .62, 1), (r_ * .36, h * .80, 1), (r_ * .36, h * .90, 1)]
        for (r0, z0, b0), (r1, z1, b1) in zip(PR, PR[1:]):
            for s in range(n): a0, a1 = [2 * math.pi * (s + e) / n for e in (0, 1)]; u0, u1 = ((s / n) + ph) % 1, ((s / n) + ph) % 1 + 1 / n; u0, u1 = (u0 - max(0, u1 - 1), min(1, u1)); PKS.poly([C(a0, r0, z + z0), C(a1, r0, z + z0), C(a1, r1, z + z1), C(a0, r1, z + z1)], [uv(i, j, u0, b0), uv(i, j, u1, b0), uv(i, j, u1, b1), uv(i, j, u0, b1)], W1)
        if k == 1: PKS.poly([C(2 * math.pi * s / n, r_ * .96, z + h) for s in range(n)], [uv(4, j, .5 + .02 * math.cos(s), .02) for s in range(n)], W1)
        else: cj = int(g.integers(8)); [PKS.poly([C(2 * math.pi * s / 8, r_ * .42, z + h * .88), C(2 * math.pi * (s + 1) / 8, r_ * .42, z + h * .88), C(2 * math.pi * (s + 1) / 8, r_ * .42, z + h), C(2 * math.pi * s / 8, r_ * .42, z + h)], [uv(7, cj, .5, .5)] * 4, W1) for s in range(8)]; PKS.poly([C(2 * math.pi * s / 8, r_ * .42, z + h) for s in range(8)], [uv(7, cj, .5, .6)] * 8, W1)
PAL = [(.55, .06, .05), (.62, .42, .06), (.05, .24, .11), (.06, .13, .32), (.66, .60, .48), (.40, .16, .06), (.55, .25, .30), (.10, .30, .33), (.70, .66, .60)]
NAMES = [("KHODRA W LKHIR", 0), ("L7OUT D LBARH", 3), ("FROMAGE W ZITOUN", 1), ("LWARD D CASA", 6), ("QAHWA MARCHE", 5), ("L3TTAR", 4), ("DAR LMESWAK", 2), ("LFAKIA", 5), ("CHEZ BA HMAD", 3), ("LKHOBZ SKHOUN", 1), ("L7EM TRI", 0), ("BATATA W MATICHA", 2)]; nm_ = [0]
def shop(S, s0, s1, dep=3.4, h=3.0, name=True, kind=None):      # S = the shop wall
    c = tuple(np.array((.60, .57, .50)) * g.uniform(.6, 1)); a, b = s0 + .35, s1 - .35; pane(S, SH, sbox(s0, 0, s1, 5.0).difference(sbox(a, 0, b, h)), 0, c); S.box(SH, a, a + .07, 0, h, -.08, .03, (.10, .10, .10)); S.box(SH, b - .07, b, 0, h, -.08, .03, (.10, .10, .10))
    if kind == 'shut' or (kind is None and g.random() < .16):      # roller shutter down
        q = (.16, .20, .20) if g.random() < .5 else (.24, .22, .19); [S.quad(SH, a, b, z, z + .09, -.10 + .02 * (i % 2), tuple(np.array(q) * (1 - .25 * (i % 2)))) for i, z in enumerate(np.arange(0, h, .09))]; return
    L1, L2, BK = Side(S.p(a, 0, 0)[:2], S.p(a, 0, -dep)[:2]), Side(S.p(b, 0, -dep)[:2], S.p(b, 0, 0)[:2]), Side(S.p(a, 0, -dep)[:2], S.p(b, 0, -dep)[:2])
    for q, l in ((L1, dep), (L2, dep), (BK, b - a)): q.quad(SH, 0, l, 0, h, 0, (.42, .39, .33))
    q = [S.p(a, h, 0), S.p(a, h, -dep), S.p(b, h, -dep), S.p(b, h, 0)]; SH.poly(q[::-1], [(0, 0)] * 4, (.5, .48, .44)); FLR.poly([S.p(a, .01, 0), S.p(b, .01, 0), S.p(b, .01, -dep), S.p(a, .01, -dep)], [(a, 0), (b, 0), (b, dep), (a, dep)]); x = (a + b) / 2; [LIT.poly([S.p(x - w_, h - .02, -d_), S.p(x - w_, h - .02, -d_ - .16), S.p(x + w_, h - .02, -d_ - .16), S.p(x + w_, h - .02, -d_)][::-1], [(0, 0)] * 4, (1, .93, .8)) for w_ in (min(.75, (b - a) / 2 - .15),) for d_ in (.75, 2.1)]
    for q, l in ((L1, dep - .5), (L2, dep - .5), (BK, b - a)):      # shelves with packets, tins and jars
        for z in (.35, .85, 1.35, 1.85, 2.35):
            q.box(SH, .05, l - .05, z - .03, z, 0, .3, (.30, .27, .22)); x = .1
            while x < l - .3:
                kd = 0 if g.random() < .55 else 1 if g.random() < .6 else 2; w = g.uniform(.10, .22) if kd == 0 else g.uniform(.075, .11); hh = g.uniform(.16, .34) if kd != 1 else g.uniform(.10, .20); n = int(g.integers(2, 6)); sd = int(g.integers(1 << 30))      # a row of the same product, like a grocer sets them out
                for i in range(n):
                    if x + w > l - .12: break
                    pack(q, x, z, w * .96, hh, kind=kd, seed=sd); x += w
                    if kd == 1 and z < 2.3 and g.random() < .5 and hh < .15: pack(q, x - w, z + min(hh, w * .96 * 1.3), w * .96, hh, kind=1, seed=sd)
                x += g.uniform(.01, .07)
    S.box(SH, a + .3, b - .9, 0, .95, -1.15, -.55, (.34, .30, .24)); S.box(SH, a + .25, b - .85, .95, 1.0, -1.2, -.5, (.55, .53, .48))
    CT = Side(S.p(a + .25, 0, -.5)[:2], S.p(b - .85, 0, -.5)[:2]); [pack(CT, float(x_), 1.0, .13, float(g.uniform(.10, .22)), d1=-.12) for x_ in np.arange(.15, CT.l - .3, .16) if g.random() < .55]      # things on the counter
    if name: t, k = NAMES[nm_[0] % len(NAMES)]; nm_[0] += 1; S.box(SH, a, b, h + .08, h + .72, 0, .06, tuple(np.array(PAL[k]) * .75)); write(SIGN, S, t, x_ := (a + b) / 2, h + .40, .30, .05, (.86, .80, .62) if k not in (4, 1) else (.18, .05, .04), nm_[0] % 2 and 3, (b - a) * .85)
# ------------------------------------------------ the four outer sides; the front has the gate
SW, SE, NE, NW = np.array([63.15, 0.]), np.array([-63.15, 0.]), np.array([-65.1, -57.5]), np.array([50.5, -53.5]); SW2 = np.array([63.15, 0.])
Q0 = np.array([[63.15, 0], [-63.15, 0], [-66.2, -58.5], [52.0, -53.4]])[::-1]; Q0 = Q0 if area(Q0) > 0 else Q0[::-1]; ORDER = [Side(a, b) for a, b in zip(Q0, np.roll(Q0, -1, 0))]; FRONT = min(ORDER, key=lambda s: -s.n[1]); OTHERS = [s for s in ORDER if s is not FRONT]
D1, D2, D3 = 4.0, 9.0, 13.2; ring = lambda d: offset(Q0, d); FOOT = Polygon(Q0); COURT = Polygon(ring(D3)); G0, G1 = FRONT.l / 2 - 6.7, FRONT.l / 2 + 6.7      # gallery, shops, stalls
LAND_ = lambda d0, d1: Polygon(ring(d0)).difference(Polygon(ring(d1))); GATE_X = sbox(-2.6, -14, 2.6, 1)
def side_through(S, d): return Side(S.p(0, 0, -d)[:2], S.p(S.l, 0, -d)[:2])
slab(ROOF, LAND_(.3, D3 - .3).difference(sbox(-6.8, -10, 6.8, 1)), 6.2); slab(W, LAND_(.6, D1), 4.98, down=True, c=(1, 0, .8)); slab(W, LAND_(D2, D3), 4.6, down=True, c=(1, 0, .8)); slab(FLR, LAND_(0, D3), .005)
FS = []      # shop bays kept for tables and people
def run(S, s0, s1, w=4.9, **k):
    n = max(1, round((s1 - s0) / w)); w = (s1 - s0) / n; return [(s0 + i * w, s0 + (i + 1) * w) for i in range(n)]
S = FRONT; I = side_through(S, D1); lf, rt = run(S, 8.2, G0 - 3.6), run(S, G1 + 3.6, S.l - 8.2)
for k, (a, b) in enumerate(lf + rt):
    L_, m, j = bay(S, a, b, n_peel=int(g.integers(1, 4))); u = g.random(); right = k >= len(lf)
    if (right and k - len(lf) < 4) or u < .7: cloth_in(S, L_, 3.12 + (0 if right else g.uniform(0, .5)), -.34, CB[2] if right else CB[g.integers(4)])
    if not (D1 < a < S.l - D1 - 1): continue
    shop(I, a, b, kind='open' if right and k - len(lf) < 5 else None); FS.append((a, b))
for a, b in ((G0 - 3.6, G0 - 1.2), (G1 + 1.2, G1 + 3.6)):      # narrow arch on each side of the gate
    L_, m, j = bay(S, a, b, small=True); cloth_in(S, L_, 3.3, -.34, CB[2]); shop(I, a, b, kind='shut')
for a, b in ((G0 - 1.2, G0), (G1, G1 + 1.2)): S.quad(W, a, b, 1.62, ZW, 0); S.quad(DADO, a, b, 0, 1.62, .015); peel(S, a, b, 1.8, 6, 3, 0); I.quad(SH, a, b, 0, 5, 0, (.5, .48, .43))
cornice(S, 8.2, G0); cornice(S, G1, S.l - 8.2)
for a, b in ((0, 8.2), (S.l - 8.2, S.l)):      # corner blocks, a little higher
    L_, m, j = bay(S, a, b, z_top=7.6); cloth_in(S, L_, 3.4, -.34, CB[1]); S.box(W, a, b, 5.72, 5.84, 0, .12); S.box(W, a - .08, b + .08, 7.6, 7.78, -.4, .14); [S.box(W, x, x + .5, 0, 7.6, 0, .12) for x in (a, b - .5)]; [S.box(DADO, x - .01, x + .51, 0, 1.62, 0, .14) for x in (a, b - .5)]
for S_ in OTHERS:
    I = side_through(S_, D1); B_ = run(S_, 8.2, S_.l - 8.2); mid = len(B_) // 2
    for k, (a, b) in enumerate(B_):
        L_, m, j = bay(S_, a, b, n_peel=int(g.integers(0, 3))); (g.random() < .55) and cloth_in(S_, L_, 3.2, -.34, CB[g.integers(4)])
        if k == mid: DARK_ = 1
        elif D1 < a and b < S_.l - D1: shop(I, a, b)
    cornice(S_, 8.2, S_.l - 8.2)
    for a, b in ((0, 8.2), (S_.l - 8.2, S_.l)): L_, m, j = bay(S_, a, b, z_top=7.6); cloth_in(S_, L_, 3.4, -.34, CB[1]); S_.box(W, a, b, 5.72, 5.84, 0, .12); S_.box(W, a - .08, b + .08, 7.6, 7.78, -.4, .14)
for c_ in Q0: q = c_ + (Q0.mean(0) - c_) / np.hypot(*(Q0.mean(0) - c_)) * 5.6; ROOF.flat([sq_ := np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)], float) * 3.7 + q], 7.5); W.wall(sq_, 6.2, 7.6)
# ------------------------------------------------ the gate
GX, GD_, ZG = FRONT.l / 2, .85, 10.2; S = Side(FRONT.p(G0, 0, GD_)[:2], FRONT.p(G1, 0, GD_)[:2]); GW = S.l; m = GW / 2
arch = horseshoe(m, 2.38, 2.5, 3.25, 22, .16, 40); AP = Polygon(arch); fr0, fr1 = sbox(m - 3.05, 0, m + 3.05, 6.75), sbox(m - 3.85, 0, m + 3.85, 7.45); pan = sbox(m - 4.95, 2.65, m + 4.95, 8.3); up = sbox(-9, 2.65, 99, 99)
pane(S, SEB, pan.difference(fr1), .0); fb = fr1.difference(fr0).intersection(up); pane(S, STONE, fb, .10)
for x0, x1, z0, z1 in ((m - 3.85, m - 3.05, 2.65, 7.45), (m + 3.05, m + 3.85, 2.65, 7.45), (m - 3.85, m + 3.85, 6.75, 7.45)): S.box(STONE, x0, x1, z0, z1, 0, .10)
for q, w_, d_ in ((fr1, .10, .16), (fr0, .09, .15)):      # raised edges of the stone frame
    x0, _, x1, z1 = q.bounds
    for a in ((x0, x0 + w_, 2.65, z1), (x1 - w_, x1, 2.65, z1), (x0, x1, z1 - w_, z1)): S.box(STONE, *a, .05, d_, (1, 0, .8))
ringp = Polygon(horseshoe(m, 3.14, 3.18, 3.25, 22, .22, 40)).difference(AP).intersection(up); pane(S, CARV, fr0.difference(Polygon(horseshoe(m, 3.14, 3.18, 3.25, 22, .22, 40))).intersection(up), .03); pane(S, STONE, ringp.intersection(fr0), .11, (1, 0, .9))
A_ = np.radians(np.linspace(202, -22, 34))      # wedge stones of the arch and a scalloped edge
for a, b in zip(A_, A_[1:]):
    e = (a - b) * .06; f = lambda r, t: (m + r * math.cos(t), 3.25 + r * math.sin(t) + .16 * max(0, math.sin(t)) ** 6); q = [f(2.53, b + e), f(3.02, b + e), f(3.02, a - e), f(2.53, a - e)]; pane(S, STONE, Polygon(q), .135, (1, 0, float(g.uniform(.6, 1)))); t = (a + b) / 2; c = f(3.10, t); t > -.3 and t < math.pi + .3 and pane(S, SEB, Point(c).buffer(.085, 5), .125)
reveal(S, STONE, [p for p in arch if p[1] >= 2.2], .11, -.9, (1, 0, .8)); lw = [p for p in arch if p[1] < 2.6]
base = sbox(0, 0, GW, 2.65).difference(AP); pane(S, W, base.intersection(sbox(0, 1.62, GW, 3)), .0); pane(S, DADO, base.intersection(sbox(0, 0, GW, 1.62)), .02); reveal(S, W, [(m - 2.38, 0), (m - 2.38, 2.3)], .02, -.9); reveal(S, W, [(m + 2.38, 2.3), (m + 2.38, 0)], .02, -.9)
peel(S, .3, m - 2.5, 1.7, 2.6, 4, 0); peel(S, m + 2.5, GW - .3, 1.7, 2.6, 4, 0)
for x0, x1 in ((0, 1.72), (GW - 1.72, GW)):      # tiled pilasters, carved capitals above
    for d in (.30,): S.box(GRN, x0, x1, 2.7, 8.85, 0, d); S.box(W, x0 - .04, x1 + .04, 8.85, 9.0, 0, d + .05); S.box(W, x0, x1, 0, 2.7, 0, d, (1, 0, .9)); S.box(DADO, x0 - .01, x1 + .01, 0, 1.62, 0, d + .012)
    for i in range(3): S.box(W, x0 - .03 * i, x1 + .03 * i, 9.0 + .17 * i, 9.18 + .17 * i, 0, .30 + .10 * i, (1, 0, .9))
    c = (x0 + x1) / 2
    for i in range(3):      # little stalactites
        for k in range(3 - i): x = c + (k - (2 - i) / 2) * .34; S.box(W, x - .12, x + .12, 9.05 + .16 * i, 9.2 + .16 * i, .30, .46 + .06 * i, (1, 0, .7))
    pane(S, CARV, sbox(x0 + .2, 9.02, x1 - .2, 9.45), .31)
S.quad(W, 1.72, GW - 1.72, 8.3, 9.55, .02); S.box(W, 1.72, GW - 1.72, 8.3, 8.42, 0, .10); peel(S, 1.9, GW - 1.9, 8.5, 9.4, 7, .02); S.box(W, -.12, GW + .12, 9.52, 9.68, 0, .48, (1, 0, .85)); S.box(W, -.22, GW + .22, 9.68, 9.86, 0, .60, (1, 0, .9)); S.box(W, -.10, GW + .10, 9.86, ZG, -.4, .42, (1, 0, .95)); W.poly([S.p(0, 2.3, 0)] * 3, [(0, 0)] * 3) if 0 else None
for a, b in ((S.p(GW, 0)[:2], S.p(GW, 0, -11.5)[:2]), (S.p(0, 0, -11.5)[:2], S.p(0, 0)[:2]), (S.p(GW, 0, -11.5)[:2], S.p(0, 0, -11.5)[:2])):      # the block behind it
    T = Side(a, b); T.quad(W, 0, T.l, 0, ZG, 0, (1, 0, .9)) if T.l < 12 else pane(T, W, sbox(0, 0, T.l, ZG).difference(shapely.affinity.translate(AP, 0, 0)), 0); T.box(W, 0, T.l, 9.68, 9.86, 0, .14); T.box(W, .8, T.l - .8, 7.4, 7.5, 0, .06); T.box(W, .8, T.l - .8, 9.0, 9.1, 0, .06); peel(T, .5, T.l - .5, 7, 9.4, 6, 0)
    if T.l < 12: T.quad(DADO, 0, 1.0, 0, 1.62, .012)
q0, q1 = S.p(0, 0)[:2], S.p(GW, 0)[:2]; ROOF.flat([np.array([S.p(0, 0, -.3)[:2], S.p(GW, 0, -.3)[:2], S.p(GW, 0, -11.4)[:2], S.p(0, 0, -11.4)[:2]])[::1]], ZG - .25)
for x, sg in ((m - 2.6, 1), (m + 2.6, -1)):      # passage through to the court
    a, b = S.p(x, 0, -.9)[:2], S.p(x, 0, -14.)[:2]; T = Side(a, b) if sg > 0 else Side(b, a); T.quad(SH, 0, T.l, 0, 5.8, 0, (.46, .43, .37)); T.quad(SH, 0, T.l, 0, 1.4, .01, (.16, .22, .17))
q = [S.p(m - 2.6, 5.8, -.9), S.p(m - 2.6, 5.8, -14), S.p(m + 2.6, 5.8, -14), S.p(m + 2.6, 5.8, -.9)]; SH.poly(q[::-1], [(0, 0)] * 4, (.4, .38, .33)); bk = Side(S.p(m + 2.6, 0, -.9)[:2], S.p(m - 2.6, 0, -.9)[:2]); S.quad(SH, m - 2.6, m + 2.6, 0, 0, 0) if 0 else None
for sg in (-1, 1): x = m + sg * 2.38; T = Side(S.p(x, 0, -.3)[:2], S.p(x + sg * -.02, 0, -1.6)[:2]) if sg < 0 else Side(S.p(x, 0, -1.6)[:2], S.p(x, 0, -.3)[:2]); [T.quad(SH, .05, 1.25, z, z + .09, .05 + .012 * (i % 2), (.10, .11, .11)) for i, z in enumerate(np.arange(.05, 2.4, .09))]
bx = lambda x: S.p(x, 0)      # mast, lantern and clock on the gate
tube(MET, [S.p(GW * .33, ZG, -.8), S.p(GW * .33, ZG + 4.4, -.8)], [.055, .03], 10)
def lantern(S, x, z, d=0., out=1.0):      # iron bracket and a glass lamp
    tube(MET, [S.p(x, z - .25, d), S.p(x, z + .35, d)], .03, 8); tube(MET, [S.p(x, z + .28, d), S.p(x, z + .33, d + out * .6), S.p(x, z + .22, d + out)], .022, 8); tube(MET, [S.p(x, z - .15, d), S.p(x, z + .05, d + out * .35), S.p(x, z + .3, d + out * .6)], .016, 8); q = S.p(x, 0, d + out)[:2]
    lathe(MET, q, [(.02, z + .24), (.05, z + .18), (.17, z + .06), (.19, z + .02), (.17, z + .0)], 14); lathe(LB, q, [(.15, z + .0), (.10, z - .34), (.03, z - .38)], 14); lathe(MET, q, [(.055, z - .37), (.03, z - .45), (0, z - .46)], 10)
LB = Buf(); lantern(S, GW - .86, 5.6, .3, 1.0); lantern(S, .86, 5.6, .3, 1.0); [lantern(FRONT, a, 4.4, 0, .9) for a, b in lf[1::2]]; [lantern(FRONT, a, 4.4, 0, .9) for a, b in rt[2::2]]
CK, CF = Buf(), Buf(); cx = 2.6; tube(MET, [S.p(cx, 8.95, 0), S.p(cx, 8.95, 1.5)], .03, 8); tube(MET, [S.p(cx, 8.5, 0), S.p(cx, 8.95, .8)], .02, 8); o = np.array(S.p(cx, 8.95, 1.55)); ax = np.array([S.t[0], S.t[1], 0]); 
for sg in (1, -1):      # double-faced clock seen from along the pavement
    e1 = np.array([S.n[0], S.n[1], 0]) * sg; f = lambda r, a, d: o + ax * d * sg - e1 * 0 + (e1 * -math.cos(a) * -1 * r + np.array([0, 0, 1]) * math.sin(a) * r) * 1.; H_ = np.linspace(0, 6.2832, 33); s_ = 1
    ring_ = lambda r0, d0, r1, d1, B, c: [B.poly([f(r0, a, d0), f(r0, b, d0), f(r1, b, d1), f(r1, a, d1)][::s_], [(0, 0)] * 4, c) for a, b in zip(H_, H_[1:])]
    ring_(.47, 0, .47, .10, CK, (.03, .03, .03)); ring_(.47, .10, .42, .11, CK, (.03, .03, .03)); ring_(.42, .095, .001, .095, CK, (.80, .78, .70))
    for i in range(12): a = i * math.pi / 6; q = [f(r, a + da, .10) for r, da in ((.32, -.03), (.39, -.03), (.39, .03), (.32, .03))]; CK.poly(q, [(0, 0)] * 4, (.02, .02, .02))
    for a, r, w_ in ((math.radians(200), .22, .02), (math.radians(20), .34, .014)): u_, v_ = f(1, a, 0) - o, f(1, a + math.pi / 2, 0) - o; b0 = o + ax * .105 * sg; CK.poly([b0 - v_ * w_ - u_ * .05, b0 - v_ * w_ * .4 + u_ * r, b0 + v_ * w_ * .4 + u_ * r, b0 + v_ * w_ - u_ * .05], [(0, 0)] * 4, (.02, .02, .02))
write(SIGN, S, 'MARCHE CENTRAL', m, 9.05, .42, .02, (.13, .20, .09), 3)
[lamp(0, y, 4.9, 420, 11, (1, .86, .66)) for y in (-3.5, -9.5)]
exec(open(f'{ROOT}/blender/market_court.py').read()); exec(open(f'{ROOT}/blender/market_street.py').read())
for n_, b, m_, s_ in (('Walls', W, 'M_MktWall', 0), ('Dado', DADO, 'M_MktDado', 0), ('Peel', PEEL, 'M_MktPeel', 0), ('Stone', STONE, 'M_MktStone', 0), ('Sebka', SEB, 'M_MktSebka', 0), ('GreenTiles', GRN, 'M_MktGreen', 0), ('Carved', CARV, 'M_MktCarved', 0), ('RoofTiles', TILE, 'M_GreenGlaze', .9), ('Roof', ROOF, 'M_CineConcrete', 0), ('Dark', DARK, 'M_SignalBlack', 0), ('Shops', SH, 'M_VCMatte', 0), ('Packs', PKS, 'M_Packs', 0), ('Canvas', CLO, 'M_MktCloth', .8), ('Metal', MET, 'M_FencePaint', .8), ('ShopLight', LIT, 'M_CineGlow', 0), ('Floor', FLR, 'M_CineConcrete', 0), ('Clock', CK, 'M_VCMatte', 0), ('LampGlass', LB, 'M_LampLens', .8), ('SignText', SIGN, 'M_VCMatte', 0)): emit(n_, b, m_, s_)
pieces('Mkt', ['Walls', 'Dado', 'Peel', 'Stone', 'Sebka', 'GreenTiles', 'Carved', 'RoofTiles', 'Roof', 'Dark', 'Shops', 'Canvas', 'Metal', 'ShopLight', 'Floor', 'Clock', 'LampGlass'], 22., False); pieces('Town', TOWN, 40., False); pieces('Ext', EXT, 60., False)
finish()

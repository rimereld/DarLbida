"""The arcades of Boulevard Mohammed V: the weathered stone block with the café, the white carved blocks beside it and the street down towards Marché Central.
/Applications/Blender.app/Contents/MacOS/Blender -b -P blender/avenue.py
Real: blocks, streets and the building line (OpenStreetMap, maps/boulevard_mohammed_v.json); facades, bays and heights measured on mimi's photo references/C8.jpg. Invented: the terrace (as in the photo), shop names, what the photo does not show. The tram lines of today lie flush in the road, which keeps the cars of the photo.
Local frame: x = along the arcades (towards the left as you look at them), y = towards the street, z up, 0 = joint between the stone block and the first white block. Written to kit/places/boulevard_mohammed_v."""
import json, os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); PLACE = 'boulevard_mohammed_v'; P = json.load(open(ROOT + '/scripts/places.json'))[PLACE]; OUT = f'{ROOT}/kit/places/{PLACE}'; os.makedirs(OUT, exist_ok=True)
exec(open(f'{ROOT}/blender/place_lib.py').read()); exec(open(f'{ROOT}/blender/place_kit.py').read()); TOP = 40.
g = np.random.default_rng(6); MAP = json.load(open(ROOT + '/maps/boulevard_mohammed_v.json')); MAPS = MAP['ways']; way = {w['id']: np.array([loc(p) for p in w['pts']]) for w in MAPS}
def ccw(p): p = np.asarray(p, float); p = p[:-1] if np.hypot(*(p[0] - p[-1])) < .01 else p; return p if area(p) > 0 else p[::-1]
def part(f, a, b): s = open(f'{ROOT}/blender/{f}').read(); i = s.index(a); return s[i:s.index(b, i)]
ST, WH, DK, PN, PEEL, W, MET, LB, SH, SIGN, LIT, FLR, DARK, CLO, PV = [Buf() for _ in range(15)]; wc = lambda: (1, 0, float(g.uniform(.8, 1)))
exec(part('market.py', '# ------------------------------------------------ drawing on a wall plane', '# ------------------------------------------------ one bay of the arcades')); exec(part('market.py', '# ------------------------------------------------ shops behind the arcades', '# ------------------------------------------------ the four outer sides')); mshop = shop
NAMES = [("PHARMACIE LKHIR", 2), ("LIBRAIRIE D CASA", 3), ("PATISSERIE LHLIWA", 5), ("HANOUT SI DRISS", 0), ("SALON LHLAQA", 7), ("TABAC W JRAYED", 1), ("LKHIYYAT D LBOULEVARD", 4), ("OPTIQUE CHOUF MZYAN", 3), ("SBABET W SSAK", 0), ("TELEPHONE W CHARGEUR", 2), ("ATAY W LOUZ", 1), ("PHOTO ZWINA", 7)]
KERB = .14; exec(open(f'{ROOT}/blender/casa_facades.py').read()); rr = random.Random(4)
# ------------------------------------------------ parts of a facade: s along the wall, z up, d out of it
def rect(x0, x1, z0, z1): return [(x0, z0), (x0, z1), (x1, z1), (x1, z0)]
def arched(c, hw, z0, zs, n=18): return [(c - hw, z0)] + [(c + hw * math.cos(a), zs + hw * math.sin(a)) for a in np.linspace(math.pi, 0, n)] + [(c + hw, z0)]
def plane(S, B, x0, x1, z0, z1, d, holes, dep, c):      # a wall face with openings and their thickness
    pane(S, B, sbox(x0, z0, x1, z1).difference(unary_union([Polygon(h) for h in holes])) if holes else sbox(x0, z0, x1, z1), d, c); [reveal(S, B, h + h[:1], d, d - dep, c) for h in holes]
def returns(S, B, x0, x1, z0, z1, d0, d1, c, top=False):      # the two sides of a part that stands out, and its top or underside
    for x, o in ((x0, 1), (x1, -1)): q = [S.p(x, z0, d0), S.p(x, z0, d1), S.p(x, z1, d1), S.p(x, z1, d0)]; B.poly(q[::o], [(0, z0), (d1 - d0, z0), (d1 - d0, z1), (0, z1)][::o], c)
    for z, o in ((z1, 1), (z0, -1)): q = [S.p(x0, z, d1), S.p(x1, z, d1), S.p(x1, z, d0), S.p(x0, z, d0)]; B.poly(q[::o], [(x0, 0), (x1, 0), (x1, d1 - d0), (x0, d1 - d0)][::o], c)
def cap(S, B, pts, z, up, c):
    q = np.array([S.p(s, 0, d)[:2] for s, d in pts]); q = q if (area(q) > 0) == up else q[::-1]; B.poly([(*a, z) for a in q], q, c)
def skirt_(S, B, pts, z0, z1, c, k0=1., m=None):      # upright (or, with k0 < 1, tapering) wall along a plan line
    m = m if m is not None else (pts[0][0] + pts[-1][0]) / 2; f = lambda p, k: (m + (p[0] - m) * k, p[1] * k); u = 0
    for a, b in zip(pts, pts[1:]): l = math.hypot(b[0] - a[0], b[1] - a[1]); a0, b0 = f(a, k0), f(b, k0); B.poly([S.p(a0[0], z0, a0[1]), S.p(b0[0], z0, b0[1]), S.p(b[0], z1, b[1]), S.p(a[0], z1, a[1])], [(u, z0), (u + l, z0), (u + l, z1), (u, z1)], c); u += l
BALP = [(.045, 0), (.045, .05), (.028, .09), (.05, .22), (.055, .30), (.03, .46), (.026, .56), (.045, .62), (.045, .68)]
def balusters(S, B, x0, x1, z, d, c, h=.68, st=.19):
    n = max(1, int((x1 - x0) / st)); [lathe(B, S.p(x0 + (i + .5) * (x1 - x0) / n, 0, d)[:2], [(r_, z + q * h / .68) for r_, q in BALP], 8, c) for i in range(n)]
def shape(c, hw, p, kind):
    if kind == 'oct': return [(c - hw, 0), (c - hw, p * .55), (c - hw + .38, p), (c + hw - .38, p), (c + hw, p * .55), (c + hw, 0)]
    if kind == 'round': return [(c - hw * math.cos(a), p * math.sin(a) ** .8) for a in np.linspace(0, math.pi, 13)]
    return [(c - hw, 0), (c - hw, p), (c + hw, p), (c + hw, 0)]
def inset(pts, e): c = (pts[0][0] + pts[-1][0]) / 2; hw, p = pts[-1][0] - c, max(q[1] for q in pts); return [(c + (q[0] - c) * (1 - e / hw), max(0, q[1] - e * (q[1] / p))) for q in pts]
def iron(S, pts, z0, z1, B=None, st=.11):      # railing with scrolls along a plan line
    B = B or MET; q = inset(pts, .05); ln = LineString(q); L_ = ln.length; at_ = lambda t: ln.interpolate(t).coords[0]; W3 = lambda t, z: (lambda p: S.p(p[0], z, p[1]))(at_(t)); [tube(B, [S.p(a[0], z, a[1]) for a in q], .014, 5) for z in (z0 + .05, z1 - .14, z1)]; n = max(3, int(L_ / st))
    for i in range(n + 1): tube(B, [W3(i * L_ / n, z0), W3(i * L_ / n, z1)], .007, 4)
    m = max(1, int(L_ / .42))
    for i in range(m): t0 = (i + .5) * L_ / m; r_ = min(.16, L_ / m * .42); tube(B, [W3(min(L_, max(0, t0 + r_ * math.cos(a))), (z0 + z1) / 2 - .04 + r_ * 1.25 * math.sin(a)) for a in np.linspace(0, 6.283, 15)], .009, 4)
def balcony(S, B, c, hw, z, p, kind='oct', rail='solid', h=.92, d0=0., cc=(1, 0, .9), corbel=.55):      # slab, tapering support, parapet; d0 = wall it hangs on
    T = Side(S.p(0, 0, d0)[:2], S.p(1, 0, d0)[:2]); q = shape(c, hw, p, kind); big_ = [(c + (a - c) * 1.05, b * 1.06) for a, b in q]; skirt_(T, B, big_, z - .14, z, cc); cap(T, B, big_, z, True, cc); cap(T, B, big_, z - .14, False, cc); zc = z - .14
    for k0, k1, dz in ((.86, .96, .18), (.62, .84, .5), (.25, .60, .32)): dz *= corbel * .62; qq = [(c + (a - c) * k1, b * k1) for a, b in q]; skirt_(T, B, qq, zc - dz, zc, cc, k0 / k1, c); cap(T, B, qq, zc, True, cc); zc -= dz
    if rail == 'solid':
        skirt_(T, B, q, z, z + h, cc); i_ = inset(q, .10); skirt_(T, B, i_[::-1], z, z + h, cc); skirt_(T, B, big_, z + h, z + h + .08, cc); cap(T, B, big_, z + h + .08, True, cc); cap(T, B, big_, z + h, False, cc)
        for a, b in zip(q, q[1:]):
            a_, b_ = T.p(a[0], 0, a[1])[:2], T.p(b[0], 0, b[1])[:2]; F_ = Side(a_, b_)
            if F_.l > .42: F_.quad(PN, .10, F_.l - .10, z + .14, z + h - .10, .012, (1, 0, .9)); [F_.box(B, x0, x1, z0, z1, 0, .03, cc) for x0, x1, z0, z1 in ((.06, F_.l - .06, z + .10, z + .14), (.06, F_.l - .06, z + h - .10, z + h - .06))]
    elif rail == 'iron': iron(T, q, z, z + h)
    else:
        skirt_(T, B, q, z, z + .10, cc); skirt_(T, B, inset(q, .14)[::-1], z, z + .10, cc); cap(T, B, q, z + .10, True, cc); skirt_(T, B, big_, z + h - .12, z + h, cc); cap(T, B, big_, z + h, True, cc); cap(T, B, big_, z + h - .12, False, cc)
        for a, b in zip(q, q[1:]): a_, b_ = T.p(a[0], 0, a[1])[:2], T.p(b[0], 0, b[1])[:2]; F_ = Side(a_, b_); F_.l > .2 and balusters(F_, B, .04, F_.l - .04, z + .10, -.07, cc, h - .22)
def ac(S, x, z, d):      # air conditioner with its fan
    c = (.48, .46, .42); S.box(SH, x, x + .82, z, z + .56, d, d + .30, c); pane(S, SH, Point(x + .30, z + .28).buffer(.225, 8), d + .304, (.05, .05, .05)); [S.box(SH, x + .08, x + .52, z + .28 + e, z + .29 + e, d + .30, d + .315, c) for e in (-.15, -.1, -.05, 0, .05, .1, .15)]; [S.box(MET, x + e, x + e + .03, z - .05, z, 0, d + .3) for e in (.1, .7)]
def dish(S, x, z, d, r=.45, a=.5, col=(.42, .41, .38)):
    o = np.array(S.p(x, z, d)); ax = np.array([*(S.n * math.cos(a) + S.t * math.sin(a)), .55]); ax /= np.linalg.norm(ax); u = np.cross((0, 0, 1.), ax); u /= np.linalg.norm(u); v = np.cross(ax, u); H_ = np.linspace(0, 6.2832, 21); f = lambda q, h: o + r * q * (math.cos(h) * u + math.sin(h) * v) + ax * r * .32 * q * q
    for q0, q1 in ((0, .35), (.35, .7), (.7, 1)): [B_.poly(k[::s_], [(0, 0)] * 4, col) for B_ in (SH,) for h0, h1 in zip(H_, H_[1:]) for k in [[f(q0, h0), f(q0, h1), f(q1, h1), f(q1, h0)]] for s_ in (1, -1)]
    tube(MET, [f(1, -1.57), o + ax * r * 1.1], .01, 5); tube(MET, [o, S.p(x, z - .2, 0)], .02, 6)
def lanterns(S, s, z, d=0.):      # iron bracket with three brass-topped lamps, as on the boulevard
    IR, BR = (.016, .015, .014), (.20, .13, .04); S.box(SH, s - .07, s + .07, z - .55, z + .25, d, d + .06, IR); tube(SH, [S.p(s, z - .45, d + .05), S.p(s, z - .15, d + .55), S.p(s, z, d + 1.15)], .022, 7, IR); tube(SH, [S.p(s, z + .1, d + .05), S.p(s, z + .06, d + .7), S.p(s, z, d + 1.15)], .022, 7, IR)
    for c, r_ in (((.19, -.06), .13), ((.43, -.04), .11)): tube(SH, [S.p(s, z + c[1] + r_ * math.sin(a), d + c[0] + r_ * math.cos(a)) for a in np.linspace(0, 5.6, 12)], .011, 5, IR)
    for e, o, dz in ((0, 1.15, .22), (-.34, .78, .0), (.34, .78, .0)):
        q = S.p(s + e, 0, d + o)[:2]; e and tube(SH, [S.p(s, z, d + .75), S.p(s + e, z - .02, d + o), S.p(s + e, z + .06 + dz, d + o)], .016, 6, IR); z_ = z + .06 + dz
        lathe(SH, q, [(0, z_ - .04), (.07, z_), (.05, z_ + .03)], 8, IR); lathe(LB, q, [(.085, z_ + .03), (.165, z_ + .42)], 8); [tube(SH, [(q[0] + .087 * math.cos(a), q[1] + .087 * math.sin(a), z_ + .03), (q[0] + .168 * math.cos(a), q[1] + .168 * math.sin(a), z_ + .42)], .009, 4, IR) for a in np.arange(8) * math.pi / 4]; lathe(SH, q, [(.19, z_ + .41), (.20, z_ + .44), (.14, z_ + .54), (.06, z_ + .60), (.05, z_ + .66), (.09, z_ + .70), (.02, z_ + .76), (0, z_ + .80)], 8, BR)
# ------------------------------------------------ what the arcades of all blocks share
DEP = 4.3
def arcade(x1, x0, cols, zl, B, kind, cafe=()):      # x1 west end, x0 east end (x1 > x0); cols = s of the pillars
    S = Side((x1, 0), (x0, 0)); I = Side((x1, -DEP), (x0, -DEP)); c = wc(); FLR.poly([S.p(0, .145, .05), S.p(S.l, .145, .05), S.p(S.l, .145, -DEP), S.p(0, .145, -DEP)][::1], [(0, 0), (S.l, 0), (S.l, DEP), (0, DEP)]); B.poly([S.p(0, 5.0, 0), S.p(0, 5.0, -DEP), S.p(S.l, 5.0, -DEP), S.p(S.l, 5.0, 0)], [(0, 0), (0, DEP), (S.l, DEP), (S.l, 0)], (1, 0, .6))
    S.box(B, 0, S.l, zl, 5.2, -.55, 0, c); T = Side(S.p(S.l, 0, -.55)[:2], S.p(0, 0, -.55)[:2]); T.quad(B, 0, S.l, zl, 5.05, 0, c)
    for s in cols:
        hw = .36 if kind == 'stone' else .24; q = S.p(s, 0, -.30 if kind == 'stone' else -.27)[:2]; a = math.atan2(S.t[1], S.t[0]); w = 2 * hw; box(B, q, w, w * .8 + .03, .14, zl + .02, a, (1, 0, float(g.uniform(.75, 1))))
        if kind == 'stone': box(DK, q, w + .06, w * .8 + .09, .14, .95, a, (1, 0, .4)); box(DK, q, w + .10, w * .8 + .13, .95, 1.02, a, (1, 0, .3))
        else:
            box(B, q, w + .10, w * .8 + .13, zl - .55, zl - .47, a, c); box(B, q, w + .14, w * .8 + .17, zl - .08, zl, a, c); [box(B, q, w + .03, w * .8 + .06, zl - .47, zl - .08, a, c)]; [Side(*e).quad(PN, .05, w - .03, zl - .44, zl - .11, .0) for e in ((S.p(s - hw, 0, .005)[:2], S.p(s + hw, 0, .005)[:2]),)]; red = g.random() < .55; box(SH, q, w + .02, w * .8 + .05, .14, .95, a, (.20, .012, .012) if red else (.30, .28, .24))
    ed = [0.] + [float(s) for s in cols] + [S.l]; ed = [e for i, e in enumerate(ed) if i == 0 or e - ed[i - 1] > 1.2]; ed[-1] = S.l
    for i, (a, b) in enumerate(zip(ed, ed[1:])):
        mshop(I, a, b, 3.2, 3.15, name=i not in cafe, kind='open' if i in cafe else None); x = (a + b) / 2; q = S.p(x, 0, -2.1)[:2]
        if i % 2 == 0: tube(SH, [(*q, 5.0), (*q, 4.45)], .008, 5, (.02, .02, .02)); lathe(SH, q, [(.02, 4.48), (.13, 4.40), (.15, 4.36)], 8, (.02, .02, .02)); lathe(LB, q, [(.14, 4.36), (.09, 4.05), (0, 4.03)], 8)
        if i % 3 == 1: lamp(x1 - x, -2.3, 3.9, 4200, 9, (1, .88, .74))
    return S
def shell(x1, x0, z1, B, yb=-16.8, z0=0.):      # back and end walls with plain windows, flat roof
    c = wc()
    for a, b, lo in (((x0, yb), (x1, yb), 0), ((x1, yb), (x1, 0), 5.0), ((x0, 0), (x0, yb), 5.0)):
        S = Side(a, b); n = max(1, round(S.l / 3.4)); w = S.l / n; end = abs(a[0] - b[0]) < .1; ho = []
        for f in range(1, int((z1 - 5.2) / 3.45) + 1):
            for k in range(n): m = (k + .5) * w; z = 5.2 + (f - 1) * 3.45 + .9; ho.append(rect(m - .55, m + .55, z, z + 1.6)); window(S, m - .55, m + .55, z, z + 1.6, .2, rr, .5)
        plane(S, B, 0, S.l, 5.0, z1, 0, ho, .22, c)
        if not end: S.quad(B, 0, S.l, 0, 5.0, 0, c)
        else: lo_, hi_ = (0, S.l - DEP) if a[1] < b[1] else (DEP, S.l); S.quad(B, lo_, hi_, 0, 5.0, 0, c)
    B.flat([np.array([(x0, yb), (x1, yb), (x1, 0), (x0, 0)])], z1 - .5, (1, 0, .5)); roofjunk(np.array([(x0 + 2, yb + 2), (x1 - 2, yb + 2), (x1 - 2, -3), (x0 + 2, -3)]), z1 - .5, rr, int((x1 - x0) / 4))
    for a, b in (((x1, yb), (x0, yb)), ((x0, yb), (x0, 0)), ((x1, 0), (x1, yb)), ((x0, 0), (x1, 0))): T = Side(a, b); T.quad(B, 0, T.l, z1 - .5, z1, -.25, c); B.poly([T.p(0, z1, -.25), T.p(T.l, z1, -.25), T.p(T.l, z1, 0), T.p(0, z1, 0)][::-1], [(0, 0)] * 4, c)
# ------------------------------------------------ the weathered stone block over the café
def stone_block(x1, x0, off):      # off = s of one pillar
    cols = [off + 3.8 * k for k in range(-20, 21) if .9 < off + 3.8 * k < x1 - x0 - .6]; n = len(cols); S = arcade(x1, x0, [0.45] + cols + ([x1 - x0 - .40] if x1 - x0 - cols[-1] > 2.0 else []), 4.25, ST, 'stone', cafe=tuple(range(n - 4, n + 2))); L, c, Z2, Z3, ZT = S.l, wc(), 10.1, 17.6, 19.6
    S.box(DK, 0, L, 5.25, 5.42, 0, .30, (1, 0, .4)); S.box(DK, 0, L, 5.42, 5.72, 0, .58, (1, 0, .5)); S.box(DK, 0, L, 5.72, 5.92, 0, .72, (1, 0, .35)); ho, ar = [], []
    for i, m in enumerate(cols):
        S.box(DK, m - 1.55, m + 1.55, 5.60, 5.95, 0, .92, (1, 0, .45)); S.box(DK, m - 1.40, m + 1.40, 5.46, 5.60, 0, .74, (1, 0, .4)); octo = (n - 1 - i) % 4 == 3
        if octo: h = [(m - 1.45, 6.75), (m - 1.45, 8.75), (m - .75, 9.55), (m + .75, 9.55), (m + 1.45, 8.75), (m + 1.45, 6.75), (m + .9, 6.1), (m - .9, 6.1)]; ho.append(h); window(S, m - 1.47, m + 1.47, 6.08, 9.57, .62, rr, .9, 3); band(S, ST, h, .16, 0, .07, c) if 0 else None; continue
        h = arched(m, 1.27, 5.95, 8.3); ho.append(h); ar.append(m)
    plane(S, ST, 0, L, 5.9, Z2, 0, ho, .60, c); S.quad(DK, .02, L - .02, 5.0, Z2 + .1, -.98, (1, 0, .1)); S.box(ST, 0, L, 5.15, 5.95, -.5, .02, c)
    for m in ar:      # dark recess, round white frame, roller shutter, small iron rail
        pane(S, DK, Polygon(arched(m, 1.27, 5.95, 8.3)).difference(Polygon(arched(m, .98, 5.95, 8.18))), -.60, (1, 0, .1)); fr = Polygon(arched(m, .98, 5.95, 8.18)).difference(Polygon(arched(m, .86, 5.95, 8.18))); pane(S, WH, fr, -.52, (1, 0, .9)); reveal(S, WH, arched(m, .86, 5.95, 8.18), -.52, -.72, (1, 0, .7)); op = Polygon(arched(m, .87, 5.95, 8.18)); hs = float(g.choice((6.6, 6.0, 7.4, 6.0))); k = (.30, .24, .15) if g.random() < .7 else (.38, .36, .32)
        pane(S, FB['Glass'], op, -.70, (1, 0, .4)); [pane(S, SH, op.intersection(sbox(m - 1, z, m + 1, z + .068)), -.62 - .012 * (q % 2), tuple(v * (1 - .32 * (q % 2)) for v in k)) for q, z in enumerate(np.arange(hs, 9.1, .068))]
        R_ = Side(S.p(m - .86, 0, -.48)[:2], S.p(m + .86, 0, -.48)[:2]); iron(Side(S.p(0, 0, -.48)[:2], S.p(1, 0, -.48)[:2]), [(m - .85, .05), (m + .85, .05)], 5.95, 6.75); g.random() < .55 and ac(S, m + .15 - .8 * (g.random() < .4), 5.99, .05)
    S.box(ST, 0, L, Z2 - .12, Z2, 0, .10, c)
    for i, m in enumerate(cols):      # balconies with turned balusters
        S.box(DK, m - 1.42, m + 1.42, Z2 - .02, Z2 + .20, 0, .62, (1, 0, .4)); S.box(DK, m - 1.30, m + 1.30, Z2 - .22, Z2 - .02, 0, .42, (1, 0, .35)); S.box(ST, m - 1.36, m + 1.36, Z2 + .98, Z2 + 1.14, .28, .58, c); balusters(S, ST, m - 1.26, m + 1.26, Z2 + .20, .43, c, .78, .21); [S.box(ST, x - .09, x + .09, Z2 + .2, Z2 + 1.0, .30, .56, c) for x in (m - 1.30, m + 1.30)]
    lo = [rect(m - 1.30, m + 1.30, Z2 + .2, Z3 - 1.0) for m in cols]; plane(S, ST, 0, L, Z2, Z3, 0, lo, 1.05, c)
    for m in cols:      # deep bays two floors high with a pair of columns
        K = Side(S.p(m - 1.3, 0, -1.05)[:2], S.p(m + 1.3, 0, -1.05)[:2]); hh = [rect(.45, 2.15, Z2 + .25, Z2 + 2.75), rect(.45, 2.15, Z2 + 4.2, Z2 + 6.0)]; plane(K, ST, 0, 2.6, Z2, Z3 - 1, 0, hh, .15, c); [window(K, h[0][0], h[2][0], h[0][1], h[1][1], .14, rr, .8) for h in hh]; K.box(ST, 0, 2.6, Z2 + 3.25, Z2 + 3.5, 0, .9, c); iron(K, [(.05, .9), (2.55, .9)], Z2 + 3.5, Z2 + 4.35)
        for x in (m - .62, m + .62): q = S.p(x, 0, -.18)[:2]; lathe(ST, q, [(.20, Z2 + .2), (.20, Z2 + .34), (.155, Z2 + .42), (.14, Z3 - 1.6), (.16, Z3 - 1.52), (.22, Z3 - 1.25), (.22, Z3 - 1.0)], 14, c)
    S.box(ST, 0, L, Z3 - .3, Z3, 0, .25, c); S.box(DK, -.1, L + .1, Z3, Z3 + .22, 0, .85, (1, 0, .4)); ho = [rect(m - .6, m + .6, Z3 + .6, Z3 + 1.6) for m in cols]; plane(S, ST, 0, L, Z3 + .22, ZT, 0, ho, .3, c); [window(S, m - .6, m + .6, Z3 + .6, Z3 + 1.6, .28, rr, .4) for m in cols]; S.box(ST, -.05, L + .05, ZT - .12, ZT + .06, -.3, .22, c)
    off_ = unary_union([Polygon(h).buffer(.06) for h in [*ho, *lo]] + [Polygon(arched(m, 1.33, 5.9, 8.3)) for m in cols]); peel(S, .2, L - .2, 6.1, Z3, int(L * .8), .0, off_)
    dish(S, cols[-2] + 1.75, Z2 + 1.9, .5); dish(S, cols[1] - 1.7, Z2 + 1.6, .5, .38, -.4)
    for m in cols[::-1][::3]: lanterns(S, m, 4.95, .0)
    for a, b in zip(cols, cols[1:]): swag(DARK, S.p(a + 1.2, 5.86, .76), S.p(b - 1.2, 5.86, .76), .22 + .1 * g.random(), .010, 10); g.random() < .5 and swag(DARK, S.p(a, 9.9, .06), S.p(b, 9.7, .06), .5, .008, 10)
    for m in (cols[0] - 1.7, cols[-1] - 1.9): tube(DARK, [S.p(m, 5.9, .05), S.p(m, 10.0, .05), S.p(m, 17.3, .05)], .022, 6)
    shell(x1, x0, ZT, ST); return S, cols
# ------------------------------------------------ the first white block: narrow window strips with round balconies, eight-sided balconies in the recesses
FH = 3.45; fz = lambda f: 5.2 + f * FH
def white_one(x1, x0, seed=0):
    L = x1 - x0; nm = max(1, round(L / 7.1)); M = L / nm; cols = [M * (k / 2 + .31) for k in range(2 * nm)]; S = arcade(x1, x0, cols, 4.62, WH, 'white'); c = wc(); ZT = fz(5) + 1.1; prof = []
    for k in range(nm):      # the long first balcony, angular under the strips and curved between them
        o = k * M; prof += [(o + .05, .62), (o + .95, .62), (o + 1.25, 1.22), (o + 3.05, 1.22), (o + 3.35, .62)] + [(o + 3.35 + (M - 3.5) * t, .62 + .30 * math.sin(math.pi * t)) for t in np.linspace(.12, 1, 8)]
    prof = [(0, 0), (.0, .62)] + prof[1:-1] + [(L, .62), (L, 0)]; mid = L / 2; z = fz(0); q = prof; big_ = [(a, b + .07 if b else 0) for a, b in q]
    skirt_(S, WH, big_, z - .02, z + .16, c); cap(S, WH, big_, z + .16, True, c); cap(S, WH, big_, z - .02, False, c); q1 = [(a, b * .72) for a, b in q]; skirt_(S, WH, q1, z - .24, z - .02, c); cap(S, WH, q1, z - .24, False, c); skirt_(S, WH, [(a, b * .4) for a, b in q], z - .45, z - .24, c); skirt_(S, WH, q, z + .16, z + .34, c); skirt_(S, WH, [(a, max(0, b - .14)) for a, b in q][::-1], z + .16, z + 1.3, c); skirt_(S, WH, big_, z + 1.24, z + 1.40, c); cap(S, WH, big_, z + 1.40, True, c); cap(S, WH, big_, z + 1.24, False, c)
    for a, b in zip(q, q[1:]):
        F_ = Side(S.p(a[0], 0, a[1])[:2], S.p(b[0], 0, b[1])[:2])
        if F_.l > .5 and a[1] > 0 and b[1] > 0: balusters(F_, WH, .12, F_.l - .12, z + .34, -.07, c, .90, .20); [F_.box(WH, x - .06, x + .06, z + .34, z + 1.24, -.13, 0, c) for x in (.06, F_.l - .06)]
        elif F_.l > .05 and a[1] > 0 and b[1] > 0: F_.quad(WH, 0, F_.l, z + .34, z + 1.24, 0, c)
    for k in range(nm):
        o = k * M; a0, a1 = o + 1.30, o + 2.95; m = (a0 + a1) / 2; r0, r1 = a1 + .0, o + M + 1.30; ho = []; seg0 = (o if k else 0)
        if k == 0: plane(S, WH, 0, a0, z + .16, ZT - 1.2, 0, [], .1, c); S.box(WH, 0, .55, z + .16, ZT, 0, .35, c)
        r1 = min(r1, L); D = .42      # the strip stands out .42
        for f in range(5): zz = fz(f) + (.2 if f == 0 else .30); ho.append(rect(m - .50, m + .50, zz, zz + 2.45)); window(S, m - .5, m + .5, zz, zz + 2.45, -D + .30, rr, .55, 2)
        plane(S, WH, a0, a1, z + .16, ZT, D, ho, .30, c); returns(S, WH, a0, a1, z + .16, ZT, 0, D, c); [S.box(WH, x, x + .09, z + 1.5, ZT, D, D + .05, c) for x in (a0 + .08, a1 - .17)]
        for f in range(1, 5): balcony(S, WH, m, .68, fz(f) + .22, .50, 'round', 'solid' if f % 2 else 'solid', .72, D, c, .62)
        w = r1 - r0; cm = r0 + w * .40; ho = []; dw = .62      # recess: doors with eight-sided balconies on one side, smooth carved wall on the other
        for f in range(4): zz = fz(f) + .18; h = rect(cm - dw, cm + dw, zz, zz + 2.5) if f % 2 else arched(cm, dw, zz, zz + 2.0, 12); ho.append(h); window(S, cm - dw, cm + dw, zz, zz + 2.62 if not f % 2 else zz + 2.5, .24, rr, .5, 2)
        plane(S, WH, r0, r1, z + .16, fz(4) - .1, 0, ho, .26, c)
        for f in range(1, 4): balcony(S, WH, cm, 1.02, fz(f) + .14, 1.02, 'oct', ('bal', 'solid', 'iron')[(f + k + seed) % 3], .95, 0, c, .9); S.quad(PN, cm + 1.10, min(r1 - .75, cm + 2.1), fz(f) + 1.0, fz(f) + 2.7, .012, (1, 0, .9)) if f == 3 else None
        px = r1 - .75      # fluted pilaster that runs to the top
        if px > r0 + 2: S.box(WH, px, px + .62, z + 1.4, fz(4) + .1, 0, .52, c); [S.box(WH, px + .06 + i * .14, px + .13 + i * .14, z + 1.7, fz(4) - .2, .52, .56, c) for i in range(4)]; S.box(WH, px - .08, px + .70, fz(4) - .1, fz(4) + .15, 0, .62, c)
        zl = fz(4); S.box(WH, r0, r1, zl - .1, zl + .14, -1.5, .55, c); K = Side(S.p(r0, 0, -1.5)[:2], S.p(r1, 0, -1.5)[:2]); hh = [rect(x - .6, x + .6, zl + .15, zl + 2.5) for x in (w * .28, w * .72)]; plane(K, WH, 0, w, zl, ZT - .8, 0, hh, .15, c); [window(K, h[0][0], h[2][0], h[0][1], h[1][1], .14, rr, .5) for h in hh]; [S.box(WH, x - .17, x + .17, zl + .14, ZT - 1.1, -.2, .14, c) for x in (r0 + w / 3, r0 + 2 * w / 3)]; iron(S, [(r0 + .05, .50), (r1 - .05, .50)], zl + .14, zl + 1.15); S.box(WH, r0, r1, ZT - 1.2, ZT, -1.5, .10, c); S.quad(PN, r0 + .1, r1 - .1, ZT - 1.05, ZT - .35, .11, (1, 0, .9))
        for x, o_ in ((r0, 1), (r1, -1)): q_ = [S.p(x, zl, -1.5), S.p(x, zl, 0), S.p(x, ZT - 1.2, 0), S.p(x, ZT - 1.2, -1.5)]; WH.poly(q_[::o_], [(0, 0), (1.5, 0), (1.5, 2.6), (0, 2.6)][::o_], c)
    S.box(WH, -.05, L + .05, ZT - .16, ZT + .06, -.3, .62, c); S.box(WH, 0, L, ZT + .06, ZT + .7, -.3, .05, c); off_ = None
    for i in range(int(L / 6)): f = int(g.integers(0, 4)); ac(S, float(g.uniform(1, L - 2)) // M * M + M * .78, fz(f) + .35 + .2, .02)
    dish(S, M * .95, fz(0) + 1.9, .9, .46, .6, (.03, .03, .03)); [lanterns(S, s, 4.75, .0) for s in cols[1::4]]; shell(x1, x0, ZT + .6, WH); return S
# ------------------------------------------------ the second white block: broad towers under flat roofs, arched windows, loggias between
def white_two(x1, x0, seed=0):
    L = x1 - x0; nm = max(1, round(L / 11.2)); M = L / nm; cols = [M * (i + .5) / 3 for i in range(3 * nm)]; S = arcade(x1, x0, cols, 4.62, WH, 'white'); c = wc(); ZT = fz(5) + 1.3; D = .75; S.box(WH, 0, L, 5.0, 5.36, 0, .35, c)
    for k in range(nm):
        o = k * M; t0, t1 = o + .5, o + 6.6; m1, m2 = t0 + 1.35, t1 - 1.35; ho = []
        for f in range(5):
            for m in (m1, m2): zz = fz(f) + .35; rd = f in (1, 2, 4); h = arched(m, .50, zz, zz + 1.95, 12) if rd else rect(m - .5, m + .5, zz, zz + 2.35); ho.append(h); window(S, m - .5, m + .5, zz, zz + 2.46, -D + .30, rr, .45, 2)
        for m in (m1, m2): ho.append([(m + .24 * math.cos(a), fz(1) - .1 + .33 * math.sin(a)) for a in np.linspace(math.pi, -math.pi, 17)[:-1]])
        plane(S, WH, t0, t1, 5.36, ZT, D, ho, .30, c); returns(S, WH, t0, t1, 5.36, ZT, 0, D, c)
        for m in (m1, m2): S.quad(FB['Glass'], m - .26, m + .26, fz(1) - .45, fz(1) + .25, D - .28); [balcony(S, WH, m, .66, fz(f) + .26, .46, 'round', 'solid' if f != 2 else 'iron', .70, D, c, .58) for f in (0, 2, 3, 4)]; S.quad(PN, m - .42, m + .42, fz(3) - .62, fz(3) - .12, D + .012, (1, 0, .9)) if 0 else None
        cm = (m1 + m2) / 2; [S.quad(PN, cm - .55, cm + .55, a, b, D + .012, (1, 0, .9)) for a, b in ((fz(3) + .3, fz(3) + 2.7), (ZT - 1.0, ZT - .25))]; [S.box(WH, *q, D, D + .05, c) for q in ((cm - .68, cm - .55, fz(3) + .2, ZT - .2), (cm + .55, cm + .68, fz(3) + .2, ZT - .2))]; S.box(WH, t0, t1, fz(1) - .75, fz(1) - .6, D, D + .08, c)
        S.box(WH, t0 - .25, t1 + .25, ZT, ZT + .16, -4, D + .95, c); S.box(WH, t0 - .12, t1 + .12, ZT - .14, ZT, -2, D + .30, c); n = 11; [S.box(WH, t0 + .1 + i * (t1 - t0 - .35) / n, t0 + .3 + i * (t1 - t0 - .35) / n, ZT - .14, ZT, D + .30, D + .80, c) for i in range(n + 1)]
        r0, r1 = t1, o + M + .5; r1 = min(r1, L); w = r1 - r0; lg = 1.3; zt = ZT - 1.5      # loggias one over the other
        if k == 0: S.quad(WH, 0, t0, 5.36, ZT - 1, 0, c)
        K = Side(S.p(r0, 0, -lg)[:2], S.p(r1, 0, -lg)[:2]); hh = [rect(x - .58, x + .58, fz(f) + .2, fz(f) + 2.5) for f in range(5) for x in (w * .27, w * .73)]; plane(K, WH, 0, w, 5.2, zt, 0, hh, .15, c); [window(K, h[0][0], h[2][0], h[0][1], h[1][1], .14, rr, .5) for h in hh]
        for x, o_ in ((r0, 1), (r1, -1)): q_ = [S.p(x, 5.2, -lg), S.p(x, 5.2, 0), S.p(x, zt, 0), S.p(x, zt, -lg)]; WH.poly(q_[::o_], [(0, 0), (lg, 0), (lg, 15), (0, 15)][::o_], c)
        for f in range(5):
            zz = fz(f); S.box(WH, r0, r1, zz - .25, zz + .10, -lg, .12, c); [S.box(WH, r0, r1, zz - .25 - .12 * (i + 1), zz - .25 - .12 * i, -.3, .06 - .05 * i, c) for i in range(3)] if f else None; rl = (f + k + seed) % 3
            if rl == 0: iron(S, [(r0 + .04, .10), (r1 - .04, .10)], zz + .1, zz + 1.1)
            elif rl == 1: S.box(WH, r0, r1, zz + .98, zz + 1.10, -.10, .10, c); balusters(S, WH, r0 + .05, r1 - .05, zz + .1, 0, c, .88, .2)
            else: S.box(WH, r0, r1, zz + .1, zz + 1.1, -.10, .06, c); S.quad(PN, r0 + .15, r1 - .15, zz + .25, zz + .98, .07, (1, 0, .9))
            [S.box(WH, x - .13, x + .13, zz + 1.1, zz + FH - .25, -.16, .08, c) for x in (r0 + w / 2,)]
        S.box(WH, r0 - .05, r1 + .05, zt - .1, zt + .12, -2, .95, c); S.box(WH, r0, r1, zt + .12, zt + .8, -.3, 0, c)
        for i in range(4): e = .34 - .08 * i; S.box(WH, r0, r0 + .9 - .2 * i, 5.36 + FH * 2 - .22 * i - .22, 5.36 + FH * 2 - .22 * i, 0, e, c) if 0 else None
        g.random() < .8 and ac(S, r0 + .3, fz(int(g.integers(1, 4))) + 1.15, .1)
    [lanterns(S, s, 4.75, .0) for s in cols[2::4]]; shell(x1, x0, ZT - .3, WH); return S
SB, SBC = stone_block(36.2, 0., 36.2 - 1.8); white_one(0., -18.6, 0); white_two(-18.6, -51.8, 0); white_one(-66.7, -88., 1); white_two(-88., -131.2, 1); white_one(-131.2, -164.6, 2)
exec(open(f'{ROOT}/blender/avenue_street.py').read())
exec(open(f'{ROOT}/blender/tram.py').read())
for n_, b, m_, s_ in (('Stone', ST, 'M_AvStone', 0), ('White', WH, 'M_AvWhite', 0), ('DarkStone', DK, 'M_AvDark', 0), ('Panel', PN, 'M_AvPanel', 0), ('Peel', PEEL, 'M_AvPeel', 0), ('PeelEdge', W, 'M_AvStone', 0), ('Metal', MET, 'M_FencePaint', .8), ('LampGlass', LB, 'M_LampLens', 0), ('Shops', SH, 'M_VCMatte', 0), ('Packs', PKS, 'M_Packs', 0), ('ShopLight', LIT, 'M_CineGlow', 0), ('Floor', FLR, 'M_CineConcrete', 0), ('Cables', DARK, 'M_Cable', 0), ('Cloth', CLO, 'M_MktCloth', .8), ('SignText', SIGN, 'M_VCMatte', 0)): emit(n_, b, m_, s_)
pieces('Av', ['Stone', 'White', 'DarkStone', 'Panel', 'Peel', 'PeelEdge', 'Metal', 'LampGlass', 'Shops', 'ShopLight', 'Floor', 'Cables', 'Cloth'], 20., False); pieces('Town', TOWN, 40., False); pieces('Ext', EXT, 60., False)
finish()

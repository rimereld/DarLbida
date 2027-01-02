# The open galleries round the foot of the minaret, the three pavilions and the curved annex; run by mosque.py
GB, GD, GH = 6.58, 6.3, 12.6      # bay, depth of one aisle, height
def arcade(w, pier, cor, thick):      # an arch over a bay, seen from both sides; the pier stands on the left end
    s = Set(); S = Side((-w / 2, 0), (w / 2, 0)); K = Side((w / 2, thick), (-w / 2, thick)); m = w / 2; R_ = m - .95; op = arch(m, R_, 8.35, m - .72, 26, pt=.08); op = op.union(sbox(m - w / 2, 0, m + w / 2, 6.5)); top = GH if cor else 11.2; q = sbox(0, 6.5, w, top)
    for F, B in ((S, s.St), (K, s.St)):
        [pane(F, B, p, 0, (1, 0, .7)) for p in cutp(q.difference(op), 7, 7)]; relief(F, s.St, lobes([(m + (R_ + .30) * math.cos(a), 8.35 + (R_ + .30) * math.sin(a) * 1.03) for a in np.radians(np.linspace(-16, 196, 30))], .10, 41), 0, .10, (1, 0, .9)); relief(F, s.St, ringq(m, 8.35, R_ + .04, R_ + .22, -20, 200, 30).difference(op), 0, .07, (1, 0, .8))
    l = [p for p in list(shapely.geometry.polygon.orient(max(rings(op.intersection(sbox(.0, 6.5, w, 99))), key=lambda q: q.area)).exterior.coords)[::-1]]
    for a, b in zip(l, l[1:]):
        if max(a[1], b[1]) > 6.52: e = math.hypot(b[0] - a[0], b[1] - a[1]); s.St.poly([S.p(*a, -thick), S.p(*b, -thick), S.p(*b, 0), S.p(*a, 0)], [(0, 0), (e, 0), (e, thick), (0, thick)], ST_)
    for a, b in ((0, m - (m - .72)), (w - .72, w)): s.St.poly([S.p(a, 6.5, 0), S.p(a, 6.5, -thick), S.p(b, 6.5, -thick), S.p(b, 6.5, 0)], [(0, 0), (1, 0), (1, 1), (0, 1)], ST_)
    if cor:
        for F in (S, K):
            for z0, z1, d in ((11.3, 11.48, .16), (11.9, 12.05, .12), (12.3, 12.6, .22)): F.box(s.St, 0, w, z0, z1, 0, d, (1, 0, .9))
            for x in (0, w): F.box(s.Cv, max(0, x - .5), min(w, x + .5), 10.4, 12.3, 0, .13, (1, 0, .7))
        s.St.poly([S.p(0, GH, 0), S.p(w, GH, 0), S.p(w, GH, -thick), S.p(0, GH, -thick)], [(0, 0), (w, 0), (w, 1), (0, 1)], ST_)
    return s
def pier(w=1.5, t=1.2):      # foot in green tile, core, a pair of slender columns on each side
    s = Set(); c = np.array([0, t / 2]); box(s.Da, c, w, t + .1, .25, 1.75); box(s.St, c, w + .14, t + .24, 0, .25, 0, ST_); box(s.St, c, w + .10, t + .20, 1.75, 1.92, 0, ST_); box(s.St, c, w - .55, t - .35, 1.92, 6.1, 0, ST_); box(s.St, c, w + .06, t + .10, 6.1, 6.52, 0, (1, 0, .9)); s.St.poly([(-w / 2, -.05, 6.1), (-w / 2, t + .05, 6.1), (w / 2, t + .05, 6.1), (w / 2, -.05, 6.1)], [(0, 0), (1, 0), (1, 1), (0, 1)], ST_)
    for x in (-.42, .42): [column(s, x, y, 1.92, 6.1, .17) for y in (.06, t - .06)]
    return s
mod('Arc', arcade(GB, 1, True, 1.2)); mod('Cross', arcade(GD - 1.2, 1, False, .9)); mod('Pier', pier()); GAL = []
def arm(A_, B_, n, aisles, ends=(True, True)):      # gallery from A to B, outside on the right-hand side
    A_, B_ = np.array(A_, float), np.array(B_, float); S = Side(A_, B_); w = S.l / n; an = math.degrees(math.atan2(S.t[1], S.t[0])); inw = -S.n
    for j in range(aisles + 1):
        o = A_ + inw * GD * j; [place('Arc', *(o + S.t * w * (k + .5)), 0, an, [w / GB, 1, 1]) for k in range(n)]; [place('Pier', *(o + S.t * w * k), 0, an) for k in range(n + 1) if (k > 0 or ends[0]) and (k < n or ends[1])]
    for j in range(aisles):
        for k in range(1, n): place('Cross', *(A_ + S.t * (w * k + .45) + inw * (GD * j + 1.2 + (GD - 1.2) / 2)), 0, an + 90)
        for k in range(n): a, b = w * k + .45, w * (k + 1) - .45; d0, d1 = -(GD * j + 1.2), -GD * (j + 1); q = [S.p(a, 11.0, d1), S.p(b, 11.0, d1), S.p(b, 11.0, d0), S.p(a, 11.0, d0)]; M.Ce.poly(q[::-1], [(a, d1), (b, d1), (b, d0), (a, d0)][::-1], ST_)
    D_ = -(GD * aisles + 1.2); M.St.poly([S.p(0, 12.2, D_), S.p(0, 12.2, -.6), S.p(S.l, 12.2, -.6), S.p(S.l, 12.2, D_)][::-1], [(0, D_), (0, 0), (S.l, 0), (S.l, D_)][::-1], ST_); GAL.append(Polygon([S.p(0, 0, 0)[:2], S.p(S.l, 0, 0)[:2], S.p(S.l, 0, D_)[:2], S.p(0, 0, D_)[:2]])); return S, w
mp = lambda *p: loc(p); SW = arm(mp(-68.4, -74.5), mp(-28.3, -97.0), 7, 2); SE = arm(mp(-6.3, -96.6), mp(34.6, -75.4), 7, 2); WW = arm(mp(-74.2, -27.0), mp(-75.5, -52.0), 4, 1); EE = arm(mp(45.4, -55.4), mp(46.4, -33.9), 3, 1)
def pavface():      # a great arch with a zellige fountain behind it, between two carved panels
    s = Set(); w = 13.2; S = Side((-w / 2, 0), (w / 2, 0)); m = w / 2; A0 = arch(m, 2.95, 8.6, 2.8, 24, pt=.12); H_ = 15.3; P1 = [sbox(.9, 2.2, 3.1, 12.4), sbox(w - 3.1, 2.2, w - .9, 12.4)]; wallp(S, s.St, sbox(0, 0, w, H_).difference(unary_union(P1)), [A0], 0, 2.2, None); sb = lambda i, j: (i + j) % 2 == 0; fo = arch(m, 1.75, 4.4, 1.6, 24, pt=.10); wallp(S, s.St, A0, [fo], -2.2, .35, s.Ze)
    for p in P1: x0, _, x1, _ = p.bounds; sebka(S, s, x0, x1, 2.2, 12.4, -.03, .74, .95, .22, .065, teal=sb); [S.box(s.St, a, b, c, d, 0, .10, (1, 0, .9)) for a, b, c, d in ((x0 - .16, x0, 2, 12.6), (x1, x1 + .16, 2, 12.6), (x0, x1, 2, 2.2), (x0, x1, 12.4, 12.6))]
    relief(S, s.Cv, ringq(m, 4.4, 1.85, 2.6, -14, 194, 20), -2.2, -2.05); relief(S, s.St, lobes([(m + 2.7 * math.cos(a), 4.4 + 2.7 * math.sin(a)) for a in np.radians(np.linspace(-14, 194, 20))], .15, 27), -2.2, -2.0, (1, 0, .9)); S.box(s.Da, m - 2.0, m + 2.0, 0, .95, -2.2, -1.1); S.box(s.Wh, m - 2.1, m + 2.1, .95, 1.1, -2.2, -1.0); relief(S, s.St, lobes([(m + 3.35 * math.cos(a), 8.6 + 3.35 * math.sin(a) * 1.03) for a in np.radians(np.linspace(-20, 200, 30))], .16, 39), 0, .16, (1, 0, .9))
    for a, b in ((0, 3.4), (w - 3.4, w)): S.box(s.Da, a, b, .3, 1.8, 0, .05)
    for x in (m - 2.95, m + 2.95): [column(s, *S.p(x + e, 0, .1)[:2], 1.8, 6.4, .17) for e in (-.25, .25)]
    S.box(s.Te, 0, w, 13.3, 14.1, 0, .06, (1, 0, .5)); [S.box(s.St, 0, w, a, b, 0, d, (1, 0, .9)) for a, b, d in ((13.05, 13.3, .18), (14.1, 14.35, .18), (14.95, 15.3, .24))]; S.box(s.St, 0, w, 0, .3, 0, .12); return s
mod('PavFace', pavface())
for i in (416815759, 416815761, 416815764):      # pavilions at the corners, on their real outlines
    r = ccw(Polygon(way[i]).simplify(1.3).exterior.coords); GAL.append(Polygon(r)); M.St.flat([r], 15.0, ST_)
    for a, b in zip(r, np.roll(r, -1, 0)):
        S = Side(a, b)
        if S.l > 9: place('PavFace', *(a + b) / 2, 0, math.degrees(math.atan2(S.t[1], S.t[0])), [S.l / 13.2, 1, 1]); continue
        M.St.poly([S.p(0, 0), S.p(S.l, 0), S.p(S.l, 15.3), S.p(0, 15.3)], [(0, 0), (S.l, 0), (S.l, 15.3), (0, 15.3)], ST_); S.box(M.Te, 0, S.l, 13.3, 14.1, 0, .06, (1, 0, .5)); S.box(M.Da, 0, S.l, .3, 1.8, 0, .05); [S.box(M.St, 0, S.l, a_, b_, 0, d, (1, 0, .9)) for a_, b_, d in ((13.05, 13.3, .18), (14.1, 14.35, .18), (14.95, 15.3, .24))]
# ------------------------------------------------ the curved annex at the east end, with its green pyramids
an_ = Polygon(way[118173667]).simplify(.4); c_ = np.array(LineString(way[118173667][1:-1]).simplify(.8).coords); cv = LineString(way[118173667][1:-1]); cv = cv if LineString(way[118173667]).is_ring and Polygon(way[118173667]).exterior.is_ccw else LineString(list(cv.coords)[::-1]); n = round(cv.length / GB); Q = [np.array(cv.interpolate(k * cv.length / n).coords[0]) for k in range(n + 1)]
for a, b in zip(Q, Q[1:]): S = Side(a, b); an = math.degrees(math.atan2(S.t[1], S.t[0])); place('Arc', *(a + b) / 2, 0, an, [S.l / GB, 1, 1]); place('Pier', *a, 0, an)
core = an_.buffer(-5.4); core = max(rings(core), key=lambda q: q.area); r = ccw(core.exterior.coords); M.St.wall(r, 0, 12.3, ST_); M.Da.wall(offset(r, -.04), .3, 1.8, ST_); M.St.flat([ccw(an_.buffer(-.5).exterior.coords)], 12.2, ST_); M.Ce.flat([ccw(an_.buffer(-1.25).exterior.coords)], 11.0, ST_); k0 = len(M.Ce.f); M.Ce.f = [f if max(M.Ce.v[i][2] for i in f) != 11.0 or area(np.array([M.Ce.v[i][:2] for i in f])) < 0 else f[::-1] for f in M.Ce.f]; GAL.append(an_)
def pyramid(c, w, z0, z1, h0=0.):
    c = np.array(c, float); q = c + w / 2 * np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]); o = c + (w / 2 + 1.2) * np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]); M.St.wall(q, h0, z0, ST_)
    for a, b in zip(o, np.roll(o, -1, 0)): l = np.hypot(*(b - a)); M.Rf.poly([(*a, z0), (*b, z0), (*c, z1)], [(0, 0), (l, 0), (l / 2, math.hypot(l / 2, z1 - z0))], ST_); tube(M.Rf, [(*a, z0 + .1), (*c, z1 + .15)], .2, 6, ST_)
    M.Wd.flat([o[::-1]], z0 - .02, ST_); M.Wd.f[-2:] = [f[::-1] for f in M.Wd.f[-2:]]; lathe(M.Go, c, [(.3, z1 - .1), *[(x * .5, z1 + .3 + y) for x, y in ((.3, 0), (1, .4), (.3, .9), (.7, 1.2), (.2, 1.6), (0, 2.4))]], 12)
pyramid(np.mean(ccw(way[416755069]), 0), 14.0, 15.5, 21.5, 0); pyramid(np.mean(ccw(way[416755072]), 0), 15.5, 15.2, 20.5, 12.)

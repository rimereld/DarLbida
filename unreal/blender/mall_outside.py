# The outside of Lkora Mall; run by mall.py. Building, cinema dome, lagoon and roads stand on their mapped outlines (OpenStreetMap); facade bands, plaza, planting and cars follow mimi's photos.
D_ = json.load(open(ROOT + '/maps/lkora_mall.json'))['ways']; way = {w['id']: np.array([loc(p) for p in w['pts']]) for w in D_}; g5 = np.random.default_rng(12); EXT = []
def ext(n, b, m, sm=0): emit(n, b, m, sm); EXT.append(n)
def ccw(p): p = np.asarray(p, float); p = p[:-1] if np.hypot(*(p[0] - p[-1])) < .01 else p; return p if area(p) > 0 else p[::-1]
def soft(p, n=2):      # rounds the corners of a mapped outline
    for _ in range(n): q = np.roll(p, -1, 0); p = np.stack([p * .75 + q * .25, p * .25 + q * .75], 1).reshape(-1, 2)
    return p
OUTL = soft(ccw(way[174580197])); ring = seg(Polygon(OUTL).exterior, 2.0); BLD = Polygon(ring); top_ = 17.6
XG, XB, XW, XF, XS, XP, XI = [Buf() for _ in range(7)]; nr = len(ring); u = np.r_[0, np.cumsum(np.hypot(*(np.roll(ring, -1, 0) - ring).T))]
door = lambda m: m[0] < 6 and -19 < m[1] < 7
sweep(XW, ring, [(0, 4.6), (-1.5, 4.5), (-1.6, 4.75), (-1.5, 5.15), (0, 5.3)], flip=True); sweep(XW, ring, [(0, 13.6), (-.9, 13.5), (-1.7, 14.2), (-2.05, 15.3), (-1.9, 16.6), (-1.2, 17.5), (-.2, 17.9), (.5, 17.9), (.6, 17.2)], flip=True)
for i in range(nr):
    a, b = ring[i], ring[(i + 1) % nr]; S = Side(a, b); m = (a + b) / 2; l = S.l; road = m[1] > 0; teal = m[0] < 26 or (int(u[i] // 16) % 3 == 0); screen = road and (30 < m[0] < 58 or 118 < m[0] < 140)
    S.quad(XG if not door(m) else XS, 0, l, .1, 4.5, -.12); S.box(XB, -.04, .04, 0, 4.5, -.2, .04); S.box(XB, 0, l, 0, .14, -.2, .02); S.box(XB, 0, l, 3.0, 3.08, -.18, .02)
    if not door(m): v = float(g5.uniform(.3, 1)); S.quad(XI, 0, l, 0, 4.5, -2.6, (v * .9, v * .72, v * .5))
    if screen: XP.poly([S.p(0, 5.9, .35), S.p(l, 5.9, .35), S.p(l, 13.1, .35), S.p(0, 13.1, .35)], [((u[i] + q) / 21.6, w) for q, w in ((0, 0), (l, 0), (l, 1), (0, 1))]); S.box(XB, 0, l, 5.6, 5.9, 0, .5); S.box(XB, 0, l, 13.1, 13.4, 0, .5)
    elif teal: S.quad(XG, 0, l, 5.3, 13.6, .02, (1, 0, float(g5.random()))); S.box(XF, -.035, .035, 5.3, 13.6, 0, .14); [S.box(XF, 0, l, h - .03, h + .03, 0, .09) for h in (7.3, 9.4, 11.5)]
    else:
        for h0, h1 in ((5.3, 9.4), (9.43, 13.6)): S.quad(XW, .012, l - .012, h0, h1, 0, (1, 0, float(g5.random())))
RT = Buf(); slab(RT, BLD.buffer(-.5).difference(drums), top_ - .4); ext('ExtRoof', RT, 'M_MallRoof')
for _ in range(150):      # machines on the roof
    p = np.array([g5.uniform(10, 425), g5.uniform(-52, 44)]); w, d, h = g5.uniform(1.5, 5), g5.uniform(1.2, 3), g5.uniform(.8, 2.2)
    if BLD.buffer(-6).difference(drums.buffer(4)).contains(Point(*p)): box(XW, p, w, d, top_ - .4, top_ - .4 + h, 0)
VA, VM = Buf(), Buf(); H = np.linspace(0, 2 * math.pi, 49); rv = RA + 1.4; pv = lambda f, h: np.array([A[0] + rv * f * math.cos(h), A[1] + rv * f * math.sin(h), TOP + 3.1 + 7.5 * (1 - f * f) ** .8])      # blue glass vault over the first hall
for f0, f1 in zip(np.linspace(.12, 1, 10), np.linspace(.12, 1, 10)[1:]):
    for a, b in zip(H, H[1:]): VA.poly([pv(f0, a), pv(f1, a), pv(f1, b), pv(f0, b)], [(0, 0)] * 4, (1, 0, float(g5.random()))); tube(VM, [pv(f0, a), pv(f1, a)], .07, 5); tube(VM, [pv(f1, a), pv(f1, b)], .06, 5)
ext('ExtVault', VA, 'M_CurtainBlue'); ext('ExtVaultBars', VM, 'M_WhitePaint')
for n, b, m in (('ExtGlass', XG, 'M_Curtain'), ('ExtDoors', XS, 'M_ShopGlass'), ('ExtBlack', XB, 'M_BlackGloss'), ('ExtFrames', XF, 'M_Steel'), ('ExtScreens', XP, 'M_MallScreen'), ('ExtInside', XI, 'M_GlowVC')): ext(n, b, m)
ext('ExtWhite', XW, 'M_WhiteClad', .6)
# ------------------------------------------------ the cinema dome
E_ = ccw(way[590985880]); E_ = soft(E_, 3); cen = np.array(Polygon(E_).centroid.coords[0]); E_ = seg(Polygon(E_).exterior, 1.0); per = sum(np.hypot(*(np.roll(E_, -1, 0) - E_).T)); npn = 2 * round(per / 2.3); E_ = seg(Polygon(E_).exterior, per / npn); npn = len(E_)
KP_ = np.array([(.79, .0), (.865, 1.3), (.93, 2.9), (.975, 4.8), (.998, 6.9), (.995, 9.0), (.965, 11.0), (.905, 12.8), (.815, 14.3), (.70, 15.4), (.60, 16.0)])
def curve(P_, k):      # smooth curve through the points
    out = []; Q = np.r_[[2 * P_[0] - P_[1]], P_, [2 * P_[-1] - P_[-2]]]
    for i in range(1, len(Q) - 2):
        for t in np.linspace(0, 1, k, endpoint=False): out.append(.5 * (2 * Q[i] + (Q[i + 1] - Q[i - 1]) * t + (2 * Q[i - 1] - 5 * Q[i] + 4 * Q[i + 1] - Q[i + 2]) * t * t + (3 * Q[i] - Q[i - 1] - 3 * Q[i + 1] + Q[i + 2]) * t ** 3))
    return np.array(out + [P_[-1]])
PR = curve(KP_, 2); at_d = lambda j, i: np.array([*(cen + (E_[i % npn] - cen) * PR[j][0]), PR[j][1]]); DM = Buf(); tone = g5.random((len(PR), npn))
for j in range(len(PR) - 1):
    for i in range(npn): DM.poly([at_d(j, i), at_d(j, i + 1), at_d(j + 1, i + 1), at_d(j + 1, i)], [(i / 2, j), ((i + 1) / 2, j), ((i + 1) / 2, j + 1), (i / 2, j + 1)], (1, 0, float(tone[j, (i % npn) // 2])))
ext('ExtDome', DM, 'M_DomePanel', 1.); TPB = Buf(); r6 = cen + (E_ - cen) * .60; sweep(TPB, r6, [(0, 15.9), (-.25, 16.0), (-.25, 16.75), (.5, 16.75), (.5, 16.2)], flip=True); TPB.flat([cen + (E_ - cen) * .585], 16.3); tube(TPB, [(*cen, 16.3), (*cen, 24.)], .05, 6); ext('ExtDomeTop', TPB, 'M_WhitePaint', .6)
ddir = np.array([.12, 1.]); ddir /= np.hypot(*ddir); i0 = int(np.argmax((E_ - cen) @ ddir)); arc = np.r_[0, np.cumsum(np.hypot(*(np.roll(E_, -1, 0) - E_).T))]
LT = Buf(); V, F, w, hh = letters('LKORA MALL', 3); k = 2.5 / hh
def on_dome(x, z, d):      # x metres along the dome (left to right seen from the road), z height, d out of the surface
    s = (arc[i0] + x) % per; i = int(np.searchsorted(arc, s, 'right') - 1) % npn; t = (s - arc[i]) / (arc[i + 1] - arc[i]); e = E_[i] * (1 - t) + E_[(i + 1) % npn] * t; f = np.interp(z, PR[:, 1], PR[:, 0]); n = E_[(i + 1) % npn] - E_[i]; n = np.array([n[1], -n[0]]) / np.hypot(*n); return (*(cen + (e - cen) * f + n * d), z)
Q = [on_dome(v[0] * k, 8.6 + v[1] * k, .22 + v[2] * k * 1.5) for v in V]
for f in F: LT.poly([Q[i] for i in f], [(0, 0)] * len(f))
for i in range(-2, 3): S = Side(cen + (E_[(i0 + 18 + i) % npn] - cen) * .97, cen + (E_[(i0 + 19 + i) % npn] - cen) * .97); S.quad(LT, 0, S.l, 0, 3.3, .1)      # the dark way in
ext('ExtDomeSign', LT, 'M_BlackGloss')
# ------------------------------------------------ roads, pavements, lagoon, lawns, sea
W_ = dict(primary=11, primary_link=6.5, tertiary=11, service=6, residential=7, unclassified=7, living_street=6); REG = sbox(-330, -185, 620, 420); ln = {k: [way[w['id']] for w in D_ if w['kind'] == k and len(w['pts']) > 1] for k in W_}
RO_ = unary_union([LineString(p).buffer(W_[k] / 2, quad_segs=6) for k in W_ for p in ln[k]]).intersection(REG).buffer(1.5).buffer(-1.5); foot = unary_union([BLD, Polygon(E_)]); RO_ = RO_.difference(foot.buffer(2.5)); LAG = Polygon(soft(ccw(way[284533534]), 2)); RO_ = RO_.difference(LAG.buffer(2))
HOU = [Polygon(ccw(way[w['id']])).buffer(0) for w in D_ if w['kind'] == 'building' and w['id'] not in (174580197, 590985880)]; HOU = [h for h in HOU if h.area > 40 and REG.contains(h) and not h.intersects(RO_) and not h.intersects(foot)]
def big(B, g, z, cell=70.):      # large flat areas, cut in cells
    x0, y0, x1, y1 = g.bounds
    for i in range(math.floor(x0 / cell), math.ceil(x1 / cell)):
        for j in range(math.floor(y0 / cell), math.ceil(y1 / cell)):
            for q in rings(g.intersection(sbox(i * cell, j * cell, (i + 1) * cell, (j + 1) * cell))):
                if q.geom_type == 'Polygon' and q.area > .05: q = shapely.geometry.polygon.orient(q); B.flat([np.array(q.exterior.coords)[:-1]] + [np.array(h.coords)[:-1] for h in q.interiors], z)
GR, GP, GL_, GW, GK, GD_, GS = [Buf() for _ in range(7)]; land = REG.difference(unary_union([RO_, foot, LAG])); lawn = land.intersection(unary_union([sbox(-60, -185, 460, -78), sbox(20, -78, 460, -70)])).buffer(-1.5).buffer(1.5).difference(LAG.buffer(3.5)); plaza = land.intersection(sbox(-90, -42, 60, 50)); pave = land.difference(unary_union([lawn, plaza, *HOU]))
big(GR, RO_, -.16); big(GP, unary_union([pave, Polygon(E_).buffer(.1)]), -.01); big(GD_, plaza, -.01); big(GL_, lawn, .02); big(GW, LAG, -.35)
for g_, h0, h1 in ((RO_, -.16, .0), (LAG, -.6, .06)):
    for q in rings(g_):
        for h in [q.exterior, *q.interiors]:
            r = np.array(h.coords)[:-1]; r = r if area(r) > 0 else r[::-1]; inner = h is not q.exterior
            for a, b in zip(r, np.roll(r, -1, 0)):
                if np.hypot(*(b - a)) > .05: S = Side(b, a) if not inner else Side(a, b); S.quad(GK, 0, S.l, h0, h1, 0); S.quad(GK, 0, S.l, 0, .22, 0) if 0 else GK.poly([S.p(0, h1, 0), S.p(S.l, h1, 0), S.p(S.l, h1, -.2), S.p(0, h1, -.2)], [(0, 0), (S.l, 0), (S.l, .2), (0, .2)])
LM = Buf()
for k in ('primary', 'tertiary'):
    for p in ln[k]:
        l = LineString(p); s = 2.
        while s + 3 < l.length:
            a, b = [np.array(l.interpolate(q).coords[0]) for q in (s, s + 3)]
            if RO_.contains(Point(*a)): LM.strip([a, b], .13, -.150)
            s += 8
def zebra(c, d, w=4., n=11):      # crossing: stripes along the driving direction d
    d = np.array(d, float) / np.hypot(*d); s = np.array([-d[1], d[0]])
    for i in range(n): p = np.array(c) + s * (i - (n - 1) / 2) * 1.0; LM.strip([p - d * w / 2, p + d * w / 2], .5, -.149)
zebra((-44, 14), (22, 11)); zebra((-77, 14.5), (-6, 3)); zebra((14, 39), (24, 8))
SEA = Buf(); big(SEA, sbox(-4000, -5200, 4600, -185), -2.2, 1500.); ext('ExtSea', SEA, 'M_Sea'); FAR = Buf(); big(FAR, sbox(-900, -190, 1200, 1100).difference(REG), -.2, 300.); ext('ExtFar', FAR, 'M_Paving')
BN_ = Buf(); r = np.array([(-330, -185), (620, -185)]); S = Side(r[0], r[1]); S.quad(BN_, 0, S.l, -2.4, .7, 0); ext('ExtSeaWall', BN_, 'M_WhiteClad')
for n, b, m in (('ExtRoad', GR, 'M_Asphalt'), ('ExtPave', GP, 'M_Paving'), ('ExtPlaza', GD_, 'M_RedPaving'), ('ExtLawn', GL_, 'M_Lawn'), ('ExtLagoon', GW, 'M_Lagoon'), ('ExtKerb', GK, 'M_WhiteClad'), ('ExtLines', LM, 'M_RoadPaint')): ext(n, b, m)
exec(open(f'{ROOT}/blender/street_details.py').read()); street_details(RO_, pave.union(plaza), -.16, -.01, (-20, 12), 100.)
HW, HG, HR_ = Buf(), Buf(), Buf()      # the houses across the road, plain
for h in HOU:
    r = np.array(h.exterior.coords)[:-1] if h.exterior.is_ccw else np.array(h.exterior.coords)[::-1][:-1]; H_ = float(g5.choice((6.6, 9.8, 13.0), p=(.5, .35, .15))); c_ = (1, 0, float(g5.uniform(.5, 1))); HR_.flat([r], H_ - .5)
    for a, b in zip(r, np.roll(r, -1, 0)):
        if np.hypot(*(b - a)) < .3: continue
        S = Side(a, b); S.quad(HW, 0, S.l, 0, H_, 0, c_); n = int(S.l / 3.2)
        for i in range(n):
            for z in np.arange(1.0, H_ - 2, 3.2): x = S.l * (i + .5) / n; S.quad(HG, x - .65, x + .65, z, z + 1.45, .02, (1, 0, float(g5.random())))
ext('ExtHouses', HW, 'M_Facade'); ext('ExtHouseGlass', HG, 'M_WindowGlass'); ext('ExtHouseRoof', HR_, 'M_MallRoof')
# ------------------------------------------------ plaza: concrete troughs, shrubs, palms, totem, lamps, cars, people
TR, SH = Buf(), Buf()
def shrub(p, z, r, h, n):
    for _ in range(n):
        a, q = g5.uniform(0, 6.28), g5.random(3); o = np.array([p[0] + r * q[0] ** .5 * math.cos(a), p[1] + r * q[0] ** .5 * math.sin(a), z + h * q[1]]); d = np.array([math.cos(a) * .7, math.sin(a) * .7, g5.uniform(-.2, .9)]); w = np.array([-math.sin(a), math.cos(a), 0]) * g5.uniform(.03, .055); l = g5.uniform(.12, .26); SH.poly([o, o + d * l * .5 + w, o + d * l, o + d * l * .5 - w], [(0, 0), (1, 0), (1, 1), (0, 1)], (1, 0, float(g5.random() * .5)))
kerb_line = LineString([(-50, 11.2), (-44, 14), (-33, 19), (-19, 25), (-10, 28)]).parallel_offset(6.7, 'right'); kl = np.array(kerb_line.coords); kl = kl if kl[0][0] < kl[-1][0] else kl[::-1]; kerb_line = LineString(kl)
s = 1.
while s + 2.2 < kerb_line.length:
    a, b = [np.array(kerb_line.interpolate(q).coords[0]) for q in (s, s + 2.1)]; m = (a + b) / 2; an = math.atan2(*(b - a)[::-1]); s += 2.22
    if RO_.buffer(.5).contains(Point(*m)): continue
    box(TR, m, 2.1, .75, 0, .62, an); box(SH if 0 else TR, m, 2.2, .85, .62, .70, an); [shrub(m + (b - a) * q, .68, .36, g5.uniform(.3, .65), 260) for q in (-.34, 0, .34)]; [shrub(m + (b - a) * q, .7, .13, g5.uniform(1.0, 1.7), 170) for q in (-.35, .1, .4)]; [tube(TR, [(*(m + (b - a) * q), .6), (*(m + (b - a) * q + g5.normal(0, .06, 2)), g5.uniform(1.9, 2.5))], .014, 5, (1, 0, .1)) for q in (-.35, .1, .4)]
BO = Buf()      # red flower bowls on the forecourt, as in the photo
for x, y in ((-50, 37.5), (-39, 34.5), (-28, 38), (-47, 30), (-17, 35), (-58, 33), (-70, 34), (-6, 34)):
    if RO_.buffer(1.6).contains(Point(x, y)): continue
    lathe(BO, (x, y), [(.0, .0), (.42, .0), (.46, .10), (.36, .16), (.70, .42), (.92, .74), (.95, .86), (.88, .87), (.82, .74), (0, .72)], 28); shrub((x, y), .74, .72, .45, 620)
ext('ExtBowls', BO, 'M_RedBowl', .6); ext('ExtTroughs', TR, 'M_WhiteClad'); ext('ExtShrubs', SH, 'M_PalmLeaf')
def free(p, m=1.2): return not RO_.buffer(m).contains(Point(*p)) and not foot.buffer(2.6).contains(Point(*p)) and not LAG.buffer(1).contains(Point(*p))
def palm(x, y, s=1.):
    if free((x, y)): n = R.randint(1, 2); [put(f'P_Date{n}{q}', x, y, -.05, R.uniform(0, 360), s) for q in ('_Leaves', '_Trunk')]
for x in range(16, 430, 13): palm(x, 49.5 + (0 if x > 90 else (90 - x) * -.09), R.uniform(.9, 1.2))
for x in range(30, 440, 17): palm(x, -71, R.uniform(1., 1.35)); palm(x + 6, -120 - 14 * math.sin(x * .02), R.uniform(1., 1.35))
for x, y in ((-66, 27), (-60, 8.5), (-8, 20), (-5, -40), (-26, 9), (-62, -20), (-84, 26), (-42, 41), (-36, 31.5), (-2, 38), (-74, 40)): palm(x, y, R.uniform(.85, 1.1))
TT = Buf(); tp = np.array([8., 29.3]); q = [(-1.6, -.45), (1.6, -.45), (1.6, .45), (-1.6, .45)]; TT.wall(np.array(q) + tp, 0, 11.); TT.flat([np.array(q) + tp], 11.); TS = Buf()
for S in (Side(tp + (-1.6, -.45), tp + (1.6, -.45)), Side(tp + (1.6, .45), tp + (-1.6, .45))): write(TS, S, 'LKORA', 1.6, 8.9, .62, .02, (1, 1, 1), 3, 2.7); write(TS, S, 'MALL', 1.6, 7.9, .62, .02, (1, 1, 1), 3, 2.7); write(TS, S, 'لكورة مول', 1.6, 6.7, .7, .02, (1, .85, .5), 0, 2.7); write(TS, S, 'MER7BA BIKOUM', 1.6, 1.9, .3, .02, (1, 1, 1), 0, 2.5)
MS, ML = Buf(), Buf()      # street lamps with a curved arm, on the pavement beside the road; traffic lights at the crossings
def mast(x, y, a, h=9.):
    d = np.array([math.cos(a), math.sin(a), 0]); p = np.array([x, y, 0.]); lathe(MS, (x, y), [(.16, 0), (.16, .5), (.10, .55), (.10, .9)], 14); tube(MS, [p, p + (0, 0, h * .75)] + [p + d * 1.9 * (1 - math.cos(q)) + (0, 0, h * .75 + h * .25 * math.sin(q)) for q in np.linspace(.25, 1.5, 7)], [.085, .06] + [.05] * 7, 12); e = p + d * 2.2 + (0, 0, h); box(MS, e[:2], .75, .26, h - .05, h + .07, a); box(ML, e[:2], .6, .2, h - .065, h - .05, a)
road_edge = [np.array(g_.interpolate(s_).coords[0]) for q in rings(RO_) for g_ in [q.exterior, *q.interiors] for s_ in np.arange(6, g_.length, 24.)]; nm = 0
for p in road_edge:
    if not (-110 < p[0] < 430 and -45 < p[1] < 70): continue
    n_ = min((np.array([math.cos(a), math.sin(a)]) for a in np.linspace(0, 6.28, 25)[:-1]), key=lambda v: -RO_.distance(Point(*(p - v * 1.1))))
    q = p - n_ * 1.1
    if free(q, .5): mast(*q, math.atan2(n_[1], n_[0])); nm += 1
def signal(x, y, a):      # faces the direction a
    if not free((x, y), .35): return
    box(MS, np.array([x, y]), .34, .34, 0, .25, a); tube(MS, [(x, y, 0), (x, y, 3.5)], .055, 10); f_ = np.array([math.cos(a), math.sin(a)]); s_ = np.array([-f_[1], f_[0]]); c_ = np.array([x, y]) + f_ * .16; box(TT, c_, .24, .32, 2.35, 3.35, a)
    for z_, col in ((3.15, (.9, .05, .03)), (2.85, (.10, .06, .01)), (2.55, (.01, .08, .04))): e_ = c_ + f_ * .125; TS.poly([(*(e_ + s_ * .105 * math.cos(h)), z_ + .105 * math.sin(h)) for h in np.linspace(0, 6.28, 17)[:-1]], [(0, 0)] * 16, col)
def lane(way_id, s, off, kind, back=False):      # a car in its lane
    l = LineString(way[way_id]); p, q = [np.array(l.interpolate(v).coords[0]) for v in (s, s + .5)]; d = (q - p) / np.hypot(*(q - p)); d = -d if back else d; n = np.array([d[1], -d[0]]); put('X_' + kind, *(p + n * off), -.16, math.degrees(math.atan2(d[1], d[0])) - 90)
for w, s, o, k, b in ((521207711, 14, 2.4, 'taxi_a', 0), (521207711, 27, 2.6, 'sedan', 0), (521207711, 58, 2.4, 'taxi_b', 0), (521207711, 40, 2.7, 'van', 1), (521207711, 66, 2.6, 'sedan', 1), (852378968, 12, 2.6, 'sedan', 0), (852378968, 30, 2.6, 'taxi_a', 1), (521232839, 40, 2.6, 'sedan', 0), (521232839, 90, 2.6, 'van', 1), (521232839, 130, 2.6, 'taxi_b', 0), (284533537, 40, 2.6, 'sedan', 0), (284533537, 90, 2.6, 'truck', 0)): lane(w, s, o, k, b)
for w, x, y, a in ((8, -30, 12.5, 190), (4, -31, 13.4, 185), (9, -46, 8.6, 20), (6, -53, 7.6, 200), (7, -12, 14, 100), (5, -11, 12.6, 95), (10, -58, 22, 250)):
    if free((x, y), .3): person(w, x, y, a)
for c0, d0 in (((-44, 14), (22, 11)), ((-77, 14.5), (-6, 3)), ((14, 39), (24, 8))):
    d1 = np.array(d0, float) / np.hypot(*d0); s1 = np.array([-d1[1], d1[0]])
    for sg in (1, -1):
        for w_ in np.arange(5, 14, .4):      # first free spot beyond the kerb
            p = np.array(c0) + s1 * sg * w_ - d1 * sg * 3.2
            if free(p, .5): signal(*p, math.atan2(*(-d1 * sg)[::-1])); break
print('MASTS', nm); ext('ExtMasts', MS, 'M_MastGrey', .7); ext('ExtMastGlass', ML, 'M_WhitePaint'); ext('ExtTotem', TT, 'M_BlackGloss'); ext('ExtTotemSign', TS, 'M_SignLit')
for w, x, y, a in ((6, -51.5, 40.5, 160), (4, -50.8, 41.6, 163), (9, -46, 34, -40), (3, -53, 33.5, 20), (8, -40, 37.5, 200)):
    if free((x, y), .3): person(w, x, y, a)
for i in range(26):      # pairs and small groups on the forecourt
    x, y, h_ = R.uniform(-80, 10), R.uniform(24, 46), R.uniform(0, 360)
    for k_ in range(R.choice((1, 2, 2, 3))):
        q = np.array([x, y]) + k_ * .75 * np.array([-math.sin(math.radians(h_)), math.cos(math.radians(h_))])
        if free(q, .6) and math.hypot(q[0] + 62, q[1] - 48) > 9: ped(*q, 0, h_ + R.uniform(-12, 12))
for i in range(46):
    x, y = R.uniform(-85, 14), R.uniform(-32, 38)
    if free((x, y), .6): ped(x, y, 0, R.uniform(0, 360))
SX = [n for n, *_ in PROPS if n.startswith('X_')]; print('OUTSIDE', 'houses', len(HOU), 'palms', sum(1 for q in PROPS if q[0].endswith('_Trunk')), 'cars', sum(1 for n in SX if 'ped' not in n))

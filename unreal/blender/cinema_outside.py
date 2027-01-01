# Around CINEGRAMA; run by cinema.py. Roads, houses and beach stand on the map; the forecourt with its paving, bollards, palms and parked cars follows mimi's photo.
EXT = []
def ext(n, b, m, sm=0): emit(n, b, m, sm); EXT.append(n)
REG = sbox(-300, -190, 300, 240); SKIP = {1339114749, 1339114750, 1364921733, 1395439966}
wide = lambda w: dict(primary=3.4 * int(w['lanes'] or 3), secondary=3.4 * int(w['lanes'] or 3), secondary_link=5, primary_link=5.5, tertiary=8, service=5.5, residential=7).get(w['kind'])
RW = [(w, way[w['id']]) for w in MAPS if not w['area'] and w['kind'] != 'building' and wide(w) and w['id'] not in SKIP and len(w['pts']) > 1]
RO_ = unary_union([LineString(p).buffer(wide(w) / 2, quad_segs=6) for w, p in RW]).intersection(REG).buffer(1.2).buffer(-1.2).difference(BLD.buffer(2.)); RO_ = unary_union([Polygon(q.exterior, [h for h in q.interiors if Polygon(h).area > 6]) for q in rings(RO_)])
HOU = [Polygon(ccw(way[w['id']])).buffer(0) for w in MAPS if w['kind'] == 'building' and w['id'] != 1364921729]; HOU = [h for h in HOU if h.geom_type == 'Polygon' and h.area > 40 and REG.contains(h) and not h.intersects(BLD) and h.intersection(RO_).area < .1 * h.area]
def big(B, g_, z, cell=70.):
    x0, y0, x1, y1 = g_.bounds
    for i in range(math.floor(x0 / cell), math.ceil(x1 / cell)):
        for j in range(math.floor(y0 / cell), math.ceil(y1 / cell)):
            for q in rings(g_.intersection(sbox(i * cell, j * cell, (i + 1) * cell, (j + 1) * cell))):
                if q.geom_type == 'Polygon' and q.area > .03: q = shapely.geometry.polygon.orient(q); B.flat([np.array(q.exterior.coords)[:-1]] + [np.array(h.coords)[:-1] for h in q.interiors], z)
GR, GP, GL_, GK, GF, GS, GC, SA, HO = [Buf() for _ in range(9)]; land = REG.difference(unary_union([RO_, BLD])); court = land.intersection(sbox(-88, 6, 100, 60)).difference(disc)
court = max(rings(court), key=lambda q: q.area); green = [Polygon(ccw(way[w['id']])).buffer(0) for w in MAPS if w['kind'] in ('garden', 'grass', 'grassland', 'pitch') and len(w['pts']) > 3]; lawn = unary_union(green).intersection(land).difference(unary_union([court, disc, *HOU])).buffer(-.2); sand = land.intersection(sbox(-300, -190, 300, -150)); pave = land.difference(unary_union([lawn, court, sand, disc]))
tilt = lambda a: shapely.affinity.rotate(a, 24, origin=(0, 0)); import shapely.affinity
bands = tilt(unary_union([sbox(-140, y - .28, 140, y + .28) for y in np.arange(-130, 131, 6.2)] + [sbox(x - .28, -140, x + .28, 140) for x in np.arange(-130, 131, 6.2)])); blobs = []
for _ in range(20):      # places where the paving was mended with cement
    c = np.array([g.uniform(-50, 55), g.uniform(20, 41)]); w = g.uniform(.4, 1.3); a = np.linspace(0, 6.28, 15)[:-1]; blobs.append(Polygon([(c[0] + w * 1.5 * g.uniform(.6, 1.1) * math.cos(h), c[1] + w * .7 * g.uniform(.6, 1.1) * math.sin(h)) for h in a]).buffer(.12).buffer(0))
blob = unary_union(blobs); pits = [(5.2, 32.0), (11.6, 25.6), (-11.8, 23.6), (-19.5, 27.), (21., 29.5), (30., 33.), (-29.5, 32.), (40., 35.), (-40., 34.)]; pit = unary_union([sbox(x - .75, y - .75, x + .75, y + .75) for x, y in pits])
big(GR, RO_, -.16); big(GP, pave, -.005); big(GL_, lawn, .02); big(SA, sand, -.3); big(GF, court.difference(unary_union([bands, blob, pit])), 0); big(GS, court.intersection(bands).difference(unary_union([blob, pit])), 0); big(GC, court.intersection(blob).difference(pit), .003); big(GL_, court.intersection(pit), -.03)
for q in rings(RO_):      # kerbs; red and white along the boulevard in front
    for h_, h in enumerate([q.exterior, *q.interiors]):
        r = np.array(h.coords)[:-1]; r = r if area(r) > 0 else r[::-1]; inner = h_ > 0; u = 0
        for a, b in zip(r, np.roll(r, -1, 0)):
            l = np.hypot(*(b - a)); m = (a + b) / 2; B = GK if (abs(m[0]) < 95 and 30 < m[1] < 47) else HO
            if l > .03: S = Side(b, a) if not inner else Side(a, b); B.poly([S.p(0, -.16, 0), S.p(l, -.16, 0), S.p(l, .02, 0), S.p(0, .02, 0)], [(u, 0), (u + l, 0), (u + l, .18), (u, .18)]); B.poly([S.p(0, .02, 0), S.p(l, .02, 0), S.p(l, .02, -.28), S.p(0, .02, -.28)], [(u, .2), (u + l, .2), (u + l, .48), (u, .48)])
            u += l
LM = Buf()
for w, p in RW:
    if w['kind'] not in ('primary', 'secondary'): continue
    l = LineString(p); n = int(w['lanes'] or 3); two = w['oneway'] != 'yes'
    for k in range(1, n):
        o = LineString(p).parallel_offset((k - n / 2) * 3.4, 'left'); s = 1.
        if o.geom_type != 'LineString': continue
        solid = two and k == n / 2
        while s + 3 < o.length:
            a, b = [np.array(o.interpolate(q).coords[0]) for q in (s, s + (8.02 if solid else 3))]; s += 8
            if RO_.buffer(-.5).contains(LineString([a, b])): LM.strip([a, b], .13, -.150)
def zebra(c, d, n=12, w=3.6):
    d = np.array(d, float) / np.hypot(*d); s = np.array([-d[1], d[0]])
    for i in range(n):
        p = np.array(c) + s * (i - (n - 1) / 2) * 1.0
        if RO_.buffer(-.3).contains(Point(*p)): LM.strip([p - d * w / 2, p + d * w / 2], .5, -.149)
zebra((-16., 53.), (1, .03), 21); zebra((38., 51.6), (1, -.05), 21)
SEA = Buf(); q = sbox(-3000, -4200, 3000, -190); big(SEA, q, -1.6, 1500.); ext('ExtSea', SEA, 'M_Sea'); FAR = Buf(); big(FAR, sbox(-900, -190, 900, 900).difference(REG), -.2, 300.); ext('ExtFar', FAR, 'M_Paving')
for n, b, m in (('ExtRoad', GR, 'M_Asphalt'), ('ExtPave', GP, 'M_Paving'), ('ExtCourt', GF, 'M_CinePave'), ('ExtBands', GS, 'M_CineBand'), ('ExtMended', GC, 'M_CineConcrete'), ('ExtLawn', GL_, 'M_Lawn'), ('ExtSand', SA, 'M_Earth'), ('ExtKerbPaint', GK, 'M_Kerb'), ('ExtKerb', HO, 'M_CineConcrete'), ('ExtLines', LM, 'M_RoadPaint')): ext(n, b, m)
exec(open(f'{ROOT}/blender/street_details.py').read()); street_details(RO_, unary_union([pave, court]).difference(pit), -.16, 0, (0, 42), 95.)
HW, HG, HR_, HB = [Buf() for _ in range(4)]      # houses of the corniche: white villas and low blocks with balconies
for h in HOU:
    r = np.array(h.exterior.coords)[:-1] if h.exterior.is_ccw else np.array(h.exterior.coords)[::-1][:-1]; near = h.centroid.y > 40; H_ = float(g.choice((6.8, 10.0, 13.2), p=(.55, .3, .15))) if h.area < 700 else 16.4 if h.centroid.y > 0 else 10.; c_ = (1, 0, float(g.uniform(.72, 1))); HR_.flat([r], H_ - .5)
    for a, b in zip(r, np.roll(r, -1, 0)):
        l = np.hypot(*(b - a))
        if l < .3: continue
        S = Side(a, b); S.quad(HW, 0, l, 0, H_, 0, c_); S.box(HW, 0, l, H_ - .12, H_, 0, .08, c_); n = int(l / 3.4); bal = l > 9 and near and g.random() < .6
        for i in range(n):
            x = l * (i + .5) / n
            for z in np.arange(.9, H_ - 2, 3.2):
                up = z > 2 and bal; z0 = z - .85 if up else z; S.quad(HG, x - .7, x + .7, z0, z + 1.4, .015, (1, 0, float(g.random()))); [S.box(HB, x + q, x + q + .07, z0, z + 1.4, 0, .06, (1, 0, .9)) for q in (-.74, -.035, .67)]; S.box(HB, x - .8, x + .8, z + 1.4, z + 1.5, 0, .12, (1, 0, .9))
        if bal:
            for z in np.arange(4.1 - .85, H_ - 2, 3.2): S.box(HW, .5, l - .5, z - .2, z, 0, 1.3, c_); S.box(HW, .5, l - .5, z, z + .9, 1.2, 1.3, c_)
for n, b, m in (('ExtHouses', HW, 'M_Facade'), ('ExtHouseGlass', HG, 'M_WindowGlass'), ('ExtHouseFrames', HB, 'M_FrameWhite'), ('ExtHouseRoof', HR_, 'M_CineConcrete')): ext(n, b, m)
# ------------------------------------------------ bollards, bins, rack
BO, SH, BI = Buf(), Buf(), Buf(); edge = LineString([(x, max([y for y in np.arange(20, 60, .1) if court.contains(Point(x, y))] or [0])) for x in np.arange(-60, 56, 1.)]); nb = 0
for s in np.arange(0, edge.length, 1.62):
    p = np.array(edge.interpolate(s).coords[0]) - (0, 2.2)
    if abs(p[0] + .2) < 1.6 or not court.buffer(-.4).contains(Point(*p)): continue
    lathe(BO, p, [(.155, 0), (.155, .74), (.14, .79), (.10, .81), (0, .815)], 20, (1, 0, float(g.uniform(.7, 1)))); nb += 1
for x, y in ((-9.6, 11.2), (10.4, 11.4), (-22, 36.5), (18, 36.5)): lathe(BI, (x, y), [(.2, .25), (.24, .85), (.25, .87), (.21, .87), (.18, .4), (0, .4)], 18); tube(BI, [(x, y, 0), (x, y, .3)], .04, 8)
for i in range(4): x = -11.2 - i * .8; tube(BI, [(x, 11.4, 0), (x, 11.4, .55)] + [(x, 11.4 + .3 * (1 - math.cos(a)), .55 + .3 * math.sin(a)) for a in np.linspace(.3, math.pi - .3, 7)] + [(x, 12.0, .55), (x, 12.0, 0)], .025, 8)
def blades(p, r, h, n):
    for _ in range(n): a, q = g.uniform(0, 6.28), g.random(2); o = np.array([p[0] + r * q[0] ** .5 * math.cos(a), p[1] + r * q[0] ** .5 * math.sin(a), -.03]); d = np.array([*g.normal(0, .3, 2), 1.]); t = np.array([math.cos(a + 1.5), math.sin(a + 1.5), 0]) * .012; k = h * g.uniform(.5, 1.1); SH.poly([o - t, o + t, o + d * k * .6 + t * .7, o + d * k], [(0, 0), (1, 0), (1, 1), (0, 1)], (1, 0, float(g.random() * .4)))
[blades(p, .75, .22, 900) for p in pits]
# ------------------------------------------------ fan palms (Washingtonia): stiff pleated fans on thorny stalks, a skirt of dry ones below
def fanpalm(name, seed, H, nl=36):
    r = np.random.default_rng(seed); Lf, Tk = Buf(), Buf(); zt = np.linspace(0, H, int(H / .12)); lean = lambda z: .035 * H * np.sin(z / H * 1.5 + seed); tube(Tk, np.stack([lean(zt) - lean(0), 0 * zt, zt], 1), .155 * (1 + .04 * (np.arange(len(zt)) % 2) + .55 * np.exp(-zt / .3)) + .035 * np.clip((zt - H + 1.1) / 1.1, 0, 1), 16); top_ = np.array([lean(H) - lean(0), 0, H])
    for i in range(nl):
        t = i / nl; dry = t > .84; el = (1.35 - 1.9 * t if not dry else -.75 - .55 * r.random()) + r.normal(0, .08); az = i * 2.39996 + r.normal(0, .12); d = np.array([math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)]); L = r.uniform(.85, 1.15) * (.7 if dry else 1); base = top_ + (0, 0, .12 - .5 * t); pts = [base]
        for k in range(8): pts.append(pts[-1] + d * L / 8); d = d - (0, 0, .035); d /= np.linalg.norm(d)
        tube(Lf, pts, np.linspace(.024, .012, 9), 5, (1, 0, .55 if not dry else 1.)); c = pts[-1]; side = np.cross(d, (0, 0, 1.)); side /= np.linalg.norm(side); up = np.cross(side, d); ns = 34; R_ = r.uniform(.72, .92) * (.8 if dry else 1); shade = .95 if dry else float(r.uniform(0, .35) + .25 * max(0, t - .5)); fold = .34 if dry else .16
        for k in range(ns):
            a0, a1 = [(-2.35 + 4.7 * q / ns) * (.55 if dry else 1) for q in (k, k + 1)]; am = (a0 + a1) / 2; rad = lambda a: d * math.cos(a) + side * math.sin(a); cup = lambda a, q: up * (fold * q * q * abs(math.sin(a)) - .10 * q * q * (1 + math.cos(a)) * .5); ln = R_ * (1 - .16 * abs(am) / 2.35) * r.uniform(.93, 1.05); m1 = .56; rib = up * .018
            p0, p1 = c + rad(a0) * ln * m1 + cup(a0, m1), c + rad(a1) * ln * m1 + cup(a1, m1); pm = c + rad(am) * ln * m1 + cup(am, m1) + rib; q8 = c + rad(am) * ln * .85 + cup(am, .85) + (0, 0, -.03 * ln); w_ = np.cross(rad(am), up) * .014; tip = c + rad(am) * ln + cup(am, 1.) + (0, 0, -(.10 + .10 * r.random()) * ln - (.1 if dry else 0)); cc = (1, 0, min(1, shade + float(r.uniform(-.05, .08))))
            for q in ([c, p0, pm], [c, pm, p1], [p0, q8 - w_, q8, pm], [pm, q8, q8 + w_, p1], [q8 - w_, tip, q8], [q8, tip, q8 + w_]): Lf.poly(q, [(0, 0)] * len(q), cc)
    emit(name + '_Leaves', Lf, 'M_CineFan', world=True); emit(name + '_Trunk', Tk, 'M_FanTrunk', .9, world=True)
[fanpalm(f'P_Fan{i}', 3 + i, h) for i, h in ((1, 6.9), (2, 5.7), (3, 6.3))]
def palm(x, y, k, s=1.): a = R.uniform(0, 360); [put(f'P_Fan{k}{q}', x, y, -.03, a, s) for q in ('_Leaves', '_Trunk')]
[palm(x, y, k, s) for (x, y), k, s in zip(pits, (1, 2, 3, 2, 3, 1, 1, 2, 3), (1., 1., 1., .95, 1.05, .95, 1.05, 1., .95))]
free = lambda p, m=1.: not RO_.buffer(m).contains(Point(*p)) and not BLD.buffer(1.).contains(Point(*p)) and not any(h.buffer(1).contains(Point(*p)) for h in HOU)
MS, ML, TT = Buf(), Buf(), Buf()
def mast(x, y, a, h=9.):
    d = np.array([math.cos(a), math.sin(a), 0]); p = np.array([x, y, 0.]); lathe(MS, (x, y), [(.16, 0), (.16, .5), (.10, .55), (.10, .9)], 14); tube(MS, [p, p + (0, 0, h * .75)] + [p + d * 1.9 * (1 - math.cos(q)) + (0, 0, h * .75 + h * .25 * math.sin(q)) for q in np.linspace(.25, 1.5, 7)], [.085, .06] + [.05] * 7, 12); e = p + d * 2.2 + (0, 0, h); box(MS, e[:2], .75, .26, h - .05, h + .07, a); box(ML, e[:2], .6, .2, h - .065, h - .05, a)
nm = np_ = 0; done = []
for q in rings(RO_):
    for g_ in [q.exterior, *q.interiors]:
        for j, s_ in enumerate(np.arange(8, g_.length, 13.)):
            p = np.array(g_.interpolate(s_).coords[0]); n_ = min((np.array([math.cos(a), math.sin(a)]) for a in np.linspace(0, 6.28, 25)[:-1]), key=lambda v: -RO_.distance(Point(*(p - v * 1.3)))); o = p - n_ * 1.3
            if not (-200 < o[0] < 200 and -60 < o[1] < 170) or not free(o, .7) or any(np.hypot(*(o - q_)) < 9 for q_ in done) or (abs(o[0]) < 26 and o[1] < 47): continue
            done.append(o)
            if j % 2 == 0: mast(*o, math.atan2(n_[1], n_[0])); nm += 1
            else: palm(*o, R.randint(1, 3), R.uniform(.9, 1.15)); np_ += 1
for n, b, m, s in (('ExtBollards', BO, 'M_WhiteClad', .7), ('ExtBins', BI, 'M_GreyMetal', .9), ('ExtMasts', MS, 'M_MastGrey', .7), ('ExtMastGlass', ML, 'M_WhitePaint', 0), ('ExtShrubs', SH, 'M_PalmLeaf', 0)): ext(n, b, m, s)
# ------------------------------------------------ cars and people
kinds = ('sedan', 'sedan', 'taxi_a', 'sedan', 'van', 'sedan', 'sedan', 'taxi_b')
for sg in (1, -1):      # parked along the wings, noses to the wall
    for i in range(12):
        x = sg * (13.2 + i * 2.75)
        if R.random() < .22 and i > 1: continue
        a = math.degrees(math.atan2(-1, .012 * x)); put('X_' + ('sedan' if i < 2 else R.choice(kinds)), x, yf(x) + 6.4, 0, a - 90 + R.uniform(-2, 2) + (180 if R.random() < .3 else 0))
def lane(wid, s, k, kind, back=False):
    l = LineString(way[wid]); s = min(s, l.length - 1); p, q = [np.array(l.interpolate(v).coords[0]) for v in (s, s + .5)]; d = (q - p) / np.hypot(*(q - p)); d = -d if back else d; n = np.array([d[1], -d[0]]); put('X_' + kind, *(p + n * k), -.16, math.degrees(math.atan2(d[1], d[0])) - 90)
for a in ((1364921732, 8, 5.1, 'sedan', 0), (1364921732, 22, 1.7, 'taxi_a', 0), (1364921732, 118, 5.1, 'van', 0), (1364921732, 112, 5.1, 'taxi_b', 1), (1364921732, 20, 1.7, 'sedan', 1), (1364921734, 20, 1.7, 'sedan', 0), (1364921734, 40, 5.1, 'sedan', 1), (39390955, 40, 1.7, 'sedan', 0), (252838710, 20, 1.7, 'taxi_a', 0), (1364921731, 25, 0, 'sedan', 0)): lane(*a)
for w, x, y, a in ((8, -5.2, 27.2, -96), (4, -4.2, 27.3, -92), (7, -8.6, 28.6, -70), (2, -9.6, 28.4, -74), (6, -3.7, 19.4, 84), (10, -2.7, 19.0, 88), (9, 14.0, 21.5, -40), (3, -14.5, 21.8, 160), (4, -7.6, 12.6, 95), (7, 3.0, 30.8, 200), (10, 12.6, 30.6, 10)): person(w, x, y, a)
for i in range(30):
    x, y, h_ = R.uniform(-45, 45), R.uniform(14, 40), R.uniform(0, 360)
    if math.hypot(x, y - YC) < 9 or abs(y - yf(x) - 6.4) < 3.2 or not court.buffer(-1).contains(Point(x, y)) or math.hypot(x, y - 48) < 14: continue
    for k_ in range(R.choice((1, 2, 2, 3))): ped(x - k_ * .75 * math.sin(math.radians(h_)), y + k_ * .75 * math.cos(math.radians(h_)), 0, h_ + R.uniform(-10, 10))
for i in range(60):
    p = (R.uniform(-170, 170), R.uniform(-40, 130))
    if free(p, .8) and not court.contains(Point(*p)): ped(*p, 0, R.uniform(0, 360))
for x, y in ((-7.4, -1.2), (-2, -1), (3, -3.2), (5.5, 2), (-6.5, -2.8)): ped(x, y, FZ, R.uniform(0, 360))
print('OUTSIDE', 'houses', len(HOU), 'bollards', nb, 'masts', nm, 'palms', np_, 'cars', sum(1 for q in PROPS if q[0].startswith('X_') and 'ped' not in q[0]))

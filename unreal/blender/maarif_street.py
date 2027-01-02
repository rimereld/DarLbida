# Boulevards, medians, trees, blue lamps, traffic and houses round the Twin Center; run by maarif.py
EXT, TOWN = [], []; g = np.random.default_rng(33)
def ext(n, b, m, sm=0): b.f and (emit(n, b, m, sm), EXT.append(n))
exec(part('market_street.py', 'def big(', 'GR, GP')); REG = sbox(-330, -215, 300, 485).union(sbox(-775, -115, -329, 150))
half = dict(primary=lambda w: 1.65 * int(w['lanes'] or 4), secondary=lambda w: 6.8, tertiary=lambda w: 4.6, residential=lambda w: 3.7, unclassified=lambda w: 3.7, living_street=lambda w: 3.2)
WY = [(w, LineString(way[w['id']])) for w in MAPS if w['kind'] in half and len(w['pts']) > 1 and not w['tunnel']]
HOU = []
for w in MAPS:
    if w['kind'] == 'building' and w['id'] not in (97667268, 75698627, 416499076, 416499077, 416499078, 1312281231, 417872284) and len(w['pts']) > 3:
        p = Polygon(way[w['id']]).buffer(0)
        if p.geom_type == 'Polygon' and p.area > 45 and REG.contains(p): HOU.append((w, p))
SOLID = unary_union([HULL, hp_, *[p for _, p in HOU]]); ROAD = unary_union([l.buffer(half[w['kind']](w), cap_style=1, quad_segs=5) for w, l in WY]).difference(SOLID.buffer(2.4)).buffer(2.2).buffer(-2.2).buffer(-1.1).buffer(1.1).intersection(REG)
ROAD = unary_union([Polygon(q.exterior, [h for h in q.interiors if Polygon(h).area > 14]) for q in rings(ROAD) if q.area > 80]); land = REG.difference(ROAD)
L1, L2 = [LineString(way[i]) for i in (407176687, 407176689)]; BED = Polygon([*way[407176687], *way[407176689]]).buffer(0).difference(unary_union([L1.buffer(6.7), L2.buffer(6.7), Point(50, 40).buffer(26), *[l.buffer(half[w['kind']](w) + 1) for w, l in WY if w['id'] not in (407176687, 407176689) and w['kind'] in ('tertiary', 'secondary')]]))
CUTS = [L1.interpolate(d).buffer(9.5) for d in (42, 128, 290)]; BED = BED.difference(unary_union([shapely.affinity.scale(c, .28, 1.3) for c in CUTS])); BED = unary_union([q for q in rings(BED) if q.area > 8]).intersection(REG).buffer(-.3).buffer(.3)
ROAD = ROAD.difference(BED); land = REG.difference(ROAD); MEDIAN, BED = BED, BED.buffer(-.28)
PARKS = unary_union([Polygon(way[w['id']]).buffer(0) for w in MAPS if w['kind'] in ('park', 'garden') and len(w['pts']) > 3]).intersection(land).buffer(-.3)
GR, GP, GC, GB, KB, FAR, PT = [Buf() for _ in range(7)]; big(GR, ROAD, 0); big(GP, land.difference(BED).difference(HULL).difference(PARKS), .14); big(GC, COURT, .14, 20.); big(GB, unary_union([BED, PARKS]), .17, 30.); big(FAR, sbox(-900, -800, 900, 1000).difference(REG), -.05, 200.)
for q in rings(ROAD):
    for h_, h in enumerate([q.exterior, *q.interiors]):
        r = np.array(h.coords)[:-1]; r = r if area(r) > 0 else r[::-1]; u = 0
        for a, b in zip(r, np.roll(r, -1, 0)):
            l = np.hypot(*(b - a))
            if l > .03: S = Side(b, a) if h_ == 0 else Side(a, b); KB.poly([S.p(0, 0, 0), S.p(l, 0, 0), S.p(l, .15, 0), S.p(0, .15, 0)], [(u, 0), (u + l, 0), (u + l, .15), (u, .15)]); KB.poly([S.p(0, .15, 0), S.p(l, .15, 0), S.p(l, .15, -.25), S.p(0, .15, -.25)], [(u, .2), (u + l, .2), (u + l, .45), (u, .45)])
            u += l
# ------------------------------------------------ road paint
BUSYX = [Point(60, 30), Point(262, -115), Point(-100, 24), Point(100, 12), Point(-642, 42), Point(-522, 23)]; junction = unary_union([p.buffer(r_) for p, r_ in zip(BUSYX, (38, 34, 20, 20, 20, 14))]).union(unary_union([l.buffer(half[w['kind']](w) + 1.5) for w, l in WY if w['kind'] in ('tertiary', 'residential', 'unclassified')]))
def dash(a, b, w=.13, k=1.): S = Side(a, b); c_ = tuple(np.array((.37, .36, .33)) * g.uniform(.6, 1.)); q = [(*S.p(0, 0, -w / 2)[:2], .005), (*S.p(S.l, 0, -w / 2)[:2], .005), (*S.p(S.l, 0, w / 2)[:2], .005), (*S.p(0, 0, w / 2)[:2], .005)]; q = q if area(np.array(q)[:, :2]) > 0 else q[::-1]; PT.poly(q, [(0, 0)] * 4, c_)
def along(l, off, d): p, q = np.array(l.interpolate(d).coords[0]), np.array(l.interpolate(min(d + .5, l.length)).coords[0]); p, q = (p, q) if d + .5 < l.length else (np.array(l.interpolate(d - .5).coords[0]), p); t = (q - p) / max(np.hypot(*(q - p)), 1e-6); return np.array(l.interpolate(d).coords[0]) + np.array((t[1], -t[0])) * off, t      # off = to the right of travel
MAIN = [(w, l) for w, l in WY if w['kind'] in ('primary', 'secondary') and l.length > 9]
for w, l in MAIN:
    one = w['oneway'] == 'yes'; offs = ([-3.3, 0, 3.3] if int(w['lanes'] or 4) == 4 else [-1.65, 1.65]) if one else [-6.6, -3.3, 3.3, 6.6] if w['kind'] == 'primary' else [-3.4, 3.4]
    for o in offs:
        for d in np.arange(1, l.length - 3, 8.2):
            a, b = along(l, o, d)[0], along(l, o, d + 3)[0]; m = Point(*((a + b) / 2)); ROAD.buffer(-.6).contains(m) and not junction.contains(m) and dash(a, b)
    if not one:
        for d in np.arange(.5, l.length - 4, 4.2): a, b = along(l, 0, d)[0], along(l, 0, d + 4.1)[0]; m = Point(*((a + b) / 2)); ROAD.contains(m) and not junction.contains(m) and dash(a, b, .16)
ZB = []
def zebra(c, ang, width):      # bars across a road of this width; ang = direction of traffic
    t = np.array((math.cos(ang), math.sin(ang))); n = np.array((-t[1], t[0])); ZB.append(LineString([np.array(c) - n * width / 2, np.array(c) + n * width / 2]).buffer(4.6, cap_style=2))
    for o in np.arange(-width / 2 + .6, width / 2 - .3, 1.05): a = np.array(c) + n * o; ROAD.buffer(-.2).contains(Point(*a)) and dash(a - t * 1.6, a + t * 1.6, .5)
for l, d in ((L1, 42), (L2, L2.length - 40), (L1, 128), (L2, L2.length - 126), (L1, 290), (L2, L2.length - 300)): p, t = along(l, 0, d); zebra(p, math.atan2(t[1], t[0]), 14)
MS = LineString([(-770, 67), (-655, 43), (-548, 27), (-398, 14), (-240, 13), (-107, 24), (-9, 36)]); [zebra(along(MS, 0, MS.project(Point(x, 20)))[0], .09, 20.5) for x in (-70, -128, -622)]
PT, PTD = halves(PT)
for n, b, m in (('ExtRoad', GR, 'M_Asphalt'), ('ExtPaintDark', PTD, 'M_VCMatte'), ('ExtPave', GP, 'M_MktPave'), ('ExtCourt', GC, 'M_TwinPave'), ('ExtBed', GB, 'M_HomeLawn'), ('ExtKerb', KB, 'M_CineConcrete'), ('ExtFar', FAR, 'M_Paving'), ('ExtPaint', PT, 'M_RoadPaint')): ext(n, b, m)
exec(open(f'{ROOT}/blender/street_details.py').read()); street_details(ROAD, land.difference(BED).difference(HULL).difference(PARKS), 0, .14, (-70, 40), 70.); street_details(ROAD, land.difference(BED).difference(HULL).difference(PARKS), 0, .14, (-615, 35), 60., seed=8, tag='2')
# ------------------------------------------------ houses: the mapped ones, and blocks of flats where the map is empty
BIG_ = unary_union([l for w, l in MAIN]); CEN = Point(0, 10); HOT = Point(-612, 10); near_main = lambda p: p.distance(BIG_) < 36 or p.distance(CEN) < 115 or p.distance(HOT) < 75; nb = 0; KIND = ('hr', 'deco', 'hr', 'grid')
shop0 = shop; SHOPN = (('HWAYEJ ZWINA', 'clothes'), ('SEBBAT W SAFI', 'shoes'), ('TILIFOUN SHOP', 'phones'), ('PARFUMERIE RIHA', 'perfume'), ('SSAK DYALI', 'bags'), ('HLIWAT LKHIR', 'sweets'), ('LIBRAIRIE KTABI', 'books'), ('CAFTAN LALLA', 'clothes'), ('SPORT CASA', 'shoes'), ('DHEB W LOUIZ', 'perfume')); sk = [0]
def shop(S, x0, x1, z0, z1, r, tone):      # the shops people walk past get windows one can look into
    m = np.array(S.p((x0 + x1) / 2, 0)[:2]); near = min(np.hypot(*(m - q)) for q in ((-60, 30), (0, 20), (-610, 20), (-170, 280))) < 78; faces_road = near and ROAD.distance(Point(*(m + S.n * 4))) < 6
    if not faces_road or r.random() < .30 or x1 - x0 < 1.7: return shop0(S, x0, x1, z0, z1, r, tone)
    a, b, t = x0 + .25, x1 - .25, z1 - 1.05; S.hole(FB['Wall'], x0, x1, z0, z1, a, b, z0, t, .35, (1, 0, tone)); nm, kd = SHOPN[sk[0] % 10]; sk[0] += 3 if sk[0] % 2 else 1; k = CV[int(gv.integers(len(CV)))]; S.box(FB['Frame'], a, b, z0, z0 + .4, -.45, -.28, (1, 0, .3)); [S.box(FB['Frame'], q - .03, q + .03, z0 + .4, t, -.40, -.30, (1, 0, .3)) for q in (a + .03, b - .03)]; vitrine(S, a, b, z0 + .4, t, .36, kd); S.box(TB, x0 + .1, x1 - .1, z1 - .98, z1 - .30, 0, .14, tuple(v * .8 for v in k)); lum = sum(k) / 3; write(TB, S, nm, (x0 + x1) / 2, z1 - .64, .30, .12, (.72, .69, .62) if lum < .36 else (.05, .04, .04), sk[0] % 4, (x1 - x0) * .8)
    if r.random() < .35: w = r.uniform(.9, 1.3); q = [S.p(a, t - .30, w), S.p(b, t - .30, w), S.p(b, t + .05, .02), S.p(a, t + .05, .02)]; cc = (r.random() * .54, r.random() * .7, .5); u = [(0, 0), (b - a, 0), (b - a, w), (0, w)]; FB['Shop'].poly(q, u, cc); FB['Shop'].poly(q[::-1], u, cc); S.quad(FB['Shop'], a, b, t - .5, t - .30, w, cc)
WALLS = {k: Buf() for k in ('White', 'Cream', 'Ochre', 'Pink')}
def house(p, fl, sd):
    r = ccw(Polygon(p.exterior).simplify(.45).exterior.coords); r = r[np.hypot(*(r - np.roll(r, -1, 0)).T) > .5]
    if len(r) < 3: return 0
    FB['Wall'] = WALLS[('White', 'Cream', 'White', 'Cream', 'Ochre', 'White', 'Pink')[int(g.integers(7))]]
    building(r, 500 + sd, fl, 'grid' if fl > 11 else KIND[int(g.integers(4))], ground=4.6, fh=3.15, tone=float(g.uniform(.6, 1)), setback=1 if fl > 6 and p.area > 320 and g.random() < .5 else 0); return 1
for w, p in HOU:
    if near_main(p): nb += house(p, max(2, min(18, int(float(w['levels'] or (g.choice((6, 7, 7, 8)) if p.distance(BIG_) < 30 else g.choice((3, 4, 5, 6))))))), nb)
free_ = land.difference(unary_union([ROAD.buffer(3.6), HULL.buffer(9), hp_.convex_hull.buffer(5), Point(-615, 17).buffer(17), PARKS.buffer(3), BED.buffer(3), *[p.buffer(.25) for _, p in HOU], Point(-13, 64).buffer(13), sbox(-30, 40, 10, 80), sbox(-78, -12, 96, 46)])).buffer(-1.5).buffer(1.5); ni = 0
for f in rings(free_):
    if f.geom_type != 'Polygon' or f.area < 220 or not near_main(f): continue
    mr = np.array(f.minimum_rotated_rectangle.exterior.coords); e = mr[1] - mr[0]; a_ = math.atan2(e[1], e[0]); c_ = f.centroid; fr = shapely.affinity.rotate(f, -a_, origin=c_, use_radians=True); x0, y0, x1, y1 = fr.bounds; nx, ny = max(1, round((x1 - x0) / 19)), max(1, round((y1 - y0) / 17))
    for i in range(nx):
        for j in range(ny):
            for p in rings(fr.intersection(sbox(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, x0 + (x1 - x0) * (i + 1) / nx, y0 + (y1 - y0) * (j + 1) / ny))):
                if p.geom_type != 'Polygon' or p.area < 75 or p.distance(fr.exterior) > 1: continue
                p = shapely.affinity.rotate(p, a_, origin=c_, use_radians=True)
                if near_main(p): ni += house(p, int(g.choice((6, 7, 7, 8)) if p.distance(BIG_) < 30 else g.choice((4, 5, 6))), 400 + ni)
for k, b in [*[(k, b) for k, b in FB.items() if k != 'Wall'], *WALLS.items()]: b.f and (emit('F_' + k, b, FM.get(k, 'M_Casa' + k)), TOWN.append('F_' + k))
# ------------------------------------------------ petrol station on its island
ST_B = Buf(); c0 = np.array((-13., 64.)); [box(ST_B, c0 + (x, y), .35, .35, .14, 4.4, .1, (.55, .54, .52)) for x in (-3, 3) for y in (-1.5, 1.5)]; box(ST_B, c0, 9.5, 6.4, 4.4, 5.3, .1, (.50, .49, .46)); box(ST_B, c0, 9.6, 6.5, 4.6, 5.0, .1, (.02, .12, .30)); [(box(ST_B, c0 + (x, 0), 1.0, .5, .14, 1.9, .1, (.40, .40, .39)), box(ST_B, c0 + (x, 0), 1.04, .54, 1.2, 1.65, .1, (.02, .12, .30))) for x in (-1.6, 1.6)]; ext('ExtFuel', ST_B, 'M_VCSatin')
# ------------------------------------------------ sky-blue lamp posts and traffic lights of Casablanca
BL = (.10, .26, .50); LA = Buf(); lathe(LA, (0, 0), [(.17, 0), (.17, .04), (.11, .06), (.105, 1.2), (.085, 1.25), (.055, 8.6)], 14, BL); tube(LA, [(0, 0, 8.5), (0, .25, 9.1), (0, .9, 9.45), (0, 1.9, 9.6)], [.055, .05, .045, .04], 10, BL); box(LA, (0, 2.2), .28, .80, 9.53, 9.66, 0, (.42, .42, .40)); box(LA, (0, 2.2), .22, .64, 9.50, 9.53, 0, (.72, .71, .66)); box(LA, (0, 0), .14, .02, .5, .95, 0, (.07, .18, .36)); emit('P_BlueLamp', LA, 'M_VCSatin', .7, world=True)
SI = Buf(); lathe(SI, (0, 0), [(.16, 0), (.16, .04), (.10, .07), (.075, 5.6), (0, 5.65)], 14, (.46, .46, .45)); tube(SI, [(0, 0, 5.4), (0, 2.5, 5.75), (0, 5.2, 5.85)], [.06, .05, .04], 10, (.46, .46, .45))
for y, z in ((5.0, 5.35), (.16, 2.9)):
    box(SI, (0, y), .30, .30, z - .55, z + .55, 0, (.50, .17, .012))
    for k, c_ in enumerate(((.5, .02, .01), (.10, .06, .01), (.01, .07, .03))): zc = z + .34 - .34 * k; SI.poly([(-.152, y + .115 * math.cos(a), zc + .115 * math.sin(a)) for a in np.linspace(6.283, 0, 17)[:-1]], [(0, 0)] * 16, c_); tube(SI, [(-.15, y, zc + .03), (-.30, y, zc + .03)], .135, 10, (.35, .12, .01))
emit('P_MaarifSignal', SI, 'M_VCSatin', .7, world=True)
def side_points(l, off, st, d0=10.):      # places along a road, off metres to the right of it
    for d in np.arange(d0, l.length - 4, st): p, t = along(l, off, d); yield p, math.degrees(math.atan2(t[1], t[0]))
LP = []
def post(n, p, a, zmin=.14):
    if land.buffer(-.25).contains(Point(*p)) and not SOLID.buffer(.8).contains(Point(*p)) and not junction.buffer(-3).contains(Point(*p)) and all(np.hypot(*(p - q)) > 5 for q in LP) and all(math.hypot(p[0] - v['eye'][0], p[1] - v['eye'][1]) > 9 for v in P['shots'].values()): LP.append(p); put(n, *p, .14, a)
for l in (L1, L2): [post('P_BlueLamp', p, a) for p, a in side_points(l, 7.3, 29.)]
for w, l in MAIN:
    if w['oneway'] != 'yes': [post('P_BlueLamp', p, a + s) for o, s in ((half[w['kind']](w) + .7, 0), (-half[w['kind']](w) - .7, 180)) for p, a in side_points(l, o, 29., 6.)]
for l, d in ((L2, L2.length - 46), (L1, 300), (L2, L2.length - 306)): p, t = along(l, 7.4, d); put('P_MaarifSignal', *p, .14, math.degrees(math.atan2(t[1], t[0])))
# ------------------------------------------------ green: clipped balls and red flowers on the medians, date and fan palms, street trees
exec(open(f'{ROOT}/blender/bushes.py').read()); bushes()
emit_, emit = emit, (lambda n, b, m, *a: raw(n, b, m)); feather('P_Date', 5, 6.6, .27, 76, 3.9, 1.35, 1.7, .55, .024); feather('P_Queen', 9, 9.2, .135, 26, 3.5, 1.30, 2.1, .62, .026, False); emit = emit_; TREES = []; FLW = Buf()
def tr(n, x, y, s=1.):
    if any(math.hypot(x - a, y - b) < 3.2 for a, b in TREES) or any(math.hypot(x - q[0], y - q[1]) < 1.6 for q in LP) or any(math.hypot(x - v['eye'][0], y - v['eye'][1]) < 7 for v in P['shots'].values()): return
    TREES.append((x, y)); [put(n + e, x, y, .15, float(g.uniform(0, 360)), s * {'X_ficus': 5.6, 'X_FanPalm': 11.}.get(n, 1)) for e in (('_Leaves', '_Trunk') if n.startswith('P_') else ('',))]
def bush(x, y, d, h, z=.15): put(f'P_Bush{int(g.integers(1, 4))}', x, y, z, float(g.uniform(0, 360)), [d, d, h])
MID = LineString([(np.array(L1.interpolate(t, True).coords[0]) + np.array(L2.interpolate(1 - t, True).coords[0])) / 2 for t in np.linspace(0, 1, 40)]); k = 0
for d in np.arange(4, MID.length, 2.6):
    p = np.array(MID.interpolate(d).coords[0]); k += 1
    if not BED.buffer(-.4).contains(Point(*p)) or any(math.hypot(*(p - np.array(v['eye'][:2]))) < 4 for v in P['shots'].values()): continue
    if k % 9 == 0: tr('P_Date', *p, float(g.uniform(.7, .95)))
    elif k % 3 == 0: tube(FLW, [(*p, .1), (*(p + .03), 1.25)], .035, 6, (.10, .065, .035)); bush(*p, .95, .85, 1.1); bush(*p, 1.1, .6)
    else: bush(*p, float(g.uniform(1.0, 1.5)), float(g.uniform(.45, .8)))
    for _ in range(26):      # geraniums
        q = p + g.normal(0, .8, 2)
        if BED.contains(Point(*q)): z = .20 + g.uniform(.05, .28); s = g.uniform(.03, .06); a = g.uniform(0, 3.14); u = np.array((math.cos(a), math.sin(a), 0)) * s; v = np.array((-math.sin(a) * .5, math.cos(a) * .5, .8)) * s; o = np.array((*q, z)); c_ = (.45, .02, .02) if g.random() < .8 else (.48, .16, .20); FLW.poly([o - u - v, o + u - v, o + u + v, o - u + v], [(0, 0)] * 4, c_); FLW.poly([o - u + v, o + u + v, o + u - v, o - u - v], [(0, 0)] * 4, c_)
ext('ExtFlowers', FLW, 'M_VCMatte')
WALK = land.difference(BED).difference(PARKS).difference(SOLID.buffer(2.2))
for l, o, st, kd in ((L1, 8.6, 13., 'P_Queen'), (L2, 8.6, 11.5, 'X_ficus'), (MS, 11.6, 12., 'P_Queen'), (MS, -11.6, 14., 'P_Queen')):
    for p, a in side_points(l, o, st, 5.): WALK.contains(Point(*p)) and not junction.buffer(-4).contains(Point(*p)) and tr(kd if g.random() < .85 else 'P_Queen', *p, float(g.uniform(.75, 1.1)) * (.75 if kd == 'X_ficus' else 1))
for x, y in ((-30, 14), (-24, 17), (-16, 16), (-3, 18), (12, 20), (18, 17), (33, 21), (46, 19), (56, 15), (62, 9), (-40, 11), (-46, 4), (15, -2), (15, -14), (14, -26)): (not Polygon(TW_).union(Polygon(TE_)).buffer(1.5).contains(Point(x, y)) and not POD.buffer(1).contains(Point(x, y))) and (ROAD.contains(Point(x, y)) or tr('P_Queen' if g.random() < .75 else 'P_Date', x, y, float(g.uniform(.8, 1.1))))
for _ in range(90):
    x, y = float(g.uniform(-330, 300)), float(g.uniform(-215, 485)); PARKS.contains(Point(x, y)) and tr('X_ficus', x, y, float(g.uniform(.8, 1.2)))
# ------------------------------------------------ traffic: jammed at the lights, as in the photos; Casablanca's red petits taxis
CARS = []; EYES = [v['eye'] for v in P['shots'].values()]; KINDS = ('sedan', 'taxi_a', 'sedan', 'van', 'taxi_b', 'sedan', 'taxi_a')
def car(p, a, k=None):
    if any(z.contains(Point(*p)) for z in ZB) or any(np.hypot(*(p - q)) < 5.6 and abs((p - q) @ np.array((math.cos(math.radians(a)), math.sin(math.radians(a))))) > 1.9 or np.hypot(*(p - q)) < 2.3 for q in CARS) or any(math.hypot(p[0] - e[0], p[1] - e[1]) < 6.5 for e in EYES) or not ROAD.buffer(-1.2).contains(Point(*p)): return
    CARS.append(p); put('X_' + (k or KINDS[int(g.integers(len(KINDS)))]), *p, 0, a - 90)
for w, l in MAIN:
    one = w['oneway'] == 'yes'; z_ = l in (L1, L2) or l.equals(L1) or l.equals(L2)
    for o, s in ([(-4.9, 0), (-1.6, 0), (1.65, 0), (4.9, 0)] if one else [(1.7, 0), (5.0, 0), (-1.7, 180), (-5.0, 180)]):
        d = g.uniform(2, 9)
        while d < l.length - 3:
            p, t = along(l, o + g.uniform(-.2, .2), d); far = min(np.hypot(*(p - q)) for q in ((0, 30), (-130, 260), (-600, 30))); dens = 0 if far > 170 else (.62 if np.hypot(*(p - (40, 45))) < 80 else .34) if z_ else .20; g.random() < dens and p.tolist() and far < 170 and car(p, math.degrees(math.atan2(t[1], t[0])) + s + g.uniform(-1.5, 1.5)); d += g.uniform(6.2, 9.5)
for w, l in WY:      # parked at the kerb of side streets
    if w['kind'] in ('tertiary', 'residential', 'unclassified') and (l.distance(CEN) < 90 or l.distance(HOT) < 60):
        for o, s in ((half[w['kind']](w) - 1.25, 0), (-half[w['kind']](w) + 1.25, 180)):
            for d in np.arange(9, l.length - 8, 6.1): p, t = along(l, o, d); g.random() < .72 and p[0] == p[0] and not unary_union([ll for ww, ll in MAIN]).buffer(13).contains(Point(*p)) and car(p, math.degrees(math.atan2(t[1], t[0])) + s)
# ------------------------------------------------ people
for w, x, y, a in P.get('people', []): person(w, x, y, a, .14)
def ped(x, y, z, a):
    if all(math.hypot(x - q[0], y - q[1]) > .9 for q in near_) and all(math.hypot(x - e[0], y - e[1]) > 7 for e in EYES) and all(math.hypot(x - q[0], y - q[1]) > .8 for q in LP) and all(math.hypot(x - q[0], y - q[1]) > .8 for q in TREES): put(f'X_ped{R.randint(1, 6)}', x, y, z, a - 90); near_.append((x, y, z))
for l, o, n in ((L1, 10.2, 60), (L2, 10.2, 70), (MS, 13.2, 110), (MS, -13.2, 110)):
    for _ in range(n): p, t = along(l, o + g.uniform(-1.5, 1.5), g.uniform(3, l.length - 3)); WALK.contains(Point(*p)) and ped(*p, .145, math.degrees(math.atan2(t[1], t[0])) + float(g.choice((0, 180)) + g.uniform(-14, 14)))
for _ in range(70): x, y = float(g.uniform(-62, 78)), float(g.uniform(-40, 24)); q = Point(x, y); land.contains(q) and not unary_union([Polygon(TW_), Polygon(TE_), POD]).buffer(1).contains(q) and ped(x, y, .145, float(g.uniform(0, 360)))
print('MAARIF houses', nb, 'infill', ni, 'cars', len(CARS), 'trees', len(TREES), 'bed', round(BED.area), 'road', round(ROAD.area))

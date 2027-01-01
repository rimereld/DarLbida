# Streets, medina houses and the town across the road at Bab Marrakech; run by gate.py. Streets and lanes from OpenStreetMap, houses fill the blocks between them.
g = np.random.default_rng(77); EXT, TOWN = [], []
def ext(n, b, m, sm=0): emit(n, b, m, sm); EXT.append(n)
exec(part('market_street.py', 'def big(', 'GR, GP')); IN, OU = sbox(-120, -62, 120, -1), sbox(-120, -1, 120, 78)
MED = {w['id'] for w in MAPS if w['kind'] in ('service', 'residential') and way[w['id']][:, 1].mean() < -2}; line = lambda ids, r: unary_union([LineString(way[i]).buffer(r, quad_segs=5) for i in ids if len(way[i]) > 1])
LANE = line(MED, 1.7).union(sbox(-1.86, -14, 1.86, 1)).union(Point(0, -9).buffer(6)).intersection(IN); OUT_ = [w['id'] for w in MAPS if w['kind'] in ('tertiary', 'residential', 'primary') and way[w['id']][:, 1].mean() > -2 and not w['area']]
ROAD = unary_union([line([i], 3.4) for i in OUT_]).intersection(OU).union(sbox(-120, -1, 120, 9.6)).union(sbox(-34, 0, 40, 20.5)).buffer(2).buffer(-2).intersection(OU); land = OU.difference(ROAD)
GR, GP, GL, KB, FAR = [Buf() for _ in range(5)]; big(GR, ROAD, 0); big(GP, land, .14); big(GL, IN, 0); big(FAR, sbox(-700, -700, 700, 700).difference(unary_union([IN, OU])), -.05, 200.)
for q in rings(ROAD):
    for h_, h in enumerate([q.exterior, *q.interiors]):
        r = np.array(h.coords)[:-1]; r = r if area(r) > 0 else r[::-1]; u = 0
        for a, b in zip(r, np.roll(r, -1, 0)):
            l = np.hypot(*(b - a))
            if l > .03 and min(a[1], b[1]) > -.5: S = Side(b, a) if h_ == 0 else Side(a, b); KB.poly([S.p(0, 0, 0), S.p(l, 0, 0), S.p(l, .15, 0), S.p(0, .15, 0)], [(u, 0), (u + l, 0), (u + l, .15), (u, .15)]); KB.poly([S.p(0, .15, 0), S.p(l, .15, 0), S.p(l, .15, -.25), S.p(0, .15, -.25)], [(u, .2), (u + l, .2), (u + l, .45), (u, .45)])
            u += l
for n, b, m in (('ExtRoad', GR, 'M_Asphalt'), ('ExtPave', GP, 'M_MktPave'), ('ExtLane', GL, 'M_MktPave'), ('ExtKerb', KB, 'M_CineConcrete'), ('ExtFar', FAR, 'M_Paving')): ext(n, b, m)
exec(open(f'{ROOT}/blender/street_details.py').read()); street_details(ROAD, land, 0, .14, (0, 8), 85.)
ext('ExtIvy', IV, 'M_ProduceLeaf', 1.2); ext('ExtIvyDark', IVD, 'M_VCMatte'); ext('ExtFence', FN, 'M_FencePaint', .8)
exec(open(f'{ROOT}/blender/casa_facades.py').read()); LOTS = []; HOUSE = []; near = lambda q, d: q.distance(Point(0, 0)) < d
TW = np.array([-4.6, -34.]); keep = Polygon(TW + 4.0 * np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)])); GH = sbox(-9, -30, 9, -24)      # minaret; the low green roof just inside
fr = IN.difference(unary_union([LANE, WALLF.buffer(2.6), sbox(-9, -23, 9, 0), keep.buffer(1.), GH.buffer(1.)]))
for i in range(-13, 13):
    for j in range(-6, 1):
        o = 4.5 if j % 2 else 0; q = fr.intersection(sbox(i * 9.5 + o, j * 10.5 - 4.4, i * 9.5 + 9.5 + o, j * 10.5 + 6.1))
        for p in rings(q):
            if p.geom_type == 'Polygon' and p.area > 28 and (p.distance(LANE) < 4 or j > -3): LOTS.append((p, 'medina'))
fo = land.buffer(-2.6)
for i in range(-7, 7):
    for j in range(0, 5):
        o = 9 if j % 2 else 0; q = fo.intersection(sbox(i * 18 + o, j * 17 + 9, i * 18 + 18 + o, j * 17 + 26))
        for p in rings(q):
            if p.geom_type == 'Polygon' and p.area > 95 and p.distance(ROAD) < 16: LOTS.append((p, ('deco', 'medina', 'deco', 'hr', 'medina')[int(g.integers(5))]))
nb = 0
for p, kd in LOTS:
    p = Polygon(p.exterior).simplify(.5); r = ccw(p.exterior.coords); r = r[np.hypot(*(r - np.roll(r, -1, 0)).T) > .5]
    if len(r) < 3 or Polygon(r).area < 25: continue
    ins = r[:, 1].mean() < 0; KERB = 0. if ins else .14; fl = int(g.choice((2, 3, 3, 4))) if ins else int(g.choice((3, 4, 5, 6), p=(.25, .35, .25, .15))); fl = min(fl, 3) if ins and r[:, 1].max() > -14 else fl; building(r, 100 + nb, fl, kd, ground=3.3 if kd == 'medina' else 4.2, fh=3.0, tone=float(g.uniform(.4, 1))); HOUSE.append(Polygon(r)); nb += 1
for k, b in FB.items(): emit('F_' + k, b, FM[k]); b.f and TOWN.append('F_' + k)
# ------------------------------------------------ the minaret and the low green roof seen through the arch
MN, MG, MT, RF = Buf(), Buf(), Buf(), Buf(); hw = 2.6; q = TW + hw * np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)])
for a, b in zip(q, np.roll(q, -1, 0)):
    S = Side(a, b); S.quad(MN, 0, S.l, 0, 24, 0, (1, 0, .95))
    for z0, z1 in ((5.2, 12.2), (13.6, 21.0)): S.quad(MG, .55, S.l - .55, z0, z1, .06, (1, 0, .9)); [S.box(MN, x0, x1, z0 - .2, z1 + .2, 0, .16) for x0, x1 in ((.30, .55), (S.l - .55, S.l - .30))]; [S.box(MN, .30, S.l - .30, z, z + .2, 0, .16) for z in (z0 - .2, z1)]
    S.box(MN, -.12, S.l + .12, 23.0, 23.2, 0, .12); S.quad(MT, 0, S.l, 21.9, 22.9, .03, (1, 0, .9)); n = 7; [S.box(MN, i * S.l / n + .1, (i + 1) * S.l / n - .1, 24, 24.8, -.3, 0) for i in range(n)]
MN.flat([q], 24, (1, 0, .8)); q2 = TW + 1.2 * np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)])
for a, b in zip(q2, np.roll(q2, -1, 0)): S = Side(a, b); S.quad(MN, 0, S.l, 24, 28, 0, (1, 0, .95)); S.quad(MG, .3, S.l - .3, 24.8, 27.2, .04, (1, 0, .9))
ap = (*TW, 29.8); [MT.poly([(*a, 28), (*b, 28), ap], [(0, 0), (1, 0), (.5, 1)], (1, 0, .7)) for a, b in zip(q2 * 1.0, np.roll(q2, -1, 0))]; ML = Buf(); lathe(ML, TW, [(.04, 29.5), (.04, 30.2), (.28, 30.45), (.04, 30.75), (.20, 30.95), (.03, 31.15), (.12, 31.3), (0, 31.6)], 12)
x0, y0, x1, y1 = GH.bounds; W.wall(ccw(GH.exterior.coords), 0, 3.3, (1, 0, .9)); rz = ((x0 - .5, y1 + .6), (x1 + .5, y1 + .6)); MT.poly([(x1 + .5, y1 + .6, 3.2), (x0 - .5, y1 + .6, 3.2), (x0 - .5, y0, 4.9), (x1 + .5, y0, 4.9)], [(0, 0), (1, 0), (1, 1), (0, 1)], (1, 0, .3))
for x in np.arange(x0 - .4, x1 + .5, .22): tube(MT, [(x, y1 + .62, 3.24), (x, y0, 4.94)], .07, 6, (1, 0, float(g.uniform(.1, 1))))
for x in np.arange(x0, x1 + .1, 3.): box(MN, np.array([x, y1 + .3]), .25, .25, 0, 3.2)
for n, b, m, s in (('ExtMinaret', MN, 'M_BabStone', 0), ('ExtMinaretTile', MG, 'M_MktSebka', 0), ('ExtGreenRoof', MT, 'M_GreenGlaze', .8), ('ExtFinial', ML, 'M_FencePaint', .8)): ext(n, b, m, s)
lamp_ = [(x, 10.4) for x in range(-100, 111, 30)]; LP, LG = Buf(), Buf()
for x, y in lamp_:
    if land.buffer(-.3).contains(Point(x, y + .4)): y += .4; lathe(LP, (x, y), [(.12, .14), (.12, .5), (.07, .6), (.045, 7.2), (0, 7.25)], 12); tube(LP, [(x, y, 6.9), (x, y - .8, 7.3), (x, y - 1.7, 7.35)], .03, 8); box(LP, np.array([x, y - 1.9]), .22, .6, 7.28, 7.38); LG.flat([np.array([(x - .09, y - 2.15), (x + .09, y - 2.15), (x + .09, y - 1.65), (x - .09, y - 1.65)])], 7.275)
ext('ExtLamps', LP, 'M_Galvanised', .7); ext('ExtLampGlass', LG, 'M_LampLens')
# ------------------------------------------------ cars parked further off, people
for x, y, a, k in ((-52, 7.6, 90, 'taxi_a'), (-66, 7.4, 90, 'sedan'), (-81, 7.6, 90, 'van'), (52, 7.6, 90, 'sedan'), (71, 7.4, 90, 'taxi_b'), (92, 7.6, 90, 'sedan')): put('X_' + k, x, y, 0, a)
OB = unary_union([WALLF.buffer(.35), *OCC, sbox(8, -1, 15.6, 1.9), sbox(-1.6, 2.8, .1, 6.6)])
for w, x, y, a in ((4, 3.4, 10.9, 262), (9, 3.9, 9.6, 20), (3, 1.3, 8.6, 95), (8, -4.0, 7.2, 185), (10, -4.6, 10.2, 200), (6, -9.4, 8.8, 172), (7, 4.9, 11.0, 120), (2, -11.8, 7.7, 10), (6, 3.0, 6.4, 80), (3, -7.0, 6.6, 262), (4, -3.0, 5.4, 270), (10, 1.2, -10.5, 85), (2, -2.2, -8.4, 250), (7, 4.4, -9.2, 200), (9, -36.5, 7.6, 175), (3, -34.8, 8.8, 5), (6, -31.5, 6.4, 190)): person(w, x, y, a)
def ped(x, y, z, a):      # everyday clothes only here (5 wears a suit), and nobody low-detail right in front of a camera
    if all(math.hypot(x - q[0], y - q[1]) > .75 for q in near_) and all(math.hypot(x - v['eye'][0], y - v['eye'][1]) > 6 for v in P['shots'].values()): put(f'X_ped{R.choice((1, 2, 3, 3, 4, 6, 6))}', x, y, z, a - 90); near_.append((x, y, z))
def crowd(n, box_, ang):
    for i in range(n):
        x, y = g.uniform(box_[0], box_[2]), g.uniform(box_[1], box_[3])
        if not OB.contains(Point(x, y)) and not any(h.buffer(.6).contains(Point(x, y)) for h in HOUSE) and not GH.buffer(.5).contains(Point(x, y)): ped(float(x), float(y), 0. if y < 9.5 or ROAD.contains(Point(x, y)) else .14, float(g.choice(ang) + g.uniform(-25, 25)))
crowd(26, (-20, 2.2, 20, 8.5), (0, 180)); crowd(12, (-1.4, -22, 1.4, 1), (90, 270)); crowd(16, (-8, -22, 8, -5), (0, 90, 180, 270)); crowd(60, (-75, 2.5, 75, 9), (0, 180)); crowd(40, (-80, 9, 80, 40), (0, 180))
print('STREET houses', nb, 'lanes', len(MED), 'roads', len(OUT_))

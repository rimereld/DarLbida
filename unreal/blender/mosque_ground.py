# Esplanade, gardens, sea wall, sea, roads and the houses behind; run by mosque.py
from shapely.ops import split, linemerge
EXT, TOWN = [], []; g = np.random.default_rng(12); SEA = -6.2
def ext(n, b, m, sm=0): emit(n, b, m, sm); b.f and EXT.append(n)
def big(B, q_, z, cell=60., uv=1.):
    for q in cutp(q_, cell, cell): q = shapely.geometry.polygon.orient(q); B.flat([np.array(q.exterior.coords)[:-1]] + [np.array(h.coords)[:-1] for h in q.interiors], z)
of = lambda *k: [w['id'] for w in MAPS if w['kind'] in k]; BOX = sbox(-620, -560, 640, 420); cl = linemerge([LineString(way[i]) for i in of('coast')]); cl = max(rings(cl), key=lambda l: l.length).intersection(BOX); cl = max(rings(cl), key=lambda l: l.length); LAND = next(q for q in split(BOX, cl).geoms if q.contains(Point(0, -40)))
bd = LineString([p for i in (57899737,) for p in way[i]]); t = np.array(bd.coords[-1]) - np.array(bd.coords[0]); t /= np.hypot(*t); e0, e1 = np.array(bd.coords[0]) - t * 900, np.array(bd.coords[-1]) + t * 900
HALF = next(q for q in split(BOX, LineString([e0, e1])).geoms if q.contains(Point(0, -20))); wide = dict(trunk=7.2, primary=6.2, secondary=5., tertiary=4.2, residential=3.4, living_street=3., unclassified=3.4, trunk_link=3.6, primary_link=3.6)
ROAD = unary_union([LineString(way[w['id']]).buffer(wide[w['kind']], quad_segs=4) for w in MAPS if w['kind'] in wide]).buffer(1.5).buffer(-1.5).intersection(LAND); CLEAR = sbox(-112, -175, 168, 125); ROAD = ROAD.difference(CLEAR); print('ROADS NEAR', [(round(q.area), [round(v) for v in q.bounds]) for q in rings(ROAD) if q.distance(Point(60, -182)) < 60]); GRASS = [Polygon(way[i]).buffer(0) for i in of('grass') if len(way[i]) > 3]; GRASS = [q for q in GRASS if q.area > 40 and not q.intersects(ROAD) and q.distance(hall) > 20 and q.intersection(LAND).area > q.area * .9]
PLAZA = LAND.intersection(HALF).intersection(sbox(-215, -300, 260, 130)).difference(ROAD.buffer(.3)); GRS = unary_union(GRASS); PL, GP, GR, GL, KB, SW_, SE_, RE = [Buf() for _ in range(8)]
big(PL, PLAZA.difference(GRS), 0.); big(GR, ROAD, -.14); big(GP, LAND.difference(ROAD).difference(PLAZA).difference(GRS), 0.)
for q in GRASS:      # lawns behind low walls in green tile, good to sit on
    q = q.simplify(.3); r = ccw(q.exterior.coords); big(GL, q.buffer(-.35), .42); M.Da.wall(r, .06, .46, ST_); M.St.wall(offset(r, -.05), 0, .08, ST_); M.St.wall(offset(r, -.06), .46, .56, ST_); i_ = offset(r, .40); o_ = offset(r, -.06)
    for a, b, c, d in zip(o_, np.roll(o_, -1, 0), np.roll(i_, -1, 0), i_): l = np.hypot(*(b - a)); M.St.poly([(*a, .56), (*b, .56), (*c, .56), (*d, .56)], [(0, 0), (l, 0), (l, .46), (0, .46)], ST_)
for q in rings(ROAD):
    for h_, h in enumerate([q.exterior, *q.interiors]):
        r = np.array(h.coords)[:-1]; r = r if area(r) > 0 else r[::-1]; u = 0
        for a, b in zip(r, np.roll(r, -1, 0)):
            l = np.hypot(*(b - a))
            if l > .05: S = Side(b, a) if h_ == 0 else Side(a, b); KB.poly([S.p(0, -.14, 0), S.p(l, -.14, 0), S.p(l, .012, 0), S.p(0, .012, 0)], [(u, 0), (u + l, 0), (u + l, .15), (u, .15)]); KB.poly([S.p(0, .012, 0), S.p(l, .012, 0), S.p(l, .012, -.25), S.p(0, .012, -.25)], [(u, .2), (u + l, .2), (u + l, .45), (u, .45)])
            u += l
# ------------------------------------------------ sea wall with its ribs and parapet, rocks, water
C_ = np.array(cl.simplify(.6).coords); C_ = C_ if LAND.contains(Point(*((C_[5] + C_[6]) / 2 + .5 * np.array([-(C_[6] - C_[5])[1], (C_[6] - C_[5])[0]]) / np.hypot(*(C_[6] - C_[5]))))) else C_[::-1]      # land on the left
for a, b in zip(C_, C_[1:]):
    S = Side(a, b); l = S.l
    if l < .05: continue
    S.quad(SW_, 0, l, SEA - 2.5, 0, 0, (1, 0, .5)); S.box(SW_, -.05, l + .05, -.5, 0, 0, .55, (1, 0, .8)); near = min(np.hypot(*a), np.hypot(*b)) < 330
    if near: S.box(SW_, 0, l, 0, 1.0, -.45, 0, (1, 0, .7)); S.box(SW_, -.04, l + .04, 1.0, 1.14, -.55, .10, (1, 0, .9)); n = max(1, round(l / 2.6)); [S.box(SW_, (k + .5) * l / n - .55, (k + .5) * l / n + .55, SEA - 2.5, -.5, 0, .5, (1, 0, .6)) for k in range(n) if l > 1.4]
n0 = 430; gx, gy = np.linspace(-420, -120, n0), np.linspace(-230, 120, n0 + 70); r_ = np.random.default_rng(3); GY, GX = np.meshgrid(gy, gx, indexing='ij')      # the rocky shelf west of the mosque, dry at low tide
def field(k):
    q = r_.random((k + 2, k + 2)); yy, xx = np.meshgrid(np.linspace(0, k, len(gy)), np.linspace(0, k, len(gx)), indexing='ij'); i, j = yy.astype(int), xx.astype(int); f, h = yy % 1, xx % 1; f, h = f * f * (3 - 2 * f), h * h * (3 - 2 * h); return (q[i, j] * (1 - h) + q[i, j + 1] * h) * (1 - f) + (q[i + 1, j] * (1 - h) + q[i + 1, j + 1] * h) * f
H_ = sum(a * field(k) for k, a in ((5, .9), (11, .5), (26, .45), (61, .38), (120, .22))); H_ = (H_ / 2.45 - .5) * 3.4
rid = sum(a * (1 - 2 * np.abs(field(k) - .5)) for k, a in ((34, .55), (78, .38), (160, .24))); H_ += (rid - .78) * np.clip((H_ + .35) * 1.6, .25, 1.3)      # sharp ledges and gullies, higher where the rock is dry
cd = shapely.distance(shapely.points(GX, GY), cl); ZZ = SEA - .05 + H_ - np.maximum(0, cd - 45) * .04; LD = shapely.contains_xy(LAND, GX, GY)
weed, tone = field(40) + .6 * field(110), field(16) * .5 + field(90) * .5; k_ = np.clip((ZZ - SEA + .05) / .95, 0, 1)[..., None]; w_ = np.clip((weed - .78) * 5, 0, 1)[..., None]; wet = w_ * np.array((.060, .075, .022)) + (1 - w_) * np.array((.070, .052, .038)); CC = ((1 - k_) * wet + k_ * np.array((.185, .150, .112))) * (.72 + .56 * tone)[..., None]      # weed on the wet parts, bare brown rock above
for j in range(len(gy) - 1):
    for i in range(n0 - 1):
        c = ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i))
        if (LD[j, i] and LD[j + 1, i + 1]) or max(ZZ[q] for q in c) < SEA - .6: continue
        RE.poly([(float(gx[b]), float(gy[a]), float(ZZ[a, b])) for a, b in c], [(float(gx[b]), float(gy[a])) for a, b in c]); RE.c[-4:] = [(*map(float, CC[q]), 1) for q in c]
for i in range(-10, 10):
    for j in range(-3, 16): x, y = i * 400., j * 400.; SE_.poly([(x, y, SEA), (x + 400, y, SEA), (x + 400, y + 400, SEA), (x, y + 400, SEA)], [(x, y), (x + 400, y), (x + 400, y + 400), (x, y + 400)])
FAR = Buf(); big(FAR, sbox(-3000, -2600, 3000, -555).union(sbox(-3000, -2600, -615, -560)).union(sbox(635, -2600, 3000, -100)), -.3, 400.)
for n_, b, m_ in (('ExtPlaza', PL, 'M_MosPave'), ('ExtPave', GP, 'M_StreetPave'), ('ExtRoad', GR, 'M_Asphalt'), ('ExtLawn', GL, 'M_Lawn'), ('ExtKerb', KB, 'M_CineConcrete'), ('ExtSeaWall', SW_, 'M_MosTravertine')): ext(n_, b, m_)
emit('ExtReef', RE, 'M_MosRock', 1.2); emit('ExtSea', SE_, 'M_Sea'); emit('ExtFar', FAR, 'M_Paving')
# ------------------------------------------------ star basins, lamps, benches
AQ = Buf()
for x, y in ((34, -138), (-48, -128)):
    st = np.array([(x + 5.2 * (1 if k % 2 == 0 else .72) * math.cos(k * math.pi / 8), y + 5.2 * (1 if k % 2 == 0 else .72) * math.sin(k * math.pi / 8)) for k in range(16)]); i_ = offset(st, .5); M.Da.wall(st, 0, .62, ST_); M.Da.f += [f[::-1] for f in []]; M.St.flat([offset(st, -.06), offset(st, .55)[::-1]], .72, ST_) if 0 else None
    for a, b, c, d in zip(offset(st, -.05), np.roll(offset(st, -.05), -1, 0), np.roll(i_, -1, 0), i_): M.St.poly([(*a, .70), (*b, .70), (*c, .70), (*d, .70)], [(0, 0), (1, 0), (1, .5), (0, .5)], ST_); M.St.poly([(*a, .62), (*b, .62), (*b, .70), (*a, .70)], [(0, 0), (1, 0), (1, .1), (0, .1)], ST_); M.Da.poly([(*d, .0), (*d, .70), (*c, .70), (*c, .0)][::-1], [(0, 0), (0, .7), (1, .7), (1, 0)][::-1], ST_)
    AQ.flat([i_], .48); lathe(M.Ma, (x, y), [(.5, 0), (.5, .5), (.22, .7), (.18, 1.2), (.9, 1.45), (1.0, 1.55), (.92, 1.55), (.3, 1.42), (0, 1.42)], 20)
ext('ExtBasin', AQ, 'M_Lagoon'); BASIN = [Point(34, -138).buffer(6), Point(-48, -128).buffer(6)]; LP, LG = Buf(), Buf(); LAMPS = [(-120, -60), (-118, -5), (-105, -118), (-20, -150), (58, -150), (110, -95), (112, -60), (60, -112), (-62, -112)]
for x, y in LAMPS:
    if not PLAZA.buffer(-1).contains(Point(x, y)): continue
    lathe(LP, (x, y), [(.42, 0), (.42, .35), (.26, .5), (.20, 1.1), (.15, 1.25), (.10, 10.6), (.16, 10.7), (.05, 11.0), (.05, 11.5), (0, 11.5)], 14)
    for k in range(4): a = k * math.pi / 2 + .4; c = np.array([x + .95 * math.cos(a), y + .95 * math.sin(a)]); tube(LP, [(x, y, 10.5), (x + .5 * math.cos(a), y + .5 * math.sin(a), 11.0), (*c, 10.9)], .035, 6); lathe(LP, c, [(0, 11.05), (.10, 11.0), (.24, 10.82), (.24, 10.76)], 12); lathe(LG, c, [(.22, 10.76), (.17, 10.5), (.0, 10.44)], 12)
ext('ExtLamps', LP, 'M_FencePaint', .7); ext('ExtLampGlass', LG, 'M_LampLens', .8)
# ------------------------------------------------ houses on their real outlines
exec(open(f'{ROOT}/blender/casa_facades.py').read()); nb = 0; KERB = .0; HOUSE = []
for w in MAPS:
    if w['kind'] != 'building' or len(way[w['id']]) < 4: continue
    p = Polygon(way[w['id']]).buffer(0)
    if p.geom_type != 'Polygon' or p.area < 30 or p.intersects(CLEAR) or p.intersects(ROAD) or not LAND.contains(p) or p.distance(PLAZA) < 4 or p.distance(Point(0, -60)) > 430: continue
    r = ccw(p.simplify(.6).exterior.coords)
    if len(r) < 3: continue
    fl = int(w['levels'] or g.choice((3, 4, 5, 6))); fl = max(1, min(fl, 12)); building(r, 300 + nb, fl, ('deco', 'hr', 'grid', 'medina', 'deco')[int(g.integers(5))], ground=4., fh=3.0, tone=float(g.uniform(.4, 1))); HOUSE.append(p); nb += 1
for k, b in FB.items(): b.f and (emit('F_' + k, b, FM[k]), TOWN.append('F_' + k))
# ------------------------------------------------ people on the esplanade
OB = unary_union([hall, *GAL, *BASIN, *[q.buffer(.6) for q in GRASS], Polygon([(0, -19), (19, 0), (0, 19), (-19, 0)])]); eyes = [v['eye'] for v in P['shots'].values()]
for w_, x, y, a in PEOPLE0 if 'PEOPLE0' in globals() else ((4, 52, -150, 100), (9, 53, -149.6, 100), (2, 44, -141, 30), (6, 60, -128, 190), (7, 61, -127.3, 185), (3, 30, -104, 80), (10, 31.1, -103.5, 75), (8, 75, -30, 250), (5, 76.2, -24, 70)):
    if not OB.contains(Point(x, y)): person(w_, x, y, a)
def crowd(n, bx, ang, sp=25):
    for _ in range(n):
        x, y = float(g.uniform(bx[0], bx[2])), float(g.uniform(bx[1], bx[3]))
        if PLAZA.contains(Point(x, y)) and not OB.contains(Point(x, y)) and all(math.hypot(x - e[0], y - e[1]) > 9 for e in eyes):
            a = float(g.choice(ang) + g.uniform(-sp, sp)); ped(x, y, 0., a); g.random() < .45 and ped(x + .8 * math.sin(math.radians(a)), y - .8 * math.cos(math.radians(a)), 0., a + 4)
crowd(60, (-130, -150, 140, -70), (20, 90, 200, 270), 40); crowd(26, (60, -70, 104, 4), (60, 90, 240, 270)); crowd(16, (-110, -60, -76, 4), (90, 270)); crowd(30, (-60, -110, 60, -98), (0, 180), 30)
AX = np.array(SE[0].t); [ped(*(SE[0].a + AX * q - SE[0].n * d), 0., a) for q, d, a in ((20, 3.4, 30), (27, 3.9, 210), (34, 3.2, 205), (35, 9.6, 30), (14, 9.8, 215))]
print('GROUND houses', nb, 'lawns', len(GRASS), 'road', round(ROAD.area), 'plaza', round(PLAZA.area))

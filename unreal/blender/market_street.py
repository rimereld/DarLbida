# The street round Marché Central; run by market.py. Streets, tram lines and mapped houses from OpenStreetMap, the empty lots filled with typical downtown blocks; the fence, cafe and street things follow mimi's photo C5.
g = np.random.default_rng(77)      # own dice, as in market_court.py
EXT, TOWN = [], []
def ext(n, b, m, sm=0): emit(n, b, m, sm); EXT.append(n)
REG = sbox(-170, -140, 170, 110); NORTH = {589301643, 701823713, 1387592226, 731541476, 731541477}
wide = lambda w: dict(primary=3.4 * int(w['lanes'] or 3), service=5.5, residential=6.8).get(w['kind'])
RW = [(w, way[w['id']]) for w in MAPS if not w['area'] and w['kind'] != 'building' and wide(w) and w['id'] not in NORTH and len(w['pts']) > 1]; BED = sbox(-170, 10.05, 170, 16.75)
RO_ = unary_union([LineString(p).buffer(wide(w) / 2 * (.72 if 'Mohammed V' in (w['name'] or '') else 1), quad_segs=6) for w, p in RW]).intersection(REG).buffer(1.5).buffer(-1.5).difference(FOOT.buffer(1.6)).difference(BED)
RO_ = unary_union([Polygon(q.exterior, [h for h in q.interiors if Polygon(h).area > 12]) for q in rings(RO_) if q.area > 30])
def big(B, g_, z, cell=60.):
    x0, y0, x1, y1 = g_.bounds
    for i in range(math.floor(x0 / cell), math.ceil(x1 / cell)):
        for j in range(math.floor(y0 / cell), math.ceil(y1 / cell)):
            for q in rings(g_.intersection(sbox(i * cell, j * cell, (i + 1) * cell, (j + 1) * cell))):
                if q.geom_type == 'Polygon' and q.area > .03: q = shapely.geometry.polygon.orient(q); B.flat([np.array(q.exterior.coords)[:-1]] + [np.array(h.coords)[:-1] for h in q.interiors], z)
GR, GP, GB, KB, FAR, RL = [Buf() for _ in range(6)]; land = REG.difference(unary_union([RO_, BED, FOOT.buffer(-.1)])); big(GR, RO_, -.14); big(GP, land, 0); big(GB, BED, .0); big(FAR, sbox(-700, -700, 700, 700).difference(REG), -.02, 200.)
for q in rings(RO_):
    for h_, h in enumerate([q.exterior, *q.interiors]):
        r = np.array(h.coords)[:-1]; r = r if area(r) > 0 else r[::-1]; inner = h_ > 0; u = 0
        for a, b in zip(r, np.roll(r, -1, 0)):
            l = np.hypot(*(b - a))
            if l > .03: S = Side(b, a) if not inner else Side(a, b); KB.poly([S.p(0, -.14, 0), S.p(l, -.14, 0), S.p(l, .012, 0), S.p(0, .012, 0)], [(u, 0), (u + l, 0), (u + l, .15), (u, .15)]); KB.poly([S.p(0, .012, 0), S.p(l, .012, 0), S.p(l, .012, -.25), S.p(0, .012, -.25)], [(u, .2), (u + l, .2), (u + l, .45), (u, .45)])
            u += l
for yc in (11.85, 15.1):
    for sg in (-1, 1):
        y = yc + sg * .74; q = [(-170, y - .035), (170, y - .035), (170, y + .035), (-170, y + .035)]
        for i in range(-170, 170, 10): RL.poly([(i, y - .036, .022), (i + 10, y - .036, .022), (i + 10, y + .036, .022), (i, y + .036, .022)], [(0, 0), (10, 0), (10, .07), (0, .07)], (1, 0, 1)); KB.poly([(i, y - sg * .04 - .04, .004), (i + 10, y - sg * .04 - .04, .004), (i + 10, y - sg * .04 + .04, .004), (i, y - sg * .04 + .04, .004)], [(0, 0), (10, 0), (10, .07), (0, .07)], (1, 0, 0)) if 0 else None
        [RL.poly([(i, y + e, z0), (i + 10, y + e, z0), (i + 10, y + e, z1), (i, y + e, z1)][::o], [(0, 0)] * 4, (1, 0, .4)) for i in range(-170, 170, 10) for e, o in ((-.036, 1), (.036, -1)) for z0, z1 in ((0, .022),)]
KT = Buf(); [KT.wall(np.array([(i, y), (i + 1.0, y), (i + 1.0, y + .22), (i, y + .22)]), 0, .025) or KT.flat([np.array([(i, y), (i + .99, y), (i + .99, y + .22), (i, y + .22)])], .025) for y in (9.98, 16.6) for i in range(-90, 90)]
for n, b, m in (('ExtRoad', GR, 'M_Asphalt'), ('ExtPave', GP, 'M_MktPave'), ('ExtYard', YARD, 'M_Asphalt'), ('ExtBed', GB, 'M_MktBed'), ('ExtKerb', KB, 'M_CineConcrete'), ('ExtTrackEdge', KT, 'M_CineConcrete'), ('ExtFar', FAR, 'M_Paving'), ('ExtRails', RL, 'M_RailSteel')): ext(n, b, m)
exec(open(f'{ROOT}/blender/street_details.py').read()); street_details(RO_, land, -.14, 0, (0, 20), 90.)
# ------------------------------------------------ tram fence, overhead line
for k in range(3):
    B = Buf(); q = np.random.default_rng(20 + k); S = Side(np.array([-.75, 0]), np.array([.75, 0])); bx = lambda x0, x1, z0, z1, d=.02: (S.box(B, x0, x1, z0, z1, -d, d), S.quad(B, 0, 0, 0, 0)); T = Side(np.array([.75, 0]), np.array([-.75, 0]))
    def plate(x0, x1, z0, z1, d=.012): S.box(B, x0, x1, z0, z1, -d, d); T.quad(B, 1.5 - x1, 1.5 - x0, z0, z1, d)
    plate(.02, .10, 0, 1.12, .035); plate(1.40, 1.48, 0, 1.12, .035); plate(.02, 1.48, 1.06, 1.12, .035); plate(.10, 1.40, .72, .75); plate(.10, 1.40, .08, .11); n = 9; w = 1.30 / n
    for i in range(n + 1): plate(.10 + i * w - .006, .10 + i * w + .006, .11, .72, .008)
    for j in range(1, 4): plate(.10, 1.40, .11 + j * .1525 - .006, .11 + j * .1525 + .006, .008)
    for i in range(n):
        for j in range(4):
            if q.random() < .48: plate(.10 + i * w, .10 + (i + 1) * w, .11 + j * .1525, .11 + (j + 1) * .1525, .010)
    emit(f'P_Fence{k}', B, 'M_FencePaint', world=True)
[put(f'P_Fence{int(g.integers(3))}', x, 9.85, 0, 180 * int(g.integers(2))) for x in np.arange(-57, 58, 1.5) if abs(x) > 0 or True]
CAT = Buf(); xs = np.arange(-165, 170, 33.) - 1
for x in xs:
    lathe(CAT, (x, 13.47), [(.17, 0), (.17, .03), (.11, .05), (.10, 3.5), (.075, 7.2), (0, 7.25)], 14)
    for sg in (-1, 1): y = 13.47 + sg * 1.62; tube(CAT, [(x, 13.47, 6.5), (x, y + sg * .3, 6.55)], .03, 8); tube(CAT, [(x, 13.47, 5.75), (x, y, 5.62)], .02, 8); tube(CAT, [(x, y, 6.5), (x, y, 5.62)], .012, 6)
WIR = Buf()
for y in (11.85, 15.09):
    for a, b in zip(xs, xs[1:]): swag(WIR, (a, y, 6.5), (b, y, 6.5), .30, .012, 14); [tube(WIR, [(a + (b - a) * t, y, 6.5 - 4 * .30 * t * (1 - t)), (a + (b - a) * t, y, 5.6)], .004, 4) for t in np.linspace(.12, .88, 6)]; tube(WIR, [(a, y, 5.6), (b, y, 5.6)], .010, 5)
ext('ExtMasts', CAT, 'M_Galvanised', .7); ext('ExtWires', WIR, 'M_Cable')
# ------------------------------------------------ the town
KERB = 0.; exec(open(f'{ROOT}/blender/casa_facades.py').read()); LOTS = []
HOU = [Polygon(ccw(way[w['id']])).buffer(0) for w in MAPS if w['kind'] == 'building' and w['id'] != 272993158]; HOU = [h for h in HOU if h.geom_type == 'Polygon' and h.area > 60 and REG.contains(h) and h.intersection(unary_union([RO_, BED.buffer(1)])).area < .08 * h.area and not h.intersects(FOOT.buffer(4))]
for h in HOU: LOTS.append((h.difference(RO_.buffer(1.5)), 1))
free_ = REG.difference(unary_union([RO_.buffer(3.0), sbox(-170, -1, 170, 24.5), FOOT.buffer(9), *[h.buffer(.4) for h in HOU]])); near = RO_.buffer(26).union(sbox(-170, 0, 170, 45))
for i in range(-9, 9):
    for j in range(-8, 7):
        o = 11 if j % 2 else 0; q = free_.intersection(sbox(i * 21 + o, j * 19 + 24.5, i * 21 + 21 + o, j * 19 + 43.5))
        for p in rings(q):
            if p.geom_type == 'Polygon' and p.area > 130 and p.intersection(near).area > .5 * p.area: LOTS.append((p, 0))
nb = 0
for q, real in LOTS:
    for p in rings(q):
        if p.geom_type != 'Polygon' or p.area < 60: continue
        p = Polygon(p.exterior).simplify(.7); r = ccw(p.exterior.coords); r = r[np.hypot(*(r - np.roll(r, -1, 0)).T) > .5]
        if len(r) < 3: continue
        d = Point(*r.mean(0)).distance(FOOT); building(r, 100 + nb, int(g.choice((4, 5, 6, 7), p=(.2, .35, .3, .15))), ('deco', 'deco', 'hr', 'deco', 'grid')[int(g.integers(5))], tone=float(g.uniform(.45, 1))); nb += 1
for k, b in FB.items(): emit('F_' + k, b, FM[k]); b.f and TOWN.append('F_' + k)
# ------------------------------------------------ cafe, benches, planter, hydrant
def chair(name, col):      # moulded plastic armchair
    B = Buf(); c = col
    for x, y in ((-.21, -.2), (.21, -.2), (-.2, .2), (.2, .2)): box(B, np.array([x, y]), .045, .045, 0, .43, col=c)
    box(B, np.array([0, 0]), .46, .44, .41, .44, col=c)
    for x in (-.24, .24): box(B, np.array([x, -.02]), .05, .42, .62, .65, col=c); box(B, np.array([x, .17]), .045, .045, .43, .63, col=c)
    A_ = np.linspace(-.9, .9, 8)
    for a, b in zip(A_, A_[1:]):
        for z0, z1, e0, e1 in ((.44, .62, 0, .03), (.68, .86, .04, .08)): f = lambda t, z, e: (.25 * math.sin(t) / .78, -.10 - .16 * math.cos(t) - e, z); q = [f(a, z0, e0), f(b, z0, e0), f(b, z1, e1), f(a, z1, e1)]; B.poly(q, [(0, 0)] * 4, c); B.poly(q[::-1], [(0, 0)] * 4, c)
    emit(name, B, 'M_VCMatte', world=True)
chair('P_ChairBlue', (.02, .09, .34)); chair('P_ChairWhite', (.60, .59, .55)); B = Buf(); lathe(B, (0, 0), [(.0, .70), (.38, .70), (.39, .72), (.38, .735), (0, .735)], 24, (.02, .09, .34)); lathe(B, (0, 0), [(.05, .05), (.035, .7)], 10, (.02, .08, .3)); [box(B, np.array([.2 * math.cos(a), .2 * math.sin(a)]), .4, .05, 0, .06, a, (.02, .08, .3)) for a in np.arange(3) * 2.094]; lathe(B, (.12, .08), [(.0, .74), (.028, .74), (.033, .83), (.027, .83), (.024, .80), (0, .80)], 10, (.55, .33, .10)); emit('P_Table', B, 'M_VCMatte', world=True)
cafe = [(a, b) for a, b in rt[:4]]; fx = lambda s: FRONT.l / 2 - s
for k, (a, b) in enumerate(cafe):
    if k not in (1, 2): continue
    for i in range(3):
        x, y = fx(a + .9 + i * 1.55), -1.5 - .5 * (i % 2); put('P_Table', x, y, .01, g.uniform(0, 90)); [put('P_ChairBlue' if k == 1 else 'P_ChairWhite', x + .62 * math.cos(t), y + .62 * math.sin(t), .01, math.degrees(t) + 90 + g.uniform(-15, 15)) for t in (g.uniform(-.3, .3), math.pi + g.uniform(-.3, .3), math.pi / 2)]
BN, PLT, HY, GL2 = Buf(), Buf(), Buf(), Buf(); S = Side(np.array([fx(cafe[1][1]) + 4.2, 1.1]), np.array([fx(cafe[1][1]) + 2.3, 1.1])); S = Side(np.array([-18.0, 1.35]), np.array([-19.9, 1.35]))
for z in (.40,): [S.box(BN, 0, 1.9, z, z + .035, -.42 + i * .09, -.35 + i * .09, (.17, .09, .045)) for i in range(5)]
[S.box(BN, 0, 1.9, .55 + i * .11, .63 + i * .11, -.47, -.44, (.17, .09, .045)) for i in range(3)]; [S.box(BN, x, x + .07, 0, .88, -.5, -.44, (.14, .075, .04)) or S.box(BN, x, x + .07, 0, .42, -.08, -.02, (.14, .075, .04)) for x in (.05, 1.78)]
S = Side(np.array([-13.3, 1.2]), np.array([-15.1, 1.2])); S.box(PLT, 0, 1.8, .06, .62, -.55, 0, (.17, .06, .035)); T = Side(np.array([-15.1, .65]), np.array([-13.3, .65])); T.quad(PLT, 0, 1.8, .06, .62, 0, (.17, .06, .035))
for i in range(420): x, y = g.uniform(-15.05, -13.35), g.uniform(.7, 1.15); a = g.uniform(0, 6.28); leaf(GL2, (x, y, .58), (math.cos(a) * .6, math.sin(a) * .6, 1), (math.cos(a + 1), math.sin(a + 1), .4), g.uniform(.09, .24), .03, rj((.07, .22, .03), .3), .3, 3)
hc = np.array([-20.8, 1.75]); R3 = (.42, .025, .015); lathe(HY, hc, [(.14, 0), (.14, .05), (.09, .06), (.08, .10), (.085, .55), (.12, .56), (.12, .60), (.10, .62), (.10, .72), (.07, .80), (.02, .84), (.02, .88), (0, .88)], 18, R3)
for d in ((1, 0), (-1, 0), (0, 1)): d = np.array([*d, 0.]); o = np.array([*hc, .60]); tube(HY, [o, o + d * .13], .05, 12, R3); tube(HY, [o + d * .12, o + d * .17], .062, 12, (.45, .43, .38)); q = o + d * .17; blob(HY, q, .058, (.45, .43, .38), .3, (np.array([d[1], -d[0], 0]), np.array([0, 0, 1.]), d))
for n, b, m, s in (('ExtBench', BN, 'M_VCMatte', 0), ('ExtPlanter', PLT, 'M_VCMatte', 0), ('ExtHydrant', HY, 'M_Produce', .8), ('ExtPlanterLeaf', GL2, 'M_ProduceLeaf', 1.2)): ext(n, b, m, s)
# ------------------------------------------------ flower sellers on both sides of the gate
FL, FB2, FS_ = Buf(), Buf(), Buf()
for sg in (-1, 1):
    for i in range(11):
        c = np.array([sg * (8.1 + (i % 4) * .46), 1.5 + (i // 4) * .52 + (i % 2) * .1]); z = .0 + .0 * (2 - i // 4); h = .34; k = (.05, .05, .055) if i % 3 else (.03, .14, .30); lathe(FB2, c, [(0, z), (.13, z), (.165, z + h), (.15, z + h), (.14, z + h - .06), (0, z + h - .06)], 16, k); hue = [(.60, .02, .04), (.72, .32, .42), (.76, .74, .66), (.75, .45, .03), (.40, .05, .30), (.70, .16, .03)][int(g.integers(6))]
        for q in range(24): a, e = g.uniform(0, 6.28), g.uniform(0, .19); t = np.array([*c, z + h - .05]); p = t + (math.cos(a) * e, math.sin(a) * e, g.uniform(.24, .42) - e * .5); tube(FS_, [t + (math.cos(a) * e * .4, math.sin(a) * e * .4, 0), p], .004, 4, (.05, .16, .03)); k = rj(hue); blob(FL, p, .026, k, .8); [leaf(FS_, p, (math.cos(w), math.sin(w), .5), (0, 0, 1), .036, .017, k, .5, 2) for w in np.arange(6) * 1.047]; leaf(FS_, t + (p - t) * .5, (math.cos(a + 1), math.sin(a + 1), .4), (0, 0, 1), .13, .025, rj((.05, .17, .03), .25), -.2, 3)
ext('ExtFlowerPots', FB2, 'M_VCMatte', .7); ext('ExtBlooms', FL, 'M_Produce', 1.2); ext('ExtStems', FS_, 'M_ProduceLeaf', 1.2)
# ------------------------------------------------ palms, lamps, cars, people
emit_, emit = emit, (lambda n, b, m, *a: raw(n, b, m)); feather('P_Date', 5, 8.5, .24, 60, 3.6, 1.35, 1.5, .52, .022); emit = emit_
[(put(f'P_Date{e}', x, y, 0, a), ) for x, y, a in ((12.5, cen[1] + 6.5, 40), (-12.0, cen[1] - 6.0, 200), (26.6, cen[1], 120), (-26.0, cen[1], 10)) for e in ('_Leaves', '_Trunk')]
def lane(wid, s, k, kind, back=False):
    l = LineString(way[wid]); s = min(s, l.length - 1); p, q = [np.array(l.interpolate(v).coords[0]) for v in (s, s + .5)]; d = (q - p) / np.hypot(*(q - p)); d = -d if back else d; n = np.array([d[1], -d[0]]); put('X_' + kind, *(p + n * k), -.14, math.degrees(math.atan2(d[1], d[0])) - 90)
for a in ((544921616, 20, -.2, 'taxi_a'), (544921616, 48, 0, 'sedan'), (544921616, 95, .1, 'van'), (544921616, 140, 0, 'taxi_b'), (545576576, 40, 1.6, 'sedan'), (545576576, 62, 1.6, 'taxi_a'), (545576576, 52, -1.7, 'sedan'), (545576577, 30, 2.2, 'sedan'), (545576577, 52, 2.2, 'van'), (545576577, 78, -2.2, 'sedan'), (545576577, 120, 2.2, 'taxi_a'), (579200155, 25, 2.2, 'van'), (579200155, 48, 2.2, 'sedan')): lane(*a)
for w, x, y, a in ((4, -13.4, 5.6, 200), (9, -8.3, 1.9, 8), (3, -8.9, 1.2, 12), (8, -1.2, 3.2, 190), (10, 5.5, 4.6, 185), (6, 1.6, 2.6, 80), (7, 9.6, 5.2, 15), (2, 33.0, -18.9, 0), (6, 35.6, -18.2, 184), (10, 41.5, -17.6, 170), (8, 38.2, -20.4, 20)): person(w, x, y, a)
for i in range(46):
    x, y = g.uniform(8, 62) if i % 3 else g.uniform(-60, -22), g.uniform(1.2, 8.8); ped(float(x), float(y), 0, float(g.choice((0, 180)) + g.uniform(-25, 25)))
KU = unary_union(KIOSK).buffer(3.2 if 0 else 2.6)
for i in range(60):
    p = (g.uniform(-48, 48), g.uniform(-44, -17))
    if COURT.buffer(-3.2).contains(Point(*p)) and not KU.contains(Point(*p)) and math.hypot(p[0] - 25, p[1] + 18.5) > 6: ped(float(p[0]), float(p[1]), 0, float(g.uniform(0, 360)))
for i in range(70):
    p = (g.uniform(-150, 150), g.uniform(-110, 60)); q = Point(*p)
    if land.contains(q) and not FOOT.buffer(1).contains(q) and not any(h[0].buffer(.6).contains(q) for h in LOTS): ped(float(p[0]), float(p[1]), 0, float(g.uniform(0, 360)))
print('OUTSIDE', 'houses', nb, 'stalls', order)

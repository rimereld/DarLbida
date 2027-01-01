# The street and the park of Rue Felix et Max Guedj; run by home.py. Road, side streets and mapped houses from OpenStreetMap; kerbs, wall, garden and lamps after references/C4.jpg.
g = np.random.default_rng(91); EXT, TOWN = [], []
def ext(n, b, m, sm=0): emit(n, b, m, sm); EXT.append(n)
exec(part('market_street.py', 'def big(', 'GR, GP')); REG = sbox(-330, -150, 150, 190); YC, RW_ = 8.1, 4.1
main_ = way[39627491]; main_ = main_[main_[:, 0].argsort()]; near_line = [(x, y + (YC - float(np.interp(0, main_[:, 0], main_[:, 1]))) * 1.) for x, y in main_]; near_line = [(x, YC if x > -62 and x < 60 else y) for x, y in near_line]; ML = LineString(near_line)
wide = lambda w: {'primary': 3.3 * int(w['lanes'] or 3), 'secondary': 8.0, 'service': 5.4, 'residential': 6.5, 'tertiary': 7.5, 'living_street': 6.}.get(w['kind'])
SKIP = {39627491}; RL_ = [(w, way[w['id']]) for w in MAPS if not w['area'] and w['kind'] != 'building' and wide(w) and w['id'] not in SKIP and len(w['pts']) > 1 and w['name'] not in ('Rue Mohamed Ben Lahcen', 'Rue Mohamed Sennoun')]
HB = unary_union([sbox(0, -17, 34, 0), sbox(-27, -17, 0, 0), sbox(-55.5, -20, -33.5, 0)]); ROAD = unary_union([ML.buffer(RW_, cap_style=2), *[LineString(p).buffer(wide(w) / 2) for w, p in RL_]]).intersection(REG).difference(HB.buffer(2.2)).union(sbox(-32.6, -60, -28.4, 6)).union(sbox(-61.3, -60, -57.1, 6)).buffer(1.8).buffer(-1.8).buffer(-1.).buffer(1.)
ROAD = unary_union([Polygon(q.exterior, [h for h in q.interiors if Polygon(h).area > 25]) for q in rings(ROAD) if q.area > 60]); land = REG.difference(ROAD)
PARK = land.intersection(Polygon([*[(x, y + RW_ + 2.95) for x, y in near_line if -135 < x < 120][::1], (128, 11.2 + 4), (128, 84), (20, 78), (-140, 40)]).buffer(0)).difference(ROAD.buffer(2.6)); PARK = max(rings(PARK), key=lambda q: q.area)
GR, GP, FAR, PT, KT, GRS, PTH, WAL, COP = [Buf() for _ in range(9)]; pathw = unary_union([LineString([(40, 15), (22, 30), (-10, 34), (-60, 32), (-110, 30)]).buffer(1.5), LineString([(-10, 34), (-4, 60), (10, 78)]).buffer(1.5), LineString([(22, 30), (60, 46), (126, 50)]).buffer(1.5), Point(-10, 34).buffer(6)]).intersection(PARK)
big(GR, ROAD, 0); big(GP, land.difference(PARK).difference(HOLES), .15); big(GRS, PARK.difference(pathw), .30, 24.); big(PTH, pathw, .31, 24.); big(FAR, sbox(-900, -700, 700, 800).difference(REG), -.05, 200.)
u = 0.
for q in rings(ROAD):      # kerb stones, painted red and white in turn and worn
    for h_, h in enumerate([q.exterior, *q.interiors]):
        l = LineString(h.coords) if h.is_ccw else LineString(list(h.coords)[::-1]); n = max(4, int(l.length / 1.0)); pt = [l.interpolate(l.length * i / n).coords[0] for i in range(n)]
        for i in range(n):
            a, b = np.array(pt[i]), np.array(pt[(i + 1) % n])
            if np.hypot(*(b - a)) < .05: continue
            S = Side(b, a) if h_ == 0 else Side(a, b); red = (i // 2) % 2 == 0; k = (.20, .030, .026) if red else (.33, .315, .285); k = tuple(np.array(k) * g.uniform(.7, 1.05) * (1 if g.random() > .12 else .0) + np.array((.17, .16, .145)) * (0 if g.random() > .25 else .35)) ; k = k if sum(k) > .1 else (.20, .19, .17); far_ = abs(a[0]) > 130; k = (.20, .19, .17) if far_ else k
            KT.poly([S.p(0, 0, 0), S.p(S.l - .012, 0, 0), S.p(S.l - .012, .15, -.02), S.p(0, .15, -.02)], [(0, 0)] * 4, k); KT.poly([S.p(0, .15, -.02), S.p(S.l - .012, .15, -.02), S.p(S.l - .012, .158, -.24), S.p(0, .158, -.24)], [(0, 0)] * 4, tuple(v * .95 for v in k))
at_ = lambda d: np.array(ML.interpolate(d).coords[0]); X0 = ML.project(Point(0, YC))
d = 2.
while d < ML.length - 5:      # centre line, worn
    a, b = at_(d), at_(d + 2.6); S = Side(a, b)
    if all(abs((a + b)[0] / 2 - xc) > 4.5 for xc in (-24.5, -64.5)): c_ = tuple(np.array((.36, .35, .32)) * g.uniform(.6, 1.)); PT.poly([(*S.p(0, 0, .06)[:2], .005), (*S.p(0, 0, -.06)[:2], .005), (*S.p(S.l, 0, -.06)[:2], .005), (*S.p(S.l, 0, .06)[:2], .005)][::-1], [(0, 0)] * 4, c_)
    d += 6.6
for xc in (-24.5, -64.5): [PT.poly([(xc - 1.6, y, .005), (xc + 1.6, y, .005), (xc + 1.6, y + .5, .005), (xc - 1.6, y + .5, .005)], [(0, 0)] * 4, tuple(np.array((.40, .39, .36)) * g.uniform(.75, 1))) for y in np.arange(4.4, 12, 1.0)]
for x, y, r_ in ((21, 6.2, .32), (-9, 9.3, .32), (-44, 7.0, .32), (12, 2.4, .30)): z_ = .006 if y > 4 else .157; PT.poly([(x + r_ * math.cos(a), y + r_ * math.sin(a), z_) for a in np.linspace(0, 6.283, 25)[:-1]], [(0, 0)] * 24, (.05, .05, .05)); [PT.poly([(x - .22, y + e - .012, z_ + .002), (x + .22, y + e - .012, z_ + .002), (x + .22, y + e + .012, z_ + .002), (x - .22, y + e + .012, z_ + .002)], [(0, 0)] * 4, (.10, .10, .095)) for e in (-.14, -.05, .05, .14)]
# ------------------------------------------------ the low wall of the park, with its worn coping; two openings
pl = LineString([(x, y + RW_ + 2.95) for x, y in near_line if -135 < x < 120]); gaps = [(-31, -26), (38, 43)]; WL = []
xs = np.arange(-126, 112, 2.0)
for a, b in zip(xs, xs[1:]):
    if any(a < q[1] and b > q[0] for q in gaps): continue
    ya, yb_ = [float(np.interp(x, *np.array(pl.coords).T)) for x in (a, b)]; S = Side((b, yb_), (a, ya)) ; N_ = Side((a, ya + .34), (b, yb_ + .34)); S = Side((a, ya), (b, yb_)); u0 = a
    for T, o in ((S, 1), (N_, -1)): pass
    WAL.poly([(a, ya, .15), (b, yb_, .15), (b, yb_, .84), (a, ya, .84)], [(a, 0), (b, 0), (b, .7), (a, .7)], (1, 0, float(g.uniform(.6, 1)))); WAL.poly([(b, yb_ + .34, .15), (a, ya + .34, .15), (a, ya + .34, .84), (b, yb_ + .34, .84)], [(b, 0), (a, 0), (a, .7), (b, .7)], (1, 0, .8)); e = float(g.uniform(-.008, .008)); z0, z1 = .84, .93 + e
    COP.wall(np.array([(a + .006, ya - .05), (b - .006, yb_ - .05), (b - .006, yb_ + .39), (a + .006, ya + .39)]), z0, z1, (1, 0, float(g.uniform(.5, 1)))); COP.flat([np.array([(a + .006, ya - .05), (b - .006, yb_ - .05), (b - .006, yb_ + .39), (a + .006, ya + .39)])], z1, (1, 0, float(g.uniform(.5, 1))))
for q in gaps:
    for x in q: y = float(np.interp(x, *np.array(pl.coords).T)) + .17; box(WAL, (x, y), .55, .55, .15, 1.25, 0, (1, 0, .9)); box(COP, (x, y), .66, .66, 1.25, 1.36, 0, (1, 0, .8))
wy = lambda x: float(np.interp(x, *np.array(pl.coords).T))
# ------------------------------------------------ garden: palms, trees, hedges, flower bushes, benches
HED = Buf()
def bush(x, y, rx, ry, h, n, z=.30, tone=1.):      # leaves on the skin of a rounded bush
    for _ in range(n):
        a = g.uniform(0, 6.283); t = math.acos(g.uniform(0, 1)) ; q = g.uniform(.58, 1.07) if g.random() < .4 else g.uniform(.88, 1.05); nrm = np.array([math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)]); o = np.array([x + rx * q * nrm[0], y + ry * q * nrm[1], z + .05 + h * q * max(.02, nrm[2] ** .7)]); d = nrm + g.normal(0, .45, 3); d /= np.linalg.norm(d); w = np.cross(d, (0, 0, 1.)); w /= max(.1, np.linalg.norm(w)); l = g.uniform(.045, .085); w = w * l * .26; up = nrm * l * .09; c_ = tuple(np.array((.035, .075, .016)) * tone * g.uniform(.5, 1.6) * (.35 + .65 * min(1, max(0, (q - .6) / .35))) * (np.array((1.5, 1.15, .7)) if g.random() < .06 else 1)); tip = o + d * l - nrm * l * .18
        for sd in (1, -1): HED.poly([o, o + d * l * .32 + w * sd + up, o + d * l * .68 + w * sd * .72 + up * .7, tip][::sd], [(0, 0), (1, 0), (1, 1), (0, 1)], c_)      # two halves folded along the middle rib
    lathe(HED, (x, y), [(0, z), (min(rx, ry) * .58, z), (min(rx, ry) * .62, z + h * .42), (min(rx, ry) * .40, z + h * .62), (0, z + h * .68)], 10, (.008, .014, .004))
x = 31.
while x > -120:
    if not any(q[0] - 1.5 < x < q[1] + 1.5 for q in gaps): h = float(g.choice((.75, .9, 1.1, 1.5))); bush(x, wy(x) + 1.6 + g.uniform(0, .5), .85, .75, h, 1000 if x > 4 else 420 if x > -45 else 160)
    x -= 1.45 if g.random() < .72 else 4.4
emit_, emit = emit, (lambda n, b, m, *a: raw(n, b, m)); feather('P_Date', 5, 7.2, .25, 74, 3.9, 1.4, 1.65, .55, .024); feather('P_Yucca', 6, 1.5, .10, 34, 1.5, 1.3, .7, .30, .03, False); emit = emit_
TREES = []
def tr(n, x, y, s=1.):
    if not PARK.contains(Point(x, y)) or pathw.buffer(.6).contains(Point(x, y)) or any(math.hypot(x - a, y - b) < 2.6 for a, b in TREES): return
    TREES.append((x, y)); [put(n + e, x, y, .25, float(g.uniform(0, 360)), s * {'X_ficus': 5.6, 'X_FanPalm': 11.}.get(n, 1)) for e in (('_Leaves', '_Trunk') if n.startswith('P_') else ('',))]
tr('X_FanPalm', 10.5, 19.3, 1.12); tr('P_Date', -1.5, 19.6, 1.12); tr('P_Date', 14.8, 25.0, 1.2); tr('P_Date', -14, 21, 1.0); tr('P_Date', -19.5, 19.5, .92); tr('P_Date', 2.6, 23.5, 1.1); tr('X_ficus', 7.4, 27.5, 1.15); tr('P_Date', 16.6, 19.0, .8); tr('P_Yucca', 12.2, 21.8, 1.2); tr('P_Yucca', 7.6, 22.4, 1.3); tr('X_ficus', -7.5, 18.8, .75); tr('X_FanPalm', -36, 20, 1.); tr('P_Date', -44, 19, 1.05); tr('X_FanPalm', 47, 20, 1.05); tr('P_Date', 56, 24, 1.1)
for _ in range(190):
    x, y = float(g.uniform(-128, 124)), float(g.uniform(16, 84)); k = g.random(); tr('X_ficus' if k < .62 else 'P_Date' if k < .84 else 'X_FanPalm' if k < .93 else 'P_Yucca', x, y, float(g.uniform(.8, 1.3))) if not (y < 19.5 and x > -10) else None
for _ in range(60):
    x, y = float(g.uniform(-60, 40)), float(g.uniform(20, 46)); p_ = Point(x, y)
    if PARK.contains(p_) and not pathw.buffer(1.2).contains(p_): bush(x, y, g.uniform(.6, 1.2), g.uniform(.6, 1.2), g.uniform(.5, 1.3), 380 if y < 30 else 150, tone=float(g.uniform(.7, 1.5)))
BN = Buf(); [box(BN, (0, e), 1.8, .09, .44, .48, 0, (.10, .16, .06)) for e in (-.18, -.06, .06, .18)]; [box(BN, (0, .26 + .02 * i), 1.8, .035, .58 + .13 * i, .67 + .13 * i, 0, (.10, .16, .06)) for i in range(3)]; [box(BN, (e, .03), .06, .5, 0, .44, 0, (.03, .03, .03)) for e in (-.75, .75)]; [box(BN, (e, .28), .05, .05, .44, .98, 0, (.03, .03, .03)) for e in (-.75, .75)]; emit('P_ParkBench', BN, 'M_VCSatin', world=True)
for x, y, a in ((4, 31.0, 0), (-28, 31.2, 0), (-50, 30.6, 0), (30, 31.5, 20), (-10, 41, 0)): put('P_ParkBench', x, y, .31, a)
# ------------------------------------------------ street lamps, signs, bins
LA = Buf(); pz = [(0, 0), (.0, 7.2), (.10, 7.75), (.42, 8.12), (.95, 8.28), (1.75, 8.36)]; lathe(LA, (0, 0), [(.15, 0), (.15, .03), (.10, .05), (.095, 1.1), (.075, 1.15), (.055, 7.2)], 14, (.30, .30, .29)); tube(LA, [(0, q, z) for q, z in pz[1:]], [.052, .05, .045, .04, .036], 10, (.30, .30, .29)); box(LA, (0, 2.05), .26, .72, 8.33, 8.43, 0, (.33, .33, .32)); box(LA, (0, 2.05), .20, .60, 8.315, 8.33, 0, (.75, .74, .70)); box(LA, (0, -.0), .13, .02, .5, .9, 0, (.24, .24, .23)); emit('P_StreetLamp', LA, 'M_VCSatin', .7, world=True)
for x in (29.6, 5.0, -19.6, -44.5, -69., -94.): yk = float(np.interp(x, *np.array(near_line).T)) - RW_ - .45; put('P_StreetLamp', x, yk, .15, 0)
BI = Buf(); box(BI, (0, 0), .42, .38, .12, .98, 0, (.11, .125, .13)); box(BI, (0, 0), .48, .44, .98, 1.04, 0, (.16, .17, .17)); box(BI, (0, -.195), .28, .01, .74, .88, 0, (.01, .01, .01)); [box(BI, (e, 0), .05, .34, 0, .12, 0, (.05, .05, .05)) for e in (-.16, .16)]; emit('P_BinGrey', BI, 'M_VCSatin', world=True); put('P_BinGrey', 7.6, .75, .15, 180)
GB_ = Buf(); lathe(GB_, (0, 0), [(.0, 0), (.25, 0), (.30, .82), (.33, .84), (.33, .90), (0, .92)], 16, (.015, .14, .075)); emit('P_BinGreen', GB_, 'M_VCSatin', .7, world=True); [put('P_BinGreen', x, y, .15, 0) for x, y in ((3.9, 2.3), (3.3, 2.5))]
SG_ = Buf(); tube(SG_, [(0, 0, 0), (0, 0, 2.5)], .028, 8, (.34, .34, .33)); lathe(SG_, (0, 0), [(0, 0)], 3); n = 24; [SG_.poly([(r_ * math.cos(a) , -.035 - o, 2.55 + r_ * math.sin(a)) for a in np.linspace(0, 6.283, n + 1)[:-1]], [(0, 0)] * n, c_) for r_, o, c_ in ((.30, 0, (.34, .02, .02)), (.235, .004, (.02, .07, .30)))]; SG_.poly([(-.19, -.045, 2.72), (-.15, -.045, 2.76), (.19, -.045, 2.38), (.15, -.045, 2.34)], [(0, 0)] * 4, (.34, .02, .02)); SG_.poly([(r_ * math.cos(a), .035, 2.55 + r_ * math.sin(a)) for r_ in (.30,) for a in np.linspace(0, 6.283, n + 1)[:-1]], [(0, 0)] * n, (.28, .28, .27)); emit('P_NoParking', SG_, 'M_VCSatin', world=True); put('P_NoParking', -19, 12.75, .15, -90); put('P_NoParking', -27.8, 3.2, .15, -90)
# ------------------------------------------------ goods in front of the grocer, people, cars
CRT, PRO, LEAF, IN_ = Buf(), Buf(), Buf(), []; src = part('market_court.py', '# ------------------------------------------------ goods: crates on a slope', "order = 0\n"); exec(src); g = np.random.default_rng(92)
put('P_Stall2', 2.0, .65, .15, 0, .62), put('P_Stall2_Fruit', 2.0, .65, .15, 0, .62), put('P_Stall2_Leaf', 2.0, .65, .15, 0, .62)
# ------------------------------------------------ town
LOTS = []; HOU = [Polygon(ccw(way[w['id']])).buffer(0) for w in MAPS if w['kind'] == 'building']; keep = unary_union([ROAD.buffer(1.6), PARK.buffer(1), HB.buffer(.3)]); HOU = [h for h in HOU if h.geom_type == 'Polygon' and h.area > 60 and REG.contains(h) and h.intersection(keep).area < .12 * h.area]; LOTS += [h.difference(keep) for h in HOU]
free_ = REG.difference(unary_union([ROAD.buffer(3.2), PARK.buffer(3), HB.buffer(.02), *[h.buffer(.3) for h in HOU]]))
xs = [(34.0, 53), (53, 74), (74, 92), (92, 114), (114, 135)] + [(-62 - 21 * i - 21, -62 - 21 * i) for i in range(12)]
band_ = ML.buffer(40).difference(ML.buffer(RW_ + 3.9)); used = []
for a, b in xs:
    q = free_.intersection(sbox(a, -150, b, 190)).intersection(ML.buffer(RW_ + 21).difference(ML.buffer(RW_ + 3.95)))
    for p in rings(q):
        if p.geom_type == 'Polygon' and p.area > 110: LOTS.append(p); used.append(p)
rest = free_.difference(unary_union([p.buffer(.3) for p in used]))
for i in range(-17, 8):
    for j in range(-8, 10):
        o = 10 if j % 2 else 0; q = rest.intersection(sbox(i * 20 + o, j * 20 - 4, i * 20 + 20 + o, j * 20 + 16))
        for p in rings(q):
            if p.geom_type == 'Polygon' and p.area > 150: LOTS.append(p)
nb = 0
for q in LOTS:
    for p in rings(q):
        if p.geom_type != 'Polygon' or p.area < 70: continue
        r = ccw(Polygon(p.exterior).simplify(.5).exterior.coords); r = r[np.hypot(*(r - np.roll(r, -1, 0)).T) > .6]
        if len(r) < 3: continue
        m = r.mean(0); building(r, 300 + nb, int(g.choice((5, 6, 6, 7))), ('deco', 'hr', 'deco')[int(g.integers(3))], ground=4.9, fh=3.4, tone=float(g.uniform(.85, 1))); nb += 1
for k, b in FB.items(): emit('F_' + k, b, FM[k]); b.f and TOWN.append('F_' + k)
for n, b, m, s_ in (('ExtRoad', GR, 'M_Asphalt', 0), ('ExtPave', GP, 'M_MktPave', 0), ('ExtFar', FAR, 'M_Paving', 0), ('ExtPaint', PT, 'M_VCMatte', 0), ('ExtKerb', KT, 'M_VCMatte', 0), ('ExtLawn', GRS, 'M_HomeLawn', 0), ('ExtPath', PTH, 'M_MktBed', 0), ('ExtWall', WAL, 'M_HomeWall', 0), ('ExtCoping', COP, 'M_CineConcrete', 0), ('ExtHedge', HED, 'M_ProduceLeaf', 0)): ext(n, b, m, s_)
exec(open(f'{ROOT}/blender/street_details.py').read()); street_details(ROAD, land.difference(PARK).difference(HOLES), 0, .15, (20, 8), 95., leaves=1.8)
for w, x, y, a in ((9, 12.2, 1.35, 4), (10, 10.2, 1.75, 186), (4, 1.9, 2.6, 190), (2, 15.8, 12.95, 180), (7, -22.0, 7.5, 92), (6, -13.0, 1.6, 5), (8, -30.0, 1.9, 182), (3, 26.0, 2.2, 176)): person(w, x, y, a, 0. if 4 < y < 12 else .15)
for x, y, a, k in ((-1.2, 5.05, -90, 'sedan'), (-6.9, 5.0, -90, 'sedan'), (-12.4, 5.05, -90, 'sedan'), (-17.6, 5.05, -90, 'taxi_b'), (-36.5, 5.0, -90, 'van'), (-42.3, 5.0, -90, 'taxi_a'), (-48.2, 5.05, -90, 'sedan'), (-54, 5.0, -90, 'sedan'), (-40.5, 10.3, 90, 'taxi_a'), (-78, 8.6, 90, 'sedan')): put('X_' + k, x, y, 0, a)
def ped(x, y, z, a):
    if all(math.hypot(x - q[0], y - q[1]) > .9 for q in near_) and all(math.hypot(x - v['eye'][0], y - v['eye'][1]) > 8 for v in P['shots'].values()): put(f'X_ped{(1, 2, 3, 4, 6)[R.randint(0, 4)]}', x, y, z, a - 90); near_.append((x, y, z))
for i in range(60): x = float(g.uniform(-58, 50)); y = float(g.choice((g.uniform(1.0, 3.0), g.uniform(13, 14.3)), p=(.8, .2))); ok = not (-33.5 < x < -27 and y < 4) and not (0 < x < 9 and y < 3); ok and ped(x, y, .15, float(g.choice((0, 180)) + g.uniform(-14, 14)))
for i in range(14): x, y = float(g.uniform(-60, 36)), float(g.uniform(28, 36)); pathw.contains(Point(x, y)) and ped(x, y, .31, float(g.uniform(0, 360)))
print('STREET houses', nb, 'trees', len(TREES), 'land', round(PARK.area))

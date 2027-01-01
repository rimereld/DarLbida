# The street, the café terrace and the town round the arcades of Boulevard Mohammed V; run by avenue.py.
g = np.random.default_rng(77); EXT, TOWN = [], []
def ext(n, b, m, sm=0): emit(n, b, m, sm); EXT.append(n)
exec(part('market_street.py', 'def big(', 'GR, GP')); REG = sbox(-470, -75, 100, 75); SX = [(-59.3, -75, 0, 7.6), (-172.8, -75, 0, 7.6), (-304.5, -75, 0, 8.), (45.5, -75, 0, 7.)]; SY = [(-47.2, 17, 75, 5.5), (-78.4, 17, 75, 6.5), (-176, 17, 75, 7.), (-226, 17, 75, 6.5), (-300, 17, 75, 7.5)]
ROAD = unary_union([sbox(-470, 1.7, 100, 15.1), *[sbox(x - w / 2, a, x + w / 2, 3) for x, a, b, w in SX], *[sbox(x - w / 2, 14, x + w / 2, b) for x, a, b, w in SY]]).buffer(-.01).buffer(1.6).buffer(-1.6 - .0).buffer(-1.).buffer(1.).intersection(REG)
land = REG.difference(ROAD); GR, GP, KB, FAR, RL, PT = [Buf() for _ in range(6)]; big(GR, ROAD, 0); big(GP, land.difference(unary_union([sbox(-51.8, -4.3, 36.2, 0), sbox(-164.6, -4.3, -66.7, 0)])), .14); big(FAR, sbox(-900, -700, 700, 700).difference(REG), -.05, 200.)
for q in rings(ROAD):
    for h_, h in enumerate([q.exterior, *q.interiors]):
        r = np.array(h.coords)[:-1]; r = r if area(r) > 0 else r[::-1]; u = 0
        for a, b in zip(r, np.roll(r, -1, 0)):
            l = np.hypot(*(b - a))
            if l > .03: S = Side(b, a) if h_ == 0 else Side(a, b); KB.poly([S.p(0, 0, 0), S.p(l, 0, 0), S.p(l, .15, 0), S.p(0, .15, 0)], [(u, 0), (u + l, 0), (u + l, .15), (u, .15)]); KB.poly([S.p(0, .15, 0), S.p(l, .15, 0), S.p(l, .15, -.25), S.p(0, .15, -.25)], [(u, .2), (u + l, .2), (u + l, .45), (u, .45)])
            u += l
for yc in (6.95, 10.45):      # tram rails flush with the asphalt
    for sg in (-1, 1):
        for i in range(-470, 100, 10): y = yc + sg * .735; RL.poly([(i, y - .034, .006), (i + 10, y - .034, .006), (i + 10, y + .034, .006), (i, y + .034, .006)], [(0, 0), (10, 0), (10, .07), (0, .07)], (1, 0, 1)); PT.poly([(i, y - sg * .07 - .025, .004), (i + 10, y - sg * .07 - .025, .004), (i + 10, y - sg * .07 + .025, .004), (i, y - sg * .07 + .025, .004)], [(0, 0)] * 4, (.01, .01, .01))
def paint(x0, x1, y, w=.12): PT.poly([(x0, y - w / 2, .005), (x1, y - w / 2, .005), (x1, y + w / 2, .005), (x0, y + w / 2, .005)], [(0, 0)] * 4, tuple(np.array((.34, .33, .30)) * g.uniform(.75, 1.)))
for y, on, st in ((5.05, 3., 8.), (12.35, 3., 8.), (8.7, 10., 10.)): [paint(x, min(x + on, 100), y) for x in np.arange(-470, 100, st)]
for xc in (-53.6, -65., -167.2, -178.4): [paint(xc - 1.5, xc + 1.5, y, .5) for y in np.arange(2.6, 14.8, 1.05)]      # crossings
PT, PTD = halves(PT)
for n, b, m in (('ExtRoad', GR, 'M_Asphalt'), ('ExtPaintDark', PTD, 'M_VCMatte'), ('ExtPave', GP, 'M_MktPave'), ('ExtKerb', KB, 'M_CineConcrete'), ('ExtFar', FAR, 'M_Paving'), ('ExtRails', RL, 'M_RailSteel'), ('ExtPaint', PT, 'M_RoadPaint')): ext(n, b, m)
exec(open(f'{ROOT}/blender/street_details.py').read()); street_details(ROAD, land, 0, .14, (-70, 6), 125.)
# ------------------------------------------------ town: blocks across the street and behind
LOTS = []; fr = land.buffer(-.0).difference(unary_union([sbox(-51.8, -19, 36.2, 5), sbox(-164.6, -19, -66.7, 5), sbox(-470, -2, 100, 17.6)]))
xs = -326.
for w in (19, 15, 23, 17, 21, 16, 24, 18, 20, 15, 22, 17, 19, 23, 16, 21, 18, 20, 25, 17, 15, 20): LOTS.append((fr.intersection(sbox(xs, 17.5, xs + w, 33)), 's')); xs += w
xs = -298.
for w in (22, 19, 25, 21, 23, 16): LOTS.append((fr.intersection(sbox(xs, -17, xs + w, -2.1)), 'n')); xs += w
xs = -466.
for w in (24, 20, 26, 22, 23, 19): LOTS += [(fr.intersection(sbox(xs, 17.5, xs + w, 33)), 's'), (fr.intersection(sbox(xs, -17, xs + w, -2.1)), 'n')]; xs += w
LOTS.append((sbox(-498, -12, -472, 30), 's')); LOTS += [(fr.intersection(sbox(-330, -18, -309, -2.1)), 'n'), (fr.intersection(sbox(51, -20, 75, -2.1)), 'n'), (fr.intersection(sbox(75, -20, 99, -2.1)), 'n')]
for x0 in range(-164, 40, 20): LOTS.append((fr.intersection(sbox(x0, -42, x0 + 20, -24)), 'b'))
nb = 0
for q, kd in LOTS:
    for p in rings(q):
        if p.geom_type != 'Polygon' or p.area < 70: continue
        r = ccw(Polygon(p.exterior).simplify(.4).exterior.coords); r = r[np.hypot(*(r - np.roll(r, -1, 0)).T) > .5]
        if len(r) < 3: continue
        building(r, 100 + nb, int(g.choice((5, 6, 6, 7))) if kd != 'b' else int(g.choice((4, 5, 6))), ('deco', 'deco', 'hr', 'deco')[int(g.integers(4))], ground=5.0, fh=3.4, tone=float(g.uniform(.75, 1))); nb += 1
for k, b in FB.items(): emit('F_' + k, b, FM[k]); b.f and TOWN.append('F_' + k)
# ------------------------------------------------ café: amber band over the glazing, rattan chairs, round tables with tea, the board
def sign(t, x, z, h, wm):      # thin painted letters
    V, F, w_, hh = letters(t, 1); k = min(h / hh, wm / w_); [SIGN.poly([SB.p(x + V[a][0] * k, z + V[a][1] * k, -.474) for a in f], [(0, 0)] * len(f), (.52, .46, .34)) for f in F if min(V[a][2] for a in f) > .02]
S = SB; c2 = [s for s in SBC][-5:]; AMB = (.34, .115, .010)
for a, b in zip(c2, c2[1:] + [SB.l - .4]):
    if b - a < 2: continue
    S.box(SH, a + .36, b - .36, 2.45, 3.05, -.62, -.48, AMB); S.box(SH, a + .36, b - .36, 3.05, 4.25, -.60, -.52, (.012, .012, .012)); [S.box(MET, x, x + .02, 3.1, 4.2, -.52, -.50) for x in np.arange(a + .45, b - .4, .13)]
sign('QAHWA D LCORNICHE', (c2[1] + c2[2]) / 2, 2.75, .20, 2.5); sign('QAHWA W ATAY', (c2[2] + c2[3]) / 2, 2.75, .20, 2.2); sign('FTOUR W GHDA', (c2[0] + c2[1]) / 2, 2.75, .20, 2.2)
CANE, WEAVE = (.20, .095, .032), (.33, .235, .115)
RW, RH, RP = .225, .47, .50; top = lambda x: .45 + RH * max(0, 1 - (x / RW) ** 2) ** (RP / 2); back = lambda z: -.195 - .055 * (z - .45) / RH      # outline and lean of the back
def rattan(B):      # bistro chair facing +y: round woven back inside a cane hoop
    tube(B, [(.215 * math.cos(a), .215 * math.sin(a), .445) for a in np.linspace(0, 6.283, 25)], .016, 8, CANE); tube(B, [(.185 * math.cos(a), .185 * math.sin(a), .20) for a in np.linspace(0, 6.283, 19)], .008, 6, CANE)
    for sx in (-1, 1): tube(B, [(.185 * sx, .185, 0), (.165 * sx, .145, .43)], .013, 8, CANE)
    hoop = [(RW * math.cos(a), back(top(RW * math.cos(a))), top(RW * math.cos(a))) for a in np.linspace(math.pi, 0, 29)]; tube(B, [(-.20, -.235, 0), (-.215, -.20, .30)] + hoop + [(.215, -.20, .30), (.20, -.235, 0)], .014, 8, CANE)
    q = [(.205 * math.cos(a), .205 * math.sin(a)) for a in np.linspace(0, 6.283, 25)[:-1]]; B.flat([np.array(q)], .458, WEAVE); B.poly([(*p, .440) for p in q[::-1]], [(0, 0)] * 24, WEAVE)
    n, m = 16, 20; dx = 2 * RW / n; dz = RH / m      # woven cells, over and under
    for a in range(n):
        for b in range(m):
            x0, x1, z0, z1 = -RW + a * dx, -RW + (a + 1) * dx, .45 + b * dz, .45 + (b + 1) * dz; e = lambda x, z: min(z, top(x) - .004)
            if min(top(x0), top(x1)) < z0 + .004: continue
            k = tuple(v * (1.08 if (a + b) % 2 else .66) for v in WEAVE); p = [(x0, z0), (x1, z0), (x1, e(x1, z1)), (x0, e(x0, z1))]; [B.poly([(u, back(v) + .003 * o, v) for u, v in p][::o], [(0, 0)] * 4, k) for o in (1, -1)]
B = Buf(); rattan(B); emit('P_Rattan', B, 'M_VCMatte', .7, world=True); B = Buf(); lathe(B, (0, 0), [(0, .70), (.33, .70), (.35, .715), (.35, .735), (.33, .745), (0, .745)], 26, (.30, .17, .07)); lathe(B, (0, 0), [(.22, 0), (.22, .015), (.05, .05), (.028, .10), (.028, .70)], 14, (.018, .017, .016))
for x, y, k in ((.12, .08, (.36, .16, .025)), (-.13, -.05, (.07, .03, .012))): lathe(B, (x, y), [(.0, .748), (.026, .748), (.033, .84), (.030, .84), (.026, .815), (0, .815)], 10, k)
lathe(B, (-.02, .15), [(0, .746), (.06, .746), (.07, .757), (0, .752)], 12, (.50, .48, .44)); emit('P_BistroTable', B, 'M_VCMatte', .7, world=True)
B = Buf()
for sg in (1, -1):
    f = lambda x, z, d=0.: (x, sg * (.28 - .25 * z / 1.15 + d), z); o = 1 if sg < 0 else -1
    B.poly([f(-.29, .16), f(.29, .16), f(.29, 1.10), f(-.29, 1.10)][::o], [(0, 0)] * 4, (.013, .017, .014)); [tube(B, [f(x, 0), f(x, 1.17)], .022, 6, (.16, .07, .025)) for x in (-.31, .31)]; [tube(B, [f(-.31, z), f(.31, z)], .020, 6, (.16, .07, .025)) for z in (.14, 1.13)]
emit('P_Board', B, 'M_VCMatte', world=True); BD = np.array([36.2 - c2[2] + .25, 1.05]); put('P_Board', *BD, .14, 12)
xw = [(36.2 - (c2[1] + c2[2]) / 2 + e, y) for e, y in ((.95, .55), (-.75, .70), (.7, -1.35), (-.95, -1.55))] + [(36.2 - (c2[2] + c2[3]) / 2 + e, y) for e, y in ((1.0, .5), (-.75, .65), (.85, -1.5), (-.8, -1.3))] + [(36.2 - (c2[0] + c2[1]) / 2 + e, y) for e, y in ((.9, .6), (-.8, .6), (.1, -1.5))]; TB = []
for i, (x, y) in enumerate(xw):
    put('P_BistroTable', x, y, .145, float(g.uniform(0, 360))); TB.append(Point(x, y).buffer(.95))
    for t in (g.uniform(-.25, .25), math.pi + g.uniform(-.25, .25)) + ((-math.pi / 2,) if i % 3 == 0 else ()): put('P_Rattan', x + .66 * math.cos(t), y + .66 * math.sin(t), .145, math.degrees(t) + 90 + float(g.uniform(-18, 18)))
T = Side(BD + (.28, .30), BD + (-.28, .30)); tl = Buf()
for i, t in enumerate(('LYOUMA', 'NOSS NOSS', 'ATAY B NE3NA3', 'MSEMMEN', 'HARIRA')): V, F, w_, hh = letters(t, 3); k = min((.10 if i == 0 else .068) / hh, .46 / w_); z0 = .98 - i * .155; [tl.poly([(-v[0] * k, .28 - .25 * (z0 + v[1] * k) / 1.15 + .012, z0 + v[1] * k) for v in (V[a] for a in f)], [(0, 0)] * len(f), (.50, .48, .42)) for f in F if max(V[a][2] for a in f) > .02 and min(V[a][2] for a in f) > .02]
emit('P_BoardText', tl, 'M_VCMatte', world=True); put('P_BoardText', *BD, .14, 12)
# ------------------------------------------------ overhead wires of the tram, hung between the houses
WIR = Buf()
for x in range(-300, 90, 30):
    if not any(abs(x - q[0]) < 8 for q in SX + SY): tube(WIR, [(x, .8, 7.6), (x, 6.95, 6.6), (x, 10.45, 6.6), (x, 17.5, 7.6)], .006, 4)
for y in (6.95, 10.45): [tube(WIR, [(x, y, 6.55), (x + 30, y, 6.55)], .007, 4) for x in range(-300, 90, 30)]
ext('ExtWires', WIR, 'M_Cable')
emit_, emit = emit, (lambda n, b, m, *a: raw(n, b, m)); feather('P_Date', 5, 8.5, .24, 60, 3.6, 1.35, 1.5, .52, .022); emit = emit_; [put('P_Date' + e, x, y, .14, a) for x, y, a in ((-183, 16.6, 40), (-232, 16.6, 200), (-300, 16.8, 120)) for e in ('_Leaves', '_Trunk')]
# ------------------------------------------------ cars, people
for x, y, a, k in ((6.2, 3.05, -90, 'van'), (1.3, 3.0, -90, 'sedan'), (-3.5, 3.05, -90, 'sedan'), (-8.8, 3.0, -90, 'taxi_b'), (-18.5, 3.0, -90, 'sedan'), (-24.3, 3.05, -90, 'van'), (-33, 3.0, -90, 'sedan'), (-39, 3.0, -90, 'sedan'), (-72, 3., -90, 'sedan'), (-79, 3., -90, 'taxi_a'), (-92, 3., -90, 'sedan'), (-104, 3., -90, 'van'), (-117, 3., -90, 'sedan'), (-140, 3., -90, 'sedan'), (-20.5, 11.4, 90, 'sedan'), (-58, 11.2, 90, 'taxi_a'), (-190, 11.3, 90, 'sedan'), (-212, 11.2, 90, 'van'), (-88, 6.9, -90, 'sedan'), (-198, 7., -90, 'taxi_a'), (-30, 14.1, 90, 'sedan'), (-205, 14., 90, 'sedan'), (-222, 14., 90, 'taxi_b')): put('X_' + k, x, y, 0, a + 180 * 0)
near_ += [(x, y, 0) for x, y in xw]; BUSY = unary_union(TB)
for w, x, y, a in ((9, 17.0, .75, 185), (4, 24.6, -2.9, 10), (3, 21.3, -3.1, 200), (8, 15.2, -2.0, 175), (10, -3.2, -1.2, 5), (6, -7.6, -2.9, 190), (2, 9.4, -2.4, 350), (7, 6.6, 6.4, 82), (4, -9.2, .6, 180), (9, 12.3, -3.0, 20)): person(w, x, y, a, 0. if y > 1.7 else .145)
def ped(x, y, z, a):
    if all(math.hypot(x - q[0], y - q[1]) > .75 for q in near_) and all(math.hypot(x - v['eye'][0], y - v['eye'][1]) > 7 for v in P['shots'].values()): put(f'X_ped{R.randint(1, 6)}', x, y, z, a - 90); near_.append((x, y, z))
for i in range(95):
    x = float(g.uniform(-165, 34)); y = float(g.choice((g.uniform(-3.4, -1.0), g.uniform(.5, 1.3), g.uniform(15.8, 17.0)))); ok = land.contains(Point(x, y)) and not BUSY.contains(Point(x, y)); ok and ped(x, y, .145, float(g.choice((0, 180)) + g.uniform(-14, 14)))
for i in range(40): x, y = float(g.uniform(-300, -165)), float(g.choice((-.8, .6, 16.2))); land.contains(Point(x, y)) and ped(x, y, .145, float(g.choice((0, 180))))
print('STREET houses', nb)

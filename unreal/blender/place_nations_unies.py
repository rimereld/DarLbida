# Landmarks and street furniture of Place des Nations Unies, after public photos (Wikimedia Commons, see scripts/places.json "photos"). Executed by casa_layout.py.
g2 = lambda x, z: np.array([x - CX, CZ - z], float)
CAM, HEAD, FPX, HOR = g2(*P['photo']['eye']), P['photo']['heading'], P['photo']['f'], P['photo']['horizon']; EYEZ = P['photo']['height']
def at(u, d):      # ground point seen at pixel column u, d metres in front of the camera
    f = np.array([math.sin(HEAD), math.cos(HEAD)]); s = np.array([f[1], -f[0]]); return CAM + f * d + s * (u - 1000) / FPX * d
def depth(v): return EYEZ * FPX / (v - HOR)
def px(u, v): return at(u, depth(v))
# ------------------------------------------------ clock tower: 5.3 m square shaft, open lantern, clock stage, ribbed dome
def sq(c, w): return np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)], float) * w / 2 + c
def arch(w, h, spring, n=14):      # slightly pointed horseshoe outline, from left foot to right foot
    r_ = w / 2 * 1.10; L_ = [(-w / 2, 0), (-w / 2, spring)]; a = np.linspace(math.pi * 1.10, -math.pi * .10, n); return L_ + [(r_ * math.cos(t), spring + w * .14 + r_ * max(math.sin(t), -.4) * (h - spring - w * .14) / r_) for t in a] + [(w / 2, spring), (w / 2, 0)]
def pierced(S, B, x0, x1, z0, z1, holes, dep, c, back=None):      # wall panel with arched openings, reveals and an optional back plane
    mid = []
    for cx, zb, o in holes: mid.append(np.array([(cx + x, zb + z) for x, z in o]))
    rings = [[Vector((x0, z0, 0)), Vector((x1, z0, 0)), Vector((x1, z1, 0)), Vector((x0, z1, 0))]] + [[Vector((*q, 0)) for q in m] for m in mid]; al = [v for r_ in rings for v in r_]
    for t in tessellate_polygon(rings):
        q = [al[i] for i in t]
        if (q[1] - q[0]).cross(q[2] - q[0]).z < 0: q = q[::-1]
        B.poly([S.p(v.x, v.y) for v in q], [(v.x, v.y) for v in q], c)
    for m in mid:
        for a, b in zip(m, np.roll(m, -1, 0)): q = [S.p(*b), S.p(*a), S.p(*a, -dep), S.p(*b, -dep)]; B.poly(q, [(0, 0), (.3, 0), (.3, dep), (0, dep)], c); B.poly(q[::-1], [(0, 0), (.3, 0), (.3, dep), (0, dep)], c)
        if back is not None:
            for t in tessellate_polygon([[Vector((*q, 0)) for q in m]]):
                q = [m[i] for i in t]; q = q if np.cross(q[1] - q[0], q[2] - q[0]) > 0 else q[::-1]; back.poly([S.p(*v, -dep) for v in q], [tuple(v) for v in q], c)
TW, TS, TC, TK, TG = Buf(), Buf(), Buf(), Buf(), Buf(); c0 = g2(441, 232); K = (1, 0, .6); D_ = (1, 0, .25)
def course(z, w, h=.22, out=.16): q = sq(c0, w + 2 * out); TS.wall(q, z, z + h, K); TS.flat([q], z + h, K); TS.flat([q], z - .001, K)
def dbl(q): TK.poly(q, [(0, 0), (1, 0), (1, 1), (0, 1)]); TK.poly(q[::-1], [(0, 0), (1, 0), (1, 1), (0, 1)])
def sides(w): q = sq(c0, w); return [Side(a, b) for a, b in zip(q, np.roll(q, -1, 0))]
W_ = 5.3; H0, H1, H2, H3, H4 = 3.0, 9.0, 18.4, 24.4, 29.5
q = sq(c0, W_ + .3); TS.wall(q, 0, H0, D_); course(H0, W_ + .3, .2, .1)
for i, S in enumerate(sides(W_)):
    sl = [(x, 6.3, [(-.22, 0), (.22, 0), (.22, .95), (-.22, .95)]) for x in (1.2, 2.65, 4.1)]; pierced(S, TW, 0, W_, H0, H1, sl, .35, K, TK)
    pierced(S, TW, 0, W_, H1, H2, [(W_ / 2, H1 + .5, arch(3.5, 7.4, 5.0))], .28, K); S2 = Side(np.array(S.p(.6, 0, -.28)[:2]), np.array(S.p(W_ - .6, 0, -.28)[:2]))      # recessed arch field with a small window
    pierced(S2, TW, 0, S2.l, H1 + .3, H2, [(S2.l / 2, H1 + 4.3, [(-.32, 0), (.32, 0), (.32, 1.0), (-.32, 1.0)])], .3, (1, 0, .85), TK)
    for k in range(-9, 26):      # lattice relief in the spandrels
        for sg in (1, -1):
            L_ = [(k * .42 + sg * t, H1 + 6.2 + t) for t in np.arange(0, 3.0, .12)]; o = np.array(arch(3.5, 7.4, 5.0)[2:-2]); seg = []
            for x, z in L_ + [(99, 0)]:
                ok = .3 < x < W_ - .3 and z < H2 - .35 and ((x - W_ / 2) / 2.08) ** 2 + (max(z - H1 - 5.9, 0) / 2.25) ** 2 > 1
                if ok: seg.append((x, z))
                elif len(seg) > 1: a, b = seg[0], seg[-1]; d = .035; P_ = S.p; TS.poly([P_(a[0] - d, a[1], .05), P_(a[0] + d, a[1], .05), P_(b[0] + d, b[1], .05), P_(b[0] - d, b[1], .05)], [(0, 0), (.1, 0), (.1, 1), (0, 1)], (1, 0, .9)); seg = []
                else: seg = []
    for x0, x1, z0, z1 in ((0, .24, H1, H2), (W_ - .24, W_, H1, H2), (.24, W_ - .24, H2 - .3, H2)): S.box(TS, x0, x1, z0, z1, 0, .07, K)
course(H1, W_, .28, .2); course(H2, W_, .3, .3)
def merlons(z, w, out, n):
    for S in sides(w + 2 * out):
        for k in range(n): x = (k + .5) * S.l / n; S.box(TS, x - .16, x + .16, z, z + .42, -.28, 0, K); S.box(TS, x - .08, x + .08, z + .42, z + .6, -.24, -.04, K)
merlons(H2 + .3, W_, .28, 7); TS.flat([sq(c0, W_)], H2 + .31, D_); W3 = 3.7
for S in sides(W3):
    pierced(S, TW, 0, W3, H2 + .3, H3, [(x, H2 + 1.35, arch(.72, 3.4, 2.3, 10)) for x in (.82, W3 / 2, W3 - .82)], .45, K)
    for x in (.36, 1.34, 2.36, W3 - .36): p_ = S.p(x, 0, .02); lathe(TS, p_[:2], [(.15, H2 + 1.35), (.10, H2 + 1.5), (.10, H2 + 3.4), (.17, H2 + 3.65)], 10, K)
TK.flat([sq(c0, 1.3)], H3 - .3, D_); q = sq(c0, 1.2); TW.wall(q, H2 + .3, H3, D_); course(H3, W3, .25, .28); W4 = 4.0
for S in sides(W4):
    S.quad(TW, 0, W4, H3 + .25, H4, 0, K); m, zc = W4 / 2, H3 + 2.75
    for x0, x1, z0, z1 in ((0, .3, H3 + .25, H4), (W4 - .3, W4, H3 + .25, H4)): S.box(TS, x0, x1, z0, z1, 0, .09, K)
    for sc, B, d in ((1.36, TS, .06), (1.18, TC, .09)):      # scalloped surround, then the white dial
        n = 72; ring = [(m + sc * (1 + .07 * math.cos(8 * h)) * math.cos(h), zc + sc * (1 + .07 * math.cos(8 * h)) * math.sin(h)) for h in np.linspace(0, 2 * math.pi, n + 1)]
        for a, b in zip(ring, ring[1:]): B.poly([S.p(m, zc, d), S.p(*a, d), S.p(*b, d)], [(m, zc), a, b], K)
    ck = lambda h, r0, r1, w: dbl([S.p(m + math.sin(h) * r0 - math.cos(h) * w, zc + math.cos(h) * r0 + math.sin(h) * w, .11), S.p(m + math.sin(h) * r0 + math.cos(h) * w, zc + math.cos(h) * r0 - math.sin(h) * w, .11), S.p(m + math.sin(h) * r1 + math.cos(h) * w, zc + math.cos(h) * r1 - math.sin(h) * w, .11), S.p(m + math.sin(h) * r1 - math.cos(h) * w, zc + math.cos(h) * r1 + math.sin(h) * w, .11)])
    for h in range(12): ck(h * math.pi / 6, .78, .98, .045)
    ck(math.radians(318), -.1, .55, .05); ck(math.radians(200), -.15, .85, .035)
course(H4, W4, .25, .25); merlons(H4 + .25, W4, .22, 5); TS.flat([sq(c0, W4)], H4 + .3, D_)
lathe(TW, c0, [(1.5, H4 + .3), (1.5, H4 + 1.2)], 32, K); dm = [(1.55 * math.cos(t) * (1.04 if t < .5 else 1), H4 + 1.2 + 2.5 * math.sin(t)) for t in np.linspace(0, math.pi / 2 - .02, 14)]; lathe(TS, c0, dm, 192, (1, 0, .75), .09, 24)
z = H4 + 3.6; tube(TK, [(*c0, z), (*c0, z + 2.0)], .035); [lathe(TK, c0, [(r_ * math.sin(t), z + h - r_ * math.cos(t)) for t in np.linspace(.02, math.pi - .02, 9)], 14) for h, r_ in ((.45, .22), (1.0, .16), (1.4, .11))]
emit('Tower_Wall', TW, 'M_Tower'); emit('Tower_Stone', TS, 'M_TowerStone'); emit('Tower_White', TC, 'M_TowerWhite'); emit('Tower_Dark', TK, 'M_DarkInside')

# ------------------------------------------------ rampart of the old medina, along its mapped line
RW, RC = Buf(), Buf(); rr = np.random.default_rng(5)
line = [(178, 251), (332.3, 245.4), (335.4, 244.5), (351.5, 239.6), (372.4, 238.9), (371.9, 230.5), (384.3, 230.2), (455.5, 228.9), (470.3, 220.7), (477.2, 213.5)]; gaps = [(344.0, 4.0, 5.2), (351.6, 3.0, 5.0), (384.4, 3.4, 5.4)]
ph = rr.uniform(0, 6.28, (6, 2)); noise = lambda u, z: sum(math.sin(u * f + ph[i][0]) * math.cos(z * f * 1.3 + ph[i][1]) / (1 + i * .4) for i, f in enumerate((.17, .39, .83, 1.7, 3.1, 5.3))) / 3
u = 0
for k, (a, b) in enumerate(zip(line, line[1:])):
    A, B_ = g2(*a), g2(*b); S = Side(A, B_); S = S if S.n[1] < 0 or abs(S.n[1]) < .2 else Side(B_, A); H = 7.4 if a[0] < 440 else 5.7; nx = max(1, int(S.l / .7)); nz = 10; X, Z = np.linspace(0, S.l, nx + 1), np.linspace(0, H, nz + 1)
    gap = lambda x, z: any(abs((S.a + S.t * x)[0] + CX - gx) < gw / 2 and z < gh for gx, gw, gh in gaps) and S.l > 5
    vc = lambda x, z: (min(1, max(0, 1.12 - .9 * max(0, noise(u + x, z) - .45) * 2)), 0, min(1, max(0, .35 + .5 * noise(u * .7 + x * .6, z * .3) + .5 * max(0, 1 - z / 1.2) + .35 * max(0, z - H + .9))))
    for i in range(nx):
        for j in range(nz):
            if gap((X[i] + X[i + 1]) / 2, Z[j]): S.quad(TK, X[i], X[i + 1], Z[j], Z[j + 1], -1.0); continue
            n0 = len(RW.v); S.quad(RW, X[i], X[i + 1], Z[j], Z[j + 1]); RW.uv[n0:] = [(q[0] + u, q[1]) for q in RW.uv[n0:]]
            RW.c[n0:] = [(*vc(x, z_), 1) for x, z_ in ((X[i], Z[j]), (X[i + 1], Z[j]), (X[i + 1], Z[j + 1]), (X[i], Z[j + 1]))]
    S.box(RC, -.1, S.l + .1, H, H + .22, -1.3, .1, (1, 0, .6)); Side(np.array(S.p(S.l, 0, -1.2)[:2]), np.array(S.p(0, 0, -1.2)[:2])).quad(RW, 0, S.l, 0, H); u += S.l
emit('Rampart', RW, 'M_Rampart'); emit('Rampart_Coping', RC, 'M_TowerStone')

# ------------------------------------------------ Zevaco's globe: steel bands on great circles, 15 m across
GB, GR = Buf(), Buf(); gc = np.array([*g2(404, 282.7), .45]); rg = np.random.default_rng(11); N_ = []
for t, n in ((.35, 5), (.75, 8), (1.1, 11), (1.42, 9)): N_ += [(t + rg.uniform(-.08, .08), 2 * math.pi * k / n + rg.uniform(-.15, .15), rg.uniform(-.22, .22)) for k in range(n)]
for i, (t, p_, off) in enumerate(N_):
    n = np.array([math.sin(t) * math.cos(p_), math.sin(t) * math.sin(p_), math.cos(t)]); x = np.cross(n, [0, 0, 1.]); x /= np.linalg.norm(x); y = np.cross(n, x); Rr = 7.35 + .05 * (i % 4); rad = Rr * math.sqrt(1 - off * off); prev = None
    for h in np.linspace(0, 2 * math.pi, 121):
        o = rad * (math.cos(h) * x + math.sin(h) * y) + n * off * Rr; nn = o / np.linalg.norm(o); w = n * .115
        cur = [gc + o - w, gc + o + w, gc + o + w - nn * .035, gc + o - w - nn * .035] if o[2] > -.05 else None
        if prev and cur:
            for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)): GB.poly([prev[a], cur[a], cur[b], prev[b]][::-1], [(0, h), (0, h + .3), (.2, h + .3), (.2, h)], (1, max(0, 1 - o[2] / 2.4) * (i % 3 > 0), rg.uniform(.35, .75)))
        prev = cur
lathe(GR, gc[:2], [(7.75, 0), (7.75, .62), (7.2, .62), (7.2, .1)], 64); [tube(GR, [(gc[0] + 7.4 * math.cos(h), gc[1] + 7.4 * math.sin(h), .7), (gc[0] + 3 * math.cos(h + .3), gc[1] + 3 * math.sin(h + .3), .35)], .08, 6) for h in np.arange(0, 6.2, .35)]
emit('Globe', GB, 'M_Globe'); emit('Globe_Base', GR, 'M_GlobeRed')

# ------------------------------------------------ planter in the foreground, with its low walls
PW, PS, PL2 = Buf(), Buf(), Buf(); a, b, c, e = px(1262, 966), px(2330, 985), at(1700, 46), at(1318, 46); a0, b0, e0 = a, b, e
for s, t in ((a, b), (e, a)): S = Side(s, t); S.box(PW, 0, S.l, 0, .95, -.32, 0)
PS.flat([np.array([a, b, at(2330, 46), e])], .55); S = Side(at(1430, 29), at(2400, 25)); S.box(PL2, 0, S.l, .3, 1.35, -.25, 0)
emit('Planter', PW, 'M_PebbleWall'); emit('Planter_Soil', PS, 'M_Earth'); emit('Planter_White', PL2, 'M_Plaster_Casa')
K1 = Buf(); q = [px(1185, 948), px(1195, 965), px(2400, 1008)]; r2 = [px(1240, 860)] + q      # its kerb, red and white
for s, t in zip(r2, r2[1:]): S = Side(s, t); S.box(K1, 0, S.l, 0, .17, -.22, 0)
emit('Planter_Kerb', K1, 'M_Kerb'); PV = Buf(); PV.flat([np.array([px(1240, 860), px(1188, 948), px(1198, 965), px(2400, 1008), b, a, e])], .15); emit('Planter_Pavement', PV, 'M_Paving')

# ------------------------------------------------ leaves: feather palms (date palms on the avenue, slim ones in the planter) and yuccas
feather('P_Date1', 1, 6.6, .34, 130, 4.6, 1.45, 1.75, .58, .034); feather('P_Date2', 2, 5.6, .36, 120, 4.3, 1.4, 1.9, .56, .034); feather('P_Slim1', 3, 2.7, .11, 15, 2.6, 1.25, 1.5, .62, .02, False); feather('P_Slim2', 4, 3.0, .10, 11, 2.4, 1.3, 1.2, .6, .02, False)
def yucca(name, seed, n, L, w):
    B = Buf(); r = np.random.default_rng(seed)
    for i in range(n):
        az, th = r.uniform(0, 6.283), 1.5 * r.random() ** .7; d = np.array([math.cos(az) * math.cos(th), math.sin(az) * math.cos(th), math.sin(th)]); s = np.array([-math.sin(az), math.cos(az), 0]) * w; l = L * r.uniform(.75, 1.1); o = np.array([0, 0, .35]); m = o + d * l * .5; t = o + d * l - np.array([0, 0, .12 * l]); c = (1, 0, r.random()); B.poly([o - s * .6, o + s * .6, m + s, m - s], [(0, 0), (1, 0), (1, 1), (0, 1)], c); B.poly([m - s, m + s, t], [(0, 0), (1, 0), (.5, 1)], c)
    emit(name, B, 'M_PalmLeaf')
yucca('P_Yucca1', 1, 150, .85, .022); yucca('P_Yucca2', 2, 110, 1.1, .03); TT = Buf(); zz = np.linspace(0, 1, 40); tube(TT, np.stack([.012 * np.sin(zz * 3), 0 * zz, zz], 1), .021 + .008 * np.exp(-zz * 14) + .0004 * (np.arange(40) % 2), 28); emit('P_FanTrunk', TT, 'M_FanTrunk')

# ------------------------------------------------ street lamps: tapered galvanised masts with flat LED heads
def ring_loft(B, R_, c=(1, 0, .5), cap=True):      # closed skin through rings with the same number of points
    n = len(R_[0]); m = np.mean([np.mean(r_, 0) for r_ in R_], 0)
    def q_(q):
        q = [np.asarray(v, float) for v in q]; N = np.cross(q[1] - q[0], q[2] - q[0]); return q
    for a, b_ in zip(R_, R_[1:]):
        for i in range(n): j = (i + 1) % n; B.poly(q_([a[i], a[j], b_[j], b_[i]]), [(i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, .2), (i / n, .2)], c)
    if cap: B.poly(R_[0][::-1], [(v[0], v[1]) for v in R_[0][::-1]], c); B.poly(R_[-1], [(v[0], v[1]) for v in R_[-1]], c)
def led(B, L_, o, a, tilt=.12, k=1.):      # one lamp head: slim aluminium body with fins, clear panel below
    f, s, up = np.array([math.cos(a) * math.cos(tilt), math.sin(a) * math.cos(tilt), math.sin(tilt)]), np.array([-math.sin(a), math.cos(a), 0]), None; up = np.cross(f, s); P_ = lambda x, y, z: tuple(np.asarray(o) + (f * x + s * y + up * z) * k); R_ = []
    for x, w, h in ((-.10, .035, .03), (.0, .045, .035), (.07, .10, .05), (.16, .135, .06), (.50, .135, .05), (.66, .11, .034), (.72, .06, .02)):
        R_.append([P_(x, w * math.copysign(abs(math.cos(t)) ** .55, math.cos(t)), h * (math.copysign(abs(math.sin(t)) ** .7, math.sin(t)) * (1. if math.sin(t) > 0 else .35))) for t in np.linspace(0, 2 * math.pi, 21)[:-1]])
    ring_loft(B, R_, (1, 0, .55))
    for y in np.linspace(-.09, .09, 7): q = [P_(x, y + e, z) for x, z in ((.18, .055), (.48, .046)) for e in (-.004, .004)]; t = [P_(x, y + e, z) for x, z in ((.18, .078), (.48, .066)) for e in (-.004, .004)]; B.poly([q[0], q[2], t[2], t[0]], [(0, 0), (1, 0), (1, .1), (0, .1)]); B.poly([q[3], q[1], t[1], t[3]], [(0, 0), (1, 0), (1, .1), (0, .1)]); B.poly([t[0], t[2], t[3], t[1]], [(0, 0), (1, 0), (1, .1), (0, .1)])
    L_.poly([P_(.20, -.10, -.024), P_(.62, -.085, -.018), P_(.62, .085, -.018), P_(.20, .10, -.024)][::-1], [(0, 0), (1, 0), (1, 1), (0, 1)], (0, .2, 0)); L_.poly([P_(.20, -.10, -.024), P_(.62, -.085, -.018), P_(.62, .085, -.018), P_(.20, .10, -.024)], [(0, 0), (1, 0), (1, 1), (0, 1)], (0, .2, 0))
def mast(name, h, arms, r0=.09, reach=.9, k=1.):
    B, L_ = Buf(), Buf(); lathe(B, (0, 0), [(r0 * 2.3, 0), (r0 * 2.3, .025), (r0 * 1.15, .03), (r0 * 1.12, .10), (r0, .12), (r0, 1.4), (r0 * .97, 1.42), (r0 * .45, h), (.01, h + .02)], 20)
    for t in np.arange(4) * math.pi / 2 + .78: lathe(B, (r0 * 1.8 * math.cos(t), r0 * 1.8 * math.sin(t)), [(.018, .02), (.018, .055), (.001, .056)], 6)
    S = Side(np.array([-.055, -r0 * 1.02]), np.array([.055, -r0 * 1.02])); S.box(B, 0, .11, .55, .95, -.03, .006, (1, 0, .35))
    for a in arms:
        x, y = math.cos(a), math.sin(a); c_ = [(x * reach * t, y * reach * t, h - .35 + .45 * math.sin(t * math.pi / 2) ** .8) for t in np.linspace(0, 1, 9)]; tube(B, c_, np.linspace(.032, .026, 9), 10); led(B, L_, c_[-1], a, .14, k)
    emit(name, B, 'M_Galvanised'); emit(name + '_Lens', L_, 'M_LampLens')
mast('P_MastTall', 17, [0, 2.1, 4.2], .14, 1.1, 1.25); mast('P_Lamp', 11, [0, math.pi]); mast('P_LampSingle', 10, [0], .085, 1.5)
# ------------------------------------------------ traffic lights: grey pole, black housing with rounded corners, domed lenses under long hoods
def head(B, L_, G, c, z, lit, side):      # c = pole centre; the face looks along -Y
    o = np.array([c[0] + side * .235, c[1] - .02]); w, h, dp, e = .150, .47, .075, .045
    rr = lambda y, g=0.: [(o[0] + sx * (w - g - e) + (e) * math.cos(t), o[1] + y, z + sz * (h - g - e) + e * math.sin(t)) for sx, sz, t0 in ((1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi), (1, -1, 1.5 * math.pi)) for t in np.linspace(t0, t0 + math.pi / 2, 5)]
    ring_loft(B, [rr(-dp, .008), rr(-dp + .01), rr(dp - .02), rr(dp, .02)]); ring_loft(B, [[(x + (x - o[0]) * .18, y, zz + (zz - z) * .06) for x, y, zz in rr(-.012)], [(x + (x - o[0]) * .18, y, zz + (zz - z) * .06) for x, y, zz in rr(-.006)]])
    for zz in (z - h + .1, z + h - .1): tube(G, [(c[0], c[1], zz), (o[0] - side * (w - .02), o[1], zz)], .018, 8)
    for k, hue in enumerate((0., .5, 1.)):
        cz = z + .30 - k * .30; y0 = o[1] - dp; n = 28; R0 = .100; col = (float(k == lit), hue, 0)
        for i in range(5):      # dome
            a0, a1 = i / 5, (i + 1) / 5; r0_, r1_ = R0 * a0, R0 * a1; d0, d1 = .026 * (1 - a0 ** 2), .026 * (1 - a1 ** 2)
            for t0, t1 in zip(np.linspace(0, 2 * math.pi, n + 1), np.linspace(0, 2 * math.pi, n + 1)[1:]):
                P_ = lambda r_, d, t: (o[0] + r_ * math.cos(t), y0 - .004 - d, cz + r_ * math.sin(t)); q = [P_(r0_, d0, t0), P_(r1_, d1, t0), P_(r1_, d1, t1), P_(r0_, d0, t1)]; q = q[1:] if i == 0 else q; L_.poly(q, [(0, 0), (1, 0), (1, 1), (0, 1)][:len(q)], col)
        T_ = np.linspace(-.42, math.pi + .42, 19); ln = lambda t: .05 + .155 * max(0, math.sin(t) * .5 + .5) ** .8      # hood, longest over the top
        for t0, t1 in zip(T_, T_[1:]):
            H_ = lambda r_, t, d: (o[0] + r_ * math.cos(t), y0 - d, cz + r_ * math.sin(t) - d * .12); a_, b_ = [H_(.112, t0, 0), H_(.112, t1, 0), H_(.114, t1, ln(t1)), H_(.114, t0, ln(t0))], [H_(.107, t0, 0), H_(.107, t0, ln(t0)), H_(.107, t1, ln(t1)), H_(.107, t1, 0)]; B.poly(a_[::-1], [(0, 0), (1, 0), (1, 1), (0, 1)]); B.poly(a_, [(0, 0), (1, 0), (1, 1), (0, 1)]); B.poly(b_, [(0, 0), (1, 0), (1, 1), (0, 1)]); B.poly([a_[2], a_[3], b_[1], b_[2]], [(0, 0), (1, 0), (1, 1), (0, 1)])
def signal(name, h, reach=0, lit=0):
    B, L_, G = Buf(), Buf(), Buf(); lathe(G, (0, 0), [(.12, 0), (.12, .02), (.058, .025), (.058, h + (.35 if not reach else 0)), (.01, h + (.37 if not reach else .02))], 18); head(B, L_, G, (0, 0), h - .30, lit, 1)
    if reach: c_ = [(0, 0, h - .1), (0, 0, h + 1.2), (.12, 0, h + 1.9), (.5, 0, h + 2.35), (1.1, 0, h + 2.5), (reach, 0, h + 2.6)]; tube(G, c_, [.055, .052, .05, .046, .042, .035], 12); head(B, L_, G, (reach - .235, 0), h + 2.05, lit, 1); tube(G, [(reach, 0, h + 2.45), (reach, 0, h + 2.62)], .025, 8)
    emit(name, B, 'M_SignalBlack'); emit(name + '_Lens', L_, 'M_SignalLens'); emit(name + '_Pole', G, 'M_Galvanised')
signal('P_Signal', 3.1); signal('P_SignalGreen', 3.1, 0, 2); signal('P_SignalArm', 3.3, 3.6); B = Buf(); lathe(B, (0, 0), [(.09, 0), (.09, .015), (.03, .02), (.03, 2.62), (.002, 2.63)], 14)      # back of a round sign: dished sheet with a folded rim and two clamps
H_ = np.linspace(0, 6.283, 41); Q_ = lambda r_, t, y: (r_ * math.cos(t), y, 2.2 + r_ * math.sin(t))
for t0, t1 in zip(H_, H_[1:]):
    for (r0_, y0), (r1_, y1) in (((0, .044), (.325, .044)), ((.325, .044), (.328, .066)), ((.328, .066), (.338, .066)), ((.338, .066), (.340, .036)), ((.340, .036), (0, .036))): q = [Q_(r0_, t0, y0), Q_(r1_, t0, y1), Q_(r1_, t1, y1), Q_(r0_, t1, y0)]; q = q[1:] if r0_ == 0 else (q[:3] if r1_ == 0 else q); u_ = [(0, 0), (1, 0), (1, 1), (0, 1)][:len(q)]; B.poly(q, u_); B.poly(q[::-1], u_)
for z in (2.05, 2.35): box(B, np.array([0, .02]), .16, .05, z, z + .035)
emit('P_RoundSign', B, 'M_Galvanised')

# ------------------------------------------------ worn markings and tarmac repairs, traced from the ground of the photo
RP, RT = Buf(), Buf()
def patch(B, pp, z): q = np.array([px(*p_) for p_ in pp]); q = q if area(q) > 0 else q[::-1]; B.flat([q], z)
patch(RT, [(-200, 1085), (330, 1014), (560, 1022), (1165, 1100), (1100, 1160), (300, 1200), (-300, 1180)], .006); patch(RT, [(520, 1010), (600, 1000), (640, 1008), (560, 1020)], .007)
for s, t, w in (((1212, 1074), (1282, 968), .42), ((1240, 1078), (2300, 1120), .13), ((640, 916), (1170, 946), .16), ((760, 918), (935, 884), .12), ((1340, 1040), (1820, 1068), .12), ((1490, 994), (1770, 1006), .12), ((905, 915), (930, 908), .2), ((970, 890), (985, 886), .2), ((420, 897), (560, 906), .12), ((0, 893), (90, 893), .12)): RP.strip([px(*s), px(*t)], w, .013)
emit('Patches', RT, 'M_AsphaltPatch'); emit('Markings', RP, 'M_RoadPaint'); M2 = Buf(); ks = [px(*q) for q in ((558, 912), (600, 916), (700, 912), (985, 866), (930, 858), (600, 893))]; ks = np.array(ks); ks = ks if area(ks) > 0 else ks[::-1]      # the pointed island between the lanes
M2.flat([offset(ks, .2)], .15); K2 = Buf(); K2.wall(ks, 0, .15); ki = offset(ks, .2); [K2.poly([(*a_, .15), (*b_, .15), (*bi, .15), (*ai, .15)], [(0, 0), (np.hypot(*(b_ - a_)), 0), (np.hypot(*(b_ - a_)), .2), (0, .2)]) for a_, b_, ai, bi in zip(ks, np.roll(ks, -1, 0), ki, np.roll(ki, -1, 0))]; emit('Island', M2, 'M_Paving'); emit('Island_Kerb', K2, 'M_Kerb')

# ------------------------------------------------ what stands where: [mesh, x, y, z, turn in degrees, scale]
PROPS = []
def put(n, p_, rz=0., s=1., z=0.): PROPS.append([n, float(p_[0]), float(p_[1]), float(z), float(rz), float(s)])
VIEW = math.degrees(HEAD)      # turn 0 = model facing north; a car at turn -VIEW drives away from the camera
for u_, d, n, s in ((1085, 118, 1, 1.05), (1142, 140, 2, 1.0), (1210, 126, 1, 1.0), (1510, 97, 1, 1.12), (1372, 88, 2, 1.0), (1440, 100, 1, 1.0), (1960, 53, 2, .8), (1262, 150, 1, 1.1), (1172, 158, 2, 1.05), (1228, 128, 2, 1.0), (1245, 175, 2, 1.05), (1200, 142, 1, 1.0)):
    for part in ('_Leaves', '_Trunk'): put(f'P_Date{n}' + part, at(u_, d), u_ * 7 % 360, s)
for u_, d, n, s, t in ((1448, 21, 1, 1.05, 30), (1622, 25, 2, 1.1, 200), (1530, 30, 2, .8, 90), (1390, 27, 1, .8, 260)):
    for part in ('_Leaves', '_Trunk'): put(f'P_Slim{n}' + part, at(u_, d), t, s, .5)
for u_, d, n, s in ((1380, 20, 1, 1.1), (1600, 21, 2, .95), (1692, 22, 1, .95), (1766, 21, 1, 1.0), (1330, 19, 1, .8), (1475, 23, 2, .8), (1300, 22, 1, .9), (1350, 24, 2, .9)): put(f'P_Yucca{n}', at(u_, d), u_ % 360, s, .5)
for u_, v_, h, t in ((143, 870, 6.7, 10), (174, 868, 7.0, 130)): put('X_FanPalm', px(u_, v_), t, 4.3, h - .5 + .16); PROPS.append(['P_FanTrunk', *map(float, px(u_, v_)), .1, 0., [8.5, 8.5, h]])      # two fan palms on the pavement in front of the globe
put('P_MastTall', at(638, 47), 20, .8, .16); put('P_Lamp', at(1092, 110), 40); put('P_Lamp', at(1445, 55), 70, 1.05); put('P_LampSingle', at(1880, 84), 200); put('P_Lamp', at(980, 170), 0)
put('P_Signal', px(256, 876), -VIEW + 90, 1.0, .16); put('P_Signal', px(1288, 936), -VIEW - 25, .95, .15); put('P_RoundSign', px(1247, 938), -VIEW, .8, .15); put('P_SignalArm', at(1905, 48), -VIEW + 180, 1.0); put('P_Signal', px(632, 854), -VIEW + 160, .95, .16)
A_ = -VIEW; toR, toL = A_ - 90, A_ + 90
for t, u_, v_, a in (('taxi_a', 559, 882, A_ + 171), ('taxi_b', 806, 862, A_ + 172), ('taxi_a', 1097, 868, A_ - 3), ('taxi_b', 668, 822.5, toR + 14), ('van', 712, 841.8, toL + 18), ('van', 792, 837.2, toL + 14), ('truck', 878, 852, toR - 7), ('sedan', 1062, 852, toL + 2), ('van', 1012, 838, toR + 4), ('sedan', 1138, 846, A_ + 2), ('taxi_a', 1125, 837.5, A_ + 2), ('sedan', 1208, 833.5, A_ + 180), ('sedan', 1205, 825, A_ + 3), ('taxi_b', 1070, 830, A_ + 180), ('van', 545, 822, toL - 15)): put('X_' + t, px(u_, v_), a)
for k in range(12): put('X_' + ('sedan', 'van', 'sedan', 'taxi_a', 'truck', 'sedan', 'taxi_b')[k % 7], CAM + np.array([math.sin(HEAD), math.cos(HEAD)]) * (63 if k < 7 else 74) + np.array([math.cos(HEAD), -math.sin(HEAD)]) * (20 + (k % 7) * 7.2 + (k * 5 % 3) * .5), (toR if k < 7 else toL) + (k * 7 % 5 - 2))
PEOPLE = []      # [who, x, y, z, turn] in scene metres; turn 0 = facing south, like the MetaHumans
def person(n, p_, a, z=.16): PEOPLE.append([n, float(p_[0]), float(p_[1]), z, float(a + 180)])
for n, u_, v_, a, z in ((4, 206, 877, toR - 25, .16), (6, 305, 868, toL + 12, .16), (9, 403, 867.5, toL + 25, .16), (5, 480, 864, toR + 22, .16), (3, 615, 855, A_ - 10, .16), (10, 936, 870.5, toR - 8, .15), (7, 974, 867.2, toL + 15, .15), (8, 1212, 851, A_ + 160, .16), (4, 1238, 846, A_ + 20, .16), (2, 1300, 842.5, A_ + 195, .16), (8, 60, 852, toR + 10, .16), (1, 560, 852, toL, .16)): person(n, px(u_, v_), a, z)
put('X_ficus', at(1955, 27), 20, 5.0, -1.2); put('X_ficus', at(2040, 30), 90, 5.5, -1.0); put('X_ficus', at(15, 57), 0, 6); put('X_kiosk', at(1560, 89), 0, 3.0); put('X_busstop', at(1380, 84), 120, 4.0)
CARS_ = dict(taxi_a=(1.66, 3.74), taxi_b=(2.0, 4.04), sedan=(2.0, 4.26), van=(2.0, 4.06), truck=(2.66, 5.91)); CROSSING = {6, 7}      # the two who are walking across the end of the pointed island
def CHECK():      # nothing may stand in the road except cars, and no car may stand on a pavement or in another car
    def pin(q, p_):
        c = False
        for a, b in zip(p_, np.roll(p_, -1, 0)):
            if (a[1] > q[1]) != (b[1] > q[1]) and q[0] < a[0] + (q[1] - a[1]) / (b[1] - a[1]) * (b[0] - a[0]): c = not c
        return c
    edge = lambda q, p_: min(np.hypot(*(a + (b - a) * np.clip(((q - a) @ (b - a)) / max((b - a) @ (b - a), 1e-9), 0, 1) - q)) for a, b in zip(p_, np.roll(p_, -1, 0)))
    ccw = lambda p_: np.array(p_); own = [[ccw(ks)], [ccw([px(1240, 860), px(1188, 948), px(1198, 965), px(2400, 1008), b0, a0, e0])]]; paved = PAVED + own; build_ = [clean(pts(q[3])) for q in D['buildings'] if np.abs(pts(q[3]).mean(0)).max() < R]
    def on(q): return next((min(edge(q, r_) for r_ in P_) for P_ in paved if pin(q, P_[0]) and not any(pin(q, h) for h in P_[1:])), None)
    bad = []; boxes = []; back = lambda q: (round(1000 + ((q - CAM) @ np.array([math.cos(HEAD), -math.sin(HEAD)])) / ((q - CAM) @ np.array([math.sin(HEAD), math.cos(HEAD)])) * FPX), round(float((q - CAM) @ np.array([math.sin(HEAD), math.cos(HEAD)])), 1))
    for n, x, y, z, rz, sc in PROPS:
        q = np.array([x, y]); k = n[2:]
        if k in CARS_:
            w, l = CARS_[k]; a = math.radians(rz); f, s = np.array([-math.sin(a), math.cos(a)]), np.array([math.cos(a), math.sin(a)]); c = [q + s * w / 2 * i + f * l / 2 * j for i in (-1, 0, 1) for j in (-1, -.5, 0, .5, 1)]
            if any(on(v) is not None for v in c): bad.append((n, back(q), 'car on a pavement'))
            if any(np.hypot(*(q - o)) < (l + l2) / 2 * .75 for o, l2 in boxes): bad.append((n, back(q), 'cars too close'))
            boxes.append((q, l))
        elif not n.endswith(('_Leaves', '_Lens')) and 'Yucca' not in n and 'Slim' not in n:
            e = on(q)
            if e is None or e < .35: bad.append((n, back(q), 'in the road' if e is None else f'{e:.2f} m from the kerb'))
    for i, (n, x, y, z, a) in enumerate(PEOPLE):
        q = np.array([x, y]); e = on(q)
        if (e is None or e < .3) and i not in CROSSING: bad.append((f'person {n}', back(q), 'in the road' if e is None else f'{e:.2f} m from the kerb'))
        if any(np.hypot(*(q - o)) < l / 2 + .5 for o, l in boxes): bad.append((f'person {n}', back(q), 'in a car'))
    for b in bad: print('CHECK', *b)
    print('CHECK', len(PROPS), 'things and', len(PEOPLE), 'people,', len(bad), 'wrong')
STYLE.update({1846: dict(floors=12, kind='hr', fh=3.15, tone=1.0, setback=2), 1847: dict(floors=13, kind='grid', tone=.30, fh=3.0), 4: dict(floors=13, kind='hr', tone=.95), 1163: dict(floors=9, tone=.6, kind='grid'), 2646: dict(floors=7, kind='hr', tone=.9), 2644: dict(floors=5, tone=.95)})
def SKIP(i, q, p):
    if q[2]: return False
    m = p.mean(0); x, z = m[0] + CX, CZ - m[1]; near = min(np.hypot(*(np.array([dense(np.array([g2(*a), g2(*b)]), 3.)])[0] - m).T).min() for a, b in zip(line, line[1:]))
    return near < 11 or (z > 228 and z < 262 and x > 300) or (320 < x < 445 and 320 < z < 430) or (z > 215 and 475 < x < 560) or (z > 238 and x < 335 and z < 262)
far = at(1137, 330); fq = sq(far, 1) * 0 + far + np.array([(-13, -6), (13, -6), (13, 6), (-13, 6)]); building(fq, 77, 11, 'hr', tone=.6)

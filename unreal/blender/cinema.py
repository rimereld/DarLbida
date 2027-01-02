"""CINEGRAMA: the seafront cinema of Ain Diab (after Megarama), with invented films and its own lettering.
/Applications/Blender.app/Contents/MacOS/Blender -b -P blender/cinema.py
Real: the site, roads and houses (OpenStreetMap, maps/cinegrama.json) and the porch, ramp and facade, measured on mimi's photo references/C11.jpg. Invented: the lobby, films and signs.
Local frame: x = along the front (towards the left as you look at it), y = towards the boulevard, z up, 0 = middle of the porch. Written to kit/places/cinegrama."""
import json, os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); PLACE = 'cinegrama'; P = json.load(open(ROOT + '/scripts/places.json'))[PLACE]; OUT = f'{ROOT}/kit/places/{PLACE}'; os.makedirs(OUT, exist_ok=True)
exec(open(f'{ROOT}/blender/place_lib.py').read()); exec(open(f'{ROOT}/blender/place_kit.py').read()); TOP = 40.
g = np.random.default_rng(4); MAPS = json.load(open(ROOT + '/maps/cinegrama.json'))['ways']; way = {w['id']: np.array([loc(p) for p in w['pts']]) for w in MAPS}; tone = lambda a=.75, b=1.: (1, 0, float(g.uniform(a, b)))
def ccw(p): p = np.asarray(p, float); p = p[:-1] if np.hypot(*(p[0] - p[-1])) < .01 else p; return p if area(p) > 0 else p[::-1]
YC, YE = 17., 8.04; yf = lambda x: 7.5 + .006 * max(abs(x), 9.5) ** 2      # porch centre; the front wall, curving forward on both sides
XS_ = np.r_[np.arange(-110, -9.5, 1.0), -9.5, 9.5, np.arange(10, 110.1, 1.0)]; SITE = Polygon(ccw(way[1364921729])); BLD = SITE.intersection(Polygon([(x, yf(x)) for x in XS_] + [(110, -90), (-110, -90)])).buffer(0)
W, GR_, GG, GD, ST, PO, SL, DK, CON, RAIL = [Buf() for _ in range(10)]      # white walls, green frames, green glass, door glass, steel, posters, soffits, dark, concrete, rails
def edges(ring):      # pieces of about a metre, counter-clockwise, corners kept
    r = np.array(ring.coords)[:-1]; r = r if area(r) > 0 else r[::-1]; u = 0.
    for a, b in zip(r, np.roll(r, -1, 0)):
        l = np.hypot(*(b - a)); n = max(1, round(l / 1.05))
        for i in range(n): yield Side(a + (b - a) * i / n, a + (b - a) * (i + 1) / n), (a + (b - a) * (i + .5) / n), u + l * i / n
        u += l
def quad(B, S, z0, z1, d=0., u=0., c=(1, 0, .95)): B.poly([S.p(0, z0, d), S.p(S.l, z0, d), S.p(S.l, z1, d), S.p(0, z1, d)], [(u, z0), (u + S.l, z0), (u + S.l, z1), (u, z1)], c)
def top(B, S, z, d0, d1, u=0., down=False): q = [S.p(0, z, d1), S.p(S.l, z, d1), S.p(S.l, z, d0), S.p(0, z, d0)]; t = [(u, 0), (u + S.l, 0), (u + S.l, d1 - d0), (u, d1 - d0)]; B.poly(q[::-1] if down else q, t[::-1] if down else t, (1, 0, .9))
fore = lambda m: abs(m[0]) < 46 and m[1] > 4
middle = lambda m, w=9.5: abs(m[0]) < w and abs(m[1] - YE) < .3; back = lambda m: m[1] < -24
# ------------------------------------------------ ground floor: posters wall, green window band, balcony band
Z1, Z2, Z3, ZT, ZR = 2.8, 4.45, 6.1, 4.75, 9.5
for q in rings(BLD):
    for S, m, u in edges(q.exterior):
        if fore(m):      # above the posters: slanted green glass between thin rails
            for j in range(6): a, b = Z2 + (Z3 - Z2) * j / 6, Z2 + (Z3 - Z2) * (j + 1) / 6; da, db = .22 - .60 * j / 6, .22 - .60 * (j + 1) / 6; GG.poly([S.p(0, a, da), S.p(S.l, a, da), S.p(S.l, b, db), S.p(0, b, db)], [(u, a), (u + S.l, a), (u + S.l, b), (u, b)], tone(.5, 1)); S.box(W, 0, S.l, b - .022, b + .022, db - .05, db + .05, (1, 0, .95))
            quad(W, Side(S.p(S.l, 0)[:2], S.p(0, 0)[:2]), ZT, Z3, .42, u); S.box(W, 0, S.l, Z2 - .10, Z2 + .03, -.1, .30, (1, 0, .95)); S.box(ST, 0, S.l, 2.50, Z2 - .10, -.1, .12)
            if int(u / 1.05) % 2 == 0: tube(W, [S.p(0, Z2, .25), S.p(0, Z3, -.35)], .028, 6, (1, 0, .95))
        else: quad(W, S, Z2, Z3, .28, u); top(W, S, Z2, 0, .28, u, True); top(W, S, Z3, .06, .28, u)
        fore(m) or quad(W, Side(S.p(S.l, 0)[:2], S.p(0, 0)[:2]), ZT, Z3, -.06, u)
        for h in (6.32, 6.52): tube(RAIL, [S.p(0, h, .16), S.p(S.l, h, .16)], .02, 6, (1, 0, .5))
        if int(u) % 2 == 0: tube(RAIL, [S.p(0, Z3, .16), S.p(0, 6.52, .16)], .018, 6, (1, 0, .5))
        if middle(m): continue
        if back(m): quad(W, S, 0, Z2, 0, u); continue
        if fore(m):      # sand-coloured foot, dark windows, then the poster band
            quad(CON, S, 0, 1.0, .03, u); top(CON, S, 1.0, -.2, .03, u); quad(GG, S, 1.0, 2.5, -.16, u, tone(0, .3)); S.box(GR_, -.03, .03, 1.0, 2.5, -.18, -.04); S.box(GR_, 0, S.l, 1.0, 1.06, -.18, -.05)
            if int(u / 1.05) % 5 == 0: S.box(CON, -.28, .28, 1.0, 2.5, -.18, .03)
            continue
        quad(W, S, .22, Z1, 0, u); quad(CON, S, 0, .22, .03, u); top(CON, S, .22, 0, .03, u); top(W, S, Z1, -.22, 0, u)
        quad(GG, S, Z1, Z2, -.18, u, tone(0, 1)); S.box(GR_, -.035, .035, Z1, Z2, -.2, -.08)
        for h in (Z1 + .04, (Z1 + Z2) / 2, Z2 - .04): S.box(GR_, 0, S.l, h - .03, h + .03, -.2, -.09)
        if int(u / 1.05) % 7 == 0: S.box(W, -.16, .16, Z1, Z2, -.2, .0, (1, 0, .95))
# ------------------------------------------------ terrace, upper floor set back, wide eaves, roof and the big halls behind
IN = BLD.buffer(-2.4, join_style=2); EAV = BLD.buffer(-.8, join_style=2); slab(CON, BLD.buffer(-.05).difference(IN.buffer(-.1)), ZT)
for q in rings(IN):
    for S, m, u in edges(q.exterior):
        mid_ = abs(m[0]) < 7.6 and m[1] > 0
        if mid_:
            quad(GG, S, ZT + .1, 7.5, -.1, u, tone(0, .6)); quad(W, S, 7.5, 8.2, 0, u); S.box(GR_, -.04, .04, ZT, 7.5, -.12, .03, (0, 0, .3)); [S.box(GR_, 0, S.l, h - .035, h + .035, -.12, .02, (0, 0, .3)) for h in (ZT + .08, 6.95, 7.47)]
        elif m[1] > -4 and int(u / 1.05) % 23 in (5, 7):
            for a, b in ((ZT, 5.5), (7.1, 8.2)): quad(W, S, a, b, 0, u)
            quad(GG, S, 5.5, 7.1, -.14, u, tone(0, .5)); [S.box(ST, a, b, 5.5, 7.1, -.16, .02) for a, b in ((0, .07), (S.l / 2 - .03, S.l / 2 + .03), (S.l - .07, S.l))]; [S.box(ST, 0, S.l, h, h + .07, -.16, .02) for h in (5.5, 7.03)]
        else: quad(W, S, ZT, 8.2, 0, u)
for q in rings(EAV):
    for S, m, u in edges(q.exterior): quad(W, S, 8.2, 9.9, 0, u); top(W, S, 9.9, -.3, 0, u); quad(W, Side(S.p(S.l, 0)[:2], S.p(0, 0)[:2]), ZR, 9.9, -.3 + .6, u); quad(W, S, 9.62, 9.72, .05, u); top(W, S, 9.72, 0, .05, u)
slab(SL, EAV.difference(IN), 8.2, down=True); slab(CON, EAV.buffer(-.3).difference(sbox(-34.7, -27.7, -4.8, -8.3)), ZR)      # open over the big hall
for x0, x1, h in ((-70, -38, 11.4), (-35, -4, 12.2), (-1, 32, 12.4), (35, 66, 11.6)):
    b_ = sbox(x0, -28, x1, -8).intersection(IN)
    for q in rings(b_):
        for S, m, u in edges(q.exterior): quad(W, S, ZR, h, 0, u)
        slab(CON, q, h)
for _ in range(40):
    p = np.array([g.uniform(-75, 90), g.uniform(-28, 4)]); w, d, h = g.uniform(1, 2.4), g.uniform(.8, 1.6), g.uniform(.6, 1.3)
    if EAV.buffer(-4).contains(Point(*p)): box(ST, p, w, d, ZR if p[1] > -7 else 11.2, ZR + h + (2.9 if p[1] < -8 else 0), 0)
# ------------------------------------------------ the way in: glass between dark frames, four double doors, lobby behind
E = Side(np.array([9.5, YE]), np.array([-9.5, YE])); FZ = .12; at = lambda x: 9.5 - x      # at(x): place along the entrance wall
for a, b in ((9.5, 7.0), (-7.0, -9.5)):
    n = 3
    for i in range(n): x0, x1 = at(a) + (a - b) * i / n, at(a) + (a - b) * (i + 1) / n; E.quad(GG, x0, x1, .3, Z2, -.12, tone(0, .8)); E.box(GR_, x0 - .035, x0 + .035, .1, Z2, -.15, 0); [E.box(GR_, x0, x1, h - .03, h + .03, -.15, -.02) for h in (.3, 1.13, 1.96, 2.8, 3.62, Z2 - .03)]
    E.box(CON, at(a), at(b), 0, .3, -.15, .02)
doors = [(-.9 - 1.5 * i) for i in range(4)]; fr = (0, 0, .25)
for x in np.arange(-7, 7.01, 1.4): E.box(DK, at(x) - .04, at(x) + .04, FZ, Z2, -.14, 0, fr)
for h in (2.62, 3.5, Z2 - .04): E.box(DK, at(7), at(-7), h - .04, h + .04, -.13, -.01, fr)
E.quad(GD, at(7), at(-7), 2.66, Z2, -.07)
for i, x in enumerate(np.arange(7, -6.9, -1.4)):
    s0, s1 = at(x) + .04, at(x - 1.4) - .04; door = x < 0
    if not door: E.quad(GD, s0, s1, FZ + .05, 2.58, -.07); continue
    for k, (a, b) in enumerate(((s0, (s0 + s1) / 2), ((s0 + s1) / 2, s1))):
        hinge = a if k == 0 else b; op = 80 if (i in (5, 6)) else 0; w = b - a; an = math.radians(op); sg = 1 if k == 0 else -1; A_ = np.array(E.p(hinge, 0, -.07)[:2]); t = E.t * sg * math.cos(an) - E.n * math.sin(an); B1 = A_ + t * w; D = Side(A_, B1) if k == 0 else Side(B1, A_)
        D.quad(GD, .07, w - .07, FZ + .2, 2.5, 0); [D.box(ST, *q, -.025, .025) for q in ((0, .07, FZ + .01, 2.58), (w - .07, w, FZ + .01, 2.58), (0, w, FZ + .01, FZ + .2), (0, w, 2.5, 2.58))]; hx = w - .14 if k == 0 else .14; tube(ST, [D.p(hx, 1.0, .06), D.p(hx, 1.5, .06)], .014, 6)
exec(open(ROOT + '/blender/cinema_inside.py').read())      # foyer and the two halls
# ------------------------------------------------ the porch: ten columns, the ring with its cross beams, the ramp winding up to the terrace
def ring_wall(B, r, z0, z1, a0=0, a1=360, out=True, n=None, zf=None, c=(1, 0, .95)):      # curved wall about the porch centre; zf(angle) lifts it (ramp)
    n = n or max(6, int(abs(a1 - a0) / 4)); A_ = np.radians(np.linspace(a0, a1, n + 1)); lf = [zf(math.degrees(a)) if zf else 0 for a in A_]
    for i in range(n):
        a, b = A_[i], A_[i + 1]; q = [(r * math.cos(a), YC + r * math.sin(a), z0 + lf[i]), (r * math.cos(b), YC + r * math.sin(b), z0 + lf[i + 1]), (r * math.cos(b), YC + r * math.sin(b), z1 + lf[i + 1]), (r * math.cos(a), YC + r * math.sin(a), z1 + lf[i])]; t = [(a * r, q[0][2]), (b * r, q[1][2]), (b * r, q[2][2]), (a * r, q[3][2])]; B.poly(q if out else q[::-1], t if out else t[::-1], c)
def ring_flat(B, r0, r1, z, a0=0, a1=360, up=True, zf=None, c=(1, 0, .9)):
    n = max(6, int(abs(a1 - a0) / 4)); A_ = np.radians(np.linspace(a0, a1, n + 1)); lf = [zf(math.degrees(a)) if zf else 0 for a in A_]
    for i in range(n):
        a, b = A_[i], A_[i + 1]; q = [(r * math.cos(h), YC + r * math.sin(h), z + k) for r, h, k in ((r0, a, lf[i]), (r1, a, lf[i]), (r1, b, lf[i + 1]), (r0, b, lf[i + 1]))]; B.poly(q if up else q[::-1], [(a * r1, r0), (a * r1, r1), (b * r1, r1), (b * r1, r0)][::1 if up else -1], c)
PW, PF = Buf(), Buf(); RC, RO, RI = 8.0, 8.38, 7.72; ZB, ZH = 8.12, 9.28
for k in range(10): a = math.radians(90 + 36 * k); c_ = (RC * math.cos(a), YC + RC * math.sin(a)); lathe(PW, c_, [(.255, 1.62), (.255, ZB)], 28, (1, 0, .95)); lathe(CON, c_, [(.275, 0), (.275, 1.62), (.255, 1.62)], 28, (1, 0, .9))
ring_wall(PW, RO, ZB, ZH, n=120); ring_wall(PW, RI, ZB, ZH, out=False, n=120); ring_flat(PW, RI, RO, ZH); ring_flat(PW, RI, RO, ZB, up=False)
for t in (-2.7, 2.7):      # two beams each way, on four slim columns
    h = math.sqrt(RI ** 2 - t * t) + .1
    for q in ([(t - .17, YC - h), (t + .17, YC - h), (t + .17, YC + h), (t - .17, YC + h)], [(-h, YC + t - .17), (h, YC + t - .17), (h, YC + t + .17), (-h, YC + t + .17)]): q = np.array(q); PW.wall(q, 8.22, 9.08, (1, 0, .9)); PW.flat([q], 9.08); n0 = len(PW.f); PW.flat([q], 8.22); PW.f[n0:] = [f[::-1] for f in PW.f[n0:]]
    for s_ in (-2.7, 2.7): lathe(PW, (t, YC + s_), [(.21, 0), (.21, 8.22)], 24, (1, 0, .95))
A0, A1, R0, R1, ZQ = -95., 200., 4.55, 6.9, ZT; rz = lambda a: FZ + (ZQ - FZ) * min(1, max(0, (a - A0) / (A1 - A0)))      # the ramp: from the ground behind on the left, round the front, up to the terrace on the right
A2 = 238.      # level landing
ring_flat(PF, R0, R1, 0, A0, A2, zf=rz); ring_flat(PW, R0, R1, -.32, A0 + 12, A2, up=False, zf=rz)
low = lambda a: max(rz(a) - .32, 0)
for r, o in ((R1, True), (R0 + .14, True), (R1 - .14, False), (R0, False)):
    outer = r in (R1, R0); n = 74; A_ = np.linspace(A0, A2 - (14 if r > 6 else 26) * 0, n + 1)
    for a, b in zip(A_, A_[1:]):
        za, zb = (low(a), low(b)) if outer else (rz(a), rz(b)); ha, hb = rz(a) + 1.12, rz(b) + 1.12; ca, sa, cb, sb = math.cos(math.radians(a)), math.sin(math.radians(a)), math.cos(math.radians(b)), math.sin(math.radians(b)); q = [(r * ca, YC + r * sa, za), (r * cb, YC + r * sb, zb), (r * cb, YC + r * sb, hb), (r * ca, YC + r * sa, ha)]; t = [(math.radians(a) * r, za), (math.radians(b) * r, zb), (math.radians(b) * r, hb), (math.radians(a) * r, ha)]; PW.poly(q if o else q[::-1], t if o else t[::-1], (1, 0, .95))
for r in (R0, R1 - .14): ring_flat(PW, r, r + .14, 1.12, A0, A2, zf=rz)
for r in (R0, R1 - .14):      # ends of the parapets at the foot of the ramp
    a = math.radians(A0); p0, p1 = np.array([r * math.cos(a), YC + r * math.sin(a)]), np.array([(r + .14) * math.cos(a), YC + (r + .14) * math.sin(a)]); S = Side(p0, p1); S.quad(PW, 0, S.l, 0, rz(A0) + 1.12); S = Side(p1, p0); S.quad(PW, 0, S.l, 0, rz(A0) + 1.12)
ring_wall(PW, R0 + .06, 0, 0, A0 + 25, 92, n=50, zf=None) if 0 else None
A_ = np.linspace(A0 + 5, 92, 60)      # the solid wall under the first half of the ramp
for a, b in zip(A_, A_[1:]):
    for r, o in ((5.0, True), (4.7, False)): q = [(r * math.cos(math.radians(h)), YC + r * math.sin(math.radians(h)), z) for h, z in ((a, 0), (b, 0), (b, low(b) + .02), (a, low(a) + .02))]; t = [(math.radians(h) * r, z) for h, z in ((a, 0), (b, 0), (b, low(b)), (a, low(a)))]; PW.poly(q if o else q[::-1], t if o else t[::-1], (1, 0, .85))
a = math.radians(92); S = Side(np.array([5.0 * math.cos(a), YC + 5.0 * math.sin(a)]), np.array([4.7 * math.cos(a), YC + 4.7 * math.sin(a)])); S.quad(PW, 0, S.l, 0, low(92)); S = Side(np.array([4.7 * math.cos(a), YC + 4.7 * math.sin(a)]), np.array([5.0 * math.cos(a), YC + 5.0 * math.sin(a)])); S.quad(PW, 0, S.l, 0, low(92))
arc = lambda r, a0, a1, n=16: [(r * math.cos(math.radians(a)), YC + r * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]
sec = Polygon(arc(R1, 199, A2) + arc(R0, A2, 199)); br = Polygon([arc(R1, A2, A2, 1)[0], arc(R0, A2, A2, 1)[0], (arc(R0, A2, A2, 1)[0][0], YE - .2), (arc(R1, A2, A2, 1)[0][0], YE - .2)]).buffer(0)
slab(PF, br, ZT + .002); slab(PW, br, ZT - .32, down=True); r = np.array(br.exterior.coords)[:-1]; r = r if area(r) > 0 else r[::-1]
for a, b in zip(r, np.roll(r, -1, 0)):
    if abs((b - a)[0]) < .02 and np.hypot(*(b - a)) > .5:      # its two free sides
        S = Side(a, b); S.box(PW, 0, S.l, ZT - .32, ZT + 1.12, -.14, 0, (1, 0, .95)); quad(PW, Side(b, a), ZT, ZT + 1.12, .14)
for x in (8.3, 5.9, -7.9, -8.9):      # black ticket machines with a red screen
    K6 = Side((x - .28, YE + .62), (x + .28, YE + .62)); K6 = K6 if K6.n[1] > 0 else Side((x + .28, YE + .62), (x - .28, YE + .62)); K6.box(DK, 0, .56, FZ - .02, 1.22, -.42, 0, (0, 0, .2)); DK.poly([K6.p(0, 1.22, 0), K6.p(.56, 1.22, 0), K6.p(.56, 1.72, -.24), K6.p(0, 1.72, -.24)], [(0, 0)] * 4, (0, 0, .2)); DK.poly([K6.p(.56, 1.22, -.42), K6.p(0, 1.22, -.42), K6.p(0, 1.72, -.30), K6.p(.56, 1.72, -.30)], [(0, 0)] * 4, (0, 0, .2)); [DK.poly([K6.p(u, 1.22, 0), K6.p(u, 1.72, -.24), K6.p(u, 1.72, -.30), K6.p(u, 1.22, -.42)], [(0, 0)] * 4, (0, 0, .2)) for u in (0, .56)]; LG.poly([K6.p(.05, 1.27, -.012), K6.p(.51, 1.27, -.012), K6.p(.51, 1.68, -.209), K6.p(.05, 1.68, -.209)], [(0, 0)] * 4, (.42, .012, .010)); LW.poly([K6.p(.14, 1.36, -.045), K6.p(.42, 1.36, -.045), K6.p(.42, 1.44, -.083), K6.p(.14, 1.44, -.083)], [(0, 0)] * 4, (.45, .44, .42))
E.quad(LW, at(7), at(-7), 1.38, 1.46, -.055, (.50, .36, .02))      # yellow tape across the glass
disc = Point(0, YC).buffer(9.4, quad_segs=24).union(sbox(-9.5, YE - .1, 9.5, YC)).difference(BLD); DF = Buf(); slab(DF, disc, FZ - .02)
for q in rings(disc):
    for S, m, u in edges(q.exterior): quad(CON, S, 0, FZ - .02, 0, u)
# the sign: gold letters standing on the ring, to the right of the middle
SG_ = Buf(); V, F, w, hh = letters('CINEGRAMA', 0); k = .98 / hh; sp = 1.06
for f in F: SG_.poly([(lambda s, h, d: ((RO + d) * math.cos(s), YC + (RO + d) * math.sin(s), h))(math.radians(90 + 16.5) + V[i][0] * k * sp / RO, 8.74 + V[i][1] * k, .07 + V[i][2] * k * 2.2) for i in f], [(0, 0)] * len(f), (1, 0, 1))
# ------------------------------------------------ film posters in steel frames, on the front wall
def poster(x, i, w=1.24, h=1.72, z=2.56, o=.12):
    y = yf(x); d = 1e-2; S = Side(np.array([x + w / 2, yf(x + w / 2)]), np.array([x - w / 2, yf(x - w / 2)])); S.box(ST, -.05, S.l + .05, z - .04, z + h + .04, o, o + .03); u0, v0 = (i % 4) / 4, 1 - (i // 4 + 1) / 2; PO.poly([S.p(0, z, o + .035), S.p(S.l, z, o + .035), S.p(S.l, z + h, o + .035), S.p(0, z + h, o + .035)], [(u0, v0), (u0 + .25, v0), (u0 + .25, v0 + .5), (u0, v0 + .5)])
n0 = len(PO.f)
for i, x in enumerate(np.arange(-44.5, 44.6, 1.40)): poster(x, (i * 3 + i // 8) % 8)
k = 0
for j, i in FILMS: f = PO.f[j]; u0, v0 = (i % 4) / 4, 1 - (i // 4 + 1) / 2; PO.uv[f[0]:f[0] + 4] = [(u0, v0), (u0 + .25, v0), (u0 + .25, v0 + .5), (u0, v0 + .5)]
for n_, b, m, s in (('Walls', W, 'M_CinePlaster', 0), ('Porch', PW, 'M_CinePlaster', .6), ('RampFloor', PF, 'M_CineConcrete', 0), ('Soffit', SL, 'M_CinePlaster', 0), ('Concrete', CON, 'M_CineConcrete', 0), ('PorchFloor', DF, 'M_CinePave', 0), ('GreenFrames', GR_, 'M_CineGreen', 0), ('GreenGlass', GG, 'M_CineGlass', 0), ('DarkFrames', DK, 'M_SignalBlack', 0), ('Steel', ST, 'M_GreyMetal', 0), ('Rails', RAIL, 'M_GreyMetal', .9), ('Posters', PO, 'M_Posters', 0), ('LobbyFloor', CP, 'M_CineCarpet', 0), ('LobbyWalls', LW, 'M_CineRoom', .6), ('LobbyGlow', LG, 'M_CineGlow', 0)): emit(n_, b, m, s)
emit('DoorGlass', GD, 'M_ShopGlass'); emit('SignGold', SG_, 'M_CineGold'); emit('SignLobby', LS, 'M_SignLit')
exec(open(ROOT + '/blender/cinema_outside.py').read())
pieces('Cine', ['Walls', 'Porch', 'RampFloor', 'Soffit', 'Concrete', 'PorchFloor', 'GreenFrames', 'GreenGlass', 'DarkFrames', 'Steel', 'Rails', 'Posters', 'LobbyFloor', 'LobbyWalls', 'LobbyGlow'], 24., False)
pieces('Ext', [n for n in EXT if n not in ('ExtSea', 'ExtShrubs')], 70., False); pieces('ExtShrubs', ['ExtShrubs'], 70., False)
finish()

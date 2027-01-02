# The inside of CINEGRAMA after mimi's photos (references/cinema): long foyer, big hall, 4D hall; run by cinema.py in place of the first small lobby.
# Foyer y -7 to 6.9 behind the front wall; halls behind it. Big hall looks towards +x, 4D hall towards -x. Invented: the plan, counter names and all lettering.
LF, LW, LG, LB, LS, CP = [Buf() for _ in range(6)]; FX, FY0, FY1, CH = 30., -7., 6.9, 4.35
CRED, CDK, CBLU, GOLDC, WHT_ = (.155, .010, .012), (.012, .012, .014), (.006, .010, .060), (.36, .25, .11), (.50, .49, .47)
def rbox(B, c, size, r, col, T=None, n=5):      # cushion: a box with round edges; T moves each point afterwards
    h = np.array(size) / 2; r = min(r, *h); g_ = np.r_[-h.max() * 0 - 1, np.linspace(-1, 1, n + 1)[1:-1], 1]; c = np.array(c, float); T = T or (lambda p: p)
    for ax in range(3):
        for s in (-1, 1):
            def P3(u, v):
                q = np.zeros(3); q[ax] = s; q[(ax + 1) % 3] = u; q[(ax + 2) % 3] = v; q = q * h; i_ = np.clip(q, -(h - r), h - r); d = q - i_; l = np.linalg.norm(d); return tuple(T(c + i_ + (d / l * r if l > 1e-9 else d)))
            k = [-1, *[(-h_ + r) / h_ for h_ in ()], *np.linspace(-1, 1, n + 1)[1:-1], 1]
            def grid(hh): e = r / hh; return sorted({-1., -1 + e * .35, -1 + e, 0., 1 - e, 1 - e * .35, 1.}) if e < .98 else [-1, -.6, -.2, .2, .6, 1]
            U, V = grid(h[(ax + 1) % 3]), grid(h[(ax + 2) % 3])
            for a, b in zip(U, U[1:]):
                for d, e in zip(V, V[1:]): q = [P3(a, d), P3(b, d), P3(b, e), P3(a, e)]; B.poly(q if s > 0 else q[::-1], [(0, 0)] * 4, col)
def dots(B, x0, x1, y0, y1, z, st=.24, r=.040, col=(.30, .022, .026), base=(.030, .012, .022)):      # dark carpet with small red lozenges
    for a in np.arange(x0, x1 - .01, 6):
        for b in np.arange(y0, y1 - .01, 6): u, v = min(a + 6, x1), min(b + 6, y1); B.poly([(a, b, z), (u, b, z), (u, v, z), (a, v, z)], [(a, b), (u, b), (u, v), (a, v)], base)
    for i, x in enumerate(np.arange(x0 + st / 2, x1 - r, st / 2)):
        for y in np.arange(y0 + st / 2 + (i % 2) * st / 2, y1 - r, st): B.poly([(x - r, y, z + .002), (x, y - r, z + .002), (x + r, y, z + .002), (x, y + r, z + .002)], [(0, 0)] * 4, col)
# ------------------------------------------------ foyer
EN = (-9.5, 9.5, .6, YE); dots(CP, -FX, FX, FY0, EN[2], FZ); dots(CP, -FX, EN[0], EN[2], FY1, FZ); dots(CP, EN[1], FX, EN[2], FY1, FZ)
TF = Buf(); TF.poly([(9.5, YE - .1, FZ), (-9.5, YE - .1, FZ), (-9.5, 3.6, FZ), (9.5, 3.6, FZ)], [(9.5, 8), (-9.5, 8), (-9.5, 3.6), (9.5, 3.6)]); emit('EntryTiles', TF, 'M_MallFloor')      # first area after the doors: shiny tiles, then a carpet with the name woven in
CP.poly([(-9.5, .6, FZ), (9.5, .6, FZ), (9.5, 3.6, FZ), (-9.5, 3.6, FZ)], [(0, 0)] * 4, (.014, .012, .013))
for j, y in enumerate(np.arange(.85, 3.5, .36)):
    for x in np.arange(-8.9 + (j % 3) * .55, 9.0, 1.65):
        V, F, w, hh = letters('CINEGRAMA', 1); F = [f for f in F if min(V[a][2] for a in f) > .01]; k = .098 / hh
        if abs(x) + w * k / 2 < 9.45: [CP.poly([(x - V[a][0] * k, y - V[a][1] * k, FZ + .008) for a in f], [(0, 0)] * len(f), (.10, .085, .080)) for f in F]
ST0, ST1 = -22.4, -14.84      # the stairs: foot and head along x
well = sbox(-20.4, 4.7, ST1, FY1); cel = sbox(-FX, FY0, FX, FY1).union(sbox(-9.5, FY1 - .01, 9.5, YE)).difference(well)
XC = 10.; cor = sbox(XC, FY0, FX, FY1); ent = sbox(*EN[:1], EN[2], EN[1], YE); slab(LW, cel.difference(cor).difference(ent), CH, down=True, c=CBLU); slab(LW, ent.intersection(cel), CH, down=True, c=(.007, .007, .008)); slab(LW, cor, CH, down=True, c=(.007, .007, .008))      # past XC the corridor: black ceiling, light strips
DR = [(6.5, 8.5), (-8.5, -6.5), (27., 29.)]; DH = 2.55; BKW = Side((FX, FY0), (-FX, FY0)); s_ = lambda x: FX - x
def film(S, x, z, w, i, d=.11): u0, v0 = (i % 4) / 4, 1 - (i // 4 + 1) / 2; h = w * 1.39; PO.poly([S.p(x, z, d), S.p(x + w, z, d), S.p(x + w, z + h, d), S.p(x, z + h, d)], [(u0, v0), (u0 + .25, v0), (u0 + .25, v0 + .5), (u0, v0 + .5)]); FILMS.append((len(PO.f) - 1, i))
FILMS = []
def red_wall(S, holes=(), z1=CH, c=CRED, skirt=True):
    u = 0.
    for a, b in [*sorted(holes), (S.l, S.l)]:
        n = max(1, round((a - u) / 6)); [S.quad(LW, u + (a - u) * i / n, u + (a - u) * (i + 1) / n, FZ, z1, 0, c) for i in range(n)]; skirt and S.box(LW, u, a, FZ, FZ + .14, 0, .02, CDK)
        if b > a: S.quad(LW, a, b, DH, z1, 0, c)
        u = b
red_wall(BKW, sorted((s_(b), s_(a)) for a, b in DR)); F1, F2 = Side((-FX, FY1), (-9.5, FY1)), Side((9.5, FY1), (FX, FY1)); [red_wall(S) for S in (F1, F2, Side((-FX, FY0), (-FX, FY1)), Side((FX, FY1), (FX, FY0)), Side((-9.5, FY1), (-9.5, YE)), Side((9.5, YE), (9.5, FY1)))]
for x in np.arange(-27, 9.1, 3.0):      # round spots in the blue ceiling
    for y in np.arange(-5.2, 6.1, 2.8):
        if not well.buffer(.3).contains(Point(x, y)): q = [(x + .085 * math.cos(t), y + .085 * math.sin(t)) for t in np.linspace(0, 6.2832, 13)[:-1]]; LG.poly([(*p, CH - .012) for p in q[::-1]], [(0, 0)] * 12, (.85, .80, .72)); q2 = [(x + .115 * math.cos(t), y + .115 * math.sin(t)) for t in np.linspace(0, 6.2832, 13)[:-1]]; LW.poly([(*p, CH - .008) for p in q2[::-1]], [(0, 0)] * 12, (.35, .35, .36))
for x in np.arange(-24, 8.1, 8): lamp(x, 2.8, 4.0, 260, 9, (1, .86, .70)); lamp(x + 4 if x < 8 else x, -3.2, 4.0, 260, 9, (1, .86, .70))
for i, x in enumerate(np.arange(XC + .4, FX, 2.8)):      # corridor: a warm line up the wall, over the ceiling and down again
    for S, u in ((BKW, s_(x)), (F2, x - 9.5)):
        if S is BKW and 26.2 < x < 29.2: continue
        S.box(LG, u - .016, u + .016, FZ + .02, CH, 0, .012, (.60, .36, .14)); S.box(LW, u - .05, u + .05, FZ, CH, 0, .008, (.02, .004, .004))
    LG.poly([(x - .016, FY0, CH - .012), (x - .016, FY1, CH - .012), (x + .016, FY1, CH - .012), (x + .016, FY0, CH - .012)], [(0, 0)] * 4, (.60, .36, .14)); i % 2 == 0 and [lamp(x, y, 2.3, 90, 5.5, (1, .70, .38)) for y in (FY0 + .6, FY1 - .6)]
BKW.box(LW, s_(XC), BKW.l, CH - .42, CH - .30, 0, .34, CBLU); BKW.quad(LG, s_(XC), BKW.l, CH - .30, CH - .24, .30, (.30, .38, .60)); BKW.box(LG, s_(XC), BKW.l, CH - .445, CH - .42, .28, .34, (.26, .33, .52))
for x in (-27.5, -18.9, -15.2, -11.6, 6.0):      # blue light from the foot of the wall
    BKW.box(LG, s_(x) - .09, s_(x) + .09, FZ + .005, FZ + .03, .10, .28, (.02, .10, 1.)); BKW.box(LW, s_(x) - .11, s_(x) + .11, FZ, FZ + .006, .08, .30, (.3, .3, .3)); lamp(x, FY0 + .32, FZ + .22, 130, 3.2, (.03, .14, 1))
for x, S in ((-28, F1), (-12, F1)): lamp(x, FY1 - .32, FZ + .22, 110, 3.2, (.03, .14, 1)); box(LG, (x, FY1 - .2), .18, .18, FZ, FZ + .03, 0, (.02, .10, 1.))
for x in np.arange(-24, 8.1, 8.0):      # gold columns
    for y in (-2.2, 3.4):
        if abs(x) < 9 and y > 3:      # thick salmon columns with black rings, as in the ticket hall photo
            lathe(LW, (x, y), [(.60, FZ), (.60, FZ + .12), (.56, FZ + .13), (.56, CH - .62)], 36, (.235, .088, .060)); lathe(LW, (x, y), [(.34, CH - .62), (.34, CH)], 24, CDK); [lathe(LW, (x, y), [(.34, z), (.60, z), (.60, z + .05), (.34, z + .05)], 36, (.014, .014, .015)) for z in (CH - .62, CH - .48, CH - .34, CH - .20)]; [tube(LW, [(x + .57 * math.cos(t), y + .57 * math.sin(t), CH - .62), (x + .57 * math.cos(t), y + .57 * math.sin(t), CH)], .012, 5, CDK) for t in np.arange(8) * .7854]; continue
        if not (-23 < x < -14 and y > 3): lathe(LW, (x, y), [(.43, FZ), (.43, FZ + .10), (.37, FZ + .12), (.37, CH)], 32, GOLDC)
# counter with sweets, in the middle of the back wall
BKW.box(LW, s_(5.5), s_(-5.5), FZ, 1.15, 1.6, 2.3, (.10, .10, .11)); BKW.box(LW, s_(5.6), s_(-5.6), 1.15, 1.2, 1.5, 2.45, (.50, .47, .41)); BKW.quad(LG, s_(5.5), s_(-5.5), .25, .32, 2.31, (.35, .2, .07)); q0 = s_(5.3)
for i in range(5): BKW.quad(LW, q0 + i * 2.2, q0 + 1.9 + i * 2.2, 2.3, 3.3, .05, (.035, .012, .012)); BKW.box(LW, q0 - .05 + i * 2.2, q0 + 1.95 + i * 2.2, 2.25, 3.35, 0, .035, CDK); write(LS, BKW, ('POPCORN', 'MCHROUB', 'L3ACHA', 'HLIWAT', 'QAHWA')[i], q0 + .95 + i * 2.2, 2.8, .22, .05, (1, .95, .8), 0, 1.6)
pg = np.random.default_rng(9)
def popcorn(c, a):      # card box as in mimi's photo: narrow foot, curved rims, dark blue fading to black, yellow letters
    ca, sa = math.cos(a), math.sin(a); W_ = lambda x, y, z: (c[0] + x * ca - y * sa, c[1] + x * sa + y * ca, c[2] + z); n = 8; H_ = .205
    for k in range(4):
        h = k * 1.5708; ch, sh = round(math.cos(h)), round(math.sin(h)); F_ = lambda u, z: W_(*(lambda w: (u * w * ch + w * sh, u * w * sh - w * ch))(.036 + .024 * z / H_), z); rim = lambda u: H_ * (1 + .10 * (1 - u * u) - .05)
        for z0, z1 in ((0, .35), (.35, .7), (.7, 1)):
            for m in range(n): u0, u1 = -1 + 2 * m / n, -1 + 2 * (m + 1) / n; f = lambda t: tuple(np.array((.003, .004, .010)) * (1 - t) + np.array((.012, .024, .175)) * t); LW.poly([F_(u0, rim(u0) * z0), F_(u1, rim(u1) * z0), F_(u1, rim(u1) * z1), F_(u0, rim(u0) * z1)], [(0, 0)] * 4, f((z0 + z1) / 2))
        for t_, zt, ht, wt in ((('CINEGRAMA', .158, .016, .088), ('POP', .098, .024, .05), ('CORN', .070, .024, .058)) if k % 2 == 0 else (('POP', .135, .020, .05), ('CORN', .110, .020, .055))):
            V, F, w, hh = letters(t_, 1); q = min(ht / hh, wt / w)
            for f in F: LW.poly([tuple(np.array(F_((V[a][0] * q) / (.036 + .024 * zt / H_), zt + V[a][1] * q)) + np.array((ca * sh + sa * ch, sa * sh - ca * ch, 0)) * .0012) for a in f], [(0, 0)] * len(f), (.50, .36, .012))
    for _ in range(46): x, y = pg.uniform(-.045, .045, 2); rbox(LW, W_(x, y, .188 + pg.uniform(0, .034) * (1 - (abs(x) + abs(y)) / .09)), pg.uniform(.014, .024, 3), .006, tuple(np.array((.62, .56, .40)) * pg.uniform(.85, 1.05)), n=2)
for i in range(4):
    for d in (0, .17) + ((.34,) if i % 2 else ()): popcorn((*BKW.p(s_(4.2) + i * 2.6 + d, 0, 2.18 + pg.uniform(-.05, .05))[:2], 1.2), math.pi + pg.uniform(-.5, .5))
lamp(0, -5.6, 3.3, 220, 5, (1, .84, .62))
for (a, b), t in zip(DR, ('ZLZLA 4D', 'LBHAR', 'ROUGE')):      # way to each hall: short passage, padded door standing open, lit name
    for x, f in ((a, 1), (b, -1)): S = Side((x, -8.5), (x, FY0)) if f < 0 else Side((x, FY0), (x, -8.5)); S = Side(S.p(S.l, 0)[:2], S.p(0, 0)[:2]); S.quad(LW, 0, S.l, FZ, DH, 0, CDK)
    dots(CP, a, b, -8.5, FY0, FZ); LW.poly([(a, -8.5, DH), (a, FY0, DH), (b, FY0, DH), (b, -8.5, DH)], [(0, 0)] * 4, CDK); BKW.box(LW, s_(b) - .09, s_(b), FZ, DH + .09, 0, .05, CDK); BKW.box(LW, s_(a), s_(a) + .09, FZ, DH + .09, 0, .05, CDK); BKW.box(LW, s_(b) - .09, s_(a) + .09, DH, DH + .09, 0, .05, CDK); BKW.box(LW, (s_(a) + s_(b)) / 2 - .95, (s_(a) + s_(b)) / 2 + .95, 2.80, 3.24, .0, .12, CDK); write(LS, BKW, t, (s_(a) + s_(b)) / 2, 3.02, .26, .10, (1, .97, .9), 1, 1.7); sn = s_(b) - .75 if 0 < b < 20 else s_(a) + .75; write(LS, BKW, '3' if b > 20 else '2' if b > 0 else '1', sn, 1.35, 1.05, .05, (1, .98, .94), 1); BKW.box(LW, sn - .27, sn + .27, 2.0, 2.92, 0, .06, CDK); film(BKW, sn - .24, 2.05, .48 * 1.0, 3 if b > 0 else 6, .065); lamp((a + b) / 2 + (1.75 if 0 < b < 20 else -1.75), FY0 + .5, 1.5, 60, 3, (1, .96, .9))
    for x, f in ((a + .04, 1), (b - .04, -1)): rbox(LW, (x + f * .03, -7.75, FZ + 1.22), (.07, .95, 2.38), .03, (.055, .010, .012)); tube(ST, [(x + f * .11, -7.45, 1.0), (x + f * .11, -7.45, 1.45)], .014, 6)
# wide screens: three panels of night sky with the cinema's name
sg_ = np.random.default_rng(21)
def sky_screen(S, u0, u1, z0, z1, n=3, h=.46):
    S.box(LW, u0 - .06, u1 + .06, z0 - .06, z1 + .06, 0, .09, CDK); c = np.array(((u0 + u1) / 2, z0 + (z1 - z0) * .40))
    for i in range(n * 6):
        for j in range(10):
            a, b = u0 + (u1 - u0) * i / (n * 6), u0 + (u1 - u0) * (i + 1) / (n * 6); d, e = z0 + (z1 - z0) * j / 10, z0 + (z1 - z0) * (j + 1) / 10; g_ = math.exp(-((((a + b) / 2 - c[0]) / (u1 - u0) * 2.6) ** 2 + (((d + e) / 2 - c[1]) / (z1 - z0) * 1.7) ** 2)); S.quad(LG, a, b, d, e, .095, (.003 + .020 * g_, .006 + .022 * g_, .045 + .15 * g_))
    for k in range(1, n): S.box(LW, u0 + (u1 - u0) * k / n - .012, u0 + (u1 - u0) * k / n + .012, z0, z1, .09, .104, CDK)
    for _ in range(170): a, b, q = sg_.uniform(u0 + .05, u1 - .05), sg_.uniform(z0 + .05, z1 - .05), sg_.uniform(.004, .013); v = sg_.uniform(.06, .32); S.quad(LG, a - q, a + q, b - q, b + q, .098, (v * .8, v * .9, v))
    write(LS, S, 'CINEGRAMA', (u0 + u1) / 2, (z0 + z1) / 2 + .1, h, .075, (.95, .97, 1), 1, (u1 - u0) * .86)
sky_screen(BKW, s_(-19.9), s_(-25.9), .95, 3.35); EW = Side((FX, FY1), (FX, FY0)); EW = EW if EW.n[0] < 0 else Side((FX, FY0), (FX, FY1)); sky_screen(EW, 4.6, 9.3, 1.1, 2.95, 2, .40)
for S, xs in ((F2, np.arange(1.45, 18, 2.8)), (F1, (2., 16.5, 18.6))): [(S.box(ST, x - .06, x + 1.36, 1.0, 2.92, 0, .05), film(S, x, 1.07, 1.3, (k * 5 + 2) % 8, .055)) for k, x in enumerate(xs)]
# stairs to the upper floor, white cut-out railing
N_ = 25; tr, ri = (ST1 - ST0) / N_, (CH + .25 - FZ) / N_; y0_, y1_ = 4.75, FY1 - .02
for i in range(N_):
    x, z = ST0 + i * tr, FZ + i * ri; LW.poly([(x, y0_, z), (x, y0_, z + ri), (x, y1_, z + ri), (x, y1_, z)][::-1], [(0, 0)] * 4, (.06, .006, .008)); LW.poly([(x, y0_, z + ri), (x + tr, y0_, z + ri), (x + tr, y1_, z + ri), (x, y1_, z + ri)], [(0, 0)] * 4, (.040, .012, .020)); LG.poly([(x - .002, y0_ + .1, z + ri - .03), (x - .002, y0_ + .1, z + ri - .018), (x - .002, y1_ - .1, z + ri - .018), (x - .002, y1_ - .1, z + ri - .03)][::-1], [(0, 0)] * 4, (.10, .07, .04))
    LW.poly([(x, y0_ - .05, FZ), (x + tr, y0_ - .05, FZ), (x + tr, y0_ - .05, z + ri + tr * 0), (x, y0_ - .05, z + ri)], [(0, 0)] * 4, (.15, .012, .014))
    zl = lambda u: FZ + (u - ST0) / tr * ri + ri + .08; a, b = x, x + tr; A_ = lambda u, k: (u, y0_ - .03, zl(u) + k * .86)
    for k in range(3):      # the lacework: small crossed lozenges
        for p, q in (((a, k / 3), (b, (k + 1) / 3)), ((a, (k + 1) / 3), (b, k / 3))): tube(LW, [A_(*p), A_(*q)], .014, 5, WHT_)
        tube(LW, [A_((a + b) / 2, (k + .22) / 3), A_((a + b) / 2, (k + .78) / 3)], .020, 5, WHT_)
for k in (0, 1): tube(LW, [(ST0, y0_ - .03, zl(ST0) + k * .86), (ST1, y0_ - .03, zl(ST1) + k * .86)], .030 if k else .022, 8, WHT_)
box(LW, (ST0, y0_ - .03), .07, .07, FZ, zl(ST0) + .95, 0, WHT_)
W5 = [(-20.4, 4.7), (ST1 + 1.6, 4.7), (ST1 + 1.6, FY1), (-20.4, FY1)]; w5 = np.array(W5); LW.wall(w5[::-1], CH, CH + 3., CRED); LW.flat([w5], CH + 3., CBLU); LW.f[-2:] = [f[::-1] for f in LW.f[-2:]]; LW.flat([np.array([(ST1, 4.7), (ST1 + 1.6, 4.7), (ST1 + 1.6, FY1), (ST1, FY1)])], CH + .25, (.040, .012, .020)); lamp(-16, 5.8, CH + 2.4, 160, 5, (1, .84, .66))
for x, y, a in ((28.6, 2.4, 180), (28.6, .9, 180), (28.6, -.9, 180), (28.6, -2.4, 180), (-10.9, 5.5, 270), (-12.6, 5.5, 270), (-28.3, -2.0, 0), (-28.3, -4.2, 0)):      # red armchairs
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); T5 = lambda p, x=x, y=y, ca=ca, sa=sa: (x + p[0] * ca - p[1] * sa, y + p[0] * sa + p[1] * ca, FZ + p[2]); col = (.33, .020, .014)
    rbox(LW, (0, 0, .25), (.80, 1.0, .30), .05, col, T5); rbox(LW, (.05, 0, .44), (.66, .70, .14), .06, col, T5); rbox(LW, (-.34, 0, .55), (.18, 1.0, .62), .07, col, T5); [rbox(LW, (0, s * .43, .42), (.80, .16, .44), .06, col, T5) for s in (-1, 1)]
for x, y in ((9.2, -6.2), (-9.9, -6.3), (-16., -6.4), (12., 6.3)): lathe(LW, (x, y), [(0, FZ), (.24, FZ), (.27, FZ + .72), (.285, FZ + .74), (.285, FZ + .80), (.25, FZ + .82), (.20, FZ + .80), (.18, FZ + .5), (0, FZ + .5)], 28, (.010, .010, .011))
for x in (-12., 4., 18.): box(LW, (x, .6), .9, .06, CH - .34, CH - .06, 0, CDK); [write(LS, Side((x + f * .4, .6 + f * .03), (x - f * .4, .6 + f * .03)), 'KHROJ' if f > 0 else 'SORTIE', .4, CH - .20, .13, .0, (.35, 1, .45), 0) for f in (1, -1)]
for x0_, x1_ in ((-9.3, -4.6), (-4.6, -.95), (.95, 4.6), (4.6, 9.3)):      # red rope between posts, open in the middle
    for x in {x0_, x1_}: lathe(ST, (x, 3.72), [(0, FZ), (.16, FZ), (.16, FZ + .025), (.028, FZ + .05), (.028, FZ + .95), (.045, FZ + .96), (.045, FZ + 1.0), (0, FZ + 1.02)], 20)
    tube(LW, [(x0_ + (x1_ - x0_) * t, 3.72, FZ + .90 - .22 * 4 * t * (1 - t)) for t in np.linspace(0, 1, 15)], .019, 8, (.26, .010, .012))
K7 = Side((-2.6, 2.1), (-3.75, 1.7)); K7 = K7 if K7.n[1] > 0 else Side((-3.75, 1.7), (-2.6, 2.1)); K7.box(LW, 0, K7.l, FZ, FZ + 1.74, -.05, 0, CDK); film(K7, .03, FZ + .06, K7.l - .06, 2, .006)      # standing poster
box(LW, (3.2, 1.0), 1.9, .08, CH - .78, CH - .30, 0, CDK); [(write(LS, S, 'LES SALLES', .9, CH - .43, .13, .0, (1, .72, .06), 1), write(LS, S, '1 - 2 - 3', .9, CH - .64, .15, .0, (1, .72, .06), 1)) for S in (Side((4.1, 1.05), (2.3, 1.05)), Side((2.3, .95), (4.1, .95)))]; [tube(LW, [(x, 1.0, CH - .30), (x, 1.0, CH)], .012, 5, CDK) for x in (2.5, 3.9)]
# ------------------------------------------------ seats: one mesh for a few seats side by side, looking along +x
def tilt_(x0, z0, deg): c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return lambda p: (x0 + (p[0] - x0) * c - (p[2] - z0) * s, p[1], z0 + (p[0] - x0) * s + (p[2] - z0) * c)
def seat_big(B, y):      # wide leather armchair with a padded head roll and wooden arms with a cup hole
    L, L2, WD = (.022, .0135, .0105), (.030, .019, .0145), (.060, .0185, .007); T = tilt_(-.20, .46, 13)
    rbox(B, (.06, y, .42), (.56, .50, .17), .065, L2); rbox(B, (.06, y, .25), (.48, .46, .20), .02, CDK); rbox(B, (-.235, y, .78), (.15, .52, .58), .065, L, T); rbox(B, (-.215, y, 1.08), (.19, .535, .20), .085, L2, T); rbox(B, (-.315, y, .76), (.03, .53, .78), .012, WD, T)
def arm_big(B, y):
    rbox(B, (.02, y, .40), (.56, .085, .50), .02, (.022, .0135, .0105)); rbox(B, (.05, y, .665), (.60, .115, .05), .02, (.060, .0185, .007)); lathe(B, (.25, y), [(.050, .6905), (.050, .6960), (.040, .6960), (.040, .6915), (0, .6915)], 16, (.10, .032, .012)); q = [(.25 + .038 * math.cos(t), y + .038 * math.sin(t), .6935) for t in np.linspace(0, 6.2832, 13)[:-1]]; B.poly(q, [(0, 0)] * 12, (.004, .004, .004))
def seat_4d(B, y):      # tall black seat with side wings and a foot plate
    K, K2 = (.016, .016, .018), (.022, .022, .025); T = tilt_(-.20, .52, 12)
    rbox(B, (.05, y, .49), (.56, .50, .16), .06, K2); rbox(B, (-.02, y, .27), (.40, .44, .30), .03, (.010, .010, .011)); rbox(B, (-.235, y, .88), (.15, .50, .74), .07, K, T); rbox(B, (-.215, y, 1.27), (.17, .42, .26), .08, K2, T); [rbox(B, (-.185, y + s * .225, .92), (.16, .075, .62), .035, K2, T) for s in (-1, 1)]; rbox(B, (-.325, y, .86), (.05, .46, .86), .02, (.009, .009, .010), T); rbox(B, (.40, y, .20), (.16, .44, .04), .015, (.05, .05, .055))
def arm_4d(B, y): rbox(B, (.04, y, .48), (.44, .075, .36), .03, (.012, .012, .013)); rbox(B, (.06, y, .69), (.50, .095, .06), .028, (.020, .020, .022))
def seat_red(B, y):      # plain red cloth seat with a round top
    K, K2 = (.235, .007, .012), (.275, .009, .015); T = tilt_(-.20, .46, 12); rbox(B, (.05, y, .42), (.52, .49, .15), .06, K2); rbox(B, (.03, y, .27), (.40, .42, .18), .02, CDK); rbox(B, (-.235, y, .80), (.13, .535, .66), .062, K, T)
def arm_red(B, y): rbox(B, (.0, y, .38), (.44, .06, .50), .02, (.010, .010, .011)); rbox(B, (.03, y, .655), (.48, .085, .05), .022, (.016, .015, .016))
for nm, n, pit_, f_, h_ in (('P_SeatsRed', 5, .62, seat_red, arm_red), ('P_SeatsBig', 5, .66, seat_big, arm_big), ('P_Seats4D', 3, .72, seat_4d, arm_4d)):
    B = Buf(); [f_(B, (i - (n - 1) / 2) * pit_) for i in range(n)]; [h_(B, (i - n / 2) * pit_) for i in range(n + 1)]; emit(nm, B, 'M_CineVelvet' if nm == 'P_SeatsRed' else 'M_CineLeather', .9, world=True)
def hall(x0, x1, y0, y1, zc, rows, pit_, rise, xr, fwd, seats, ng, wg, cw, cc, led=None):      # shell, steps and seats; fwd = way the seats look; x0 < x1
    S_ = dict(l=Side((x0, y1), (x1, y1)), r=Side((x1, y0), (x0, y0)), a=Side((x0, y0), (x0, y1)), b=Side((x1, y1), (x1, y0))); xs, xb = (x1, x0) if fwd > 0 else (x0, x1)
    S_ = {k: Side(S.p(S.l, 0)[:2], S.p(0, 0)[:2]) if (S.n @ (np.array(((x0 + x1) / 2, (y0 + y1) / 2)) - S.a)) < 0 else S for k, S in S_.items()}
    slab(LW, sbox(x0, y0, x1, y1), zc, down=True, c=cc); mid = (y0 + y1) / 2; hw = ng * wg / 2; sw = (y1 - y0) / 2 - hw
    f0 = xr + fwd * .62; a, b = sorted((xs, f0)); dots(CP, a, b, y0, y1, FZ)      # flat floor in front
    for i in range(rows):
        xa, z = f0 - fwd * pit_ * i, FZ + rise * i; xe = xb if i == rows - 1 else xa - fwd * pit_; a, b = sorted((xa, xe)); CP.poly([(a, mid - hw, z), (b, mid - hw, z), (b, mid + hw, z), (a, mid + hw, z)], [(0, 0)] * 4, (.022, .012, .018))
        if i: q = [(xa, y0, z - rise), (xa, y1, z - rise), (xa, y1, z), (xa, y0, z)]; CP.poly(q if fwd > 0 else q[::-1], [(0, 0)] * 4, (.016, .009, .013))
        for ya, yb in ((y0, mid - hw), (mid + hw, y1)):
            dots(CP, a, b, ya, yb, z, .20, .034)
            if 0 < i: c = xa + fwd * .16; box(CP, (c, (ya + yb) / 2), .32, yb - ya, z - rise, z - rise / 2, 0, (.022, .012, .018)); e = xa + fwd * .322; q = [(e, ya + .06, z - rise / 2 - .030), (e, yb - .06, z - rise / 2 - .030), (e, yb - .06, z - rise / 2 - .012), (e, ya + .06, z - rise / 2 - .012)]; LG.poly(q if fwd > 0 else q[::-1], [(0, 0)] * 4, (.16, .006, .006) if led else (.07, .05, .03))
        if led: e = xa + fwd * .004; q = [(e, mid - hw + .02, z - .05), (e, mid + hw - .02, z - .05), (e, mid + hw - .02, z - .02), (e, mid - hw + .02, z - .02)]; i and LG.poly(q if fwd > 0 else q[::-1], [(0, 0)] * 4, led)
        for k in range(ng): put(seats, xr - fwd * pit_ * i, mid + (k - (ng - 1) / 2) * wg, z, 0 if fwd > 0 else 180)
    return S_
def side_wall(S, x0, zc, c, door=None):      # wall in bands, with the way in left open; x0 = scene x of s = 0
    u = 0.; d = S.t[0]; hs = sorted(sorted(((q - x0) * d for q in door))) if door else None
    for a, b in ([tuple(hs)] if hs else []) + [(S.l, S.l)]:
        n = max(1, round((a - u) / 5)); [S.quad(LW, u + (a - u) * i / n, u + (a - u) * (i + 1) / n, 0, zc, 0, c) for i in range(n)]; b > a and S.quad(LW, a, b, DH, zc, 0, c); u = b
def speaker(S, s, z, tilt=.14): B = LW; P_ = S.p; f = [(s - .17, z, .30 - tilt), (s + .17, z, .30 - tilt), (s + .17, z + .52, .34), (s - .17, z + .52, .34)]; S.box(B, s - .17, s + .17, z, z + .52, .05, .30 - tilt, CDK); B.poly([P_(*q) for q in f], [(0, 0)] * 4, (.016, .016, .017)); [B.poly([P_(s + e * .17, z, .05), P_(s + e * .17, z, .30 - tilt), P_(s + e * .17, z + .52, .34), P_(s + e * .17, z + .52, .05)][::e], [(0, 0)] * 4, CDK) for e in (-1, 1)]; B.poly([P_(s - .17, z + .52, .34), P_(s + .17, z + .52, .34), P_(s + .17, z + .52, .05), P_(s - .17, z + .52, .05)], [(0, 0)] * 4, CDK)
# the big hall: orange-red wall with upright light strips, very wide screen
BX0, BX1, BY0, BY1, BZ = -34.5, -5., -27.5, -8.5, 10.6; RD = (.36, .030, .012); H1 = hall(BX0, BX1, BY0, BY1, BZ, 16, 1.15, .33, -12.6, 1, 'P_SeatsBig', 5, 3.36, RD, (.055, .054, .053))
side_wall(H1['l'], H1['l'].a[0], BZ, RD, (-8.5, -6.5)); side_wall(H1['r'], H1['r'].a[0], BZ, RD); H1['a'].quad(LW, 0, H1['a'].l, 0, BZ, 0, (.030, .008, .008)); H1['b'].quad(LW, 0, H1['b'].l, 0, BZ, 0, (.006, .006, .006)); H1['a'].box(LW, 8.9, 10.1, 8.2, 8.8, 0, .04, CDK); H1['a'].quad(LG, 9.1, 9.9, 8.3, 8.7, .045, (.10, .11, .13))
def screen_(S, w, z0, z1, c): m = S.l / 2; S.box(LW, m - w / 2 - .25, m + w / 2 + .25, z0 - .25, z1 + .25, .0, .10, (.004, .004, .004)); [S.quad(LG, m - w / 2 + w * i / 8, m - w / 2 + w * (i + 1) / 8, z0, z1, .11, c) for i in range(8)]
screen_(H1['b'], 16.4, 1.75, 8.6, (.060, .060, .058))
for S in (H1['l'], H1['r']):
    d, x0 = S.t[0], S.a[0]
    for r in range(4):
        for k in range(8): x = -11.0 - 1.9 * k - (.95 if r % 2 else 0); u = (x - x0) * d; z = 4.3 + 1.38 * r + .18 * ((k * 7 + r * 3) % 3 - 1); S.box(LW, u - .06, u + .06, z, z + .95, 0, .05, (.5, .5, .5)); S.box(LG, u - .045, u + .045, z + .02, z + .93, .05, .075, (.42, .37, .32))
    for x in (-29.5, -25.5, -21.5, -17.5, -13.): speaker(S, (x - x0) * d, 9.35)
    lamp(-14, S.a[1] + S.n[1] * 1.2, 6.6, 420, 11, (1, .86, .74)); lamp(-22, S.a[1] + S.n[1] * 1.2, 7.4, 420, 11, (1, .86, .74))
lamp(-9.5, -18, 5.4, 700, 17, (.94, .96, 1)); lamp(-28.5, -18, 9.6, 240, 11, (1, .88, .76))
for x in np.arange(-31, -9, 4.4): box(LW, (x, -18), .10, 15.5, BZ - .38, BZ - .30, 0, CDK); [(box(LW, (x, y), .22, .30, BZ - .66, BZ - .38, 0, CDK), box(LG, (x, y), .12, .12, BZ - .672, BZ - .66, 0, (.10, .09, .075))) for y in np.arange(-25, -10.9, 2.35)]
# the 4D hall: deep red, black ceiling with a light line, fans on the walls, blue light under every row
DX0, DX1, DY0, DY1, DZ = 3.4, 23.5, -22., -8.5, 7.6; RD2 = (.170, .006, .008); H2 = hall(DX0, DX1, DY0, DY1, DZ, 9, 1.22, .40, 10.3, -1, 'P_Seats4D', 5, 2.20, RD2, (.008, .008, .009), (.004, .035, .75))
side_wall(H2['l'], H2['l'].a[0], DZ, RD2, (6.5, 8.5)); side_wall(H2['r'], H2['r'].a[0], DZ, RD2); H2['b'].quad(LW, 0, H2['b'].l, 0, DZ, 0, RD2); H2['a'].quad(LW, 0, H2['a'].l, 0, DZ, 0, (.006, .006, .006)); screen_(H2['a'], 11.0, 1.5, 6.6, (.030, .032, .036)); H2['b'].box(LW, 6.0, 7.5, 5.5, 6.3, 0, .04, CDK)
def fan(S, s, z):      # wall fan in its cage, on a pipe
    c = np.array(S.p(s, z, .42)); ax = np.array((*S.n, -.75)); ax /= np.linalg.norm(ax); u = np.array((*S.t, 0.)); v = np.cross(ax, u); R_ = lambda r, t, d=0.: tuple(c + (u * math.cos(t) + v * math.sin(t)) * r + ax * d); K = (.020, .020, .021)
    for r, d in ((.27, 0), (.20, .07), (.11, .095)): tube(LW, [R_(r, t, d) for t in np.linspace(0, 6.2832, 25)], .007 if r < .25 else .012, 5, K)
    for t in np.linspace(0, 6.2832, 13)[:-1]: tube(LW, [R_(.27, t, 0), R_(.20, t, .07), R_(.05, t, .10)], .004, 4, K)
    for k in range(4): t = k * 1.5708; LW.poly([R_(.05, t - .5), R_(.24, t - .25, .02), R_(.25, t + .3, -.02), R_(.05, t + .5)], [(0, 0)] * 4, (.06, .06, .062))
    tube(LW, [R_(0, 0, .06), R_(0, 0, -.16)], .065, 12, K); tube(LW, [R_(0, 0, -.1), S.p(s, z + .05, .0)], .022, 7, K)
for S in (H2['l'], H2['r']):
    d, x0 = S.t[0], S.a[0]; S.box(LG, 0, S.l, DZ - .07, DZ - .03, .03, .07, (.30, .27, .24))
    for x in (11., 14.2, 17.4, 20.6): fan(S, (x - x0) * d, 6.55); speaker(S, (x + 1.6 - x0) * d, 5.6)
H2['b'].box(LG, 0, H2['b'].l, DZ - .07, DZ - .03, .03, .07, (.30, .27, .24)); [speaker(H2['b'], s, 5.5) for s in (1.6, 4.4, 9.1, 11.9)]
for x in (11, 16, 21): [lamp(x, y, 7.0, 150, 8, (1, .80, .70)) for y in (-10.2, -20.3)]
for x in (9.4, 13, 17): [lamp(x, y, FZ + .55 + max(0, (x - 9.7) / 1.22 * .40), 60, 4.5, (.03, .14, 1)) for y in (-11.5, -19.)]
lamp(6, -15.2, 3.8, 120, 8, (.8, .88, 1))
# the third hall: red seats, curved screen that lights the dark room, stage with red-edged steps
EX0, EX1, EY0, EY1, EZ = 25.0, 46.5, -25.0, -8.5, 8.8; RD3 = (.020, .010, .012); H3 = hall(EX0, EX1, EY0, EY1, EZ, 12, 1.05, .27, 32.4, -1, 'P_SeatsRed', 4, 3.14, RD3, (.007, .007, .008))
side_wall(H3['l'], H3['l'].a[0], EZ, RD3, (27., 29.)); side_wall(H3['r'], H3['r'].a[0], EZ, RD3); [H3[k].quad(LW, 0, H3[k].l, 0, EZ, 0, (.006, .006, .006)) for k in 'ab']; H3['b'].box(LW, 7.6, 8.9, 6.9, 7.5, 0, .04, CDK); H3['b'].quad(LG, 7.8, 8.7, 7.0, 7.4, .045, (.10, .11, .13))
for k in range(3): x = 27.05 + k * .55 if 0 else 26.9 - k * .5; LW.poly([(EX0, -23.4, FZ + .2 * (k + 1)), (x, -23.4, FZ + .2 * (k + 1)), (x, -10.1, FZ + .2 * (k + 1)), (EX0, -10.1, FZ + .2 * (k + 1))], [(0, 0)] * 4, (.014, .010, .011)); LW.poly([(x, -23.4, FZ + .2 * k), (x, -10.1, FZ + .2 * k), (x, -10.1, FZ + .2 * (k + 1)), (x, -23.4, FZ + .2 * (k + 1))], [(0, 0)] * 4, (.012, .008, .009)); [LG.poly([(x + .003, y, FZ + .2 * (k + 1) - .03), (x + .003, y + .9, FZ + .2 * (k + 1) - .03), (x + .003, y + .9, FZ + .2 * (k + 1) - .012), (x + .003, y, FZ + .2 * (k + 1) - .012)], [(0, 0)] * 4, (.16, .006, .006)) for y in np.arange(-23.2, -11, 1.2)]
def film_frame(u, v):      # our own film: evening sea off the Corniche, low sun, lighthouse and palms; u, v from 0 to 1, colour of light
    hz = .40; du, dv = (u - .63) * 2.35, v - .50; d = math.hypot(du, dv)
    if v > hz: t = (v - hz) / (1 - hz); c = np.array((1., .36, .10)) * (1 - t) ** 1.6 + np.array((.14, .17, .42)) * t; c = c + np.array((1.5, .75, .25)) * math.exp(-(d / .20) ** 2) * .8; c = c * (1 + .22 * math.sin(u * 9 + 2.5 * math.sin(v * 17)) * math.exp(-((t - .45) / .25) ** 2)); k_ = max(0., min(1., (.092 - d) / .012)); c = c * (1 - k_) + np.array((3., 2.2, 1.1)) * k_
    else: t = v / hz; c = np.array((.10, .11, .20)) * (1 - t) + np.array((.55, .24, .12)) * t; c = c + np.array((1.6, .8, .3)) * math.exp(-(du / (.10 + .22 * (1 - t))) ** 2) * (.45 + .55 * (.5 + .5 * math.sin(v * 190 + 6 * math.sin(u * 40))))
    return c
SC = lambda u, v, o=0.: (EX0 + .55 + 1.15 * (2 * u - 1) ** 2 + o, EY1 - 1.1 - u * (EY1 - EY0 - 2.2), 1.75 + 5.9 * v); nu, nv = 300, 150; lit = .085
for i in range(nu):
    for j in range(nv): a, b, d, e = i / nu, (i + 1) / nu, j / nv, (j + 1) / nv; LG.poly([SC(a, d), SC(a, e), SC(b, e), SC(b, d)], [(0, 0)] * 4, (0, 0, 0)); LG.c[-4:] = [(*(lit * film_frame(*q)), 1) for q in ((a, d), (a, e), (b, e), (b, d))]
def shade(P_, c=(.0010, .0007, .0009)): LG.poly([SC(u, v, .012) for u, v in P_], [(0, 0)] * len(P_), c)
hill = lambda u: .36 + .07 * math.exp(-((u - .12) / .16) ** 2) + .012 * math.sin(u * 60); us = np.linspace(0, .42, 30); [shade([(a, 0), (b, 0), (b, hill(b) * (1 - max(0, (b - .34) / .08)) + 1e-3), (a, hill(a) * (1 - max(0, (a - .34) / .08)) + 1e-3)]) for a, b in zip(us, us[1:])]
shade([(.172, .40), (.198, .40), (.193, .70), (.177, .70)]); shade([(.170, .70), (.200, .70), (.200, .712), (.170, .712)]); shade([(.178, .712), (.192, .712), (.192, .75), (.185, .775), (.178, .75)]); shade([(.180, .722), (.190, .722), (.190, .742), (.180, .742)], (.30, .22, .10))
for u0, h_ in ((.285, .66), (.325, .58), (.90, .74), (.955, .62)):      # palms
    shade([(u0 - .003, .0 if u0 > .5 else .36), (u0 + .003, .0 if u0 > .5 else .36), (u0 + .002, h_), (u0 - .002, h_)])
    for t in np.radians((-25, 8, 40, 72, 108, 140, 172, 205)): q = [(u0 + .042 * k * math.cos(t), h_ + .105 * k * math.sin(t) - .075 * k * k) for k in np.linspace(0, 1, 6)]; [shade([(a[0], a[1] - .012 * (1 - k / 6)), (b[0], b[1] - .012 * (1 - (k + 1) / 6)), (b[0], b[1] + .006), (a[0], a[1] + .006)]) for k, (a, b) in enumerate(zip(q, q[1:]))]
for y in (-12.5, -16.75, -21.): lamp(28.2, y, 4.6, 190, 13, (1, .62, .36))
for S in (H3['l'], H3['r']): [speaker(S, (x - S.a[0]) * S.t[0], 6.6) for x in (31, 35, 39, 43)]
for x in (36., 43.): lamp(x, -16.75, 8.2, 30, 9, (1, .80, .66))
pv = (41.85 + .02, -16.75 + 1.57 * 0); [popcorn((41.93, y, FZ + .27 * 9 + .69), 1.5708 + e) for y, e in ((-16.75 + .0, .15), (-16.75 - .62 * 5, -.1))]

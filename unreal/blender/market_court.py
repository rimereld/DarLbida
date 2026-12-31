# The court of Marché Central; run by market.py. Square pillars and awnings after mimi's photo C7, stalls heaped with fruit and vegetables, two tiled kiosks and the round fish hall.
g = np.random.default_rng(55)      # own dice, so a change elsewhere does not move everything here (and re-import it)
IN_ = [Side(b, a) for a, b in zip(ring(D3), np.roll(ring(D3), -1, 0))]; CP, CW_, LEAF, PRO, CRT = Buf(), Buf(), Buf(), Buf(), Buf(); AWN = [(.022, .040, .055), (.03, .16, .11), (.40, .26, .07), (.22, .055, .04), (.06, .12, .15)]
def awning(S, a, b, z, out, drop, c):      # canvas on two poles, scalloped edge
    n, m, ph = 14, 6, g.uniform(0, 6); f = lambda i, k: S.p(a + (b - a) * i / n, z - drop * (k / m) - .07 * math.sin(math.pi * k / m) * (1 + .4 * math.sin(i * 1.9 + ph)), .04 + out * k / m)
    for i in range(n):
        for k in range(m): CLO.poly([f(i, k), f(i, k + 1), f(i + 1, k + 1), f(i + 1, k)], [(i * .3, k * .4), (i * .3, k * .4 + .4), (i * .3 + .3, k * .4 + .4), (i * .3 + .3, k * .4)], c)
    N = 16
    for i in range(N):
        x0, x1 = a + (b - a) * i / N, a + (b - a) * (i + 1) / N; xs = np.linspace(x0, x1, 6); lo = [z - drop - .16 - .09 * math.sin(math.pi * k / 5) for k in range(6)]; ws = [.04 + out + .03 * math.sin(x * 3 + ph) for x in xs]; CLO.poly([S.p(x, q, w) for x, q, w in zip(xs, lo, ws)] + [S.p(x1, z - drop, .04 + out), S.p(x0, z - drop, .04 + out)], [(x, q) for x, q in zip(xs, lo)] + [(x1, 0), (x0, 0)], tuple(v * .85 for v in c)); tube(CLO, [S.p(x, q, w + .003) for x, q, w in zip(xs, lo, ws)], .008, 4, (.55, .53, .46))
    tube(MET, [S.p(a, z - drop, .04 + out), S.p(b, z - drop, .04 + out)], .016, 8); [tube(MET, [S.p(x, z - drop, .02 + out), S.p(x, 1.75, .02)], .016, 8) for x in (a + .02, b - .02)]
def grille(S, x0, x1, z0, z1, d): [S.box(DARK, x, x + .012, z0, z1, d, d + .012) for x in np.arange(x0, x1, .07)]; [S.box(DARK, x0, x1, z, z + .012, d + .012, d + .024) for z in np.arange(z0, z1, .07)]
STALLS = []
for si, S in enumerate(IN_):
    n = round(S.l / 4.6); w = S.l / n; I = side_through(S, D3 - D2)
    for i in range(n):
        a, b = i * w, (i + 1) * w; c = (1, 0, float(g.uniform(.85, 1))); p = .38; gate_ = S is IN_[[abs(q.n[1] + 1) < .01 for q in IN_].index(True)] and abs((a + b) / 2 - S.l / 2) < 3.4 if any(abs(q.n[1] + 1) < .01 for q in IN_) else False
        S.quad(W, a, b, 3.95, 6.35, 0, c); S.box(W, a, b, 6.35, 6.47, -.4, .06, c); x0, x1 = a + .55, b - .55; [S.box(W, *q, 0, .035, c) for q in ((a, a + .3, 3.95, 6.35), (b - .3, b, 3.95, 6.35), (a, b, 5.95, 6.35), (a, b, 3.95, 4.35))]
        for x, sg in ((a, 1), (b, -1)):      # half pillars, brackets in three steps
            q = sorted((x, x + sg * p)); S.quad(W, *q, 1.42, 3.95, .03, c); S.quad(DADO, *q, 0, 1.42, .045, (1, 0, 1)); S.quad(PEEL, *q, 1.40, 1.46, .05, (1, 0, .2)); T = Side(S.p(x + sg * p, 0, .03)[:2], S.p(x + sg * p, 0, -.72)[:2]) if sg > 0 else Side(S.p(x + sg * p, 0, -.72)[:2], S.p(x + sg * p, 0, .03)[:2]); T.quad(W, 0, .75, 1.42, 3.95, 0, c); T.quad(DADO, 0, .75, 0, 1.42, .012, (1, 0, 1))
            for k in range(4): q = sorted((x, x + sg * (p + .09 + .11 * k))); S.box(W, *q, 3.38 + .15 * k, 3.53 + .15 * k, -.72, .03, c)
        q = [S.p(a, 3.95, .0), S.p(a, 3.95, -.72), S.p(b, 3.95, -.72), S.p(b, 3.95, 0)]; W.poly(q, [(0, 0), (.7, 0), (.7, 4), (0, 4)], c); K_ = Side(S.p(b, 0, -.72)[:2], S.p(a, 0, -.72)[:2]); K_.quad(W, 0, w, 3.95, 6.3, 0, c); peel(S, a + .3, b - .3, 4.2, 6.3, int(g.integers(0, 3)), .036)
        if gate_: STALLS.append((S, a, b, None)); continue
        I.quad(W, a, b, 0, 5, 0, (1, 0, .7)); k = g.random()
        for x in (a + .5, (a + b) / 2 + .08): x1 = x + (b - a) / 2 - .62; pane(I, DADO, sbox(x + .15, 2.05, x1 - .15, 3.35).buffer(.15), .03, (1, 0, .6))      # old steel shutters folded up against the wall
        if k < .4: canvas(I, CLO, a + .4, b - .4, 1.0, 2.05, .12, .10, [(.62, .17, .02), (.42, .05, .05), (.05, .16, .22)][g.integers(3)], 16, 5)
        elif k < .7: I.box(SH, a + .4, b - .4, 1.1, 2.6, .03, .07, (.46, .20, .20)); t, _ = NAMES[g.integers(len(NAMES))]; write(SIGN, I, t, (a + b) / 2, 1.95, .26, .08, (.45, .04, .04), 0, 3.2)
        else: grille(I, a + .5, b - .5, 1.0, 2.0, .05)
        [I.quad(SH, a + .3, b - .3, z, z + .05, .3, (.2, .15, .1)) for z in ()]
        if g.random() < .72: awning(S, a + .3, b - .3, 3.95, g.uniform(1.7, 2.3), g.uniform(.55, .95), AWN[int(g.integers(len(AWN)))])
        STALLS.append((S, a, b, g.random()))
    [swag(DARK, S.p(x, 4.0, -.65), S.p(x + w, 4.0, -.65), .06, .012, 8) for x in np.arange(0, S.l - w * .5, w)]
# ------------------------------------------------ goods: crates on a slope
U8 = [(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]; LAT = [(-.80, .60), (-.25, .97), (.40, .92), (.86, .51)]
def blob(B, c, r, col, sq=1., ax=None, dim=.0):      # small round fruit, eight sided, shaded smooth
    c = np.asarray(c, float); X_, Y_, Z_ = ax if ax is not None else np.eye(3); V = [[c + r * (q * k * X_ + s * k * Y_ + h * sq * Z_) for q, s in U8] for h, k in LAT]; t0, t1 = c - Z_ * r * sq, c + Z_ * r * sq * (1 - dim)
    for i in range(8):
        j = (i + 1) % 8; B.poly([V[3][i], V[3][j], t1], [(0, 0)] * 3, tuple(v * .8 for v in col) if dim else col)
        for a, b in ((0, 1), (1, 2), (2, 3)): B.poly([V[a][i], V[a][j], V[b][j], V[b][i]], [(0, 0)] * 4, col)
def rod(B, pts, rad, col, k=6, tip=None):
    pts = np.asarray(pts, float); n0 = len(B.c); tube(B, pts, rad, k, col)
def leaf(B, o, d, n, L, w, col, curl=.3, m=4):      # one crumpled leaf from o along d, facing n
    d = np.asarray(d, float); d /= np.linalg.norm(d); s = np.cross(d, n); s /= max(np.linalg.norm(s), 1e-6); n = np.cross(s, d); ph = g.uniform(0, 6); R_ = []
    for i in range(m + 1): t = i / m; ww = w * math.sin(math.pi * (.12 + .82 * t)) ** .7; c = np.asarray(o) + d * L * t + n * L * curl * t * t * (1 if curl > 0 else 1); R_.append((c - s * ww + n * (.18 * w * math.sin(ph + i * 2.3) + .3 * w), c, c + s * ww + n * (.18 * w * math.cos(ph + i * 1.9) + .3 * w)))
    for i in range(m):
        a, b = R_[i], R_[i + 1]; q = tuple(v * (.75 + .5 * i / m) for v in col); B.poly([a[0], a[1], b[1], b[0]], [(0, 0)] * 4, q); B.poly([a[1], a[2], b[2], b[1]], [(0, 0)] * 4, tuple(v * .88 for v in q))
rj = lambda c, k=.12: tuple(np.clip(np.array(c) * (1 + g.uniform(-k, k)) + g.uniform(-.012, .012, 3), .004, 1))
KIND = dict(tomato=('ball', .036, (.55, .035, .02)), orange=('ball', .042, (.75, .24, .015)), lemon=('oval', .030, (.72, .52, .04)), apple=('ball', .038, (.42, .03, .03)), golden=('ball', .038, (.60, .52, .10)), potato=('oval', .038, (.42, .28, .13)), sweet=('oval', .042, (.36, .12, .09)), onion=('ball', .038, (.34, .06, .07)), garlic=('ball', .026, (.70, .66, .56)), beet=('ball', .038, (.13, .012, .03)), mandarin=('ball', .032, (.78, .22, .01)), aubergine=('long', .034, (.045, .012, .05)), carrot=('stick', .017, (.72, .20, .02)), cucumber=('stick', .021, (.07, .18, .035)), courgette=('stick', .022, (.13, .27, .06)), pepper=('ball', .046, (.50, .02, .015)), greenpep=('stick', .024, (.05, .20, .03)), beans=('thin', .006, (.12, .27, .05)), leek=('leek', .013, (.72, .72, .60)), radish=('ball', .018, (.50, .03, .10)), melon=('ball', .080, (.62, .48, .16)), cabbage=('head', .085, (.32, .46, .20)), lettuce=('rose', .13, (.16, .34, .06)), chard=('rose', .15, (.05, .16, .025)), cauli=('cauli', .085, (.74, .70, .56)), herbs=('herb', .10, (.06, .20, .03)), artichoke=('head', .055, (.14, .22, .09)), pumpkin=('ball', .10, (.62, .22, .03)))
PL = [(.03, .16, .07), (.025, .06, .22), (.55, .38, .03), (.022, .022, .024), (.03, .16, .07), (.022, .022, .024), (.30, .20, .11)]
def crate(c, tilt, kind, w=.58, d=.40, h=.17, col=None, turn=0.):
    ct, st = math.cos(tilt), math.sin(tilt); Xa, Va, Ha = np.array([1., 0, 0]), np.array([0, -ct, st]), np.array([0, st, ct]); c = np.asarray(c, float); F = lambda u, v, z: c + Xa * u + Va * v + Ha * z; col = col or PL[g.integers(len(PL))]; ty, r, base = KIND[kind]
    def plate(p0, p1, z0, z1, th):      # crate side with slots
        p0, p1 = np.array(p0), np.array(p1); e = (p1 - p0); l = np.hypot(*e); e /= l; n = np.array([e[1], -e[0]]) * th
        for a, b in ((z0, z0 + .035), (z0 + .055, z0 + .09), (z1 - .035, z1)):
            q = [F(*p0, a), F(*p1, a), F(*p1, b), F(*p0, b)]; k = [F(*(p0 - n), a), F(*(p1 - n), a), F(*(p1 - n), b), F(*(p0 - n), b)]; CRT.poly(q, [(0, 0)] * 4, col); CRT.poly(k[::-1], [(0, 0)] * 4, col); CRT.poly([q[3], q[2], k[2], k[3]], [(0, 0)] * 4, tuple(v * 1.3 for v in col)); CRT.poly([q[1], q[0], k[0], k[1]], [(0, 0)] * 4, col)
        for t in np.linspace(.02, l - .02, 7): a, b = p0 + e * (t - .012), p0 + e * (t + .012); CRT.poly([F(*a, z0), F(*b, z0), F(*b, z1), F(*a, z1)], [(0, 0)] * 4, col)
    W2_, D2_ = w / 2, d / 2; [plate(a, b, 0, h, .012) for a, b in (((-W2_, -D2_), (W2_, -D2_)), ((W2_, -D2_), (W2_, D2_)), ((W2_, D2_), (-W2_, D2_)), ((-W2_, D2_), (-W2_, -D2_)))]
    fl = h - .05 if ty not in ('rose', 'head', 'cauli', 'herb') else h - .03; CRT.poly([F(-W2_, -D2_, fl), F(W2_, -D2_, fl), F(W2_, D2_, fl), F(-W2_, D2_, fl)], [(0, 0)] * 4, tuple(v * .45 for v in base)); CRT.poly([F(-W2_, -D2_, .0), F(-W2_, D2_, .0), F(W2_, D2_, .0), F(W2_, -D2_, .0)], [(0, 0)] * 4, col); fill = lambda u, v: fl + .055 * (1 - (u / W2_) ** 2) * (1 - (v / D2_) ** 2)
    if ty in ('ball', 'oval', 'long', 'head', 'cauli'):
        s = r * (1.86 if ty != 'long' else 2.0); nu, nv = max(2, int((w - .03) / s)), max(1, int((d - .03) / (s * .9)))
        for i in range(nv):
            for j in range(nu):
                u = (j + .5 + (.25 if i % 2 else -.25)) * (w - .04) / nu - W2_ + .02 + g.uniform(-.1, .1) * r; v = (i + .5) * (d - .03) / nv - D2_ + .015 + g.uniform(-.1, .1) * r; p = F(u, v, fill(u, v) + g.uniform(-.1, .35) * r); a = g.uniform(0, 6.28); e = g.uniform(-.5, .5); Z_ = np.array([math.sin(e) * math.cos(a), math.sin(e) * math.sin(a), math.cos(e)]); X_ = np.cross((0, 1., .1), Z_); X_ /= np.linalg.norm(X_); ax = (X_, np.cross(Z_, X_), Z_); k = rj(base)
                if ty == 'oval': ax = (Z_, X_, np.array([math.cos(a), math.sin(a) * .8, math.sin(a) * .3])); ax = (np.cross(ax[2] / np.linalg.norm(ax[2]), (0, 0, 1.)), None, ax[2] / np.linalg.norm(ax[2])); x_ = ax[0] / np.linalg.norm(ax[0]); ax = (x_, np.cross(ax[2], x_), ax[2]); blob(PRO, p, r * g.uniform(.82, 1.12), k, 1.45, ax)
                elif ty == 'long': d_ = np.array([math.cos(a * .1), math.sin(a * .1), .1]); d_ /= np.linalg.norm(d_); x_ = np.cross(d_, (0, 0, 1.)); x_ /= np.linalg.norm(x_); blob(PRO, p, r, k, 2.1, (x_, np.cross(d_, x_), d_)); blob(PRO, p + d_ * r * 2.0, r * .5, (.06, .16, .03), .8)
                elif ty == 'ball':
                    blob(PRO, p, r * g.uniform(.88, 1.08), k, .92, ax, .12)
                    if kind == 'mandarin' and g.random() < .3: leaf(LEAF, p + Ha * r, (math.cos(a), math.sin(a), .5), (0, 0, 1.), .07, .018, (.05, .16, .02))
                    if kind in ('tomato', 'pepper', 'pumpkin') and g.random() < .6: [leaf(LEAF, p + Z_ * r * .8, X_ * math.cos(t) + np.cross(Z_, X_) * math.sin(t), Z_, .020 * r / .036, .005 * r / .036, (.05, .17, .03), .1, 2) for t in np.arange(5) * 1.257]
                elif ty == 'head':      # cabbage, artichoke: closed leaves round a ball
                    blob(PRO, p, r * .9, k, .92)
                    for q in range(11): t, el = q * 2.4, g.uniform(-.2, 1.1); o = np.array([math.cos(t) * math.cos(el), math.sin(t) * math.cos(el), math.sin(el)]); up_ = np.array([0, 0, 1.]) - o * o[2]; leaf(LEAF, p + o * r * .93 - up_ * r * .8, up_ + .01, -o * -1, r * 1.5, r * .62, tuple(np.array(k) * g.uniform(.8, 1.15)), -.12)
                else:      # cauliflower: a lumpy white head in green leaves
                    for q in range(26): t, el = q * 2.4, math.asin(1 - .85 * (q + .5) / 26); o = np.array([math.cos(t) * math.cos(el), math.sin(t) * math.cos(el), math.sin(el)]); blob(PRO, p + o * r * .72, r * .30, rj(base, .05), .9)
                    for q in range(8): t = q * .785 + g.uniform(-.2, .2); o = np.array([math.cos(t), math.sin(t), 0]); leaf(LEAF, p + o * r * .7 - (0, 0, r * .6), o * .55 + (0, 0, 1.), -o, r * 1.7, r * .5, (.17, .32, .10), -.25)
    elif ty in ('stick', 'thin', 'leek'):
        L_ = dict(stick=.19, thin=.13, leek=.44)[ty]; n = dict(stick=44, thin=150, leek=30)[ty]
        for i in range(n):
            u, v = g.uniform(-W2_ + .05, W2_ - .05), g.uniform(-.10, .10) if ty != 'leek' else -D2_ + .02; a = (g.normal(0, .16) + math.pi / 2) if ty != 'thin' else g.normal(0, .35) + math.pi / 2; du, dv = math.cos(a) * L_ / 2, math.sin(a) * L_ / 2; z = fill(u, v) + r * .6 + g.uniform(0, 2.2) * r * (1 if ty != 'thin' else 4); k = rj(base)
            if ty == 'leek': p0, p1 = F(u, v, z), F(u + g.normal(0, .03), v + .26, z + .01); rod(PRO, [p0, p0 + (p1 - p0) * .5, p1], [r, r * .9, r * .9], k, 6); blob(PRO, p0, r * 1.15, k, .8); [leaf(LEAF, p1, (p1 - p0) + Xa * g.uniform(-.12, .12) + Ha * g.uniform(-.02, .06), Ha, g.uniform(.14, .24), .012, (.07, .19, .05), -.1) for _ in range(3)]
            else: P0, P1 = F(u - du, v - dv, z), F(u + du, v + dv, z + g.uniform(-.005, .012)); mid = (P0 + P1) / 2 + Xa * g.uniform(-.012, .012); rr = [r * .35, r, r * (.95 if kind != 'carrot' else .7), r * (.55 if kind != 'carrot' else .15)]; pts = [P0, P0 + (mid - P0) * .3, mid, P1]; rod(PRO, pts, rr, k, 6 if ty == 'stick' else 4)
    elif ty == 'rose':      # lettuce, chard: open rosettes laid close
        for i in range(2):
            for j in range(4):
                u, v = (j + .5) * w / 4 - W2_ + g.uniform(-.02, .02), (i + .5) * d / 2 - D2_; p = F(u, v, fl + .02)
                for q in range(15): t = q * 2.4 + g.uniform(-.2, .2); el = .35 + 1.05 * q / 15; o = Xa * math.cos(t) * math.cos(el) + Va * math.sin(t) * math.cos(el) + Ha * math.sin(el); leaf(LEAF, p, o, Ha - o * .3, r * g.uniform(.75, 1.1), r * .33, tuple(np.array(rj(base)) * (.7 + .9 * q / 15)), .22, 5)
    else:
        for i in range(12):
            u, v = g.uniform(-W2_ + .06, W2_ - .06), g.uniform(-D2_ + .05, D2_ - .05); p = F(u, v, fl)
            for q in range(16): t = g.uniform(0, 6.28); el = g.uniform(.4, 1.4); o = Xa * math.cos(t) * math.cos(el) + Va * math.sin(t) * math.cos(el) + Ha * math.sin(el); leaf(LEAF, p + o * .03, o, Ha, r * g.uniform(.6, 1.2), .016, rj(base, .3), .3, 3)
def bananas(p, n=6, s=1.):      # a hand of bananas hanging from p
    p = np.asarray(p, float); a0 = g.uniform(0, 6.28)
    for i in range(n): a = a0 + (i - n / 2) * .34; o = np.array([math.cos(a), math.sin(a), 0]); T_ = np.linspace(0, 1, 6); pts = [p + o * (.012 + .055 * math.sin(t * 2.6)) * s + np.array([0, 0, -.02 - .175 * t]) * s for t in T_]; rod(PRO, pts, np.array([.006, .013, .017, .017, .012, .004]) * s, rj((.72, .50, .04), .08), 6)
    rod(PRO, [p + (0, 0, .035), p - (0, 0, .025)], .009, (.20, .20, .04), 5)
SETS = [[['orange', 'orange', 'tomato', 'carrot', 'lemon', 'courgette'], ['melon', 'tomato', 'carrot', 'golden', 'mandarin', 'potato'], ['tomato', 'cucumber', 'golden', 'leek', 'mandarin', 'garlic'], ['beans', 'cucumber', 'apple', 'leek', 'artichoke', 'artichoke'], ['leek', 'chard', 'greenpep', 'pepper', 'lettuce', 'lettuce'], ['beet', 'onion', 'chard', 'chard', 'lettuce', 'herbs'], ['onion', 'onion', 'onion', 'cauli', 'cabbage', 'cabbage']],
        [['potato', 'sweet', 'carrot', 'tomato', 'aubergine', 'beans'], ['garlic', 'potato', 'mandarin', 'mandarin', 'radish', 'cucumber'], ['leek', 'greenpep', 'courgette', 'pepper', 'lemon', 'golden'], ['chard', 'greenpep', 'lettuce', 'lettuce', 'apple', 'apple'], ['chard', 'cauli', 'cauli', 'cabbage', 'orange', 'orange'], ['onion', 'onion', 'cabbage', 'artichoke', 'orange', 'melon'], ['beet', 'aubergine', 'pumpkin', 'pumpkin', 'melon', 'melon']],
        [['mandarin', 'orange', 'orange', 'lemon', 'apple', 'golden'], ['melon', 'melon', 'golden', 'apple', 'lemon', 'mandarin'], ['tomato', 'tomato', 'pepper', 'carrot', 'carrot', 'radish'], ['courgette', 'cucumber', 'aubergine', 'beans', 'potato', 'sweet'], ['lettuce', 'lettuce', 'chard', 'herbs', 'cauli', 'cabbage'], ['herbs', 'leek', 'leek', 'onion', 'onion', 'beet'], ['cabbage', 'cauli', 'pumpkin', 'potato', 'potato', 'garlic']]]
SW_ = .64
for k, rows in enumerate(SETS):
    PRO, LEAF, CRT = Buf(), Buf(), Buf()
    for i, r_ in enumerate(rows):
        y = 2.05 - i * .46; z = .06 + .205 * i; tilt = .40
        for j, kd in enumerate(r_): crate((( j - 2.5) * SW_ + g.uniform(-.02, .02), y + g.uniform(-.03, .03), z), tilt, kd)
        S_ = Side(np.array([2.0, y + .12]), np.array([-2.0, y + .12])); CRT.poly([(-1.95, y + .20, 0), (1.95, y + .20, 0), (1.95, y + .20, z), (-1.95, y + .20, z)][::-1], [(0, 0)] * 4, (.10, .075, .05))
    for x, y, z in ((-1.9, .35, 2.5), (1.9, .35, 2.5)):
        for q in range(3): bananas((x + g.uniform(-.12, .12), y + g.uniform(-.1, .1), z - q * .34 - g.uniform(0, .1)), 6, 1.25)
        CRT.poly([(x, y, 3.4), (x + .006, y, 3.4), (x + .006, y, z - .7), (x, y, z - .7)], [(0, 0)] * 4, (.05, .05, .05))
    emit(f'P_Stall{k}', CRT, 'M_VCMatte', world=True); emit(f'P_Stall{k}_Fruit', PRO, 'M_Produce', 1.2, world=True); emit(f'P_Stall{k}_Leaf', LEAF, 'M_ProduceLeaf', 1.2, world=True)
def stall(x, y, a, k, s=1.): [put(f'P_Stall{k}{e}', x, y, .012, a, s) for e in ('', '_Fruit', '_Leaf')]
order = 0
for S, a, b, u in STALLS:
    if u is None or a < 1.2 or b > S.l - 1.2 or u > .9: continue
    q = S.p((a + b) / 2, 0, -.15)[:2]; ang = math.degrees(math.atan2(S.n[1], S.n[0])) - 90; stall(q[0], q[1], ang, order % 3); order += 1
# ------------------------------------------------ kiosks under old green tiles and the round fish hall
cen = np.array(COURT.centroid.coords[0]); KIOSK = []
def hip(c, hw, hl, z0, z1, over=.9):      # tiled hip roof on a rectangle
    o = np.array([(-hw - over, -hl - over), (hw + over, -hl - over), (hw + over, hl + over), (-hw - over, hl + over)]) + c; rg = [np.array([-max(hw - hl, .2), 0]) + c, np.array([max(hw - hl, .2), 0]) + c]
    for a, b, p, q in ((o[0], o[1], rg[1], rg[0]), (o[1], o[2], rg[1], rg[1]), (o[2], o[3], rg[0], rg[1]), (o[3], o[0], rg[0], rg[0])):
        f = [(*a, z0), (*b, z0), (*p, z1), (*q, z1)]; f = f[:3] if np.allclose(p, q) else f; TILE.poly(f, [(0, 0)] * len(f), (1, 0, .15)); SH.poly([(v[0], v[1], v[2] - .10) for v in f][::-1], [(0, 0)] * len(f), (.16, .12, .08)); S = Side(a, b); S.box(SH, 0, S.l, z0 - .14, z0 - .02, -.05, .02, (.20, .15, .10)); n = int(S.l / .2); L_ = np.hypot(*(b - a))
        for i in range(n):
            t = (i + .5) / n; e = a + (b - a) * t; pr = (e - (p + q) / 2); d1 = S.n * -1; s = min(t, 1 - t) * L_ / (hl + over); s = min(1., s if not np.allclose(p, q) else min(t, 1 - t) * 2); r0 = np.array([*e, z0 + .02]); r1 = np.array([*(e + d1 * (hl + over if not np.allclose(p, q) else hw - max(hw - hl, .2) + over) * s), z0 + (z1 - z0) * s + .02]); c_ = float(g.uniform(.1, 1)); A_ = np.linspace(0, math.pi, 5); tx = np.array([*S.t, 0])
            if s > .04: [TILE.poly([r0 + tx * .085 * math.cos(u) + (0, 0, .075 * math.sin(u)), r0 + tx * .085 * math.cos(v) + (0, 0, .075 * math.sin(v)), r1 + tx * .075 * math.cos(v) + (0, 0, .06 * math.sin(v)), r1 + tx * .075 * math.cos(u) + (0, 0, .06 * math.sin(u))], [(0, 0)] * 4, (1, 0, c_)) for u, v in zip(A_, A_[1:])]
def kiosk(c, hw, hl, vary):
    c = np.asarray(c, float); q = np.array([(-hw, -hl), (hw, -hl), (hw, hl), (-hw, hl)]) + c; KIOSK.append(Polygon(q))
    for a, b in zip(q, np.roll(q, -1, 0)):
        S = Side(a, b); S.box(DADO, 0, S.l, 0, .95, -.1, .0, (1, 0, .9)); S.box(SH, -.05, S.l + .05, .95, 1.0, -.6, .12, (.50, .48, .44)); [S.box(W, x - .14, x + .14, 0, 2.9, -.28, .0, (1, 0, .85)) for x in np.linspace(.14, S.l - .14, max(2, round(S.l / 2.6) + 1))]; S.box(W, 0, S.l, 2.55, 2.95, -.25, .0, (1, 0, .9))
    S = Side(q[0], q[1]); box(SH, c, hw * 1.2, hl * .7, 0, 2.6, col=(.35, .32, .27)); hip(c, hw, hl, 2.85, 4.2)
    for a, b in ((q[0], q[1]), (q[2], q[3])): S = Side(a, b); p = S.p(S.l / 2, 0, -1.55)[:2]; stall(p[0], p[1], math.degrees(math.atan2(S.n[1], S.n[0])) - 90, vary, .92)
for x, k in ((-33, 0), (-19, 1), (19.5, 2), (33.5, 0)): kiosk((x, cen[1]), 4.0, 2.4, k)
FR = 6.4; H_ = np.linspace(0, 2 * math.pi, 13)[:-1] + math.pi / 12; pts_ = cen + FR * np.stack([np.cos(H_), np.sin(H_)], 1); cen = np.array([0.4, cen[1]]); pts_ = cen + FR * np.stack([np.cos(H_), np.sin(H_)], 1); KIOSK.append(Polygon(pts_))
for a, b in zip(pts_, np.roll(pts_, -1, 0)):      # the fish hall: twelve sides, open arches, ice counters
    S = Side(a, b); L_ = horseshoe(S.l / 2, 1.22, 1.27, 2.75, 20, .14, 18); pane(S, W, sbox(0, 1.1, S.l, 5.0).difference(Polygon(L_)), 0); [S.quad(DADO, *q, 0, 1.1, .012) for q in ((0, S.l / 2 - 1.22), (S.l / 2 + 1.22, S.l))]; reveal(S, W, L_, 0, -.35); S.box(W, 0, S.l, 4.55, 4.65, 0, .1); tilerow(S, 0, S.l, 4.9, 0, .7, .4, .18)
    S.quad(W, 0, S.l, 5.2, 5.6, -.02); m_ = (a + b) / 2; T = Side(S.p(.7, 0, -1.6)[:2], S.p(S.l - .7, 0, -1.6)[:2]); T.box(SH, 0, T.l, 0, .85, -.7, 0, (.24, .27, .28)); q = [T.p(0, .86, 0), T.p(T.l, .86, 0), T.p(T.l, 1.05, -.8), T.p(0, 1.05, -.8)]; SH.poly(q, [(0, 0)] * 4, (.46, .50, .52))
    for i in range(16): x, t = g.uniform(.2, T.l - .2), g.uniform(.1, .9); o = np.array(T.p(x, .90 + .19 * t, -.8 * t)); e = np.array([*(T.t * math.cos(z_ := g.normal(1.2, .4)) - T.n * math.sin(z_)), .1]); e /= np.linalg.norm(e); x_ = np.cross(e, (0, 0, 1.)); x_ /= np.linalg.norm(x_); blob(SH, o, g.uniform(.026, .042), [(.36, .40, .44), (.45, .16, .12), (.24, .28, .33)][g.integers(3)], 3.6, (x_, np.cross(e, x_), e))
ap = np.array([*cen, 7.6]); n = 12
for a, b in zip(pts_, np.roll(pts_, -1, 0)):
    a, b = cen + (a - cen) * .985, cen + (b - cen) * .985; TILE.poly([(*a, 5.55), (*b, 5.55), tuple(ap)], [(0, 0)] * 3, (1, 0, .15)); SH.poly([(*b, 5.3), (*a, 5.3), tuple(ap - (0, 0, .3))], [(0, 0)] * 3, (.40, .34, .26)); S = Side(a, b)
    for i in range(16): t = (i + .5) / 16; e = a + (b - a) * t; s = 1 - 2 * abs(t - .5); s = min(1, s * 1.0 + .02); r0, r1 = np.array([*e, 5.57]), np.array([*(e + (cen - (a + b) / 2) * s * .97), 5.57 + (7.6 - 5.55) * s * .97]); c_ = float(g.uniform(.1, 1)); A_ = np.linspace(0, math.pi, 5); tx = np.array([*S.t, 0]); [TILE.poly([r0 + tx * .08 * math.cos(u) + (0, 0, .07 * math.sin(u)), r0 + tx * .08 * math.cos(v) + (0, 0, .07 * math.sin(v)), r1 + tx * .07 * math.cos(v) + (0, 0, .06 * math.sin(v)), r1 + tx * .07 * math.cos(u) + (0, 0, .06 * math.sin(u))], [(0, 0)] * 4, (1, 0, c_)) for u, v in zip(A_, A_[1:])]
lathe(MET, cen, [(.05, 7.5), (.10, 7.75), (.16, 7.95), (.10, 8.12), (.04, 8.2), (.09, 8.35), (.03, 8.5), (0, 8.8)], 14); PRO, LEAF, CRT = Buf(), Buf(), Buf()
[lantern(S, a, 3.3, .03, .7) for S in IN_[:4] for a in np.arange(9.2, S.l - 6, 13.8)]
YARD = Buf(); slab(YARD, COURT, .0)

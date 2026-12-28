# Facades with real openings for every building of a place. Executed by casa_layout.py (uses its Buf, emit, offset, KERB).
FB = {k: Buf() for k in ('Wall', 'Glass', 'Frame', 'Shutter', 'Rail', 'Roof', 'Shop', 'Dark')}
FM = dict(Wall='M_Plaster_Casa', Glass='M_WindowGlass', Frame='M_FrameWhite', Shutter='M_ShutterPaint', Rail='M_Iron', Roof='M_Plaster_Casa', Shop='M_ShopFront', Dark='M_DarkInside')
class Side:      # a wall plane: s along the wall, z up, d outwards
    def __init__(s, a, b): s.a = np.asarray(a, float); s.l = float(np.hypot(*(b - a))); s.t = (b - a) / s.l; s.n = np.array([s.t[1], -s.t[0]])
    def p(s, x, z, d=0.): q = s.a + s.t * x + s.n * d; return (q[0], q[1], z)
    def quad(s, B, x0, x1, z0, z1, d=0., c=(1, 0, .5), k=1.): B.poly([s.p(x0, z0, d), s.p(x1, z0, d), s.p(x1, z1, d), s.p(x0, z1, d)], [(x0 * k, z0 * k), (x1 * k, z0 * k), (x1 * k, z1 * k), (x0 * k, z1 * k)], c)
    def box(s, B, x0, x1, z0, z1, d0, d1, c=(1, 0, .5)):
        s.quad(B, x0, x1, z0, z1, d1, c); P_ = s.p
        for q in ([P_(x0, z1, d1), P_(x1, z1, d1), P_(x1, z1, d0), P_(x0, z1, d0)], [P_(x0, z0, d0), P_(x1, z0, d0), P_(x1, z0, d1), P_(x0, z0, d1)], [P_(x0, z0, d0), P_(x0, z0, d1), P_(x0, z1, d1), P_(x0, z1, d0)], [P_(x1, z0, d1), P_(x1, z0, d0), P_(x1, z1, d0), P_(x1, z1, d1)]):
            e, f = np.subtract(q[1], q[0]), np.subtract(q[3], q[0]); a, b = float(np.linalg.norm(e)), float(np.linalg.norm(f)); B.poly(q, [(x0, z0), (x0 + a, z0), (x0 + a, z0 + b), (x0, z0 + b)], c)
    def hole(s, B, x0, x1, z0, z1, ox0, ox1, oz0, oz1, dep, c):      # wall cell with an opening and its reveals
        if ox0 > x0: s.quad(B, x0, ox0, z0, z1, 0, c)
        if ox1 < x1: s.quad(B, ox1, x1, z0, z1, 0, c)
        if oz0 > z0: s.quad(B, ox0, ox1, z0, oz0, 0, c)
        if oz1 < z1: s.quad(B, ox0, ox1, oz1, z1, 0, c)
        P_ = s.p; u = [(0, 0), (dep, 0), (dep, 1.5), (0, 1.5)]
        for q in ([P_(ox0, oz0), P_(ox0, oz0, -dep), P_(ox0, oz1, -dep), P_(ox0, oz1)], [P_(ox1, oz0, -dep), P_(ox1, oz0), P_(ox1, oz1), P_(ox1, oz1, -dep)], [P_(ox0, oz0), P_(ox1, oz0), P_(ox1, oz0, -dep), P_(ox0, oz0, -dep)], [P_(ox0, oz1, -dep), P_(ox1, oz1, -dep), P_(ox1, oz1), P_(ox0, oz1)]): B.poly(q, u, c)
def window(S, x0, x1, z0, z1, d, r, shut=.35, panes=2):
    S.quad(FB['Glass'], x0, x1, z0, z1, -d, (1, 0, r.random())); F = FB['Frame']; e = .05; c = (1, 0, r.uniform(.3, .8))
    for a, b, g, h in ((x0, x1, z0, z0 + e), (x0, x1, z1 - e, z1), (x0, x0 + e, z0, z1), (x1 - e, x1, z0, z1)) + tuple((x0 + (x1 - x0) * k / panes - e / 2, x0 + (x1 - x0) * k / panes + e / 2, z0, z1) for k in range(1, panes)): S.box(F, a, b, g, h, -d, -d + .05, c)
    if r.random() < shut: h = (z1 - z0) * r.choice((.25, .45, .7, 1.)); S.box(FB['Shutter'], x0 + .02, x1 - .02, z1 - h, z1, -d + .03, -d + .08, (1, 0, c[2]))      # roller shutter part way down
def shop(S, x0, x1, z0, z1, r, tone):
    S.hole(FB['Wall'], x0, x1, z0, z1, x0 + .25, x1 - .25, z0, z1 - .95, .35, (1, 0, tone)); a, b, t = x0 + .25, x1 - .25, z1 - .95
    if r.random() < .4: S.quad(FB['Shutter'], a, b, z0, t, -.3, (1, 0, r.random()))
    else: S.quad(FB['Glass'], a, b, z0 + .45, t, -.3, (1, 0, r.random())); S.box(FB['Frame'], a, b, z0, z0 + .45, -.35, -.28, (1, 0, .3)); [S.box(FB['Frame'], q - .03, q + .03, z0 + .45, t, -.32, -.26, (1, 0, .3)) for q in np.linspace(a, b, max(2, int((b - a) / 1.4) + 1))]
    if r.random() < .75: S.box(FB['Shop'], x0 + .12, x1 - .12, z1 - .88, z1 - .25, 0, .14, (r.random(), r.random(), r.random()))
    if r.random() < .45:      # awning
        w = r.uniform(.9, 1.5); q = [S.p(a, t - .55, w), S.p(b, t - .55, w), S.p(b, t + .05, .02), S.p(a, t + .05, .02)]; c = (r.random(), r.random(), r.random()); FB['Shop'].poly(q, [(0, 0), (b - a, 0), (b - a, w), (0, w)], c); FB['Shop'].poly(q[::-1], [(0, 0), (b - a, 0), (b - a, w), (0, w)], c); S.quad(FB['Shop'], a, b, t - .78, t - .55, w, c)
def life(S, x0, x1, g0, g1, deep, r):      # what people add to a balcony: air conditioners, screens, awnings, washing
    k = r.random()
    if k < .16: x = r.uniform(x0 + .2, x1 - 1.1); S.box(FB['Frame'], x, x + .8, g0 + 1.02, g0 + 1.58, -.2, .1, (1, 0, .8)); S.quad(FB['Dark'], x + .1, x + .52, g0 + 1.08, g0 + 1.52, .105)
    elif k < .24 and deep: S.box(FB['Wall'], x0, x0 + .1, g0 + .9, g1 - .12, 0, .5, (1, 0, .8))
    elif k < .31 and deep: q = [S.p(x0 + .2, g1 - 1.1, .75), S.p(x1 - .2, g1 - 1.1, .75), S.p(x1 - .2, g1 - .4, .02), S.p(x0 + .2, g1 - .4, .02)]; c = (r.random() * .54, r.random() * .7, .5); u = [(0, 0), (3, 0), (3, 1), (0, 1)]; FB['Shop'].poly(q, u, c); FB['Shop'].poly(q[::-1], u, c)
    elif k < .38 and deep:
        for j in range(r.randint(2, 4)): x = x0 + .3 + j * .55; S.box(FB['Shop'], x, x + .42, g0 + .35, g0 + .95, .57, .59, (r.random(), r.random(), r.random()))
def roofjunk(p, z, r, n):      # aerials and dishes
    m = p.mean(0)
    for _ in range(n):
        q = p[r.randrange(len(p))] * (t := r.uniform(.4, .85)) + m * (1 - t); h = r.uniform(1.6, 4.2); e = np.array([.025, 0]); f = np.array([0, .025]); B = FB['Rail']; B.wall(np.array([q - e - f, q + e - f, q + e + f, q - e + f]), z, z + h)
        for k in range(4): w = .5 - .08 * k; zz = z + h - .1 - k * .17; B.wall(np.array([q - e * w * 40 - f * .5, q + e * w * 40 - f * .5, q + e * w * 40 + f * .5, q - e * w * 40 + f * .5]), zz, zz + .025)
        if r.random() < .6:
            c = q + np.array([r.uniform(-1, 1), r.uniform(-1, 1)]); a = r.uniform(2.6, 3.6); ax = np.array([math.cos(a) * .8, math.sin(a) * .8, .6]); u = np.array([-math.sin(a), math.cos(a), 0]); v = np.cross(ax, u); o = np.array([*c, z + 1.0]); ring = [o + .45 * (math.cos(h_) * u + math.sin(h_) * v) for h_ in np.linspace(0, 6.283, 13)]; bk = o - ax * .12
            for g, h_ in zip(ring, ring[1:]): FB['Frame'].poly([bk, g, h_], [(0, 0), (1, 0), (0, 1)], (1, 0, .6)); FB['Frame'].poly([bk, h_, g], [(0, 0), (1, 0), (0, 1)], (1, 0, .6))
            B.wall(np.array([c - e - f, c + e - f, c + e + f, c - e + f]), z, z + 1.0)
def building(p, seed, floors, kind, ground=4.2, fh=3.2, tone=None, setback=0, sign=None):
    r = random.Random(seed); tone = r.random() if tone is None else tone; W = FB['Wall']; c = (1, 0, tone); z0, z1 = KERB, KERB + ground; TOP = z1 + (floors - 1) * fh; bay0 = dict(medina=3.6, deco=3.1, hr=3.3).get(kind, 3.2); bal = r.random(); par = r.uniform(.7, 1.1); rail = r.random() < .5
    for a, b in zip(p, np.roll(p, -1, 0)):
        S = Side(a, b)
        if S.l < 1.6: S.quad(W, 0, S.l, 0, TOP + par, 0, c); continue
        n = max(1, round(S.l / bay0)); w = S.l / n; S.quad(W, 0, S.l, 0, z0, 0, c)
        for k in range(n):
            x0, x1 = k * w, (k + 1) * w
            if kind == 'medina':
                if k == n // 2: S.hole(W, x0, x1, z0, z1, x0 + w / 2 - .5, x0 + w / 2 + .5, z0, z0 + 2.2, .2, c); S.quad(FB['Shutter'], x0 + w / 2 - .5, x0 + w / 2 + .5, z0, z0 + 2.2, -.18, (1, 0, r.random()))
                else: S.quad(W, x0, x1, z0, z1, 0, c)
            else: shop(S, x0, x1, z0, z1, r, tone)
        for f in range(1, floors):
            g0, g1 = z1 + (f - 1) * fh, z1 + f * fh
            if kind == 'hr':      # streamlined bands: deep strips of window behind solid white balcony fronts
                S.box(W, 0, S.l, g0 - .12, g0 + .92, 0, .55 if f < floors - 2 else .05, c); S.quad(W, 0, S.l, g0 + .92, g0 + 1.02, 0, c)
                for k in range(n):
                    x0, x1 = k * w, (k + 1) * w; m = r.uniform(.28, .5); S.hole(W, x0, x1, g0 + 1.0, g1, x0 + m, x1 - .3, g0 + 1.0, g1 - .42, .5, c); window(S, x0 + m, x1 - .3, g0 + 1.0, g1 - .42, .48, r, .3, 3); life(S, x0, x1, g0, g1, f < floors - 2, r)
                continue
            for k in range(n):
                x0, x1 = k * w, (k + 1) * w; door = kind != 'medina' and ((k + (f if bal < .3 else 0)) % (2 if bal < .7 else 3) == 0) and S.l > 5
                if kind == 'medina' and r.random() < .45: S.quad(W, x0, x1, g0, g1, 0, c); continue
                ww = r.choice((.8, 1.0)) if kind == 'medina' else (1.5 if door else 1.35); m = (x0 + x1) / 2; o0, o1 = g0 + (.12 if door else .95), g0 + 2.45; S.hole(W, x0, x1, g0, g1, m - ww / 2, m + ww / 2, o0, o1, .22, c); window(S, m - ww / 2, m + ww / 2, o0, o1, .2, r, .45)
                if door:
                    y0, y1 = max(x0 + .15, m - 1.25), min(x1 - .15, m + 1.25); S.box(W, y0, y1, g0 - .1, g0 + .06, 0, .95, c)
                    if rail:
                        for q in (0., .5, 1.): S.box(FB['Rail'], y0, y1, g0 + .1 + q * .85, g0 + .14 + q * .85, .88, .92)
                        for q in np.arange(y0, y1, .14): S.box(FB['Rail'], q, q + .018, g0 + .1, g0 + .97, .89, .91)
                    else: S.box(W, y0, y1, g0 + .06, g0 + .95, .85, .95, c); S.box(W, y0, y0 + .1, g0 + .06, g0 + .95, 0, .9, c); S.box(W, y1 - .1, y1, g0 + .06, g0 + .95, 0, .9, c)
                elif kind != 'medina': S.box(W, m - ww / 2 - .08, m + ww / 2 + .08, o0 - .1, o0, -.02, .1, c)
            if kind == 'deco' and f % 2 == 0: S.box(W, 0, S.l, g0 - .1, g0 + .02, 0, .08, c)
        S.quad(W, 0, S.l, TOP, TOP + par, 0, c)
        if kind != 'medina': S.box(W, -.12, S.l + .12, TOP - .12, TOP + .1, 0, .3, c)
    pi = offset(p, .22); FB['Roof'].flat([pi], TOP, (1, 0, tone * .6))
    for a, b, ai, bi in zip(p, np.roll(p, -1, 0), pi, np.roll(pi, -1, 0)): W.poly([(*a, TOP + par), (*b, TOP + par), (*bi, TOP + par), (*ai, TOP + par)], [a, b, bi, ai], c); W.poly([(*bi, TOP), (*ai, TOP), (*ai, TOP + par), (*bi, TOP + par)], [(0, 0), (3, 0), (3, 1), (0, 1)], c)
    m = p.mean(0); e = p[1] - p[0]; e = e / max(np.hypot(*e), .1); nn = np.array([-e[1], e[0]])      # roof clutter: stair head, tanks, dishes
    for k in range(1 + int(abs(area(p)) / 130)):
        q = p[r.randrange(len(p))] * (t := r.uniform(.25, .7)) + m * (1 - t); s, h = r.uniform(.6, 1.7), r.uniform(1.2, 2.7); B2 = np.array([q - e * s - nn * s, q + e * s - nn * s, q + e * s + nn * s, q - e * s + nn * s]); W.wall(B2, TOP, TOP + h, c); W.flat([B2], TOP + h, c)
    roofjunk(p, TOP, r, 1 + int(abs(area(p)) / 90))
    if setback:
        q = m + (p - m) * .86; building_top(q, TOP, setback, fh, r, c)
def building_top(p, z, n, fh, r, c):
    for a, b in zip(p, np.roll(p, -1, 0)):
        S = Side(a, b); k = max(1, round(S.l / 3.3)); w = S.l / k
        for f in range(n):
            g = z + f * fh; S.box(FB['Wall'], 0, S.l, g + fh - .25, g + fh, 0, .35, c)
            for i in range(k): S.hole(FB['Wall'], i * w, (i + 1) * w, g, g + fh - .25, i * w + .4, (i + 1) * w - .4, g + .9, g + 2.4, .3, c); window(S, i * w + .4, (i + 1) * w - .4, g + .9, g + 2.4, .28, r, .3, 3)
    FB['Roof'].flat([p], z + n * fh, c); FB['Wall'].wall(p, z + n * fh, z + n * fh + .8, c)
def facades_done():
    for k, b in FB.items(): emit('F_' + k, b, FM[k])

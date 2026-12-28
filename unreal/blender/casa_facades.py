# Facades with real openings for every building of a place. Executed by casa_layout.py (uses its Buf, emit, offset, KERB).
FB = {k: Buf() for k in ('Wall', 'Glass', 'Frame', 'Shutter', 'Rail', 'Roof', 'Shop', 'Dark')}
FM = dict(Wall='M_Facade', Glass='M_WindowGlass', Frame='M_FrameWhite', Shutter='M_ShutterPaint', Rail='M_Iron', Roof='M_Facade', Shop='M_ShopFront', Dark='M_DarkInside')
def window(S, x0, x1, z0, z1, d, r, shut=.35, panes=2):
    S.quad(FB['Glass'], x0, x1, z0, z1, -d, (1, 0, r.random())); F = FB['Frame']; e = .038; c = (1, 0, r.choice((r.uniform(0, .25), r.uniform(.4, .9))))
    for a, b, g, h in ((x0, x1, z0, z0 + e), (x0, x1, z1 - e, z1), (x0, x0 + e, z0, z1), (x1 - e, x1, z0, z1)) + tuple((x0 + (x1 - x0) * k / panes - e / 2, x0 + (x1 - x0) * k / panes + e / 2, z0, z1) for k in range(1, panes)): S.box(F, a, b, g, h, -d, -d + .05, c)
    if r.random() < shut: h = (z1 - z0) * r.choice((.25, .45, .7, 1.)); S.box(FB['Shutter'], x0 + .02, x1 - .02, z1 - h, z1, -d + .03, -d + .08, (1, 0, c[2]))      # roller shutter part way down
ZONES = [('strip', 3), ('iron', 1), ('plain', 1), ('strip', 2), ('iron', 1), ('plain', 2)]
def zones(n, off):      # which kind of opening each column of a big block has: the same on every floor
    out, k = [], off
    while len(out) < n: z, m = ZONES[k % len(ZONES)]; m = min(m, n - len(out)); out += [(z, i, m) for i in range(m)]; k += 1
    return out
def rail_(S, y0, y1, g, d):      # iron railing round a small balcony
    for q in (0., .87): S.box(FB['Rail'], y0, y1, g + .06 + q, g + .10 + q, d - .04, d); [S.box(FB['Rail'], x, x + .03, g + .06 + q, g + .10 + q, 0, d) for x in (y0, y1 - .03)]
    for q in np.arange(y0, y1, .12): S.box(FB['Rail'], q, q + .014, g + .08, g + .95, d - .03, d - .012)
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
    r = random.Random(seed); tone = r.random() if tone is None else tone; W = FB['Wall']; c = (1, 0, tone); z0, z1 = KERB, KERB + ground; TOP = z1 + (floors - 1) * fh; bay0 = dict(medina=3.6, deco=3.1, hr=3.0, grid=2.3).get(kind, 3.2); bal = r.random(); par = r.uniform(.7, 1.1); rail = r.random() < .5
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
            if kind == 'grid':      # older office block: long window bands between piers
                S.quad(W, 0, S.l, g0, g0 + .95, 0, c); S.quad(W, 0, S.l, g0 + 2.35, g1, 0, c); S.box(W, 0, S.l, g0 + 2.35, g0 + 2.47, 0, .22, c); S.box(W, 0, S.l, g0 + .85, g0 + .95, 0, .10, c)
                for k in range(n):
                    x0, x1 = k * w, (k + 1) * w; pier = .42 if k % 4 == 0 else .10; S.hole(W, x0, x1, g0 + .95, g0 + 2.35, x0 + pier, x1 - .06, g0 + .95, g0 + 2.35, .32, c); window(S, x0 + pier, x1 - .06, g0 + .95, g0 + 2.35, .3, r, .5, 3)
                    if k % 4 == 0: S.box(W, x0, x0 + .36, g0, g1, 0, .16, c)
                    if r.random() < .12: x = x0 + pier + .2; S.box(FB['Frame'], x, x + .8, g0 + .3, g0 + .84, 0, .32, (1, 0, .8)); S.quad(FB['Dark'], x + .1, x + .52, g0 + .36, g0 + .78, .325)
                continue
            if kind == 'hr':      # streamlined block of the 1950s: runs of deep balconies with solid white fronts, small iron balconies and plain windows in between
                ZN_ = zones(n, seed); last = f >= floors - 2
                if last: S.box(W, -.1, S.l + .1, g0 - .16, g0 + .10, 0, .75 if f == floors - 2 else .3, c)
                for k in range(n):
                    x0, x1 = k * w, (k + 1) * w; zn, i, m_ = ZN_[k]; mm = (x0 + x1) / 2
                    if zn == 'strip':
                        S.hole(W, x0, x1, g0, g1, x0 + .16, x1 - .16, g0 + .05, g1 - .46, .42, c); window(S, x0 + .16, x1 - .16, g0 + .05, g1 - .46, .40, r, .55, 4 if r.random() < .5 else 2); d = .85 if not last else .5
                        if i == 0:
                            xe = x0 + m_ * w; S.box(W, x0 + .06, xe - .06, g0 - .14, g0 + .02, 0, d, c); S.box(W, x0 + .06, xe - .06, g0 + .02, g0 + .92, d - .12, d, c); S.box(W, x0 + .06, x0 + .18, g0 + .02, g0 + .92, 0, d - .12, c); S.box(W, xe - .18, xe - .06, g0 + .02, g0 + .92, 0, d - .12, c); S.box(FB['Rail'], x0 + .1, xe - .1, g0 + 1.02, g0 + 1.05, d - .08, d - .05); [S.box(FB['Rail'], q, q + .02, g0 + .92, g0 + 1.03, d - .08, d - .05) for q in np.arange(x0 + .1, xe - .1, 1.1)]
                        k_ = r.random()
                        if k_ < .10: S.box(W, x0 + .06, x0 + .14, g0 + .92, g1 - .16, 0, d - .1, c)
                        elif k_ < .20: S.quad(FB['Glass'], x0 + .1, x1 - .1, g0 + .95, g1 - .2, d - .06, (1, 0, r.random())); [S.box(FB['Frame'], q, q + .04, g0 + .92, g1 - .16, d - .08, d - .03, (1, 0, .5)) for q in np.linspace(x0 + .1, x1 - .14, 4)]      # closed-in balcony
                        elif k_ < .27: q = [S.p(x0 + .2, g1 - 1.0, d + .25), S.p(x1 - .2, g1 - 1.0, d + .25), S.p(x1 - .2, g1 - .3, .05), S.p(x0 + .2, g1 - .3, .05)]; cc = (r.random() * .54, r.random() * .7, .5); u = [(0, 0), (3, 0), (3, 1), (0, 1)]; FB['Shop'].poly(q, u, cc); FB['Shop'].poly(q[::-1], u, cc)
                        elif k_ < .36: x = r.uniform(x0 + .3, x1 - 1.2); S.box(FB['Frame'], x, x + .8, g0 + 1.05, g0 + 1.6, d - .3, d - .02, (1, 0, .8)); S.quad(FB['Dark'], x + .1, x + .52, g0 + 1.1, g0 + 1.54, d - .015)
                        elif k_ < .44: [S.box(FB['Shop'], x0 + .3 + j * .5, x0 + .68 + j * .5, g0 + .5, g0 + 1.02, d + .005, d + .02, (r.random(), r.random(), r.random())) for j in range(r.randint(2, 4))]
                    elif zn == 'iron':
                        S.hole(W, x0, x1, g0, g1, mm - .72, mm + .72, g0 + .05, g1 - .55, .3, c); window(S, mm - .72, mm + .72, g0 + .05, g1 - .55, .28, r, .5, 2)
                        if not last: S.box(W, mm - 1.0, mm + 1.0, g0 - .12, g0 + .04, 0, .7, c); rail_(S, mm - .98, mm + .98, g0, .68)
                    else:
                        S.hole(W, x0, x1, g0, g1, mm - .82, mm + .82, g0 + .95, g1 - .55, .26, c); window(S, mm - .82, mm + .82, g0 + .95, g1 - .55, .24, r, .5, 2); S.box(W, mm - .92, mm + .92, g0 + .85, g0 + .95, 0, .12, c)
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

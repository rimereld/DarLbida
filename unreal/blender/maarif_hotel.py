# The hotel with the orange blades on the corner of Boulevard Al Massira and Rue Normandie; run by maarif.py. Outline from OpenStreetMap, front studied on photos of the real one; the name and the screen are invented.
HB_ = ccw(way[417872284]); hp_ = Polygon(HB_).buffer(0); hp_ = hp_.difference(Polygon([(-620, 1), (-620, 25), (-604, 25), (-604, 16.6), (-613.9, 3.5)])).simplify(.5); hr_ = ccw(hp_.exterior.coords); HTOP, G0, HF = 23.2, 5.4, 3.5; OR = Buf(); SCR = Buf(); HC = np.array((-600., -10.))
def front(S):      # which sides look at the two streets
    m = np.array(S.p(S.l / 2, 0)[:2]); return m[0] < -598 and S.n[0] < -.5 or m[1] > 3 and S.n[1] > .5 or m[1] < -44
def depth(u, z): t = (HTOP + .9 - z) / (HTOP - G0); k = .50 * math.cos(2 * math.pi * t * 1.42 + .55 * math.sin(u * .085)) + .58 * math.cos(u * 2 * math.pi / 41 + .6) + .22 + .30 * max(0, 1 - t * 5); return max(0., min(1.35, 1.15 * k))
U0_ = 0.
for a, b in zip(hr_, np.roll(hr_, -1, 0)):
    S = Side(a, b); c = cs(.5, .7)
    if S.l < .6: S.quad(TS, 0, S.l, 0, HTOP, 0, c); continue
    if not front(S):      # back of the house: plain rendered wall with windows
        S.quad(TS, 0, S.l, 0, G0, 0, c); n = max(1, round(S.l / 3.2)); w = S.l / n
        for f in range(5):
            z = G0 + f * HF
            for i in range(n): S.hole(TS, i * w, (i + 1) * w, z, z + HF, i * w + w * .25, (i + 1) * w - w * .25, z + .9, z + 2.5, .25, c); S.quad(TG, i * w + w * .25, (i + 1) * w - w * .25, z + .9, z + 2.5, -.23, (1, 0, float(g.uniform(0, 1))))
        S.quad(TS, 0, S.l, G0 + 5 * HF, HTOP + .6, 0, c); continue
    corner_ = S.n[0] < -.35 and S.n[1] > .35; n = max(1, round(S.l / 1.28)); w = S.l / n
    # ground floor: dark stone piers, shop windows, shutters; the hotel door on the boulevard
    S.box(TD, 0, S.l, G0 - .75, G0, -.3, .12, (.035, .035, .038)); nb_ = max(1, round(S.l / 5.)); wb = S.l / nb_
    for i in range(nb_):
        u, v = i * wb, (i + 1) * wb; S.box(TD, u, u + .35, .14, G0 - .75, -.5, .05, (.05, .048, .047)); S.box(TD, v - .35, v, .14, G0 - .75, -.5, .05, (.05, .048, .047)); k = (i * 7 + int(S.l)) % 5
        if corner_: S.box(TD, u + .35, v - .35, .14, G0 - .75, -.5, -.3, (.30, .30, .29)); [S.box(TD, u + .35, v - .35, z, z + .02, -.31, -.285, (.16, .16, .155)) for z in np.arange(.3, G0 - .8, .11)]; continue
        if k == 2: [S.box(TD, u + .35, v - .35, z, z + .10, -.36, -.335 + .02, (.33, .325, .31)) for z in np.arange(.14, G0 - .8, .115)]; continue
        vitrine(S, u + .35, v - .35, .5, 3.68, .35, 'decor' if 2 * i == nb_ - nb_ % 2 and S.n[1] > .5 else ('cakes', 'clothes', 'shoes', 'shoes', 'cakes')[k]); S.box(TD, u + .35, v - .35, .14, .5, -.5, -.3, (.04, .04, .04)); S.box(TB, u + .35, v - .35, 3.7, G0 - .75, -.45, -.12, [(.03, .03, .035), (.40, .03, .02), (.03, .10, .16), (.05, .05, .05), (.42, .24, .03)][k]); t = ('HOTEL SAFAR' if 2 * i == nb_ - nb_ % 2 and S.n[1] > .5 else ('QAHWA SAFAR', 'BOUTIQUE ZINA', 'PARFUMERIE RIHA', 'SEBBAT W SAFI', 'PÂTISSERIE SAFAR')[k]); write(GW, S, t, (u + v) / 2, 4.18, .42, -.12, (.78, .76, .72), 1, wb * .7)
        for x in (u + .38, (u + v) / 2, v - .38): S.box(TD, x - .03, x + .03, .14, 3.7, -.37, -.29, (.06, .06, .065))
    # glass skin: tall clear panes over low smoky ones, black joints, some windows tilted open
    for f in range(5):
        z = G0 + f * HF
        for i in range(n):
            e = float(g.uniform(-.006, .006)); S.quad(TG, i * w, (i + 1) * w, z + 1.0, z + HF, e, (1, 0, float(g.uniform(.0, .80)))); S.quad(TG, i * w, (i + 1) * w, z, z + 1.0, -e, (1, 0, float(g.uniform(0, .25))))
            if g.random() < .09 and not corner_: q = [S.p(i * w + .08, z + 1.7, .55), S.p((i + 1) * w - .08, z + 1.7, .55), S.p((i + 1) * w - .08, z + 2.9, .05), S.p(i * w + .08, z + 2.9, .05)]; TG.poly(q, [(0, 0), (1, 0), (1, 1), (0, 1)], (1, 0, .1)); TG.poly(q[::-1], [(0, 0), (1, 0), (1, 1), (0, 1)], (1, 0, .1)); S.quad(TD, i * w + .06, (i + 1) * w - .06, z + 1.7, z + 2.9, .012, (.01, .01, .012))
        for z_ in (z, z + 1.0): S.box(TD, 0, S.l, z_ - .02, z_ + .02, -.02, .025, (.05, .05, .055))
    for i in range(n + 1): S.box(TD, max(0, i * w - .018), min(S.l, i * w + .018), G0, HTOP - .3, -.02, .03, (.05, .05, .055))
    S.box(TS, 0, S.l, G0 + 5 * HF, HTOP + .3, -.25, .04, cs(.5, .6))
    if corner_:      # the cut corner: name in letters, big screen, name again on the roof
        write(GW, S, 'HOTEL SAFAR', S.l / 2, 14.2, .95, .05, (.80, .79, .77), 1, S.l * .8); z0, z1 = 15.6, HTOP + 1.6; S.box(TD, .6, S.l - .6, z0 - .2, z1 + .2, .0, .45, (.03, .03, .03)); nx, nz = 120, 92; W_ = S.l - 1.6
        for i in range(nx):
            for j in range(nz):
                u, v = (i + .5) / nx, (j + .5) / nz; q_ = (math.sin(u * 7 + 1.1 * math.sin(v * 5)) + math.cos(v * 6.3 - u * 2)) * .5; c_ = np.array((.02, .06, .34)) * (1 - v) + np.array((.60, .20, .03)) * v ** 2 + np.array((.02, .10, .10)) * max(0, q_)
                if math.hypot((u - .22) * W_ / (z1 - z0), v - .46) < .13: c_ = np.array((.85, .55, .10))
                if v < .26 + .10 * math.sin(u * 9) * math.sin(u * 4 + 1): c_ = np.array((.04, .012, .05))
                SCR.poly([S.p(.8 + W_ * i / nx, z0 + (z1 - z0) * j / nz, .46), S.p(.8 + W_ * (i + 1) / nx, z0 + (z1 - z0) * j / nz, .46), S.p(.8 + W_ * (i + 1) / nx, z0 + (z1 - z0) * (j + 1) / nz, .46), S.p(.8 + W_ * i / nx, z0 + (z1 - z0) * (j + 1) / nz, .46)], [(0, 0)] * 4, tuple(map(float, c_)))
        write(SCR, S, 'MARHBA BIK', S.l / 2, z1 - 1.25, 1.0, .46, (.85, .84, .80), 1, W_ * .8); write(SCR, S, 'F DARLBIDA', S.l / 2, z1 - 2.6, .75, .46, (.85, .84, .80), 1, W_ * .7); write(TD, S, 'HOTEL SAFAR', S.l / 2, HTOP + 3.0, 1.1, -.3, (.10, .025, .02), 1, S.l * .75); [tube(TD, [S.p(S.l * x, HTOP, -.3), S.p(S.l * x, HTOP + 3.0, -.3)], .05, 6, (.1, .1, .1)) for x in (.2, .4, .6, .8)]
        U0_ += S.l; continue
    zs = np.linspace(G0 - .3, HTOP + 1.0, 27)
    for i in range(n):      # the blades: thin upright boards that swell and vanish in waves
        x = (i + .5) * w; D = [depth(U0_ + x, z) for z in zs]; k = tuple(np.array((.66, .215, .022)) * g.uniform(.82, 1.08))
        for (z0, d0), (z1, d1) in zip(zip(zs, D), zip(zs[1:], D[1:])):
            if d0 < .03 and d1 < .03: continue
            a0, a1 = .05, .05
            for o, y in ((1, x + .022), (-1, x - .022)): q = [S.p(y, z0, a0), S.p(y, z1, a1), S.p(y, z1, a1 + d1), S.p(y, z0, a0 + d0)]; OR.poly(q[::-o], [(0, z0), (0, z1), (d1, z1), (d0, z0)][::-o], k)
            OR.poly([S.p(x - .022, z0, a0 + d0), S.p(x + .022, z0, a0 + d0), S.p(x + .022, z1, a1 + d1), S.p(x - .022, z1, a1 + d1)], [(0, z0), (.05, z0), (.05, z1), (0, z1)], tuple(v * 1.12 for v in k))
        if D[-1] > .03: OR.poly([S.p(x - .022, zs[-1], .05), S.p(x - .022, zs[-1], .05 + D[-1]), S.p(x + .022, zs[-1], .05 + D[-1]), S.p(x + .022, zs[-1], .05)][::-1], [(0, 0)] * 4, k)
        for z in (G0 + HF * 1.0, G0 + HF * 3.0, G0 + HF * 5.0): depth(U0_ + x, z) > .3 and S.box(TD, x - .03, x + .03, z - .05, z + .05, .03, depth(U0_ + x, z) * .7, (.03, .03, .03))      # steel brackets
    U0_ += S.l
TS.flat([offset(hr_, .1)], HTOP - .4, cs(.4, .5)); [box(TF, np.array(q), 2.2, 1.6, HTOP - .4, HTOP + 1.1, .1, (1, 0, .5)) for q in ((-570, 0), (-560, -3), (-600, -30), (-604, -38))]
emit('HotelBlades', OR, 'M_VCSatin'); emit('HotelScreen', SCR, 'M_TwinSign')

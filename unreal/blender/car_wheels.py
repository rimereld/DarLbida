# The wheels of the cars (run by cars_inside.py): a tyre with cut grooves and blocks standing on the ground, and a steel wheel or a plastic hub cap with slots, bolts, valve and brake behind it.
STYLE = dict(sedan=dict(cap=7, paint=(.40, .41, .42)), taxi_b=dict(cap=5, paint=(.36, .37, .38)), taxi_a=dict(holes=12, paint=(.33, .33, .32), hub=(.05, .05, .05)), van=dict(holes=10, paint=(.36, .36, .35), hub=(.06, .06, .06)), truck=dict(holes=8, paint=(.34, .33, .30), hub=(.25, .24, .22), nuts=6))
def wheels(n, P, UV, N, MI, body, pane_, mats):
    global WC; ty = np.array([mats[i] == 'M_Tyre' for i in MI]); C = P.mean(1); drop = ty.copy(); S_ = STYLE[n]; TY, RM, RB, BK, CH = Buf(), Buf(), Buf(), Buf(), Buf(); WC = []; rs = np.random.default_rng(len(n) + 3)
    for sx in (1, -1):
        for sy in (1, -1):
            q = P[ty & (C[:, 0] * sx > 0) & (C[:, 1] * sy > 0)].reshape(-1, 3); lo, hi = q.min(0), q.max(0); c, r, h = (lo + hi) / 2, (hi[2] - lo[2]) / 2, (hi[0] - lo[0]) / 2 - .004; WC.append(c); d = np.hypot(C[:, 1] - c[1], C[:, 2] - c[2]); drop |= body & (d < r * 1.01) & (np.abs(C[:, 0]) > abs(c[0]) - h - .04); R = r + .010; Ri = r * .615; Sx = V3(sx, 0, 0)
            at = lambda y, rad, a: V3(c[0] + sx * y, c[1] + rad * math.cos(a), c[2] + rad * math.sin(a))      # y = outwards along the axle
            # tyre: outer side, tread with four grooves and cross cuts at the shoulders, inner side; v follows kit/cars/tyre_*.png
            S = R - Ri; th = h - .022; prof = [(Ri - .004, h - .022, .004, 0), (Ri + .003, h - .010, .03, 0), (Ri + .010, h - .002, .07, 0), (Ri + .016, h + .0015, .095, 0), (Ri + .022, h + .0005, .12, 0), (Ri + S * .42, h + .005, .19, 0), (Ri + S * .62, h + .006, .24, 0), (Ri + S * .80, h + .001, .295, 0), (R - .014, h - .009, .335, 0), (R - .006, h - .016, .358, 0)]
            gr = [-.60, -.20, .20, .60]; ys = [1.]
            for g in gr[::-1]: ys += [g + .050, g + .034, g - .034, g - .050]
            ys += [-1.]; ys = sorted(ys + [.80, .40, 0., -.40, -.80], reverse=True)
            for y in ys: dp = .0065 if any(abs(y - g) < .04 for g in gr) else 0; prof.append((R - .0035 * y * y - dp, y * th, .375 + (1 - y) / 2 * .475, 2 if abs(y) >= .78 else 1))
            prof += [(R - .006, -h + .016, .865, 0), (Ri + S * .8, -h - .001, .90, 0), (Ri + S * .5, -h - .006, .94, 0), (Ri, -h + .012, .995, 0)]; npi = 60; fr = [0, .02, .115, .135, .56]; A = [(k + f, f) for k in range(npi) for f in fr] + [(npi, 0)]; u0 = rs.random(); G = []
            for k, f in A:
                a = 2 * math.pi * k / npi; row = []
                for rad, y, v, kind in prof:
                    if kind == 2 and .01 < f < .12: rad -= .0055
                    p = at(y, rad, a); z0 = c[2] - r
                    if p[2] < z0: sq = (z0 - p[2]); p[2] = z0 + .0004 * (kind == 0); 
                    low = max(0, -math.sin(a)) ** 14; p = p + Sx * np.sign(y) * .007 * low * math.exp(-((v if v < .5 else 1.235 - v) - .24) ** 2 / .006) * (kind == 0); row.append((p, (u0 - sx * k / npi, 1 - v)))
                G.append(row)
            for i in range(len(G) - 1):
                for j in range(len(prof) - 1): q = [G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]]; q = q if sx < 0 else q[::-1]; TY.poly([a[0] for a in q], [a[1] for a in q])
            # a plate given as height over (radius, angle), cut where hole > 0
            def plate(B, r0, r1, Y, hole, col, thick=.006, nr=44, nt=288):
                rr = np.linspace(r0, r1, nr); aa = np.linspace(0, 2 * math.pi, nt + 1); rg, ag = np.meshgrid(rr, aa); pts = np.stack([rg, ag], -1); F_ = hole(rg, ag); tri = []
                for i in range(nt):
                    for j in range(nr - 1): a, b, c_, d_ = (i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1); tri += [(a, b, c_), (a, c_, d_)]
                pos3 = lambda q, back=0.: at(float(Y(q[0], q[1])) - back, q[0], q[1]); w2 = lambda q: (q[0] * math.cos(q[1]), q[0] * math.sin(q[1]))
                def put(T, k): T = T if sx > 0 else T[::-1]; T = T[::-1]; B.poly([pos3(q) for q in T], [w2(q) for q in T], col(*np.mean(T, 0)))
                for t in tri:
                    p_ = [pts[i] for i in t]; f = [float(F_[i]) + 1e-7 for i in t]; k = sum(x > 0 for x in f)
                    if k == 0: put(p_, 0); continue
                    if k == 3: continue
                    l = [i for i in range(3) if (f[i] > 0) == (k == 1)][0]; a, b, c_ = [(l + i) % 3 for i in range(3)]; ab = p_[a] + (p_[b] - p_[a]) * f[a] / (f[a] - f[b]); ac = p_[a] + (p_[c_] - p_[a]) * f[a] / (f[a] - f[c_]); [put(T, 0) for T in ([[ab, p_[b], p_[c_]], [ab, p_[c_], ac]] if k == 1 else [[p_[a], ab, ac]])]; cc = tuple(np.array(col(*ab)) * .55); e = [pos3(ab), pos3(ac), pos3(ac, thick), pos3(ab, thick)]; [B.poly(q_, [w2(ab), w2(ac), w2(ac), w2(ab)], cc) for q_ in (e, e[::-1])]
            def spin(B, prof_, col, k=72):      # round part about the axle: (outwards, radius)
                aa = np.linspace(0, 2 * math.pi, k + 1)
                for (y0, r0), (y1, r1) in zip(prof_, prof_[1:]):
                    for a, b in zip(aa, aa[1:]): q = [at(y0, r0, a), at(y0, r0, b), at(y1, r1, b), at(y1, r1, a)]; q = q if sx < 0 else q[::-1]; B.poly(q, [(r0 * a, y0), (r0 * b, y0), (r1 * b, y1), (r1 * a, y1)], col)
            def nut(a, rad, y, s=.0085, l=.012, col=(.30, .29, .27)):
                o = at(y, rad, a); H = np.arange(7) * math.pi / 3 + a; e1, e2 = V3(0, 1, 0), V3(0, 0, 1); R0 = [o + s * (math.cos(t) * e1 + math.sin(t) * e2) for t in H]; R1 = [p + Sx * l * .8 for p in R0]; R2 = [o + Sx * l + s * .7 * (math.cos(t) * e1 + math.sin(t) * e2) for t in H]
                for a_, b_ in ((R0, R1), (R1, R2)):
                    for i in range(6): q = [a_[i], a_[i + 1], b_[i + 1], b_[i]]; RM.poly(q if sx > 0 else q[::-1], [(0, 0), (.01, 0), (.01, .01), (0, .01)], col)
                RM.poly(R2[:6] if sx > 0 else R2[:6][::-1], [(0, 0)] * 6, col)
            pt = np.array(S_['paint']); dst = lambda rad, a, base: tuple(np.array(base) * (1 - .45 * math.exp(-((rad / Ri - .78) / .16) ** 2) * (.6 + .4 * math.sin(a * 3 + sx + sy * 2)) - .10 * math.sin(a * 11 + 1) * math.sin(rad * 160)) * np.array((1, .965, .91))); st = (.055, .055, .056) if 'cap' in S_ else tuple(pt)
            lip = tuple(pt * .95) if 'cap' not in S_ else st; spin(RM, [(h - .020, Ri + .002), (h - .008, Ri + .005), (h - .0045, Ri + .001), (h - .005, Ri - .004), (h - .012, Ri - .007), (h - .030, Ri - .010), (h - .050, Ri - .022), (-h * .2, Ri - .026), (-h + .02, Ri - .008)], lip)
            yd = lambda rad, a: h - .050 + .024 * np.exp(-((rad / Ri - .60) / .16) ** 2) - .020 * np.clip((rad / Ri - .78) / .2, 0, 1) ** 2 + .004 * np.exp(-((rad / Ri - .36) / .05) ** 2); nh = S_.get('holes', 12); nn_ = S_.get('nuts', 4); rb_ = .050 if nn_ == 4 else .078
            def holes(rad, a): t = (a * nh / 2 / math.pi) % 1 - .5; return .36 - np.hypot(t * 2 * math.pi / nh * rad * (1.0 if n != 'taxi_a' else .8), (rad - .80 * Ri) * 1.15) / (.040 * Ri / .19 * 12 / nh)
            plate(RM, .020, Ri - .018, yd, holes, lambda rad, a: dst(rad, a, st), .005); a0 = rs.random() * 6
            spin(BK, [(h - .085, .0), (h - .085, Ri * .5), (h - .088, Ri * .5)], (.05, .048, .046)); spin(RM, [(h - .088, Ri * .5), (h - .088, Ri * .80), (h - .100, Ri * .80)], (.30, .29, .28)) if sy > 0 else spin(RM, [(h - .078, .0), (h - .078, Ri * .66), (h - .084, Ri * .70), (h - .12, Ri * .70)], (.07, .060, .052))      # brake disc in front, drum behind
            if sy > 0: box_ = [at(h - .070, Ri * e, 2.4 + f) for e, f in ((.55, -.30), (.86, -.30), (.86, .30), (.55, .30))]; bk = [p - Sx * .04 for p in box_]; [RM.poly(q, [(0, 0), (.05, 0), (.05, .05), (0, .05)], (.11, .10, .09)) for q in (box_, box_[::-1])]; [RM.poly(q_, [(0, 0), (.05, 0), (.05, .04), (0, .04)], (.09, .08, .07)) for i in range(4) for q in ([box_[i], box_[(i + 1) % 4], bk[(i + 1) % 4], bk[i]],) for q_ in (q, q[::-1])]
            spin(BK, [(-h + .03, .0), (-h + .03, Ri)], (.012, .012, .012)); va = a0 + .3; tube(RB, [at(h - .040, Ri * .90, va), at(h - .018, Ri * .88, va), at(h - .006, Ri * .875, va)], [.0055, .0045, .0035], 10, (.012, .012, .012)); tube(CH, [at(h - .006, Ri * .875, va), at(h - .002, Ri * .874, va)], .0038, 10, (.05, .05, .05))
            if 'cap' in S_:      # plastic cover: spokes, slots, ring and a small star in the middle
                ns = S_['cap']; yc = lambda rad, a: h - .002 - .010 * np.clip((rad / Ri - .80) / .2, 0, 1) ** 2 - .006 * np.exp(-((rad / Ri) / .22) ** 4) * 0 + .006 * np.cos(np.clip(rad / Ri, 0, 1) * 1.5) + .0035 * np.exp(-(((a * ns / 2 / math.pi) % 1 - .0) / .05) ** 2) * (rad > .3 * Ri) + .0035 * np.exp(-(((a * ns / 2 / math.pi) % 1 - 1.) / .05) ** 2) * (rad > .3 * Ri) - .004 * np.exp(-((rad / Ri - .29) / .02) ** 2)
                def slots(rad, a): t = np.abs((a * ns / 2 / math.pi) % 1 - .5) * 2 * math.pi / ns * rad; e = np.clip((rad / Ri - .40) / .46, 0, 1); wd = (.018 + .034 * e) * Ri / .19 * 7 / ns * .95; return np.minimum((wd - t) * 60, np.minimum((rad / Ri - .42) * 9, (.86 - rad / Ri) * 9)) - .12 * np.exp(-((rad / Ri - .42) / .05) ** 2)
                plate(RM, .004, Ri - .001, yc, slots, lambda rad, a: dst(rad, a, pt), .012, 60, 360); rim_y = h - .012; spin(RM, [(rim_y + .000, Ri - .001), (rim_y - .008, Ri + .001)], tuple(pt * .8)); [nut(a0 + k * math.pi / 2, .050, yc(.050, a0 + k * math.pi / 2) - .006, .0095, .009, tuple(pt * .75)) for k in range(4)]
                yk = float(yc(.02, 0)) + .0008; RS = [at(yk, (.021 if k % 2 == 0 else .0145), k * math.pi / 8 + a0) for k in range(16)]; RM.poly(RS[::-1] if sx < 0 else RS, [(0, 0)] * 16, tuple(pt * .35))
            else:
                for k in range(nn_): nut(a0 + k * 2 * math.pi / nn_, rb_, float(yd(rb_, 0)) - .001, col=(.20, .13, .085) if k % 2 else (.27, .25, .22))
                yk = float(yd(.03, 0)); spin(RM, [(yk - .004, .034), (yk + .010, .032), (yk + .017, .024), (yk + .019, .0)], S_['hub'], 36)
            for k in range(2): a = a0 + 2 + k * .16; p = at(h - .0035, Ri - .001, a); pad_ = [at(h - .003 + y_, Ri + e, a + t) for y_, e, t in ((0, -.006, -.06), (0, -.006, .06), (.001, .004, .06), (.001, .004, -.06))]; [RM.poly(q, [(0, 0)] * 4, (.16, .16, .165)) for q in (pad_, pad_[::-1])]      # balance weights
            rw = r + .060; aa = np.linspace(.12, math.pi - .12, 30)      # wheel arch liner, dark and dusty
            for a, b in zip(aa, aa[1:]): q = [at(-h - .06, rw, a), at(-h - .06, rw, b), at(h - .08, rw, b), at(h - .08, rw, a)]; [BK.poly(q_, [(0, 0), (.1, 0), (.1, .1), (0, .1)], (.020, .018, .016)) for q_ in (q, q[::-1])]; q = [at(-h - .06, 0, a), at(-h - .06, rw, a), at(-h - .06, rw, b)]; [BK.poly(q_, [(0, 0), (.1, 0), (.1, .1)], (.016, .015, .014)) for q_ in (q, q[::-1])]
    k = ~drop; print('WHEELS', n, [np.round(c, 3).tolist() for c in WC], 'old hub faces', int((drop & ~ty).sum())); return P[k], UV[k], N[k], MI[k], body[k], pane_[k], [('M_CarTyre', TY, .75), ('M_CarRim', RM, .6), ('M_CarRubber', RB, .7), ('M_CarPlastic', BK, .6), ('M_CarChrome', CH, .6)]

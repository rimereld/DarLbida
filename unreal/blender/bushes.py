# Garden plants that can stand close to the camera: three dense bushes made of twigs and folded leaves, and a square of grass. Borrowed by the street scripts: bushes() makes them once, P_Bush1..3 are 1 m wide and 1 m high, P_Turf is 1.3 m wide.
def bushes():
    def leaf(B, o, d, nrm, l, wd, c, fold=.10, droop=.18):      # two halves folded along the middle rib, tip bending down
        w = np.cross(d, nrm); w /= max(.1, np.linalg.norm(w)); w = w * l * wd; up = nrm * l * fold; tip = o + d * l - nrm * l * droop
        for sd in (1, -1): B.poly([o, o + d * l * .32 + w * sd + up, o + d * l * .70 + w * sd * .72 + up * .6, tip][::sd], [(0, 0), (1, 0), (1, 1), (0, 1)], c)
    for k, (col, lf, wd, nt, per, fl) in enumerate((((.045, .100, .018), (.050, .085), .27, 620, 13, 0), ((.060, .105, .030), (.034, .056), .33, 900, 14, 0), ((.050, .115, .022), (.060, .095), .30, 520, 12, 46)), 1):
        r = np.random.default_rng(40 + k); B = Buf(); col = np.array(col); ph = r.uniform(0, 6.28, 6); lump = lambda a, t: 1 + .10 * math.sin(3 * a + ph[0]) + .08 * math.sin(5 * a + ph[1] + 3 * t) + .07 * math.cos(7 * t + ph[2]); ends = []
        for i in range(nt):      # a twig from the heart of the plant to its skin, leaves on the outer part
            a, t = r.uniform(0, 6.283), math.acos(r.uniform(-.12, 1)); q = lump(a, t) * (r.uniform(.84, 1.04) if r.random() < .8 else r.uniform(.5, .84)); u_ = np.array([math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)]); e = np.array([.5 * q * u_[0], .5 * q * u_[1], max(.03, .42 + .56 * q * u_[2] if u_[2] > 0 else .42 + .40 * u_[2])]); s0 = np.array([e[0] * .25, e[1] * .25, e[2] * .35]); dd = (e - s0) / np.linalg.norm(e - s0); L_ = float(r.uniform(.15, .24)); br = float(r.uniform(.75, 1.25)); new = r.random() < .16
            side = np.cross(dd, (0, 0, 1.)); side /= max(.1, np.linalg.norm(side)); up_ = np.cross(side, dd); b0 = e - dd * L_
            for w_ in (side, up_): B.poly([b0 - w_ * .0022, b0 + w_ * .0022, e + w_ * .001, e - w_ * .001], [(0, 0), (1, 0), (1, 1), (0, 1)], (.05, .035, .018))
            for j in range(per):
                f = (j + .5) / per; h = j * 2.4 + i; o = b0 + dd * L_ * f; d = dd * (.35 + .55 * f) + (side * math.cos(h) + up_ * math.sin(h)) * (1.05 - .5 * f) + r.normal(0, .18, 3) + (0, 0, .12); d /= np.linalg.norm(d); nrm = np.array((0, 0, 1.)) * .8 + u_ * .5 + r.normal(0, .25, 3); nrm -= d * (nrm @ d); nrm /= max(.1, np.linalg.norm(nrm)); depth = np.clip((np.hypot(o[0] / .5, o[1] / .5) ** 2 + (max(0, o[2] - .42) / .56) ** 2) ** .5, 0, 1.1); c = col * br * r.uniform(.75, 1.3) * (.22 + .80 * depth ** 2.2)
                if new and f > .5: c = c * (1.7, 1.45, 1.1)
                if r.random() < .012: c = np.array((.16, .10, .025))
                leaf(B, o, d, nrm, r.uniform(*lf) * (1.1 - .35 * f), wd, tuple(c))
            if t < 1.35 and q > .9: ends.append((e, u_))
        for e, u_ in ends[:fl]:      # red hibiscus: five wide petals and a yellow stamen
            n = u_ + (0, 0, .2); n /= np.linalg.norm(n); s1 = np.cross(n, (.3, .2, 1.)); s1 /= np.linalg.norm(s1); s2 = np.cross(n, s1); o = e + n * .02; R_ = r.uniform(.034, .046); c = tuple(np.array((.50, .012, .022)) * r.uniform(.75, 1.2))
            for p in range(5):
                h = p * 1.2566; m = s1 * math.cos(h) + s2 * math.sin(h); w_ = np.cross(n, m); [B.poly([o, o + m * R_ * .55 + w_ * R_ * .42 * sg + n * .012, o + m * R_ + w_ * R_ * .30 * sg + n * .006, o + m * R_ * 1.02 + n * .010][::sg], [(0, 0), (1, 0), (1, 1), (0, 1)], c) for sg in (1, -1)]
            [B.poly([o - w_ * .002, o + w_ * .002, o + n * .042 + w_ * .002, o + n * .042 - w_ * .002], [(0, 0), (1, 0), (1, 1), (0, 1)], (.55, .36, .05)) for w_ in (s1, s2)]
        emit(f'P_Bush{k}', B, 'M_BushLeaf', world=True)
    r = np.random.default_rng(9); B = Buf()
    for _ in range(2600):      # blades in tufts
        p = r.uniform(-.65, .65, 2); cl = .5 + .5 * math.sin(p[0] * 9 + 1) * math.cos(p[1] * 8); h = r.uniform(.028, .075) * (.6 + .8 * cl); a = r.uniform(0, 6.283); w = np.array((math.cos(a), math.sin(a), 0)) * r.uniform(.0016, .0030); ln = np.array((*r.normal(0, .35, 2), 1.)); o = np.array((*p, 0)); m = o + ln * h * .55 * (.5, .5, 1); t = o + ln * h; c = np.array((.060, .100, .022)) * r.uniform(.6, 1.35) if r.random() > .14 else np.array((.19, .15, .065)) * r.uniform(.7, 1.1); B.poly([o - w, o + w, m + w * .7, m - w * .7], [(0, 0), (1, 0), (1, 1), (0, 1)], tuple(c * .7)); B.poly([m - w * .7, m + w * .7, t], [(0, 0), (1, 0), (.5, 1)], tuple(c))
    emit('P_Turf', B, 'M_BushLeaf', world=True)

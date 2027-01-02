# The small things on the ground of every street: manholes, drains at the kerb, service hatches, dead leaves, paper and cigarette ends. Borrowed by the street scripts: street_details(road, pavement, height of road, height of pavement, centre, radius)
def street_details(road, pave, zr, zp, c0, rad, seed=7, leaves=1., tag=''):
    rg = np.random.default_rng(seed); IR, LT_ = Buf(), Buf(); c0 = np.array(c0, float); U0 = [(0, 0)] * 4; iron = lambda: (.085 * rg.uniform(.8, 1.15), .080, .076)
    def flat_box(B, c, t, a0, a1, b0, b1, z0, z1, col, sides=True):      # block lying on the ground, t = its long direction
        n = np.array((-t[1], t[0])); q = [c + t * a + n * b for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]; uv = [tuple(p) for p in q]; B.poly([(*p, z1) for p in q], uv, col)
        if sides:
            for p, r_ in zip(q, q[1:] + q[:1]): B.poly([(*p, z0), (*r_, z0), (*r_, z1), (*p, z1)], [(0, 0), (.1, 0), (.1, .02), (0, .02)], col)
    def manhole(c, z):
        h = np.linspace(0, 2 * math.pi, 41)[:-1]; C = lambda r_, z_: [(c[0] + r_ * math.cos(a), c[1] + r_ * math.sin(a), z_) for a in h]; col = iron()
        for (ra, za), (rb, zb), k in (((.43, z + .002), (.405, z + .010), (.15, .14, .13)), ((.405, z + .010), (.345, z + .010), (.10, .095, .09)), ((.345, z + .010), (.338, z + .001), (.01, .01, .01)), ((.338, z + .001), (.330, z + .001), (.01, .01, .01)), ((.330, z + .001), (.326, z + .009), col)):
            A, B2 = C(ra, za), C(rb, zb); [IR.poly([A[i], A[(i + 1) % 40], B2[(i + 1) % 40], B2[i]], [p[:2] for p in (A[i], A[(i + 1) % 40], B2[(i + 1) % 40], B2[i])], k) for i in range(40)]
        D = C(.326, z + .009); IR.poly(D, [p[:2] for p in D], col); t = np.array((math.cos(1.1 * c[0]), math.sin(1.1 * c[0]))); n = np.array((-t[1], t[0]))
        for i in range(-5, 6):
            for j in range(-5, 6):
                if math.hypot(i, j) * .052 < .285 and not (abs(i) < 2 and abs(j) < 2): flat_box(IR, c + t * i * .052 + n * j * .052, t if (i + j) % 2 else n, -.019, .019, -.007, .007, z + .009, z + .0145, col)
        for s in (-1, 1): flat_box(IR, c + t * s * .24, n, -.03, .03, -.012, .012, z + .0092, z + .0096, (.008, .008, .008), False)
    def drain(p, t, z):      # cast grate against the kerb, seen from above
        flat_box(IR, p, t, -.36, .36, .02, .46, z, z + .006, (.16, .15, .14)); flat_box(IR, p, t, -.30, .30, .06, .42, z + .0062, z + .0066, (.004, .004, .004), False)
        for i in range(12): a = -.285 + .0518 * i; flat_box(IR, p, t, a - .012, a + .012, .06, .42, z + .0066, z + .012, (.07, .064, .058))
        flat_box(IR, p, t, -.30, .30, .225, .255, z + .0066, z + .0125, (.07, .064, .058))
    def hatch(c, t, z):
        flat_box(IR, c, t, -.36, .36, -.36, .36, z, z + .004, (.17, .16, .15)); flat_box(IR, c, t, -.32, .32, -.32, .32, z + .0042, z + .0046, (.01, .01, .01), False); flat_box(IR, c, t, -.312, .312, -.312, .312, z + .0046, z + .0075, (.115, .112, .108)); n = np.array((-t[1], t[0]))
        for i in range(-6, 7):
            for j in range(-6, 7): d = (t + n) / 2 ** .5 if (i + j) % 2 else (t - n) / 2 ** .5; flat_box(IR, c + t * i * .047 + n * j * .047, d, -.015, .015, -.0035, .0035, z + .0075, z + .0095, (.15, .146, .14), False)
    near_ = lambda p: np.hypot(*(np.asarray(p) - c0)) < rad; RINGS = [np.array(h.coords) for q in rings(road) for h in (q.exterior, *q.interiors)]; nd = 0; EDGE = []
    bound = road.bounds
    for r_ in RINGS:
        run = rg.uniform(3, 12)
        for a, b in zip(r_, r_[1:]):
            l = float(np.hypot(*(b - a)))
            if l < .05: continue
            t = (b - a) / l; n = np.array((-t[1], t[0])); m = (a + b) / 2; n = n if road.contains(Point(*(m + n * .05))) else -n; on_edge = min(abs(m[0] - bound[0]), abs(m[0] - bound[2]), abs(m[1] - bound[1]), abs(m[1] - bound[3])) < .5
            if on_edge: continue
            near_(m) and EDGE.append((a, t, n, l)); run -= l
            if run < 0 and l > 1.5: p = a + t * l * .5; near_(p) and drain(p, t if np.cross(t, n) > 0 else -t, zr); run = rg.uniform(17, 27)
    inner = road.buffer(-1.5); tries = 0; M_ = []
    while tries < 500 and len(M_) < max(4, rad / 6):
        tries += 1; p = c0 + rg.uniform(-rad, rad, 2)
        if near_(p) and inner.contains(Point(*p)) and all(np.hypot(*(p - q)) > 11 for q in M_): M_.append(p); manhole(p, zr)
    walk_ = pave.buffer(-.8).intersection(road.buffer(4.)); H_ = []; tries = 0
    while tries < 800 and len(H_) < rad / 7:
        tries += 1; p = c0 + rg.uniform(-rad, rad, 2)
        if near_(p) and walk_.contains(Point(*p)) and all(np.hypot(*(p - q)) > 9 for q in H_): H_.append(p); e = min(EDGE, key=lambda e: np.hypot(*(e[0] + e[1] * e[3] / 2 - p))) if EDGE else (0, np.array((1., 0))); hatch(p, e[1], zp)
    def scrap(p, z, w, l, col, curl):
        a = rg.uniform(0, 6.28); t = np.array((math.cos(a), math.sin(a))); n = np.array((-t[1], t[0])); z1, z2, z3, z4 = z + .002 + rg.uniform(0, curl, 4); k = rg.uniform(.6, 1); LT_.poly([(*(p - t * l / 2), z1), (*(p + n * w / 2 * k), z2), (*(p + t * l / 2), z3), (*(p - n * w / 2), z4)], U0, tuple(np.array(col) * rg.uniform(.75, 1.2)))
    LV = ((.17, .105, .035), (.12, .065, .022), (.20, .15, .05), (.08, .055, .025), (.10, .105, .035))
    for a, t, n, l in EDGE:
        clump = .5 + .5 * math.sin(a[0] * .35 + a[1] * .5)
        for _ in range(rg.poisson(l * 5. * leaves * (.25 + clump))): p = a + t * rg.uniform(0, l) + n * abs(rg.normal(.02, .16)); scrap(p, zr, rg.uniform(.015, .032), rg.uniform(.035, .075), LV[rg.integers(5)], .014)
        for _ in range(rg.poisson(l * .55)): p = a + t * rg.uniform(0, l) + n * rg.normal(.1, .35); scrap(p, zr if (p - a) @ n > 0 else zp, .008, .028, (.42, .36, .26) if rg.random() < .6 else (.40, .22, .09), .003)
        for _ in range(rg.poisson(l * .10)): p = a + t * rg.uniform(0, l) + n * abs(rg.normal(.05, .22)); scrap(p, zr, rg.uniform(.04, .10), rg.uniform(.06, .15), [(.42, .41, .39), (.36, .33, .28), (.08, .16, .28), (.34, .05, .04)][rg.choice(4, p=(.5, .3, .1, .1))], .03)
    ext('ExtIron' + tag, IR, 'M_CastIron'); ext('ExtLitter' + tag, LT_, 'M_VCMatte'); print('STREET DETAILS manholes', len(M_), 'hatches', len(H_), 'edges', len(EDGE), 'faces', len(IR.f), len(LT_.f))

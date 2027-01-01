# The palm atrium of Lkora Mall after mimi's photo (references/mall_atrium.png): tall date palms with shaggy trunks on an oval of sand-brown mosaic, escalators in green marble, curved balconies with green glass, glass dome, round lift, sculpture. Run by mall.py after the escalators.
OC, OX = Buf(), (lambda a, b: C_ + (a, b)); keep_ = SC; SC = Buf()
for o in (-.95, .95): escalator(C_[0] + 5.33, C_[1] - 10. + o, 0); escalator(C_[0] + 5.33, C_[1] + 10. + o, Z[1])
emit('OaEscSides', SC, 'M_GreenMarble'); SC = keep_
# island: mosaic oval with a steel edge
el = np.array([(C_[0] + .5 + 9.4 * math.cos(t), C_[1] + .6 + 5.9 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 97)[:-1]]); IS, IE = Buf(), Buf()
slab(IS, Polygon(el), .028); [IE.poly([(*a, 0), (*b, 0), (*b, .034), (*a, .034)], [(0, 0)] * 4) for a, b in zip(el, np.roll(el, -1, 0))]; [IE.poly([(*a, .034), (*b, .034), (*(b + (np.array(C_) - b) * .004), .034), (*(a + (np.array(C_) - a) * .004), .034)], [(0, 0)] * 4) for a, b in zip(el, np.roll(el, -1, 0))]
emit('OaIsland', IS, 'M_OasisFloor'); emit('OaEdge', IE, 'M_Steel')
# palms: old leaf bases standing out all round the trunk
def shaggy(name, seed, h, rt, nf, L):
    feather(name, seed, h, rt, nf, L, 1.35, 1.9, .50, .026); B = Buf(); r = np.random.default_rng(seed + 50); n = int(h * 74)
    for i in range(n):
        z = h * (i + .5) / n; a = i * 2.39996 + r.normal(0, .12); c = np.array([.04 * h * math.sin(z / h * 1.4), 0, z]); R0 = rt * (1.02 + .35 * math.exp(-z / .35)); u = np.array([math.cos(a), math.sin(a), 0]); s = np.array([-math.sin(a), math.cos(a), 0]); w = r.uniform(.045, .075); ln = r.uniform(.07, .15) * (1.3 if z > h - 1.5 else 1); up = r.uniform(.35, .95); tip = c + u * (R0 + ln) + np.array([0, 0, ln * up]); b0 = c + u * (R0 * .92); t_ = .022
        cc = tuple((np.array((.168, .092, .050)) * r.uniform(.45, 1.35)) ** 2.2); q = [b0 - s * w, b0 + s * w, tip + s * w * .55, tip - s * w * .55]; lo = [p - np.array([0, 0, .055 if k < 2 else t_]) for k, p in enumerate(q)]
        B.poly(q, [(0, 0)] * 4, cc); B.poly(lo[::-1], [(0, 0)] * 4, tuple(v * .35 for v in cc)); B.poly([lo[3], lo[2], q[2], q[3]], [(0, 0)] * 4, tuple(v * 1.9 for v in cc)); B.poly([lo[0], lo[3], q[3], q[0]], [(0, 0)] * 4, cc); B.poly([lo[2], lo[1], q[1], q[2]], [(0, 0)] * 4, cc)
        if r.random() < .30: [tube(B, [b0, b0 + u * .05 + s * r.normal(0, .03) + (0, 0, -.04), b0 + u * r.uniform(.05, .12) + s * r.normal(0, .06) + (0, 0, -r.uniform(.12, .30))], .004, 3, tuple(v * 2.2 for v in cc)) for _ in range(2)]      # loose fibres
    emit(name + '_Shag', B, 'M_VCMatte')
own, emit = emit, raw; shaggy('P_Oasis1', 21, 10.6, .24, 58, 3.5); shaggy('P_Oasis2', 22, 9.0, .225, 54, 3.3); emit = own
for a, b, k, rz, s in ((2.2, .2, 1, 20, 1.), (1.1, 1.7, 2, 200, 1.04), (-.9, 1.3, 1, 130, .95), (3.6, 2.4, 1, 300, 1.05), (-2.6, -.4, 2, 250, 1.), (5.2, .4, 2, 30, .97)): [put(f'P_Oasis{k}_{q}', C_[0] + a, C_[1] + b, .02, rz, s) for q in ('Leaves', 'Trunk', 'Shag')]
# round glass lift at the balcony edge
LX, LY = C_ + (-12.9, 4.4); LG, LS, LC, LW = [Buf() for _ in range(4)]; n = 32
for i in range(n): a, b = [2 * math.pi * (i + e) / n for e in (0, 1)]; f = lambda t, z, r=1.35: (LX + r * math.cos(t), LY + r * math.sin(t), z); LG.poly([f(a, .1), f(b, .1), f(b, TOP - .1), f(a, TOP - .1)], [(0, 0)] * 4); i % 4 == 0 and tube(LS, [f(a, 0, 1.40), f(a, TOP, 1.40)], .045, 8)
for z in (*np.arange(0, TOP, 1.375), TOP): ringt(LS, np.array([(LX + 1.40 * math.cos(t), LY + 1.40 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 49)[:-1]]), z, .03 if (z % 5.5) > .2 else .07)
zc = Z[1] + .05; lathe(LC, (LX, LY), [(0, zc - .25), (1.05, zc - .25), (1.20, zc), (0, zc)], 32); lathe(LC, (LX, LY), [(0, zc + 2.45), (1.20, zc + 2.45), (1.10, zc + 2.75), (0, zc + 2.85)], 32); lathe(LW, (LX, LY), [(0, zc + 2.44), (.9, zc + 2.44)][::-1], 24); tube(LS, [(LX - .25, LY, 0), (LX - .25, LY, TOP)], .12, 12); tube(LS, [(LX + 1.15 * math.cos(t), LY + 1.15 * math.sin(t), zc + .95) for t in np.linspace(-2, 2, 21)], .022, 7)
emit('OaLiftGlass', LG, 'M_GlassGreen', .8); emit('OaLiftSteel', LS, 'M_Steel', .8); emit('OaLiftCabin', LC, 'M_WhitePaint', .8); emit('OaLiftLight', LW, 'M_LampWarm')
# sculpture: two smooth bodies leaning towards each other, the white one with a hole
def body(B, p, h, w, d, lean, c, tw=.5, m=30, n=36):
    V = []
    for k in range(m + 1): t = k / m; r = (math.sin(math.pi * min(1, .10 + .90 * t)) ** .62) * (1 - .25 * t); ce = np.array([p[0] + lean * t * t * h, p[1] + .10 * math.sin(3 * t), h * t]); a0 = tw * t; V.append([tuple(ce + np.array([w * r * math.cos(u) * math.cos(a0) - d * r * math.sin(u) * math.sin(a0), w * r * math.cos(u) * math.sin(a0) + d * r * math.sin(u) * math.cos(a0), 0])) for u in np.linspace(0, 2 * math.pi, n + 1)[:-1]])
    for a, b in zip(V, V[1:]): [B.poly([a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]], [(0, 0)] * 4, c) for i in range(n)]
    B.poly(V[-1], [(0, 0)] * n, c)
SU, SD = Buf(), Buf(); body(SU, C_ + (-6.3, -.4), 3.0, .52, .26, .06, (1, 0, .5)); body(SD, C_ + (-5.6, 1.0), 1.75, .62, .34, -.10, (1, 0, .5), -.6); emit('OaSculptWhite', SU, 'M_WhitePaint', 1.); emit('OaSculptBlack', SD, 'M_BlackGloss', 1.)
# glass dome: white ribs and rings, daylight through it draws the stripes on the floor
ring = seg(disk(C_, RC).exterior, .9); sweep(DRO := Buf(), ring, [(0, TOP), (.18, TOP + .4), (.05, TOP + 1.2), (-.1, TOP + 1.4)]); emit('OaDrum', DRO, 'M_WhitePaint', .7); GM, GS_ = Buf(), Buf(); dz = lambda f: TOP + 1.4 + 4.2 * (1 - f * f); gp = lambda f, a: np.array([C_[0] + (RC + .15) * f * math.cos(a), C_[1] + (RC + .15) * f * math.sin(a), dz(f)]); AA = np.linspace(0, 2 * math.pi, 49); FF = np.linspace(0, 1, 9)
for i, (a, b) in enumerate(zip(AA, AA[1:])):
    tube(GM, [gp(f, a) for f in FF[(1 if i % 2 == 0 else 3):]], .075 if i % 4 == 0 else .045, 6)
    for f0, f1 in zip(FF, FF[1:]): GS_.poly([gp(f0, b), gp(f0, a), gp(f1, a), gp(f1, b)] if f0 > 0 else [gp(0, a), gp(f1, a), gp(f1, b)], [(0, 0), (1, 0), (1, 1), (0, 1)][:4 if f0 > 0 else 3]); tube(GM, [gp(f1, a), gp(f1, b)], .04 if f1 < 1 else .10, 5)
emit('OaRibs', GM, 'M_WhitePaint', .9); emit('OaSky', GS_, 'M_SkyGlass'); [lamp(C_[0] + a, C_[1] + b, TOP + 1.0, 3600, 36, (1, .97, .92)) for a, b in ((7, 0), (-7, 0))]

# The other shops as whole rooms (run by shop_goods.py after shop_rooms.py), after photos: a curved pastry counter with lit trays and a wall of cubbies, a bookshop with white shelves to the ceiling and a table of piles,
# an optician with rods of spectacles on wood and eye charts, a clock shop, a shop of pots, lamps and rugs. Printed things come from scripts/shop_prints.py.
UV4 = {'crust': (0, .5), 'pale': (.5, .5), 'cake': (0, 0), 'berry': (.5, 0)}
def pastrym(t=(1, 1, 1), r=.62, n='goods_pastry'): return material('MG_pastry_%02x%02x%02x' % tuple(int(min(1, v / 1.7) * 255) for v in t), TEX + n + '_diff.jpg', TEX + n + '_nor_gl.jpg', None, t, 1., rough=r)
def solid(name, V, F_, U, mats, mi=None, smooth=True, noise=0., ns=60.):      # mesh from points, faces and a (u, v) for each face corner
    from mathutils import noise as nz; me = bpy.data.meshes.new(name); V = [Vector(v) for v in V]; V = [v * (1 + noise * nz.noise(v * ns)) for v in V] if noise else V; me.from_pydata(V, [], F_); L = me.uv_layers.new(name='UVMap').data; k = 0
    for i, p in enumerate(me.polygons):
        p.material_index = mi[i] if mi else 0
        for l in p.loop_indices: L[l].uv = U[k]; k += 1
    [me.materials.append(m) for m in mats]; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); smooth and me.shade_smooth(); co = np.array([v.co for v in me.vertices]); LIB[name] = (me, co.max(0) - co.min(0)); return name
def tube(name, P, R_, q, mat, n=10, flat=1., noise=0., mat2=None, rep=(1, 1)):      # a roll of dough along a path; q = which part of the pastry picture; mat2 = coating of the upper half
    P = [Vector(p) for p in P]; V, F_, U, mi = [], [], [], []; m = len(P); u0, v0 = UV4[q]; uv = lambda i, j: (u0 + .01 + .48 * (.5 - abs((i / (m - 1) * rep[0]) % 1 - .5)) * 2 * .99, v0 + .01 + .48 * (.5 - abs(j / n - .5)) * 2)
    for i, p in enumerate(P):
        d = (P[min(i + 1, m - 1)] - P[max(i - 1, 0)]).normalized(); s = d.cross(Vector((0, 0, 1))).normalized(); t = s.cross(d)
        for j in range(n): a = j / n * math.tau; V.append(p + (s * math.cos(a) + t * math.sin(a) * flat) * R_[i])
    for i in range(m - 1):
        for j in range(n): a, b = i * n + j, i * n + (j + 1) % n; F_.append((a, b, b + n, a + n)); U += [uv(i, j), uv(i, j + 1), uv(i + 1, j + 1), uv(i + 1, j)]; mi.append(1 if mat2 and j < n // 2 and 0 < i < m - 2 else 0)
    z = min(v.z for v in V); V = [v - Vector((0, 0, z)) for v in V]; return solid(name, V, F_, U, [mat] + ([mat2] if mat2 else []), mi, True, noise)
def lathe(name, prof, mats, n=20, noise=0., ns=60., smooth=True):      # prof: (radius, height, picture part or None for the plain side, material index)
    V, F_, U, mi = [], [], [], []
    for r, z, *_ in prof: V += [(r * math.cos(j / n * math.tau), r * math.sin(j / n * math.tau), z) for j in range(n)]
    rm = max(p[0] for p in prof)
    for i in range(len(prof) - 1):
        r0, z0, q, m_ = prof[i]; r1, z1 = prof[i + 1][:2]; u0, v0 = UV4[q or 'crust']; top = abs(z1 - z0) < abs(r1 - r0) * 1.2
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n; F_.append((a, b, b + n, a + n)); mi.append(m_)
            for r, z, jj in ((r0, z0, j), (r0, z0, j + 1), (r1, z1, j + 1), (r1, z1, j)): t = jj / n * math.tau; U.append((u0 + .25 + .24 * r / rm * math.cos(t), v0 + .25 + .24 * r / rm * math.sin(t)) if top else (u0 + .01 + .48 * abs((jj / n * 4) % 2 - 1), v0 + .01 + .48 * (z - prof[i][1]) / max(1e-4, z1 - z0 if z1 != z0 else 1)))
    return solid(name, V, F_, U, mats, mi, smooth, noise, ns)
def slab(name, w_, d_, h_, side, top, mats, tm=0):      # a cut piece of cake
    a, b = w_ / 2, d_ / 2; V = [(x, y, z) for z in (0, h_) for x, y in ((-a, -b), (a, -b), (a, b), (-a, b))]; F_ = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)]; U = []
    for i in range(6): q = side if i < 4 else top; u0, v0 = UV4[q]; e = .48 if i % 2 == 0 or i > 3 else .24; U += [(u0 + .01, v0 + .01), (u0 + .01 + e, v0 + .01), (u0 + .01 + e, v0 + .49), (u0 + .01, v0 + .49)]
    return solid(name, V, F_, U, mats, [0, 0, 0, 0, tm, 0], False)
def sweets():      # every pastry once
    if 'pa_ghriba' in LIB: return
    c, h, ch = pastrym((1.05, 1.35, 1.30)), pastrym((1.0, 1.05, .70), .2), material('MG_choc', tint=(.055, .022, .012), rough=.16); le = material('MG_lemon', tint=(.95, .70, .16), rough=.14); ic = material('MG_icing', tint=(.90, .86, .78), rough=.3); arc = lambda R, a0, a1, n: [(R * math.cos(t), R * math.sin(t), 0) for t in np.linspace(a0, a1, n)]
    tube('pa_ghzal', arc(.024, .3, 2.85, 13), [.0015 + .0095 * math.sin(i / 12 * math.pi) ** .8 for i in range(13)], 'pale', pastrym((1.02, .94, .84), .8), 8, .9, .10); lathe('pa_ghriba', [(.001, 0, 'pale', 0), (.022, 0, 'pale', 0), (.0265, .005, 'pale', 0), (.0255, .011, 'pale', 0), (.019, .0165, 'pale', 0), (.010, .019, 'pale', 0), (.0005, .020, 'pale', 0)], [pastrym((1., .84, .62), .85)], 14, .22, 130.)
    t_ = np.linspace(0, math.tau, 40); tube('pa_chebakia', [((math.sin(t) + 2 * math.sin(2 * t)) * .0105, (math.cos(t) - 2 * math.cos(2 * t)) * .0105, -math.sin(3 * t) * .008) for t in t_], [.0052] * 40, 'crust', h, 6, .7, .12); tube('pa_cigar', [(x, 0, 0) for x in np.linspace(-.04, .04, 9)], [.004, .0095, .010, .0098, .0102, .0098, .010, .0095, .004], 'crust', pastrym((1.2, 1.5, 1.2), .35), 8, .95, .08); tube('pa_briwat', [(x, 0, 0) for x in np.linspace(-.026, .030, 7)], [.002, .009, .014, .019, .023, .026, .012], 'crust', h, 8, .36, .08)
    for i, (L_, r) in enumerate(((.52, .031), (.34, .042))): tube(f'pa_bread{i}', [(x, .004 * math.sin(x * 9), 0) for x in np.linspace(-L_ / 2, L_ / 2, 30)], [r * min(1, (1 - abs(k / 14.5 - 1)) * 5 + .18) * (1 + .05 * max(0, math.sin(k * 1.35))) for k in range(30)], 'crust', pastrym((1.25, 1.85, 2.0), .75), 14, .80, .05, None, (2, 1))
    lathe('pa_khobz', [(.001, 0, 'pale', 0), (.088, 0, 'pale', 0), (.102, .010, 'crust', 0), (.098, .024, 'crust', 0), (.074, .036, 'crust', 0), (.036, .041, 'crust', 0), (.0005, .042, 'crust', 0)], [pastrym((1.30, 1.95, 2.3), .8)], 28, .05, 24.)
    cup = [(.001, 0, 'crust', 0), (.034, 0, 'crust', 0), (.043, .019, 'crust', 0), (.0395, .0195, 'crust', 0), (.038, .0165, 'berry', 1), (.0005, .0185, 'berry', 1)]; lathe('pa_tart', cup, [c, pastrym((1., .96, .92), .12)], 24, .02); lathe('pa_lemon', [(r, z, 'pale', m) for r, z, q, m in cup], [pastrym((1., .78, .5), .7), le], 24, .02); lathe('pa_choctart', cup, [pastrym((.35, .22, .15), .7), ch], 24, .02)
    slab('pa_mille', .105, .046, .050, 'cake', 'pale', [pastrym((1.25, 1.05, .78), .6), ic], 1); slab('pa_opera', .095, .042, .044, 'cake', 'pale', [pastrym((.62, .46, .40), .6), ch], 1); slab('pa_fraise', .09, .05, .050, 'cake', 'berry', [pastrym((1.15, 1.02, .9), .5)]); tube('pa_eclair', [(x, 0, 0) for x in np.linspace(-.062, .062, 11)], [.006] + [.0165, .0185, .019, .0188, .019, .0188, .019, .0185, .0165] + [.006], 'crust', pastrym((1.05, .84, .56), .6), 12, .85, .04, ch)
    lathe('pa_gateau', [(.001, 0, 'cake', 0), (.110, 0, 'cake', 0), (.110, .078, 'berry', 1), (.0005, .081, 'berry', 1)], [pastrym((1.15, 1.02, .9), .5), pastrym((1., .96, .92), .12)], 40); lathe('pa_forest', [(.001, 0, 'cake', 0), (.105, 0, 'pale', 1), (.107, .070, 'pale', 1), (.100, .078, 'pale', 1), (.0005, .078, 'pale', 1)], [c, ch], 40); lathe('pa_dish', [(.001, .004, None, 0), (.11, .004, None, 0), (.15, .018, None, 0), (.155, .019, None, 0), (.12, .002, None, 0), (.001, 0, None, 0)], [steel()], 36)
def dish(x, y, z, R_, name, lay=6, sp=.046, s=1.):      # a round platter with a cone of small sweets
    k = R_ / .155; put('pa_dish', x, y, z, 0, k); z += .012 * k; r = R_ * .80; h = LIB[name][1][2] * s * .74; base = z
    for j in range(lay):
        rr = r
        while rr > sp * .3: n = max(1, int(math.tau * rr / sp)); [put(name, x + rr * math.cos(a) + g.uniform(-.003, .003), y + rr * math.sin(a) + g.uniform(-.003, .003), z + g.uniform(-.002, .002), math.degrees(a) + 90 + g.uniform(-25, 25), s, g.uniform(-14, 14)) for a in np.arange(n) / n * math.tau + g.uniform(0, 1)]; rr -= sp if j < lay - 1 and rr > r - sp * 1.5 or j == lay - 1 else 99
        r -= R_ * .74 / lay; z += h
    return z
def tray(x, y, z, w_, d_, name, gx, gy, a=0., s=1., card_=True): board(steel(), x - w_ / 2, x + w_ / 2, y - d_ / 2, y + d_ / 2, z, z + .006, bev=.002); [put(name, x + i, y + j, z + .006, a + g.uniform(-5, 5), s) for i in np.arange(-w_ / 2 + gx * .6, w_ / 2 - gx * .35, gx) for j in np.arange(-d_ / 2 + gy * .6, d_ / 2 - gy * .35, gy) if g.random() < .93]; card_ and tag(x, y - d_ / 2 - .006, z, 0, .065)
def poster(i, x, y, z, w_, side=0, tilt=0., asp=2.): n = len(OUT_); card(material('MG_posters', TEX + 'goods_posters_diff.png', rough=.5), 0, 0, 0, w_, w_ * asp, 0, tilt, (i % 4 / 4 + .001, .5 - i // 4 * .5 + .001, i % 4 / 4 + .249, .5 - i // 4 * .5 + .499), True); me, m = OUT_[n]; OUT_[n] = (me, Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians({0: 0, -1: 90, 1: -90, 2: 180}[side]), 4, 'Z') @ m)
def stickers(w, pn, sale=None):      # opening hours and card sign on the glass, now and then a sale sheet
    a, b, c, d = pn[0]; poster(5, b - .14, .026, 1.18, .15); poster(7, b - .14, .026, 1.02, .07); (b - a > .8) and sale is not None and poster(sale, a + .34, .026, 1.25, .42)
def r_cakes(w, D, name):      # pastry shop: a lit counter with a curved front, cubbies behind, loaves, a chalk menu
    sweets(); H = HT[0]; L_, R_ = -w / 2, w / 2; tl = surf('interior_tiles', .6); wl = paint('warm', (.98, .88, .72), .35); shell(w, D, surf('terrazzo_tiles', .5), wl, wl, wl, ceil=whitep()); d0, d1, pn = front(w); stickers(w, pn); oak, B = oakl(), material('MG_darkwood', TEX + 'wood_cabinet_worn_long_diff.jpg', TEX + 'wood_cabinet_worn_long_nor_dx.jpg', TEX + 'wood_cabinet_worn_long_arm.jpg', (.42, .36, .33), .8); y0 = 1.75; x0, x1 = L_ + .04, R_ - (.95 if w > 2.3 else .62); G_ = pane(); W = x1 - x0
    board(lacq(), x0, x1, y0 + .06, y0 + .85, .09, .44, False, .004); board(B, x0, x1, y0 + .10, y0 + .8, 0, .09, bev=0); board(steel(), x0, x1, y0 + .02, y0 + .88, .44, .47, bev=.004); board(marb(), x0 - .0, x1, y0 + .30, y0 + .92, 1.24, 1.275, False, .005); [board(steel(), x - .008, x + .008, y0 + .04, y0 + .86, .47, 1.24, bev=.003) for x in [x0 + .01, x1 - .01] + ([(x0 + x1) / 2] if W > 1.9 else [])]; board(whitep(), x0, x1, y0 + .84, y0 + .87, .47, 1.24, False, .002)
    nn = 9; A_ = [(y0 + .30 - .27 * math.sin(t), .99 + .25 * math.cos(t)) for t in np.linspace(0, math.pi / 2, nn)] + [(y0 + .03, .47)]; V = [(x, y, z) for x in (x0, x1) for y, z in A_]; solid(f'cg{w}', V, [(i, i + 1, i + 1 + nn + 1, i + nn + 1) for i in range(nn)], [(0, 0)] * 4 * nn, [G_]); put(f'cg{w}', 0, 0, 0)      # the bent glass
    S_ = ['pa_tart', 'pa_mille', 'pa_eclair', 'pa_lemon', 'pa_opera', 'pa_fraise', 'pa_choctart']; SP = {'pa_tart': (.094, .094), 'pa_lemon': (.094, .094), 'pa_choctart': (.094, .094), 'pa_mille': (.060, .118), 'pa_opera': (.056, .11), 'pa_fraise': (.064, .104), 'pa_eclair': (.046, .135)}; i = int(g.integers(7)); n = max(2, round((W - .06) / .36)); tw = (W - .06) / n
    for z, ya, yb in ((.48, y0 + .08, y0 + .82), (.76, y0 + .16, y0 + .80), (1.0, y0 + .28, y0 + .78)):
        z > .5 and (board(G_, x0 + .02, x1 - .02, ya, yb, z - .010, z, bev=.002), board(steel(), x0 + .02, x1 - .02, ya - .012, ya, z - .014, z + .004, bev=.002)); led(x0 + .04, x1 - .04, yb - .03, yb - .015, z + (.235 if z < 1 else .2), 7.)
        for k in range(n):
            xc = x0 + .03 + tw * (k + .5); dm = yb - ya
            if z == .76 and k % 2 == 0: dish(xc, ya + dm / 2, z, min(.155, tw * .46), ['pa_ghzal', 'pa_chebakia', 'pa_ghriba', 'pa_cigar', 'pa_briwat'][(i + k // 2) % 5], 4, .048); tag(xc, ya + .02, z, 0, .06)
            elif z == .48 and k % 3 == 1: q = ['pa_gateau', 'pa_forest'][(k // 3 + i) % 2]; [(put('pa_dish', xc, yy, z, 0, .8), put(q, xc, yy, z + .006, g.uniform(0, 360), min(1., tw * .42 / .11))) for yy in (ya + .18, ya + .50)]; tag(xc, ya + .03, z, 0, .065)
            else: q = S_[i % 7]; i += 1; tray(xc, ya + dm / 2, z, tw - .03, dm - .07, q, *SP[q], 90 if q in ('pa_mille', 'pa_opera', 'pa_eclair', 'pa_fraise') else g.uniform(0, 90))
    k = 0; z = 1.275; cr = kitset(['croissant'], .07); x = x0 + .22
    while x < x1 - .5: dish(x, y0 + .62, z, .17, ['pa_chebakia', 'pa_ghzal', 'pa_briwat', 'pa_ghriba'][k % 4], 7, .048); k += 1; x += .42
    have_ph('CashRegister_01') and (ph('CashRegister_01', tris=9000), put('ph_CashRegister_01', x1 - .24, y0 + .64, z, 180, min(1, .34 / LIB['ph_CashRegister_01'][1][0])))
    yb = min(D - .02, y0 + 2.3); D2 = yb; board(tl, L_, R_, D2 - .01, D2 + .03, 0, H, False, 0); board(B, L_, R_, D2 - .42, D2 - .01, 0, .90, True, .004); board(marb(), L_, R_, D2 - .46, D2 - .01, .90, .935, False, .004); nx = max(2, round(w / .52)); cw = w / nx; zs = [1.28, 1.64, 2.0, 2.36]; [board(B, L_, R_, D2 - .30, D2 - .01, z - .02, z, False, .003) for z in zs + [2.70]]; [board(B, L_ + cw * i - .011, L_ + cw * i + .011, D2 - .30, D2 - .01, 1.26, 2.70, True, .003) for i in range(nx + 1)]
    gso('Threshold_Porcelain_Teapot_White', tris=5000); gso('Threshold_Porcelain_Coffee_Mug', tris=2500); gso('Threshold_Porcelain_Pitcher', tris=4000); T_ = kitset(['brass_pot_01', 'tea_set_01', 'ceramic_vase_02', 'wicker_basket_01'], .26); [gso(k_, tris=2500) for k_ in have(['Threshold_Dinner_Plate'])]
    for zi, z in enumerate(zs):
        for i in range(nx):
            xc = L_ + cw * (i + .5); q = int(g.integers(6)); yc = D2 - .16
            if (zi == 0 and i % 2) or q == 5 and cr: [put(cr[0][0], xc + a, yc + b, z + c * .045, g.uniform(-40, 40), cr[0][1]) for a in np.arange(-cw / 2 + .09, cw / 2 - .05, .12) for b in (-.07, .05) for c in range(2)]
            elif zi == 0 or q == 0: [put(f'pa_bread{int(g.integers(2))}', xc + g.uniform(-.02, .02), yc + (j % 3 - 1) * .07, z + .055 * (j // 3), g.uniform(-9, 9), min(1, cw * .9 / .52)) for j in range(6)]
            elif q == 1: [put('gso_Threshold_Porcelain_Coffee_Mug', xc + a, yc + b, z, g.uniform(0, 360)) for a in (-.13, 0, .13) for b in (-.05, .06)]
            elif q == 2: put('gso_Threshold_Porcelain_Teapot_White', xc - .08, yc, z, 20); put('gso_Threshold_Porcelain_Pitcher', xc + .13, yc, z, -30)
            elif q == 3: [put('pa_khobz', xc + a, yc, z + .04 * j, g.uniform(0, 360), .98) for a in ((-.11, .11) if cw > .44 else (0,)) for j in range(5)]
            elif q == 4: boxes(xc - .0, yc, z, 0, 2, [(.60, .57, .53), (.56, .36, .38)])
            elif T_: n_, s_ = T_[int(g.integers(len(T_)))]; d = LIB[n_][1]; put(n_, xc, yc, z, 10, min(s_, (cw - .06) / d[0], .26 / d[1]))
    x = L_ + .28
    while x < R_ - .2: dish(x, D2 - .22, .935, .155, ['pa_ghriba', 'pa_cigar', 'pa_chebakia'][int(g.integers(3))], 6, .048) if g.random() < .5 else [put('pa_khobz', x, D2 - .2, .935 + .04 * j, g.uniform(0, 360)) for j in range(4)]; x += .36
    x = L_ + .002; poster(4, x, .95, 1.15, .62, -1); w > 2.3 and [put(n_, L_ + .62, .78, 0, 0, s_) or [put(n2, L_ + .62 + dx, .80, 0, a2, s2) for (n2, s2), dx, a2 in zip(kitset(['dining_chair_02'] * 2, .95, 8000), (-.0, .62), (180, 90)) if dx] for n_, s_ in kitset(['round_wooden_table_01'], .74, 8000)]; text(name, 0, D2 - .32, 2.76, .16, black(), wmax=w * .6)
    la = kitset(['hanging_industrial_lamp'], 9, 7000); la and [put(la[0][0], x_, y0 + .55, H - LIB[la[0][0]][1][2] * .8, 0, .8) for x_ in np.linspace(x0, x1, max(1, round(W / .9)) + 2)[1:-1] if abs(x_) > .52]; w > 2.6 and [put(n_, L_ + 1.55, .42, 0, 200, s_ * .7) for i, (n_, s_) in enumerate(kitset(['potted_plant_01'], 1.0, 12000)) if L_ + 1.9 < d0]
BOOKM = lambda: material('MG_spines', TEX + 'goods_spines_diff.png', rough=.42)
def book(x, y, z, a, th, h, dp, i, lie=False, tilt=0.):      # box with a printed back (facing -y at a = 0), covers in the colour of the back, paper edges on the other sides
    nm = f'bk_{i}'
    if nm not in LIB:
        u0, v1 = i % 16 / 16, 1 - (i // 16) * 320 / 2048 * .9999; V, F_, U = [], [], []; u1, v0 = u0 + 1 / 16, v1 - 320 / 2048; p = (u0 + .01, .004, u0 + .05, .055); arcs = [(-.5, .05), (-.36, .012), (0, 0), (.36, .012), (.5, .05)]
        for z_ in (0, 1): V += [(a_, b_, z_) for a_, b_ in arcs] + [(.5, 1, z_), (-.5, 1, z_)]
        for k in range(4): F_.append((k, k + 1, k + 8, k + 7)); us = [u0 + (u1 - u0) * (arcs[j][0] + .5) for j in (k, k + 1)]; U += [(us[0], v0), (us[1], v0), (us[1], v1), (us[0], v1)]
        c = (u0 + .5 / 16, v0 + .10 * 320 / 2048); F_ += [(4, 5, 12, 11), (6, 0, 7, 13), (5, 6, 13, 12), (0, 6, 5, 4, 3, 2, 1), (7, 8, 9, 10, 11, 12, 13)]; cc = lambda: [(c[0] + .012 * s, c[1] + .002 * t) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; U += cc() + cc() + [(p[0], p[1]), (p[2], p[1]), (p[2], p[3]), (p[0], p[3])]; U += [(p[0] + (p[2] - p[0]) * (V[q][0] + .5), p[1] + (p[3] - p[1]) * V[q][1]) for q in F_[7]] + [(p[0] + (p[2] - p[0]) * (V[q][0] + .5), p[1] + (p[3] - p[1]) * V[q][1]) for q in F_[8]]; solid(nm, V, F_, U, [BOOKM()], None, False)
    M_ = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, 'Z') @ (Matrix.Translation((0, 0, th / 2)) @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Translation((0, 0, -h / 2)) if lie else Matrix.Rotation(math.radians(tilt), 4, 'Y')) @ Matrix.Diagonal((th, dp, h, 1)); OUT_.append((LIB[nm][0], M_))
def cover(x, y, z, a, w_, h, th, i, tilt=-14, lie=False):      # a book seen from the front, standing or lying
    M_ = material('MG_covers', TEX + 'goods_covers_diff.png', rough=.3); u, v = i % 6 / 6, i // 6 % 4 / 4; nm = f'cv_{i % 24}'
    if nm not in LIB: q = [(u + .003, v + .003), (u + 1 / 6 - .003, v + .003), (u + 1 / 6 - .003, v + .247), (u + .003, v + .247)]; e = [(u + .012, v + .02), (u + .016, v + .02), (u + .016, v + .2), (u + .012, v + .2)]; V = [(x_, y_, z_) for y_ in (0, 1) for x_, z_ in ((-.5, 0), (.5, 0), (.5, 1), (-.5, 1))]; solid(nm, V, [(0, 1, 2, 3), (5, 4, 7, 6), (4, 0, 3, 7), (1, 5, 6, 2), (3, 2, 6, 7), (4, 5, 1, 0)], q + q + e + [(0, 0), (1, 0), (1, 1), (0, 1)] * 3, [M_, material('MG_pages', tint=(.86, .82, .72), rough=.9)], [0, 0, 0, 1, 1, 1], False)
    OUT_.append((LIB[nm][0], Matrix.Translation((x, y, z)) @ Euler((math.radians(-90 if lie else tilt), 0, math.radians(a)), 'XYZ').to_matrix().to_4x4() @ (Matrix.Translation((0, -th, -h / 2)) if lie else Matrix()) @ Matrix.Diagonal((w_, th, h, 1))))
def shelfbooks(P0, dx, L_, z, a, H_):      # one shelf: rows of backs, a leaning one, a lying pile, a few covers turned to the front, sometimes a gap
    s = .01; d = Vector((dx[0], dx[1], 0)); n_ = Vector((dx[1], -dx[0], 0)); at = lambda t, o: P0 + d * t + n_ * o; f = .92
    while s < L_ - .06:
        r = g.random()
        if r < .70:
            i0 = int(g.integers(96)); set_ = g.random() < .3; h0 = float(g.uniform(.19, min(.27, H_ - .05)))
            for k in range(int(g.integers(5, 16))):
                th = .022 if set_ else float(g.uniform(.011, .040))
                if s + th > L_ - .01: break
                p = at(s + th / 2, .165 + g.uniform(-.008, .004)); book(p.x, p.y, z, a, th * .98, h0 if set_ else float(min(H_ - .03, h0 * g.uniform(.86, 1.12))), .145, i0 if set_ else int(g.integers(96))); s += th
        elif r < .84 and s < L_ - .26: zz = z; [(lambda p, th: (book(p.x, p.y, zz + 0, a + g.uniform(-5, 5), th, .215, .15, int(g.integers(96)), True)))(at(s + .12, .165), .0) for _ in ()]; n = int(g.integers(3, 7)); zz = z; p = at(s + .12, .165); ths = g.uniform(.014, .032, n); [(book(p.x, p.y, z + float(ths[:j].sum()), a + g.uniform(-5, 5), float(ths[j]), .215, .15, int(g.integers(96)), True)) for j in range(n) if ths[:j + 1].sum() < H_ - .03]; s += .25
        elif s < L_ - .18: p = at(s + .085, .13); cover(p.x, p.y, z, a, .145, min(.215, H_ - .03), .018, int(g.integers(24)), -9); s += .17
        else: s += .05
def r_books(w, D, name):      # white shelves to the ceiling full of books and school things, piles on a table, covers in the window
    H = HT[0]; L_, R_ = -w / 2, w / 2; wl, oak = whitep(), oakl(); shell(w, D, surf('laminate_floor_02', .45, (1.0, .93, .84)), wl, wl, wl, ceil=whitep()); d0, d1, pn = front(w); stickers(w, pn); lq = lacq(); ye = D - 1.4; K = have(['Olive_Kids_Dinosaur_Land_Sidekick', 'Olive_Kids_Birdie_Sidekick', 'Olive_Kids_Trains', 'Jansport']); [gso(k, tris=5000) for k in K]; PC = have(['Olive_Kids_Paisley_Pencil', 'Olive_Kids_Robots_Pencil', 'Olive_Kids_Butterfly_Garden_Pencil', 'Horse_Dreams', 'Big_Dot_Pink', 'Big_Dot_Aqua', 'Pinwheel', 'Wishbone']); [gso(k, tris=1500) for k in PC]
    zs = [.10, .44, .76, 1.08, 1.40, 1.72, 2.04]
    for side, X in ((-1, L_), (1, R_)):
        y0 = 1.0; n = max(1, round((ye - y0) / .95)); bw = (ye - y0) / n; x_ = sorted((X, X - side * .28))
        for i in range(n + 1): board(lq, *x_, y0 + bw * i - .014, y0 + bw * i + .014, 0, 2.42, False, .003)
        board(lq, *x_, y0 - .02, ye + .02, 2.40, 2.46, False, .006); board(lq, *x_, y0, ye, 0, .08, False, .002)
        for i in range(n):
            for j, z in enumerate(zs):
                board(lq, *x_, y0 + bw * i + .014, y0 + bw * (i + 1) - .014, z - .022, z, False, .002); sp = (zs + [2.40])[j + 1] - z - .03; a = 90 if side < 0 else -90; P0 = Vector((X, y0 + bw * i + .02 if side < 0 else y0 + bw * (i + 1) - .02, 0)); d = (0, 1) if side < 0 else (0, -1); ln = bw - .04
                if (i + (side > 0)) % 3 == 1 and j in (2, 3) and PC: t = .12; 
                if (i + (side > 0)) % 3 == 1 and j in (2, 3) and PC:
                    while t < ln - .08: k = PC[int(g.integers(len(PC)))]; q = LIB['gso_' + k][1]; m_ = int(g.integers(1, 4)); [put('gso_' + k, X - side * .16, P0.y + d[1] * t, z + q[2] * .9 * c, a + g.uniform(-9, 9), min(1, .24 / max(q[:2]))) for c in range(m_) if q[2] * (c + 1) < sp]; t += min(.24, float(q[0])) + .03
                else: shelfbooks(P0 - Vector((side * .0, 0, 0)), d, ln, z, a, sp)
            K and [put('gso_' + K[int(g.integers(len(K)))], X - side * .17, y0 + bw * (i + f), 2.46, (90 if side < 0 else -90) + g.uniform(-14, 14), .95) for f in (.27, .73)]
    i = int(g.integers(24))      # window: sloping covers on two steps, behind the glass
    for a_, b_, _, _ in pn[:-1]:
        for y, h in ((.62, .62), (.36, .40)):
            board(oak, a_ + .03, b_ - .03, y - .10, y + .14, h - .03, h, False, .004); [board(oak, x - .014, x + .014, y - .08, y + .12, 0, h - .03, True, .002) for x in (a_ + .06, b_ - .06)]; x = a_ + .13
            while x < b_ - .1: bw_ = float(g.uniform(.13, .17)); cover(x, y, h, g.uniform(-7, 7), bw_, bw_ * 1.45, float(g.uniform(.01, .03)), i, -17); g.random() < .5 and tag(x + .05, y - .07, h); i += 1; x += bw_ + float(g.uniform(.02, .06))
        x = a_ + .18
        while x < b_ - .15: [cover(x + g.uniform(-.006, .006), .30, .024 * c, g.uniform(-5, 5), .16, .23, .022, i, 0, True) for c in range(int(g.integers(3, 8)))]; i += 1; x += .2
    tw = min(1.1, w - 1.7)
    if tw > .45:
        for y in np.arange(1.7, ye - 1.5, 2.1):      # tables with piles
            board(oak, -tw / 2, tw / 2, y, y + 1.4, .71, .75, False, .006); [board(oak, x - .025, x + .025, q - .025, q + .025, 0, .71, True, .003) for x in (-tw / 2 + .06, tw / 2 - .06) for q in (y + .06, y + 1.34)]; board(oak, -tw / 2 + .04, tw / 2 - .04, y + .05, y + 1.35, .2, .225, False, .003)
            for z, ns in ((.75, (2, 9)), (.225, (5, 14))):
                for x in np.arange(-tw / 2 + .11, tw / 2 - .07, .185):
                    for q in np.arange(y + .14, y + 1.32, .262): t = float(g.uniform(.014, .03)); k = int(g.integers(24)); [cover(x + g.uniform(-.005, .005), q + g.uniform(-.005, .005), z + t * c, g.uniform(-4, 4), .155, .225, t, k, 0, True) for c in range(int(g.integers(*ns)))]
            cover(0, y + .7, .95, 0, .16, .24, .02, int(g.integers(24)), -10)
    for z in zs + [2.36]: board(lq, L_ + .3, R_ - .3, D - .28, D, z - .022, z, False, .002); z < 2.3 and shelfbooks(Vector((L_ + .32, D, 0)), (1, 0), w - .64, z, 0, .29)
    text(name, 0, D - .29, 2.46, .22, black(), wmax=w * .6); counter(w, D, name, 0, min(1.5, w * .5), face=lq, top=oak); led(L_ + .3, R_ - .3, D - .29, D - .275, 2.345, 3.)
def specs():      # the scanned spectacles in other shapes and colours: the rim round each lens is bent from a circle to other outlines
    if 'sp_0' in LIB: return [k for k in LIB if k.startswith('sp_')]
    ph('round_spectacles', tris=1900 if EXPORT else 5200); me0 = LIB['ph_round_spectacles'][0]; co = np.array([v.co for v in me0.vertices]); yf = co[:, 1].min(); C = {'noir': (.02, .02, .022), 'ecaille': (.16, .065, .022), 'or': (.62, .43, .19), 'rouge': (.34, .03, .035), 'bleu': (.05, .10, .26), 'cristal': (.55, .52, .46)}
    for i, (e, sx, sz, cat, c, sun) in enumerate([(2, 1, 1, 0, 'noir', 0), (4.5, 1.12, .78, 0, 'noir', 0), (3, 1.08, .92, .25, 'ecaille', 0), (2, 1, 1, 0, 'or', 0), (4, 1.16, .70, 0, 'bleu', 0), (3, 1.12, .84, .5, 'rouge', 0), (3.4, 1.14, 1.0, .1, 'noir', 1), (2.3, 1.06, 1.05, -.2, 'or', 1), (3, 1.16, .95, .45, 'ecaille', 1), (2.6, 1.04, .94, 0, 'cristal', 0)]):
        me = me0.copy(); q = co.copy(); zc = (co[co[:, 1] < yf + .012][:, 2]).mean(); rl = .0225; cx = np.sign(co[:, 0]) * .0365; f = np.clip((yf + .030 - co[:, 1]) / .018, 0, 1); dx, dz = co[:, 0] - cx, co[:, 2] - zc; t = np.arctan2(dz, dx); k = (np.abs(np.cos(t)) ** e + np.abs(np.sin(t)) ** e) ** (-1 / e); rr = np.clip(np.hypot(dx, dz) / rl, 0, 1); k = 1 + (k - 1) * rr; nx = cx + dx * k * 1.0; nz_ = zc + dz * k * sz + cat * np.clip(dx * np.sign(cx), 0, .03) * .35 * (dz > -.004); q[:, 0] = (co[:, 0] * (1 - f) + nx * f) * sx; q[:, 2] = co[:, 2] * (1 - f) + nz_ * f; me.vertices.foreach_set('co', q.astype('f').ravel()); me.materials.clear(); me.materials.append(material('MG_frame_' + c, tint=C[c], rough=.18 if c != 'or' else .25, metal=1. if c == 'or' else 0.)); [setattr(p, 'material_index', 0) for p in me.polygons]
        if sun:
            bm = bmesh.new(); bm.from_mesh(me)
            for s in (-1, 1): vs = []; [vs.append(bm.verts.new(((s * .0365 + rl * 1.0 * math.cos(a) * (abs(math.cos(a)) ** e + abs(math.sin(a)) ** e) ** (-1 / e)) * sx, yf + .0045, zc + rl * math.sin(a) * (abs(math.cos(a)) ** e + abs(math.sin(a)) ** e) ** (-1 / e) * sz + cat * max(0, math.cos(a) * s) * rl * .35 * (math.sin(a) > -.2)))) for a in np.linspace(0, math.tau, 28, endpoint=False)]; fc = bm.faces.new(vs); fc.material_index = 1
            bm.to_mesh(me); bm.free(); me.materials.append(material('MG_sunlens', tint=(.02, .018, .02), rough=.05))
        me.update(); d = np.array([v.co for v in me.vertices]); d[:, 2].min(); me.transform(Matrix.Translation((0, 0, -float(d[:, 2].min())))); LIB[f'sp_{i}'] = (me, np.ptp(d, 0))
    return [k for k in LIB if k.startswith('sp_')]
def r_glasses(w, D, name):      # rods of spectacles on wooden panels with a picture above, eye charts at the back, white drawer blocks with trays
    H = HT[0]; L_, R_ = -w / 2, w / 2; gr = paint('grey', (.40, .39, .37), .35); oak, lq = oakl(), lacq(); shell(w, D, surf('laminate_floor_02', .45, (.62, .58, .55)), gr, gr, gr, ceil=whitep()); d0, d1, pn = front(w); stickers(w, pn); S_ = specs(); ye = D - .7; rim = material('MG_rail', tint=(.85, .85, .84), rough=.3, metal=.6)
    for side, X in ((-1, L_), (1, R_)):
        n = max(1, round((ye - 1.0) / 1.15)); bw = (ye - 1.0) / n
        for i in range(n):
            a, b = 1.0 + bw * i + .05, 1.0 + bw * (i + 1) - .05; board(oak, *sorted((X, X - side * .018)), a, b, .62, 2.02, False, .003); board(lq, *sorted((X, X - side * .34)), a, b, .06, .58, False, .004); [board(black(), *sorted((X - side * .34, X - side * .3405)), a, b, z, z + .004, bev=0) for z in (.23, .40)]; c = int(g.integers(len(S_)))
            for z in np.arange(.70, 1.98, .118):
                board(rim, *sorted((X - side * .02, X - side * .155)), a + .02, b - .02, z - .008, z, bev=.002); y = a + .10
                while y < b - .07: g.random() < .94 and put(S_[c % len(S_)], X - side * .09, y, z, (90 if side < 0 else -90) + g.uniform(-3, 3)); c += 1 if g.random() < .75 else 2; y += .152
            led(*sorted((X - side * .02, X - side * .16)), a, b, 2.03, 3.); im = int(g.integers(4)); hw = min(.66, bw - .16) / 2; board(material(f'MG_optic{im}', TEX + f'goods_optic{im}_diff.jpg', rough=.5), *sorted((X, X - side * .012)), (a + b) / 2 - hw, (a + b) / 2 + hw, 2.10, 2.10 + hw * 2, False, 0); me = OUT_[-1][0]; U = me.uv_layers['UVMap'].data
            for p in me.polygons:      # picture upright, whole
                for l in p.loop_indices: c_ = me.vertices[me.loops[l].vertex_index].co; f_ = (c_.y - (a + b) / 2 + hw) / (2 * hw); U[l].uv = (f_ if side < 0 else 1 - f_, (c_.z - 2.10) / (2 * hw))
            i % 2 == 0 and have_ph('wooden_stool_01') and i and [put(n_, X - side * .62, b, 0, 30, s_) for n_, s_ in kitset(['wooden_stool_01'], .5)]
    def tray_(x, y, z, tilt=14):
        k0 = len(OUT_); board(oak, -.30, .30, -.22, .22, 0, .02, False, .003); [board(oak, xx - .006, xx + .006, -.22, .22, .02, .055, True, .001) for xx in np.linspace(-.294, .294, 4)]; [board(oak, -.30, .30, yy - .006, yy + .006, .02, .055, False, .001) for yy in np.linspace(-.214, .214, 5)]; [put(S_[int(g.integers(len(S_)))], xx, yy + .02, .021, g.uniform(-5, 5)) for xx in (-.196, 0, .196) for yy in (-.16, -.053, .054, .16)]
        for k in range(k0, len(OUT_)): me, m = OUT_[k]; OUT_[k] = (me, Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(tilt), 4, 'X') @ m)
    for y in ((1.5, 3.2, 4.6) if w > 2.2 else ()):
        if y > D - 1.9: break
        board(lq, -.32, .32, y, y + .48, 0, .80, False, .005); [board(black(), -.315, .315, y - .0006, y, z, z + .004, bev=0) for z in (.27, .53)]; tray_(0, y + .24, .86)
    for a_, b_, _, _ in pn[:-1]:      # window
        xc = (a_ + b_) / 2; board(lq, a_ + .05, b_ - .05, .22, .62, 0, .78, False, .005); x = a_ + .18
        while x < b_ - .12: h = float(g.choice([.05, .12, .2])); board(oak, x - .07, x + .07, .32, .46, .78, .78 + h, False, .004); put(S_[int(g.integers(len(S_)))], x, .40, .78 + h, g.uniform(-16, 16)); tag(x + .05, .29, .78, 0, .045); x += .19
    poster(0, -w * .32, D - .012, .75, .58); poster(1, w * .32, D - .012, .75, .58); counter(w, D, name, 0, min(1.3, w * .42), face=lq, top=oak); text(name, 0, D - .012, 2.2, .24, whitep(), wmax=w * .55); ch = kitset(['ornate_mirror_01'], .7); ch and put(ch[0][0], 0, D - .05, 1.25, 0, ch[0][1])
def wristw(i):      # a wristwatch standing on its cushion: strap ring, steel case, printed dial under a rim
    nm = f'ww_{i}'
    if nm in LIB: return nm
    k0 = len(OUT_); T_ = [(.10, .045, .02), (.02, .02, .022), None, (.03, .05, .12), (.22, .10, .05), None][i % 6]; st = steel() if T_ is None else dyed('caban', 22., T_); cs = [steel(), brass(), steel(), material('MG_rosegold', rough=.25, metal=1., tint=(.72, .42, .33))][i % 4]; r = .0195 + .0015 * (i % 3); R_ = .027; n = 22; V, F_, U = [], [], []
    for j in range(n): t = j / n * math.tau; hw = .0095 + .0020 * math.cos(t); V += [(sx * hw, -math.cos(t) * rr * 1.0, math.sin(t) * rr * 1.18) for rr in (R_, R_ - .0028) for sx in (-1, 1)]
    for j in range(n): a, b = j * 4, (j + 1) % n * 4; F_ += [(a, a + 1, b + 1, b), (a + 3, a + 2, b + 2, b + 3), (a + 2, a, b, b + 2), (a + 1, a + 3, b + 3, b + 1)]; U += [(0, j * .1), (.1, j * .1), (.1, j * .1 + .1), (0, j * .1 + .1)] * 4
    solid(nm + 's', V, F_, U, [st]); put(nm + 's', 0, 0, .032); rod(cs, (0, -R_ + .001, .032), (0, -R_ - .0075, .032), r, 32); rod(cs, (r, -R_ - .003, .032), (r + .004, -R_ - .003, .032), .0026, 12); N = 32; u0, v0 = i % 4 / 4, .5 - (i // 4 % 2) * .5; V = [(0, 0, 0)] + [(r * .88 * math.cos(j / N * math.tau), 0, r * .88 * math.sin(j / N * math.tau)) for j in range(N)]; c = lambda p: (u0 + .125 + .122 * p[0] / (r * .88), v0 + .25 + .244 * p[2] / (r * .88)); F_ = [(0, 1 + j, 1 + (j + 1) % N) for j in range(N)]; solid(nm + 'd', V, F_, [c(V[q]) for f in F_ for q in f], [material('MG_dials', TEX + 'goods_dials_diff.png', rough=.12)], None, False); put(nm + 'd', 0, -R_ - .0078, .032)
    [rod(cs, (r * .94 * math.cos(a), -R_ - .0070, .032 + r * .94 * math.sin(a)), (r * .94 * math.cos(b), -R_ - .0070, .032 + r * .94 * math.sin(b)), .0014, 6) for a, b in [(j / 24 * math.tau, (j + 1) / 24 * math.tau) for j in range(24)]]; rod(dyed('velour_velvet', 4., (.78, .74, .66)), (-.013, 0, .032), (.013, 0, .032), .0235, 20); bm = bmesh.new(); ms = []; me = bpy.data.meshes.new(nm)
    for src, M_ in OUT_[k0:]:
        t = src.copy(); t.transform(M_); m0 = [ms.index(m) if m in ms else (ms.append(m), len(ms) - 1)[1] for m in src.materials]; [setattr(p, 'material_index', m0[p.material_index]) for p in t.polygons]; bm.from_mesh(t); bpy.data.meshes.remove(t)
    bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in ms]; del OUT_[k0:]; co = np.array([v.co for v in me.vertices]); me.transform(Matrix.Translation((0, 0, -float(co[:, 2].min())))); LIB[nm] = (me, np.ptp(co, 0)); return nm
def wallclock(x, y, z, r, i, side):      # round clock on a side wall (side -1, 1) or the back wall (0)
    nm = f'wc_{i}'; cs = [black(), brass(), oakl(), steel(), lacq()][i % 5]
    if nm not in LIB:
        k0 = len(OUT_); N = 40; u0, v0 = i % 4 / 4, .5 - (i // 4 % 2) * .5; V = [(0, 0, 0)] + [(.9 * math.cos(j / N * math.tau), 0, .9 * math.sin(j / N * math.tau)) for j in range(N)]; F_ = [(0, 1 + j, 1 + (j + 1) % N) for j in range(N)]; P_ = [(.90, -.02), (.93, -.16), (1.0, -.18), (1.05, -.10), (1.05, .10), (.9, .10)]; U = [(u0 + .125 + .122 * V[q][0] / .9, v0 + .25 + .244 * V[q][2] / .9) for f in F_ for q in f]; mi = [0] * N; b0 = len(V); V += [(a * math.cos(j / N * math.tau), b, a * math.sin(j / N * math.tau)) for a, b in P_ for j in range(N)]
        for k in range(5): F_ += [(b0 + k * N + j, b0 + k * N + (j + 1) % N, b0 + (k + 1) * N + (j + 1) % N, b0 + (k + 1) * N + j) for j in range(N)]; U += sum([[(j / N * 4, k * .1), ((j + 1) / N * 4, k * .1), ((j + 1) / N * 4, k * .1 + .1), (j / N * 4, k * .1 + .1)] for j in range(N)], []); mi += [1] * N
        solid(nm, V, F_, U, [material('MG_dials', TEX + 'goods_dials_diff.png', rough=.12), cs], mi, True); LIB[nm][0].set_sharp_from_angle(angle=.7)
    put(nm, x, y, z, {0: 0, -1: 90, 1: -90}[side], r)
def r_watches(w, D, name):      # lit glass counters along both sides, clocks covering the walls, cabinets, grandfather clock at the back
    H = HT[0]; L_, R_ = -w / 2, w / 2; wl = paint('navy', (.055, .065, .085), .35); dk = material('MG_darkwood', TEX + 'wood_cabinet_worn_long_diff.jpg', TEX + 'wood_cabinet_worn_long_nor_dx.jpg', TEX + 'wood_cabinet_worn_long_arm.jpg', (.62, .52, .46), .8); pw = paint('sand', (.80, .72, .60), .35); shell(w, D, mard(), pw, pw, pw, ceil=whitep()); d0, d1, pn = front(w); stickers(w, pn); WW = [wristw(i) for i in range(12)]; V_ = dyed('velour_velvet', 2., (.05, .08, .07)); ye = D - 1.5; G_ = pane(); dp = .50 if w > 2.2 else .36
    def cabinet(x0, x1, y0, y1, face, h=.98):      # glass case with two lit levels; face = direction of the customer: 'x' sides or 'y'
        board(dk, x0, x1, y0, y1, .06, .42, False, .005); board(black(), x0 + .02, x1 - .02, y0 + .02, y1 - .02, 0, .06, bev=0); board(V_, x0 + .01, x1 - .01, y0 + .01, y1 - .01, .42, .44, False, .002); board(brass(), x0, x1, y0, y1, h - .02, h - .008, bev=.003) if 0 else None; board(G_, x0, x1, y0, y1, h - .008, h, bev=.002); [board(G_, *q, .44, h - .01, bev=0) for q in ((x0, x0 + .005, y0, y1), (x1 - .005, x1, y0, y1), (x0, x1, y0, y0 + .005))]; [rod(brass(), (a, b, .42), (a, b, h), .006, 8) for a in (x0 + .006, x1 - .006) for b in (y0 + .006, y1 - .006)]; [rod(brass(), p, q, .006, 8) for p, q in (((x0, y0, h), (x1, y0, h)), ((x0, y1, h), (x1, y1, h)), ((x0, y0, h), (x0, y1, h)), ((x1, y0, h), (x1, y1, h)))]; board(G_, x0 + .02, x1 - .02, y0 + .02, y1 - .02, .70, .706, bev=0)
        long_y = (y1 - y0) > (x1 - x0); [led(*((x0 + .012, x0 + .022, y0 + .02, y1 - .02) if long_y else (x0 + .02, x1 - .02, y1 - .022, y1 - .012)), z, 6.) for z in (.690, h - .024)]; i = int(g.integers(12)); s1 = (y1 - y0 if long_y else x1 - x0); s2 = (x1 - x0 if long_y else y1 - y0)
        for z in (.44, .706):
            for p in np.arange(.07, s1 - .05, .082):
                for q in np.arange(.08, s2 - .05, .115):
                    if g.random() < .9: put(WW[i % 12], *((x0 + q, y0 + p) if long_y else (x0 + p, y0 + q)), z, (90 if face < 0 else -90) + g.uniform(-4, 4) if long_y else g.uniform(-6, 6), .95)
                    i += 1 if g.random() < .8 else 3
    cabinet(L_ + .05, L_ + .05 + dp, 1.1, ye, -1); w > 1.9 and cabinet(R_ - .05 - dp, R_ - .05, 1.1, ye, 1); i = int(g.integers(8))
    for side, X in ((-1, L_), (1, R_)):      # clocks on the wall
        for z in (1.36, 1.74, 2.12, 2.46):
            y = 1.1 + g.uniform(.1, .3)
            while y < ye - .1: r = float(g.uniform(.11, .175)); wallclock(X - side * .02, y + r, z + g.uniform(-.03, .03), r, i % 8 + 0, side); i += 1; y += 2 * r + float(g.uniform(.06, .16))
    GC = kitset(['vintage_grandfather_clock_01'], 2.1, 16000); GC and [put(GC[0][0], x, D - .3, 0, 0, GC[0][1]) for x in ((-w * .36, w * .36) if w > 2.4 else (-w * .34,))]; M_ = kitset(['mantel_clock_01', 'alarm_clock_01', 'vintage_pocket_watch', 'pocket_watch'], .28, 7000)
    for z in (1.3, 1.62, 1.94): board(dk, -w * .22, w * .22, D - .28, D, z - .025, z, False, .003); x = -w * .22 + .14; k = 0; led(-w * .22, w * .22, D - .27, D - .255, z + .27, 3.); M_ and [put(M_[k_ % min(2, len(M_))][0], xx, D - .14, z, g.uniform(-9, 9), M_[k_ % min(2, len(M_))][1]) for k_, xx in enumerate(np.arange(-w * .22 + .14, w * .22 - .08, .27))]
    for a_, b_, _, _ in pn[:-1]:      # window: velvet steps
        board(dk, a_ + .03, b_ - .03, .17, .68, 0, .62, False, .006)
        for j, (y, h) in enumerate(((.26, .66), (.42, .78), (.58, .90))): board(V_, a_ + .03, b_ - .03, y - .08, y + .08, .62, h, False, .006); x = a_ + .09; [(put(WW[int(g.integers(12))], xx, y, h, g.uniform(-9, 9)), g.random() < .6 and tag(xx + .03, y - .055, h, 0, .034)) for xx in np.arange(a_ + .10, b_ - .07, .105)]
        M_ and put(M_[0][0], (a_ + b_) / 2, .60, .90, 4, M_[0][1])
    text(name, 0, D - .012, 2.36, .22, brass(), wmax=w * .5); counter(w, D, name, 0, min(1.3, w * .42), face=dk, top=marb())
def rug(x, y, z, w_, l_, i, side=None, tint=(1, 1, 1)):      # a rug on the floor, or hanging on a side wall
    t = [('home_f_rug', .5), ('home_f_rug', .5), ('goods_stripes', .9), ('home_f_rug', .5)][i % 4]; tint = tint if tint != (1, 1, 1) else [(1, 1, 1), (.62, .16, .11), (1, 1, 1), (.16, .24, .40)][i % 4]; n = t[0] if os.path.exists(TEX + t[0] + '_diff.jpg') else 'home_f_rug'; m = surf(n, 1. if n == 'home_f_rug' else t[1], tint); N, M = 14, 22; V = []; 
    for a in range(M + 1):
        for b in range(N + 1): u, v = b / N - .5, a / M - .5; q = .006 * math.sin(u * 9 + i) * math.cos(v * 7) + .004; V.append((x + u * w_, y + v * l_, z + .008 + abs(q) * .6) if side is None else (x - side * (.02 + abs(q) * 2.2), y + u * w_, z + v * l_))
    F_ = [(a * (N + 1) + b, a * (N + 1) + b + 1, (a + 1) * (N + 1) + b + 1, (a + 1) * (N + 1) + b) for a in range(M) for b in range(N)]; sc = (1, 1) if n == 'home_f_rug' else (w_, l_); nm = f'rug_{len(LIB)}'; solid(nm, V, F_, [((k % (N + 1)) / N * sc[0], (k // (N + 1)) / M * sc[1]) for f in F_ for k in f], [m]); put(nm, 0, 0, 0)
def r_decor(w, D, name):      # pots, brass, lamps, rugs, mirrors, cushions: a full Moroccan home shop
    H = HT[0]; L_, R_ = -w / 2, w / 2; wl, oak = paint('chaux', (.92, .84, .72), .35), surf('wood_table_001', .9); shell(w, D, surf('herringbone_parquet', .6), wl, wl, wl); d0, d1, pn = front(w); stickers(w, pn, None); ye = D - 1.4
    P_ = kitset(['brass_vase_01', 'ceramic_vase_01', 'brass_vase_02', 'antique_ceramic_vase_01', 'brass_pot_01', 'ceramic_vase_02', 'brass_goblets', 'ceramic_vase_03', 'brass_vase_03', 'ceramic_vase_04', 'brass_candleholders', 'mantel_clock_01', 'brass_vase_04', 'wooden_bowl_01', 'brass_diya_lantern', 'carved_wooden_elephant', 'brass_pot_02', 'wooden_bowl_02', 'carved_wooden_plate', 'wooden_candlestick'], .32, 5000); Q_ = have(['Ecoforms_Plant_Container_GP16AMOCHA', 'Ecoforms_Plant_Container_S24Turquoise', 'Ecoforms_Garden_Pot', 'Ecoforms_Plant_Container_Urn_55', 'Cole_Hardware_Bowl', 'Cole_Hardware_Deep_Bowl', 'Room_Essentials_Bowl', 'Footed_Bowl', 'Now_Designs_Bowl', 'Ecoforms_Plant_Container_URN_SAN', 'Ecoforms_Plant_Container_URN_NAT']); [gso(k, tris=3000) for k in Q_]; A_ = P_ + [('gso_' + k, min(1., .28 / LIB['gso_' + k][1][2], .30 / max(LIB['gso_' + k][1][:2]))) for k in Q_]; i = int(g.integers(20))
    for side, X in ((-1, L_), (1, R_)):
        y = 1.0; j = 0 if side < 0 else 1
        while y < ye - .7:
            y1 = min(y + 1.5, ye); x_ = sorted((X, X - side * .36))
            if j % 2 == 0:
                [board(oak, *x_, q - .016, q + .016, 0, 2.3, True, .003) for q in (y, y1)]
                for z in (.10, .50, .90, 1.30, 1.70, 2.10):
                    board(oak, *x_, y, y1, z - .03, z, False, .004); led(*sorted((X - side * .335, X - side * .35)), y + .03, y1 - .03, z - .036, 2.5); q = y + .05
                    while q < y1 - .1:
                        n_, s_ = A_[i % len(A_)]; d = LIB[n_][1] * s_; i += 1 + int(g.integers(3)); b = max(float(d[0]), .10)
                        if b > .5: continue
                        if q + b > y1 - .03: break
                        put(n_, X - side * .18, q + b / 2, z, (90 if side < 0 else -90) + g.uniform(-20, 20), s_ * min(1, .33 / float(d[1]))); g.random() < .4 and tag(X - side * .32, q + b / 2, z, 90 if side < 0 else -90, .05); q += b + float(g.uniform(.02, .08))
            else: rug(X, (y + y1) / 2, 1.62, 1.25, 2.0, j + int(w * 10) + (side > 0), side); F_ = kitset(['throw_pillows_01', 'Ottoman_01', 'wicker_basket_01', 'wicker_basket_02'], .46, 7000); q = y + .3; [put(*(lambda e: (e[0], X - side * .32, y + .32 + t * .5, 0, 20 * t, e[1]))(F_[(j + t) % len(F_)])) for t in range(3)] if F_ else 0
            y = y1 + .05; j += 1
    for a_, b_, _, _ in pn[:-1]:      # window: an armchair or tall pots on a rug with a lamp
        xc, ww = (a_ + b_) / 2, b_ - a_; rug(xc, .62, 0, min(1.5, ww - .1), .85, 0); C_ = kitset(['mid_century_lounge_chair', 'modern_arm_chair_01', 'ArmChair_01'], 1.1, 14000)
        if ww > 1.1 and C_: n_, s_ = C_[int(w * 10) % len(C_)]; put(n_, xc - .15, .68, .01, 18, s_ * min(1, .8 / LIB[n_][1][0])); [put(n2, xc + .48, .55, .01, 0, s2) for n2, s2 in kitset(['side_table_01'], .6)]
        else: [put(n2, xc + dx_, .5 + dy, .01, 20, s2) for (n2, s2), dx_, dy in zip(kitset(['wicker_basket_02', 'antique_ceramic_vase_01'], .5), (-.16, .2), (0, .15))]
        i_ = 0; x = a_ + .16
        while x < b_ - .12: n_, s_ = A_[int(g.integers(len(A_)))]; put(n_, x, .20, .01, g.uniform(-20, 20), s_ * min(1, .26 / float(LIB[n_][1][0] * s_))); tag(x + .07, .11, .01); x += .29
    if w > 2.5:
        rug(0, 2.6, 0, min(1.4, w - 1.6), 2.2, 0); tb = kitset(['gallinera_table', 'coffee_table_round_01', 'round_wooden_table_01'], .8, 9000)
        if tb: n_, s_ = tb[1 % len(tb)]; top_ = float(LIB[n_][1][2]) * s_; put(n_, 0, 2.5, .012, 0, s_); [put(*(lambda e, a: (e[0], .22 * math.cos(a), 2.5 + .22 * math.sin(a), top_ + .012, 30, e[1] * .9))(A_[(i + k_) % len(A_)], k_ * 1.7)) for k_ in range(3)]
        for y in np.arange(3.9, ye - .6, 1.5): board(oak, -.35, .35, y, y + .9, .0, .55, False, .006); [put(*(lambda e: (e[0], xx, yy, .55, g.uniform(0, 360), e[1] * min(1, .28 / float(max(LIB[e[0]][1][:2]) * e[1]))))(A_[int(g.integers(len(A_)))])) for xx in (-.19, .18) for yy in (y + .2, y + .5, y + .78)]
    LT = kitset(['lantern_chandelier_01', 'Lantern_01', 'wooden_lantern_01'], .55, 7000); LT and [(put(LT[k_ % len(LT)][0], xx, yy, H - .30 - .22 * (k_ % 3) - LIB[LT[k_ % len(LT)][0]][1][2] * LT[k_ % len(LT)][1], 15 * k_, LT[k_ % len(LT)][1]), rod(black(), (xx, yy, H - .32 - .22 * (k_ % 3)), (xx, yy, H), .004, 6)) for k_, (xx, yy) in enumerate([(xx, yy) for yy in np.arange(1.3, ye, .8) for xx in ((-w * .2, w * .2) if w > 2.4 else (0,))])]
    F_ = kitset(['ornate_mirror_01', 'fancy_picture_frame_01', 'fancy_picture_frame_02', 'hanging_picture_frame_01', 'hanging_picture_frame_02'], .75, 7000); F_ and [put(F_[k_ % len(F_)][0], xx, D - .05, 1.25 + .1 * (k_ % 2), 0, F_[k_ % len(F_)][1]) for k_, xx in enumerate(np.arange(L_ + .4, R_ - .2, .75))]; text(name, 0, D - .012, 2.25, .24, brass(), wmax=w * .6); counter(w, D, name, 0, min(1.4, w * .45), face=oak, top=marb())
DISPLAY.update(cakes=r_cakes, books=r_books, glasses=r_glasses, watches=r_watches, decor=r_decor)

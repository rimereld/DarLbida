# Whole shops behind their glass, after photos of shops in Casablanca (references/shops): bright rooms 5 to 8 m deep, goods on both long walls, something in the middle, a counter with the name at the back,
# black ceiling with lines of light and spots, tall glass in thin black frames with the sliding door left open. Run by shop_goods.py. x across, +y into the shop, z 0 = floor.
LED, RNG = [], g; HT = [3.0]
def led(x0, x1, y0, y1, z, w_=6.): LED.append((x0, x1, y0, y1, z)); board(material('MG_led', tint=(1., .95, .86), glow=w_), x0, x1, y0, y1, z, z + .012, bev=0)
black = lambda: material('MG_blackmetal', TEX + 'tram_metal2_diff.png', TEX + 'tram_metal2_nor_dx.png', TEX + 'tram_metal2_arm.png', (.09, .09, .095), 1.5); blackp = lambda: surf('white_plaster_02', .4, (.045, .045, .05)); paint = lambda n, t, k=.3: material('MG_wall_' + n, TEX + 'goods_softplaster_diff.jpg', TEX + 'white_plaster_02_nor_dx.jpg', TEX + 'white_plaster_02_arm.jpg', t, k, grey=gain('goods_softplaster')); whitep = lambda: paint('white', (1., .99, .96), .35); marb = lambda: material('MG_marblewhite', TEX + 'goods_marblewhite_diff.jpg', rough=.16, scale=.42); mard = lambda: surf('marble_01', .5, (.30, .30, .31))
oakl = lambda: surf('laminate_floor_02', .55, (1.25, 1.1, .92)); lacq = lambda: material('MG_lacquerwhite', TEX + 'goods_lacquer_diff.jpg', tint=(1.02, 1.01, .99), scale=.8, rough=.28)
def text(txt, x, y, z, h, mat, a=0., deep=.02, font='Supplemental/Futura.ttc', wmax=99):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = txt; cu.font = bpy.data.fonts.load('/System/Library/Fonts/' + font, check_existing=True); cu.align_x = 'CENTER'; cu.extrude = deep / 2; cu.size = 1; o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); co = np.array([v.co for v in me.vertices]); k = min(h / np.ptp(co[:, 1]), wmax / np.ptp(co[:, 0])); me.transform(Matrix.Diagonal((k, k, 1, 1)) @ Matrix.Translation((-(co[:, 0].min() + np.ptp(co[:, 0]) / 2), -co[:, 1].min(), 0))); me.materials.clear(); me.materials.append(mat); [me.uv_layers.remove(q) for q in list(me.uv_layers)]; me.uv_layers.new(name='UVMap')
    for p in me.polygons: p.material_index = 0
    OUT_.append((me, Matrix.Translation((x, y, z)) @ Euler((math.pi / 2, 0, math.radians(a))).to_matrix().to_4x4()))
def shell(w, D, floor, left, right, back, fs=.5, ls=1., ceil=None):      # floor, walls, ceiling with lines of light and two tracks of spots
    H = HT[0]; board(floor, -w / 2, w / 2, 0, D, -.03, 0, False, 0); [board(m, x - .02, x + .02, .0, D, 0, H, r_, 0) for m, x, r_ in ((left, -w / 2 - .02, False), (right, w / 2 + .02, False))]; board(back, -w / 2, w / 2, D, D + .04, 0, H, False, 0); board(ceil or blackp(), -w / 2, w / 2, 0, D, H, H + .03, False, 0); [board(black(), x - .008, x + .008, .1, D, 0, .08, bev=.002) for x in (-w / 2 + .008, w / 2 - .008)]
    for x in ((-w * .18, w * .18) if w > 2.6 else (0,)):
        y = .9
        while y < D - .8: led(x - .022, x + .022, y, min(y + 1.5, D - .4), H - .07); board(black(), x - .03, x + .03, y - .01, min(y + 1.5, D - .4) + .01, H - .058, H - .02, bev=.002); y += 1.9
    for x in (-w * .33, w * .33):
        rod(black(), (x, .35, H - .12), (x, D - .4, H - .12), .014, 8)
        for y in np.arange(.55, D - .4, .95): d = Vector((math.copysign(.62, x), g.uniform(-.2, .2), -1)).normalized(); c = Vector((x, y, H - .20)); rod(black(), c - d * .06, c + d * .07, .034, 16); rod(material('MG_lamp', tint=(1, .9, .76), glow=30), c + d * .071, c + d * .073, .028, 16); SPOT.append((c + d * .085, d))
    if have_ph('security_camera_01'): ph('security_camera_01', tris=3000); put('ph_security_camera_01', w / 2 - .3, D - .3, H - .22, 0)
have_ph = lambda k: bool(glob.glob(SRC + 'ph_' + k + '/*.gltf'))
def front(w, door=None, leaf=True):      # thin black frames, glass to the floor, sliding door half open
    H = HT[0]; DOOR[:] = [0, 0]; B, G_ = black(), material('MG_frontglass', tint=(.9, .95, .93), glass=True); dw = 1.5 if w > 3.3 else .95; dx = (0 if w > 3.3 else w / 2 - dw / 2 - .06) if door is None else door; T = 2.35; d0, d1 = dx - dw / 2, dx + dw / 2; DOOR[:] = [d0 / w, d1 / w]; k0_ = len(OUT_); F_ = lambda x0, x1, z0, z1, y0=.0, y1=.07: board(B, x0, x1, y0, y1, z0, z1, bev=.003)
    F_(-w / 2, w / 2, H - .07, H); [F_(x, x + .05, 0, H) for x in (-w / 2, w / 2 - .05)]; [F_(a, b, 0, .09) for a, b in ((-w / 2, d0), (d1, w / 2)) if b - a > .1]; [F_(x - .025, x + .025, 0, H) for x in (d0, d1)]; F_(d0, d1, T, T + .12, -.02, .10); pn = []
    for a, b in ((-w / 2 + .05, d0 - .025), (d1 + .025, w / 2 - .05)):
        if b - a > .1: pn.append((a, b, .09, H - .07)); b - a > 1.9 and F_((a + b) / 2 - .015, (a + b) / 2 + .015, .09, H - .07)
    pn.append((d0 + .025, d1 - .025, T + .12, H - .07)); [board(G_, a, b, .03, .038, c, d, False, 0) for a, b, c, d in pn]
    if leaf:      # one leaf slid behind the window
        lw = dw / 2; x0 = d0 - lw + .12 if w > 3.3 else d0 - lw * 1.2
        for x in ([x0, d1 - .12] if w > 3.3 else [x0]): board(G_, x + .04, x + lw - .04, .095, .103, .10, T - .04, False, 0); [board(B, a, b, .085, .113, c, d, bev=.003) for a, b, c, d in ((x, x + .04, .02, T), (x + lw - .04, x + lw, .02, T), (x, x + lw, .02, .10), (x, x + lw, T - .05, T))]
    board(surf('tram_floor2', 1., (.35, .35, .36)) if 0 else surf('rough_linen', 3., (.07, .07, .075)), d0 + .1, d1 - .1, .25, 1.15, 0, .012, False, .003)
    if EXPORT: del OUT_[k0_:-1]      # in the game the frames are made to measure by shop_windows.py
    return d0, d1, pn      # door mat
def wallput(name, x, y, z, side, s=1., jit=5., mirror=False): put(name, x, y, z, (90 if side < 0 else -90) + g.uniform(-jit, jit), s, mirror=mirror)      # facing the middle of the shop
def counter(w, D, name, x=None, L=1.5, top=None, face=None):      # till with the name on its front
    x = 0 if x is None else x; y = D - 1.15; board(face or marb(), x - L / 2, x + L / 2, y, y + .55, 0, .98, False, .006); board(top or oakl(), x - L / 2 - .04, x + L / 2 + .04, y - .04, y + .62, .98, 1.03, False, .006); text(name, x, y - .004, .50, .13, black(), wmax=L * .7)
    if have_ph('CashRegister_01'): ph('CashRegister_01', tris=9000); s = min(1, .38 / LIB['ph_CashRegister_01'][1][0]); put('ph_CashRegister_01', x + L * .27, y + .3, 1.03, 180, s)
    board(black(), x - L * .2, x - L * .2 + .32, y + .28, y + .30, 1.10, 1.34, bev=.004); rod(black(), (x - L * .2 + .16, y + .31, 1.03), (x - L * .2 + .16, y + .31, 1.2), .012); rod(black(), (x - L * .2 + .16, y + .31, 1.03), (x - L * .2 + .16, y + .31, 1.04), .09, 24)
SHOE_K = ['TZX_Runner', 'Mens_Striper_Sneaker_in_White', 'Womens_Bluefish_2Eye_Boat_Shoe_in_White', 'Womens_Betty_Chukka_Boot_in_Navy', 'Womens_Betty_Chukka_Boot_in_Salt', 'Mens_Authentic_Original_Boat_Shoe_in_Navy', 'Womens_Hikerfish_Boot_in_Linen', 'Mens_Mako', 'Womens_Audrey', 'Timberland_Mens_Earthkeepers_Casco_Bay_Canvas', 'Mens_Billfish_Slip_On_in_Coffee_e8', 'Mens_Billfish_3Eye', 'Mens_Largo', 'Mens_Billfish_Slip_On_in_Tan']
DRESS_K = ['Mens_Tremont', 'Great_Jones_Wingtip_wx', 'Mens_Gold_Cup_ASV_Capetown', 'Timberland_Mens_Earthkeepers_Stormbuck_Plain', 'Great_Jones_Wingtip_kA', 'Timberland_Mens_Earthkeepers_Stormbuck_Lite']; BOOT_K = ['Tory_Burch_Kiernan', 'UGG_Classic_Tall', 'UGG_Bailey', 'Womens_Hikerfish_Boot_in_Black', 'MARTIN_WEDGE', 'Hilary', 'W_Lou', 'Tory_Burch_Sabe', 'Rayna', 'Timberland_Mens_Earthkeepers_Newmarket', 'Timberland_Mens_Earthkeepers_Stormbuck_Chukka']
LADY_K = ['Chelsea_BlkHeelPMP', 'Chelsea_lo_fl_rdheel_nQ', 'Cream_Tieks', 'Tiek_Blue', 'Rose_Garden', 'Lovestruck', 'Unmellow', 'Matte_Black', 'California_Navy', 'Metallic_Gold_Tieks', 'Sienna_Brown_Croc', 'Romantic_Blush', 'Tieks_Ballet_Flats_Electric', 'NAPA_VALLEY', 'Chelsea_lo_fl_rdheel_zA']
def kind_of(L_, tris=3600): L_ = [k for k in L_ if glob.glob(SRC + f'gso_{k}*/meshes/model.obj')]; [gso(k, shoe=True, tris=tris) for k in L_]; return L_
def wallrow(K, x, y0, y1, z, side, gap=(.25, .30), tags=.35, start=None):      # pairs along a side wall, toes to the middle
    y = y0 + .14; i = int(g.integers(99)) if start is None else start; r = math.radians(90 if side < 0 else -90)
    while y < y1 - .1: k = K[i % len(K)]; a = math.degrees(r) + g.uniform(-6, 6); pair('gso_' + k, x, y, z, a, .10); g.random() < tags and tag(x - side * .15, y + .10, z, math.degrees(r), .05); i += 1; y += float(g.uniform(*gap))
def boxes(x, y, z, a, n, cols):      # shoe boxes with lids, a little crooked
    for k in range(n):
        m = material('MG_box%02x%02x%02x' % tuple(int(v * 255) for v in cols[k % len(cols)]), TEX + 'rough_linen_diff.jpg', TEX + 'rough_linen_nor_dx.jpg', None, tuple(v * 1.6 for v in cols[k % len(cols)]), 2., rough=.6); k0 = len(OUT_); board(m, -.165, .165, -.095, .095, 0, .085, bev=.002); board(m, -.169, .169, -.099, .099, .085, .117, bev=.002); T_ = Matrix.Translation((x + g.uniform(-.008, .008), y + g.uniform(-.008, .008), z + k * .118)) @ Matrix.Rotation(math.radians(a + g.uniform(-3, 3)), 4, 'Z')
        for j in range(k0, len(OUT_)): me, q = OUT_[j]; OUT_[j] = (me, T_ @ q)
    return z + n * .118
def r_shoes(w, D, name):      # Ma Chaussure: white marble and pale shelves on the left over oak drawers, oak slats with single shoes on the right, boots and boxes in the middle
    oak = oakl(); shell(w, D, surf('laminate_floor_02', .45, (.80, .78, .76)), marb(), marb(), marb()); H = HT[0]; L_ = -w / 2; R_ = w / 2; A, B, C, E_ = kind_of(SHOE_K), kind_of(DRESS_K), kind_of(BOOT_K), kind_of(LADY_K); d0, d1, pn = front(w); stickers(w, pn, 2); ye = D - 1.5
    board(oak, L_, L_ + .46, 1.0, ye, .08, .72, False, .004); board(black(), L_, L_ + .49, .98, ye + .02, .72, .745, False, .003); [board(black(), L_ + .46, L_ + .464, y, y + .004, .10, .70, bev=0) for y in np.arange(1.9, ye, .9)]; [board(black(), L_ + .46, L_ + .475, y + .3, y + .6, z, z + .014, bev=.003) for y in np.arange(1.0, ye - .5, .9) for z in (.36, .64)]; board(black(), L_, L_ + .42, 1.0, ye, 0, .08, bev=0); wallrow(A, L_ + .30, 1.0, ye, .745, -1, (.22, .26), .5)
    for j, z in enumerate((1.08, 1.38, 1.68, 1.98)): board(oak, L_, L_ + .30, 1.0, ye, z - .025, z, False, .003); led(L_ + .262, L_ + .276, 1.02, ye - .02, z - .033, 2.5); wallrow((A, E_, A, E_)[j], L_ + .15, 1.0, ye, z, -1, (.23, .27), .35)
    [board(black(), L_, L_ + .012, y - .01, y + .01, .75, 2.3, bev=.002) for y in np.arange(1.0, ye + .1, (ye - 1.0) / max(2, round((ye - 1) / 1.1)))]
    for y in np.arange(1.0, ye - .05, .155): board(oak, R_ - .03, R_, y, y + .145, .55, H - .25, True, .003)      # slatted oak wall, one shoe of each pair on a small metal foot
    for z in np.arange(.72, 2.5, .235):
        y = 1.15 + .12 * (int(z * 10) % 2)
        while y < ye - .1: k = (B if z > 1.3 else A)[int(g.integers(len(B if z > 1.3 else A)))]; put('gso_' + k, R_ - .16, y, z, -90 + 68 + g.uniform(-4, 4) if 0 else -12 + g.uniform(-4, 4), 1.); board(black(), R_ - .22, R_ - .03, y - .05, y + .05, z - .006, z, bev=.001); y += float(g.uniform(.34, .37))
    board(oak, R_ - .42, R_, 1.0, ye, .0, .45, False, .004); cols = [(.03, .035, .07), (.55, .50, .46), (.50, .22, .26), (.06, .06, .06)]; [boxes(R_ - .2, y, .45 - .45, 90, 0, cols) for y in ()]; wallrow(E_, R_ - .22, 1.0, ye, .45, 1, (.23, .27), .5)
    y = 1.35      # the middle: boxes with a pair on each pile, then a black rack of boots
    nx = 2 if w < 3 else 3
    for r in range(3):
        for c in range(nx): x = (c - (nx - 1) / 2) * .37; t = boxes(x, y + r * .24, 0, 0, 2 + r, [[(.60, .57, .53), (.34, .22, .13)], [(.60, .57, .53)], [(.34, .22, .13), (.60, .57, .53)]][r]); k = E_[(r * 3 + c) % len(E_)]; pair('gso_' + k, x, y + r * .24, t, 0, .10)
    y = 2.5; rw = .9 if w > 3 else .7
    if D > 5:
        for x in (-rw / 2, rw / 2): [rod(black(), (x, y + q, 0), (x, y + q, 1.5), .012, 8) for q in (0, .42)]
        for j, z in enumerate((.18, .58, 1.0, 1.42)):
            board(oak, -rw / 2, rw / 2, y, y + .42, z - .025, z, False, .003)
            for q in (.12, .31): x = -rw / 2 + .17; [(pair('gso_' + (C if j < 3 else B)[(j * 5 + i * 3 + (q > .2)) % len(C if j < 3 else B)], x + i * (rw - .34) / max(1, int((rw - .06) / .27) - 1), y + q, z, 0 if q < .2 else 180, .11)) for i in range(int((rw - .06) / .27))]
    board(marb(), L_, R_, D - 1.9 if D > 5 else D - .02, D, 2.25, H, False, .002); text(name, 0, (D - 1.9 if D > 5 else D - .02) - .012, 2.25 + (H - 2.25) * .36, .20, black(), wmax=w * .6); led(L_ + .1, R_ - .1, D - 1.86, D - 1.84, 2.24, 4.)
    for z in (1.15, 1.5, 1.85): board(oak, L_ + .02, R_ - .02, D - .30, D, z - .02, z, False, .003); led(L_ + .05, R_ - .05, D - .27, D - .255, z - .028, 3.); x = L_ + .3; [pair('gso_' + C[i % len(C)] if LIB['gso_' + C[i % len(C)]][1][2] < .3 else 'gso_' + B[i % len(B)], L_ + .3 + i * .30, D - .14, z, 0, .10) for i in range(int((w - .4) / .30))]
    counter(w, D, name, 0 if w > 3 else -.1, min(1.6, w * .5))
# ---- clothes
FAB = [('jogging_melange', 5., (.52, .40, .30)), ('cotton_jersey', 9., (.75, .74, .70)), ('denim', 4., (.10, .15, .27)), ('stretch_poplin', 9., (.34, .46, .60)), ('caban', 7., (.035, .035, .04)), ('jogging_melange', 5., (.055, .065, .10)), ('cotton_jersey', 9., (.42, .05, .05)), ('poly_wool_herringbone', 3., (.28, .23, .18)), ('crepe_georgette', 8., (.16, .20, .13)), ('caban', 7., (.46, .32, .20)), ('stretch_poplin', 9., (.72, .72, .70)), ('knitted_fleece', 4., (.50, .44, .36)), ('cotton_jersey', 9., (.03, .03, .035)), ('gingham_check', 2.6, None)]
def fab(i): n, k, t = FAB[i % len(FAB)]; return (surf(n, k) if t is None else dyed(n, k, t) if os.path.exists(TEX + n + '_nor_dx.jpg') else material('MG_' + n + '_dye%02x%02x%02x' % tuple(int(v * 255) for v in t), TEX + n + '_diff.jpg', TEX + 'stretch_poplin_nor_dx.jpg', TEX + 'caban_arm.jpg', t, k, grey=gain(n)))
def worn_(key, f, trim=None, tris=12000, flat=None):      # one piece of clothing in another cloth; flat = squeezed, as it hangs on a rail
    nm = f'cl_{key}_{f}_{trim}' + ('_r' if flat else '')
    if nm in LIB: return nm
    s = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=ROOT + f'/people/SM_{key}.fbx'); o = join([q for q in bpy.data.objects if q not in s and q.type == 'MESH'])
    for i, m in enumerate(o.data.materials): b = m.name.split('.')[0]; o.data.materials[i] = material('MG_sole', TEX + 'caban_diff.jpg', TEX + 'caban_nor_dx.jpg', None, (.75, .73, .70), 3., rough=.5, grey=gain('caban')) if b == 'sole' else material('MG_button', tint=(.05, .05, .052), rough=.4) if b == 'button' else fab(trim if trim is not None and b in ('trim', 'rib', 'scarf') else f)
    o.data.transform(o.matrix_world); o.matrix_world = Matrix(); z0 = min(v.co.z for v in o.data.vertices); c = np.mean([v.co for v in o.data.vertices], 0); keep = (float(c[0]), float(c[1]), z0)
    if flat: o.data.transform(Matrix.Diagonal((.86, flat, 1, 1)))
    finish_mesh(o, nm, tris); co = np.array([v.co for v in LIB[nm][0].vertices]); LIB[nm] += (keep, z0); return nm
def dummy_man(who, x, y, z, a, top, legs, shoe=4, trim=None):      # a white glossy figure, dressed: all parts share the place they had on the body
    sx = dict(zip('45678', (.80, .70, .75, .76, .76)))[who]; M_ = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, 'Z') @ Matrix.Diagonal((sx, sx * .96, 1, 1))      # shop figures are slimmer than people
    for key, f in ((f'Man_{who}M', None), (f'Top_{who}M', top), (f'Legs_{who}M', legs), (f'Shoes_{who}M', shoe)):
        nm = f'dm_{key}_{f}'
        if nm not in LIB:
            s = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=ROOT + f'/people/SM_{key}.fbx'); o = join([q for q in bpy.data.objects if q not in s and q.type == 'MESH']); o.data.transform(o.matrix_world); o.matrix_world = Matrix(); me = o.data
            for i, m in enumerate(me.materials): b = m.name.split('.')[0]; me.materials[i] = material('MG_dummy', TEX + 'white_plaster_02_diff.jpg', None, None, (1., .99, .97), .1, rough=.2, grey=gain('white_plaster_02')) if f is None else material('MG_sole', TEX + 'caban_diff.jpg', TEX + 'caban_nor_dx.jpg', None, (.75, .73, .70), 3., rough=.5, grey=gain('caban')) if b == 'sole' else material('MG_button', tint=(.05, .05, .052), rough=.4) if b == 'button' else fab(trim if trim is not None and b == 'trim' else f)
            if f is None:      # no head: cut flat through the neck
                bm = bmesh.new(); bm.from_mesh(me); cz = max(v.co.z for v in bm.verts) - .245; bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, cz), plane_no=(0, 0, 1), clear_outer=True); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary and min(v.co.z for v in e.verts) > cz - .01]); bm.to_mesh(me); bm.free()
            if not me.uv_layers: me.uv_layers.new(name='UVMap')
            n = sum(len(p.vertices) - 2 for p in me.polygons); lim = {'Man': 26000, 'Top': 40000, 'Leg': 24000, 'Sho': 8000}[key[:3]]
            if n > lim: bpy.context.view_layer.objects.active = o; m = o.modifiers.new('d', 'DECIMATE'); m.ratio = lim / n; bpy.ops.object.modifier_apply(modifier='d')
            me = o.data; me.uv_layers[0].name = 'UVMap'; me.shade_smooth(); bpy.context.scene.collection.objects.unlink(o); LIB[nm] = (me, None)
        OUT_.append((LIB[nm][0], M_))
    return
def rail(x, y0, y1, z, side, kinds, depth=.30):      # a black rail along the wall, full of clothes on hangers
    rod(black(), (x, y0, z), (x, y1, z), .013, 10); [rod(black(), (x, y, z), (x + side * depth, y, z), .010, 8) for y in (y0 + .05, y1 - .05)]; y = y0 + .10; i = int(g.integers(50))
    while y < y1 - .08:
        run = int(g.integers(2, 6)); key, f = kinds[i % len(kinds)]; nm = worn_(key, f, None, 2600, .30); d = LIB[nm][1]
        for _ in range(run):
            if y > y1 - .08: break
            h = float(d[2]); put(nm, x + g.uniform(-.01, .01), y, z - .07 - h, 90 * (1 if g.random() < .9 else -1) + g.uniform(-9, 9)); rod(steel(), (x, y, z - .10), (x, y, z + .016), .0022, 6); y += float(g.uniform(.045, .075))
        i += 1 + int(g.integers(2))
def folded(x, y, z, a, n, L_): return pile(L_, x, y, z, a, n)
def r_clothes(w, D, name):      # New Balance and Alcott: pale stone floor, black ceiling, figures on a white block by the glass, rails on both walls, oak on one side, folded things on a table
    fl = surf('large_floor_tiles_02', .5, (1.15, 1.13, 1.08)); oak = oakl(); shell(w, D, fl, whitep(), oak, whitep()); H = HT[0]; L_, R_ = -w / 2, w / 2; d0, d1, pn = front(w); stickers(w, pn, 3 if int(w * 10) % 2 else None); ye = D - 1.5; TW = [k for k in LINEN if glob.glob(SRC + f'gso_{k}*/meshes/model.obj')] + ['Threshold_Textured_Damask']; TW = [k for k in TW if glob.glob(SRC + f'gso_{k}*/meshes/model.obj')]; [gso(k, tris=2500) for k in TW]
    HAVE_ = lambda L0: [q for q in L0 if os.path.exists(ROOT + f'/people/SM_{q[0]}.fbx')]; tops = [('Top_7M', 0), ('Top_5M', 3), ('Top_4M', 5), ('Top_6M', 4), ('Top_5M', 10), ('Top_7M', 11), ('Top_6M', 7), ('Top_8M', 8), ('Top_7M', 6), ('Top_5M', 13), ('Top_4M', 9), ('Top_7M', 12)]; legs = [('Legs_5M', 2), ('Legs_7M', 4), ('Legs_6M', 7), ('Legs_4M', 9)]; tops, legs = HAVE_(tops), HAVE_(legs)
    for side, X in ((-1, L_), (1, R_)):
        y = 1.25; j = 0
        while y < ye - .6:
            y1 = min(y + 1.55, ye); [board(black(), X - side * .0 - (.012 if side > 0 else 0), X + (.012 if side < 0 else 0), q - .012, q + .012, 0, 2.5, bev=.002) for q in (y, y1)]
            if j % 3 == 1: [board(lacq(), *sorted((X, X - side * .36)), y + .02, y1 - .02, z - .025, z, False, .003) for z in (.45, .85, 1.25, 1.65)]; [folded(X - side * .18, q, z, 90, int(g.integers(3, 7)), TW) for z in (.45, .85, 1.25, 1.65) for q in np.arange(y + .24, y1 - .15, .36)]
            elif j % 3 == 0: rail(X - side * .30, y + .03, y1 - .03, 1.92, side, tops)
            else: rail(X - side * .30, y + .03, y1 - .03, 2.0, side, tops[3:]); rail(X - side * .30, y + .03, y1 - .03, .98, side, legs)
            board(lacq(), *sorted((X, X - side * .36)), y, y1, 2.18, 2.205, False, .003); led(*sorted((X - side * .30, X - side * .315)), y + .03, y1 - .03, 2.172, 3.); [folded(X - side * .18, q, 2.205, 90, int(g.integers(2, 5)), TW) for q in np.arange(y + .25, y1 - .1, .5) if g.random() < .7]; y = y1 + .03; j += 1
    figs = [('7', 11, 2, 11), ('6', 4, 7, None), ('8', 8, 4, None), ('4', 5, 2, None), ('7', 9, 4, None), ('6', 7, 2, None)]; figs = [f for f in figs if os.path.exists(ROOT + f'/people/SM_Man_{f[0]}M.fbx')]; k = int(w * 10) % len(figs)
    spots = [(a / 2 + b / 2, b - a) for a, b, _, _ in pn[:-1]]; n = 0      # figures behind the glass beside the door
    for xc, ww in spots:
        ww = min(ww, 1.5) - .1; board(lacq(), xc - ww / 2, xc + ww / 2, .25, 1.0, 0, .22, False, .006); m_ = 2 if ww > 1.15 else 1
        for i in range(m_): f = figs[(k + n) % len(figs)]; n += 1; dummy_man(f[0], xc + (i - (m_ - 1) / 2) * .68, .62 + .12 * (i % 2), .22, float(g.uniform(-18, 18)) + (8 if xc < 0 else -8), f[1], f[2], 4, f[3])
    tw = min(1.0, w - 2.0)
    for y in (2.1, 4.2):      # low tables in the middle
        if y > ye - 1 or tw < .5: break
        board(oak, -tw / 2, tw / 2, y, y + 1.3, .74, .78, False, .005); [rod(black(), (x, q, 0), (x, q, .74), .014, 8) for x in (-tw / 2 + .05, tw / 2 - .05) for q in (y + .06, y + 1.24)]; board(oak, -tw / 2 + .04, tw / 2 - .04, y + .05, y + 1.25, .26, .285, False, .004)
        for z in (.285, .78): [folded(x, q, z, float(g.choice([0, 180])), int(g.integers(2, 6)), TW) for x in np.arange(-tw / 2 + .2, tw / 2 - .1, .36) for q in np.arange(y + .24, y + 1.2, .40)]
        tag(-tw / 2 + .1, y + .03, .78, 0, .09)
    if have_ph('potted_plant_02') and w > 3: pl = kitset(['pachira_aquatica_01'], 1.5, 16000); [put(n_, L_ + .4, D - .5, 0, 20, s_) for n_, s_ in pl]
    text(name, 0, D - .012, 2.05, .26, black(), wmax=w * .6); board(oak, -min(1.7, w * .5) / 2 - .2, min(1.7, w * .5) / 2 + .2, D - .03, D, 0, 2.45, False, .004) if 0 else None; counter(w, D, name, 0, min(1.6, w * .5), face=oak, top=marb())
DISPLAY.update(shoes=r_shoes, clothes=r_clothes)

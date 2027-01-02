# What stands in each kind of shop window (run by shop_goods.py). Arranged after photos of real shops: full shelves, things turned a little differently each time, tags everywhere, folded cloth in uneven piles.
SHOES_W = ['Chelsea_BlkHeelPMP', 'Chelsea_lo_fl_rdheel_nQ', 'Hilary', 'Tory_Burch_Sabe', 'Metallic_Gold_Tieks', 'Sienna_Brown_Croc', 'Tory_Burch_Kiernan', 'W_Lou']
SHOES_M = ['Colton_Wntr', 'Great_Jones_Wingtip_j5', 'Timberland_Mens_Earthkeepers_Casco_Bay_Suede', 'Mens_Gold_Cup_ASV_Dress', 'NAPA_VALLEY', 'Mens_Billfish_3Eye', 'Mens_Gold_Cup_ASV_Capetown', 'Mens_Billfish_Slip_On_in_Coffee_e8', 'Mens_Largo', 'MARTIN_WEDGE', 'UGG_Jena']
have = lambda L_: [k for k in L_ if glob.glob(SRC + f'gso_{k}*/meshes/model.obj')]
LINEN = ['Cole_Hardware_Dishtowel_BlueWhite', 'Cole_Hardware_Dishtowel_Stripe', 'Cole_Hardware_Dishtowel_Blue', 'Tag_Dishtowel_Waffle', 'Tag_Dishtowel_Dobby', 'Threshold_Hand_Towel', 'Room_Essentials_Kitchen_Towels']
def shoes(w):
    room(w, 'white_plaster_02', 'herringbone_parquet', wtint=(1.25, 1.18, 1.06), ws=.38); K = have(SHOES_W) + have(SHOES_M); [gso(k, shoe=True) for k in K]; i = int(g.integers(9)); y = 1.02
    for z in (.62, 1.02, 1.42, 1.82):      # glass shelves on steel rods
        board(pane(), -w / 2 + .05, w / 2 - .05, y - .16, y + .20, z, z + .010, bev=.002); x = -w / 2 + .24
        while x < w / 2 - .2: k = K[i % len(K)]; i += 1 if g.random() < .8 else 2; h = LIB['gso_' + k][1][2]; (h < .36) and (pair('gso_' + k, x, y + .01, z + .010, TURN_S + g.uniform(-14, 14)), tag(x + .11, y - .13, z + .010)); x += float(g.uniform(.31, .38))
    for x in np.linspace(-w / 2 + .1, w / 2 - .1, max(2, round(w / 1.2)) + 1): rod(steel(), (x, y + .17, 0), (x, y + .17, 2.3), .008); [rod(steel(), (x, y + .17, z - .006), (x, y - .14, z - .006), .005) for z in (.62, 1.02, 1.42, 1.82)]
    oak = surf('wood_table_001', .9); x = -w / 2 + .12
    while x < w / 2 - .35:      # blocks of different height in front
        b, h = float(g.uniform(.38, .62)), float(g.choice([.10, .18, .30])); b = min(b, w / 2 - .1 - x); y0 = .16 + float(g.uniform(0, .08)); board(oak, x, x + b, y0, y0 + .42, 0, h); k = K[i % len(K)]; i += 3; pair('gso_' + k, x + b / 2, y0 + .2, h, TURN_S + g.uniform(-25, 25)); tag(x + b - .07, y0 + .05, h); x += b + float(g.uniform(.03, .12))
TURN_S = 0
def dummy(x, y, a, top, z0=0.):      # wooden neck cap and steel foot of a shop bust
    n = material('MG_linenbust', TEX + 'rough_linen_diff.jpg', TEX + 'rough_linen_nor_dx.jpg', TEX + 'rough_linen_arm.jpg', (.95, .88, .76), 5.); w_ = surf('wood_table_001', 2.)
    rod(steel(), (x, y, z0), (x, y, top - .2), .013); rod(steel(), (x, y, z0), (x, y, z0 + .012), .15, 40); rod(n, (x, y, top - .30), (x, y, top + .03), .052, 32); rod(w_, (x, y, top + .03), (x, y, top + .05), .056, 32); rod(w_, (x, y, top + .05), (x, y, top + .085), .014, 20)
def pile(names, x, y, z, a, n):
    for _ in range(n): k = 'gso_' + names[int(g.integers(len(names)))]; s = .30 / max(LIB[k][1][:2]); put(k, x + g.uniform(-.008, .008), y + g.uniform(-.008, .008), z, a + g.uniform(-3, 3), s); z += float(LIB[k][1][2]) * s * .9
    return z
def clothes(w):
    room(w, 'plywood', 'herringbone_parquet', rot=True, wtint=(1., .90, .78)); W = ['rough_linen', 'velour_velvet', 'poly_wool_herringbone', 'caban', 'cotton_jersey', 'floral_jacquard']; n = max(1, round((w - .3) / 1.0)); S_ = [('Djellaba_S1', [('floral_jacquard', (.03, .16, .13), 2.2), ('quatrefoil_jacquard_fabric', (.50, .30, .07), 7)]), ('Top_6', [('poly_wool_herringbone', (.20, .16, .13), 1.6)]), ('Djellaba_S7', [('goods_stripes', None, 2.4), ('cotton_jersey', (.20, .11, .05), 6)]), ('Top_5', [('gingham_check', None, 2.6)]), ('Djellaba_S1', [('quatrefoil_jacquard_fabric', (.20, .02, .03), 2.5), ('floral_jacquard', (.50, .32, .10), 7)])]; S_ = S_[round(w * 7) % 5:] + S_[:round(w * 7) % 5]
    for i in range(n):
        f, m = S_[i % 5]; r = cloth(f, m, 110000); x = -w / 2 + (i + .5) * w / n + g.uniform(-.06, .06); y = .58 + .16 * (i % 2); h = float(r[1][2]); z = (1.52 - h) if h < 1.2 else .05; put(r[2], x, y, z, g.uniform(-24, 24)); dummy(x, y, 0, z + h - .05); tag(x + .2, y - .22, 0., w=.075)
    F_ = ['Chelsea_lo_fl_rdheel_nQ', 'Mens_Gold_Cup_ASV_Capetown', 'Metallic_Gold_Tieks', 'Timberland_Mens_Earthkeepers_Casco_Bay_Suede']; F_ = have(F_); [gso(k, shoe=True) for k in F_]; [pair('gso_' + F_[i % len(F_)], -w / 2 + (i + .5) * w / n + .33, .34, 0, 22) for i in range(n - 1)] if F_ else 0
    L_ = have(LINEN); [gso(k) for k in L_]; oak = surf('wood_table_001', .9); t = .62
    for x in ((-w / 2 + .32,) if w < 2.6 else (-w / 2 + .32, w / 2 - .32)):      # low table with folded cloth at the sides, behind
        board(oak, x - .28, x + .28, .98, 1.38, t - .03, t); [board(oak, x + a * .25 - .02, x + a * .25 + .02, 1.18 + b * .17 - .02, 1.18 + b * .17 + .02, 0, t - .03) for a in (-1, 1) for b in (-1, 1)]; board(oak, x - .26, x + .26, 1.0, 1.36, .22, .24); L_ and (pile(L_, x - .0, 1.17, t, 0, int(g.integers(4, 8))), pile(L_, x, 1.17, .24, 0, int(g.integers(4, 7))))
    if have(['DPC_Handmade_Hat']): gso('DPC_Handmade_Hat'); put('gso_DPC_Handmade_Hat', w / 2 - .32, .55, .0, 20)
def along(w, gap, items, y, z, a=14, tags=.5, tw=.05):      # a shelf: things side by side until it is full
    x = -w / 2 + .06; i = int(g.integers(99))
    while True:
        n, s = items[i % len(items)]; d = LIB[n][1] * s; i += 1 + int(g.integers(2)); b = max(d[0], min(d[0], d[1]))
        if x + b > w / 2 - .05: break
        put(n, x + b / 2, y + g.uniform(-.02, .02), z, g.uniform(-a, a), s); g.random() < tags and tag(x + b / 2 + g.uniform(-.03, .03), y - d[1] / 2 - .035, z, w=tw); x += b + float(g.uniform(*gap))
def step(w, mat, y0, y1, h0, h1): board(mat, -w / 2 + .02, w / 2 - .02, y0, y1, h0, h1)
def kitset(keys, hmax, tris=8000):      # things brought to a sensible height; returns [(name, scale)]
    r = []
    for k in keys:
        if not glob.glob(SRC + 'ph_' + k.split('.')[0] + '/*.gltf'): continue
        d = ph(k, tris=tris)[1]; r.append(('ph_' + k, min(1., hmax / d[2])))
    return r
def decor(w):      # lamps, brass, pottery, cushions, mirrors, baskets
    room(w, 'painted_plaster_wall', 'herringbone_parquet', wtint=(.95, .84, .70)); oak = surf('wood_table_001', .9); P_ = kitset(['brass_vase_01', 'ceramic_vase_01', 'brass_vase_02', 'antique_ceramic_vase_01', 'brass_pot_01', 'ceramic_vase_02', 'brass_goblets', 'ceramic_vase_03', 'brass_vase_03', 'ceramic_vase_04', 'brass_candleholders', 'mantel_clock_01', 'brass_vase_04', 'wooden_bowl_01'], .34); B_ = kitset(['wicker_basket_01', 'throw_pillows_01', 'wicker_basket_02', 'vintage_suitcase', 'potted_plant_04', 'Ottoman_01'], .46)
    for y0, h in ((.95, .78), (.55, .34)): step(w, oak, y0, y0 + .40, h - .035, h); [board(oak, x - .02, x + .02, y0 + .02, y0 + .38, 0, h - .035) for x in np.linspace(-w / 2 + .05, w / 2 - .05, max(2, round(w / 1.3)) + 1)]; along(w, (.05, .14), P_, y0 + .2, h)
    along(w, (.06, .25), B_, .27, 0., 25); F_ = kitset(['fancy_picture_frame_01', 'ornate_mirror_01', 'fancy_picture_frame_02', 'wall_clock'], .62); x = -w / 2 + .3
    for i in range(20):
        n, s = F_[i % len(F_)]; d = LIB[n][1] * s
        if x + d[0] > w / 2 - .1: break
        put(n, x + d[0] / 2, 1.40, 1.62 + g.uniform(-.05, .05) - d[2] / 2 + .25, 0, s); x += d[0] + float(g.uniform(.12, .25))
def books(w):
    room(w, 'white_plaster_02', 'plywood', wtint=(1.1, 1.03, .88), ws=.38); oak = surf('wood_table_001', .9); ph('book_encyclopedia_set_01', tris=14000); n = 'ph_book_encyclopedia_set_01'; d = LIB[n][1]
    for z in (.10, .48, .86, 1.24, 1.62, 2.0):
        step(w, oak, 1.05, 1.42, z - .03, z); x = -w / 2 + .05
        while x + d[0] < w / 2 - .03: put(n, x + d[0] / 2, 1.24 + g.uniform(-.01, .02), z, 0 if g.random() < .8 else 180); x += float(d[0]) + float(g.uniform(.0, .03))
    for x in np.linspace(-w / 2 + .02, w / 2 - .02, max(2, round(w / 1.0)) + 1): board(oak, x - .016, x + .016, 1.05, 1.43, 0, 2.35)
    covers(w)
def covers(w):      # new books lying and standing in front, with printed covers
    c = TEX + 'goods_covers_diff.png'; M_ = material('MG_covers', c, rough=.38); pg = material('MG_pages', tint=(.86, .82, .72), rough=.9); oak = surf('wood_table_001', .9); i = int(g.integers(24))
    for y, h in ((.78, .42), (.50, .24), (.24, .06)):
        step(w, oak, y - .14, y + .14, 0, h); x = -w / 2 + .06
        while x < w / 2 - .2:
            bw, bh, th = .135 + .03 * (i % 3), .21 + .015 * (i % 4), float(g.uniform(.012, .035)); u, v = i % 6 / 6, i // 6 % 4 / 4; a = math.radians(g.uniform(-9, 9)); T_ = Matrix.Translation((x + bw / 2, y, h)) @ Euler((math.radians(-16), 0, a)).to_matrix().to_4x4(); k0 = len(OUT_); board(pg, -bw / 2 + .002, bw / 2 - .003, .001, th, .003, bh - .003, bev=.001); board(M_, -bw / 2, bw / 2, th, th + .002, 0, bh, bev=0); board(M_, -bw / 2 - .001, -bw / 2 + .001, 0, th, 0, bh, bev=0); card(M_, 0, -.0005, 0, bw, bh, 0, 0, (u + .002, v + .002, u + 1 / 6 - .002, v + .248), True)
            for k in range(k0, len(OUT_)): me, m = OUT_[k]; OUT_[k] = (me, T_ @ m)
            g.random() < .5 and tag(x + bw - .02, y - .09, h); x += bw + float(g.uniform(.02, .07)); i += 1
def jewel(w, keys, hmax, back):      # watches or glasses on cloth steps
    room(w, back, 'plywood', wtint=(.30, .25, .22)); V_ = dyed('velour_velvet', 2., (.035, .012, .016) if 'watch' in keys[0] else (.45, .41, .35)); I_ = [(n, s) for n, s in kitset(keys, hmax, 9000)]
    for i in range(5): y, h = .16 + i * .17, .42 + i * .15; step(w, V_, y, y + .17, 0, h); along(w, (.05, .10), I_, y + .085, h, 22, .8, .035)
    F_ = kitset(['fancy_picture_frame_02', 'ornate_mirror_01'], .7); [put(F_[i % len(F_)][0], x, 1.40, 1.45, 0, F_[i % len(F_)][1]) for i, x in enumerate(np.linspace(-w / 2, w / 2, max(1, round(w / 1.4)) + 2)[1:-1])]
def watches(w): jewel(w, ['digital_wrist_watch', 'vintage_pocket_watch', 'pocket_watch'], .09, 'wood_cabinet_worn_long')
def glasses(w):      # optician: spectacles on glass shelves at eye height, pottery and a plant on an oak bench below
    room(w, 'white_plaster_02', 'herringbone_parquet', wtint=(1.25, 1.2, 1.1), ws=.38); oak = surf('wood_table_001', .9); I_ = kitset(['round_spectacles'], .06, 9000); F_ = kitset(['fancy_picture_frame_02', 'ornate_mirror_01'], .6); y = .55
    for z in (.86, 1.12, 1.38, 1.64): board(pane(), -w / 2 + .05, w / 2 - .05, y - .12, y + .14, z, z + .010, bev=.002); along(w, (.06, .13), I_, y, z + .010, 16, .7, .04)
    for x in np.linspace(-w / 2 + .1, w / 2 - .1, max(2, round(w / 1.2)) + 1): rod(steel(), (x, y + .12, .45), (x, y + .12, 2.0), .007); [rod(steel(), (x, y + .12, z - .006), (x, y - .10, z - .006), .005) for z in (.86, 1.12, 1.38, 1.64)]
    step(w, oak, .25, .80, .41, .45); [board(oak, x - .02, x + .02, .28, .77, 0, .41) for x in np.linspace(-w / 2 + .06, w / 2 - .06, max(2, round(w / 1.3)) + 1)]; along(w, (.18, .5), kitset(['potted_plant_04', 'ceramic_vase_01', 'brass_vase_02', 'wooden_bowl_01'], .26) + I_, .42, .45, 15, .2); along(w, (.25, .6), kitset(['wicker_basket_01', 'vintage_suitcase', 'wicker_basket_02'], .34), .5, 0, 18, 0)
    [put(F_[i % len(F_)][0], x, 1.40, 1.55, 0, F_[i % len(F_)][1]) for i, x in enumerate(np.linspace(-w / 2, w / 2, max(1, round(w / 1.1)) + 2)[1:-1])]
def cakes(w):      # pastry shop: cakes and croissants on glass, tea set, the room with tables behind
    room(w, 'painted_plaster_wall', 'herringbone_parquet', wtint=(1., .88, .74)); oak = surf('wood_table_001', .9); I_ = kitset(['carrot_cake', 'strawberry_chocolate_cake'], .16); C_ = kitset(['croissant'], .07)
    for y, h, L_ in ((.22, .30, C_), (.52, .48, I_), (.82, .66, I_ + C_)): step(w, oak, y - .15, y + .15, h - .04, h); [board(oak, x - .02, x + .02, y - .13, y + .13, 0, h - .04) for x in (-w / 2 + .06, 0, w / 2 - .06)]; L_ and along(w, (.03, .08) if L_ is C_ else (.06, .14), L_, y, h, 40, .35)
    T_ = kitset(['tea_set_01', 'brass_pot_01', 'ceramic_vase_02', 'potted_plant_04'], .3); step(w, oak, 1.2, 1.42, 1.20, 1.23); along(w, (.1, .25), T_, 1.31, 1.23, 20, 0); [put('ph_hanging_industrial_lamp', x, .8, TOPH[0] - LIB['ph_hanging_industrial_lamp'][1][2], 0) for x in np.linspace(-w / 2, w / 2, max(1, round(w / 1.4)) + 2)[1:-1]] if kitset(['hanging_industrial_lamp'], 9) else 0
DISPLAY = dict(shoes=shoes, clothes=clothes, decor=decor, books=books, watches=watches, glasses=glasses, cakes=cakes)

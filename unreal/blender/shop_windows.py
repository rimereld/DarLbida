# Shops in the street: vitrine(S, a, b, z0, z1, d, kind, inside) opens a shop behind a hole in the wall S: a whole room from kit/goods (blender/shop_goods.py), and a front of thin metal frames and glass made to measure. d = how far the frames stand behind
# the wall face, z0 = pavement, inside = outline of the building. Where there is no room for a shop behind the wall, or it would cut through the one round the corner, the roller shutter is down. Borrowed by street scripts; needs Buf, Side, put.
VG, VF, VT, SIZES, TAKEN = Buf(), Buf(), [], [], []; gv = np.random.default_rng(55); CV = [(.42, .05, .05), (.05, .11, .26), (.62, .58, .50), (.10, .22, .14), (.50, .30, .08), (.03, .03, .035), (.45, .22, .26), (.16, .28, .32), (.60, .44, .30), (.30, .28, .26)]
GOODS = json.load(open(ROOT + '/kit/goods/goods.json'))['meshes']; GOODS = {n: q for n, q in GOODS.items() if n.startswith('P_Shop_') and not n.endswith('_Pane')}; PANES = {n for n in json.load(open(ROOT + '/kit/goods/goods.json'))['meshes'] if n.endswith('_Pane')}; ROOMH = 3.08
NAMES_V = dict(clothes=('HWAYEJ ZWINA', 'CAFTAN LALLA', 'BOUTIQUE ZINA', 'LA MODE DYALNA', 'JELLABA W TAKCHITA', 'PRÊT À PORTER'), shoes=('SEBBAT W SAFI', 'CHAUSSURES CASA', 'SEBBAT LHOUMA', 'BELGHA W SEBBAT'), decor=('NHAS W FKHAR', 'DAR ZWINA', 'DÉCO DYALNA', 'TAPIS W NHAS'), books=('LIBRAIRIE KTABI', 'KTOUB W STYLO', 'PAPETERIE LMEDRASA'), watches=('LMAGANA', 'HORLOGERIE LWEQT'), glasses=('OPTIQUE CHOUF', 'NDADER CASA'), cakes=('HLIWAT LKHIR', 'PÂTISSERIE BNINA', 'KHOBZ W HLIWA'))
FRAMES = [(.035, .035, .038), (.035, .035, .038), (.10, .075, .055), (.36, .36, .36), (.05, .05, .055), (.60, .59, .56)]
def rooms(w, kind=None): L_ = [(abs(math.log(w / q['w'])), -q['D'], k) for k, q in GOODS.items() if kind is None or q['kind'] == kind]; e = min(x[0] for x in L_); return [(k, D) for r_, D, k in sorted(L_, key=lambda x: (round(x[0], 3), x[1])) if r_ < max(.22, e + .01)]
def kind_for(w, h, i, avoid=()): K = sorted({GOODS[k]['kind'] for k, D in rooms(w)}); K = [k for k in K if k not in avoid] or K; return K[i % len(K)]
def shutter(S, a, b, z0, z1, d):      # roller shutter down: curved slats, side rails, bottom bar with its lock
    c = [(.40, .40, .39), (.30, .33, .36), (.46, .43, .37), (.22, .27, .24)][int(gv.integers(4))]; n = int((z1 - z0 - .12) / .085)
    for i in range(n):
        z = z0 + .10 + i * .085; k = tuple(v * float(gv.uniform(.90, 1.05)) for v in c)
        for (q0, y0), (q1, y1) in zip(((0, 0), (.02, .012), (.055, .012), (.075, 0)), ((.02, .012), (.055, .012), (.075, 0), (.085, -.004))): VF.poly([S.p(a, z + q0, -d + y0), S.p(b, z + q0, -d + y0), S.p(b, z + q1, -d + y1), S.p(a, z + q1, -d + y1)], [(0, 0)] * 4, k)
    S.box(VF, a, b, z0, z0 + .10, -d - .02, -d + .025, c); [S.box(VF, x, x + .07, z0, z1, -d - .03, -d + .04, tuple(v * .8 for v in c)) for x in (a, b - .07)]; S.box(VF, a, b, z1 - .02, z1, -d - .2, -d + .05, tuple(v * .7 for v in c)); m = (a + b) / 2; S.box(VF, m - .05, m + .05, z0 + .03, z0 + .08, -d + .02, -d + .05, (.10, .10, .10))
def vitrine(S, a, b, z0, z1, d, kind, inside=None):
    w = b - a; t = S.t; pick = None; inside = inside and inside.buffer(-d - .03, join_style=2)      # stay clear of the windows and shutters round the corner
    f = lambda x, y: tuple(S.p(x, 0, -y)[:2])
    for k, D in sorted(rooms(w, kind), key=lambda q: -q[1] if min(a, S.l - b) < 6.5 else 0):      # near a corner the short room first: it leaves space for the shops of the other street
        D = -D; R_ = Polygon([f(a - .03, d + .05), f(b + .03, d + .05), f(b + .03, d + D + .08), f(a - .03, d + D + .08)])
        if (inside is None or R_.difference(inside).area < .05) and not any(R_.intersection(q).area > .01 for q in TAKEN): pick = k; TAKEN.append(R_.buffer(-.01)); break
    SIZES.append((kind, float(w), float(z1 - z0), bool(pick)))
    if not pick: shutter(S, a, b, z0, z1, d); return None
    q = GOODS[pick]; s = w / q['w']; p = S.p((a + b) / 2, z0, -d); ang = math.degrees(math.atan2(t[1], t[0])); sz = max(1., (z1 - z0 + .02) / 3.12); put(pick, p[0], p[1], z0 + .004, ang, [s, 1., sz]); VT.append((kind, pick, *[round(float(v), 2) for v in p[:2]], *[round(float(v), 2) for v in S.n[:2]], round(float(w), 2)))
    c = FRAMES[int(gv.integers(len(FRAMES)))]; B = lambda x0, x1, h0, h1, y0=.0, y1=.07: S.box(VF, a + x0, a + x1, z0 + h0, z0 + h1, -d - y1, -d - y0, tuple(v * float(gv.uniform(.93, 1.05)) for v in c)); H = z1 - z0; T = min(2.35, H - .15); d0, d1 = [(v + .5) * w for v in q['door']]; r = float(gv.uniform(0, 1)); G = []
    B(0, w, H - .07, H); [B(x, x + .05, 0, H) for x in (0, w - .05)]; [B(x0, x1, 0, .09) for x0, x1 in ((0, d0), (d1, w)) if x1 - x0 > .1]; [B(x - .025, x + .025, 0, H) for x in (d0, d1)]; B(d0, d1, T, T + .10, -.02, .10)
    for x0, x1 in ((.05, d0 - .025), (d1 + .025, w - .05)):
        if x1 - x0 > .1: G.append((x0, x1, .09, H - .07, .034)); x1 - x0 > 1.9 and B((x0 + x1) / 2 - .015, (x0 + x1) / 2 + .015, .09, H - .07)
    H - T > .2 and G.append((d0 + .025, d1 - .025, T + .10, H - .07, .034)); dw = d1 - d0      # the sliding leaves, pushed open
    for x0, x1 in (((d0 - dw / 2 + .12, d0 + .12), (d1 - .12, d1 + dw / 2 - .12)) if w > 3.3 else ((d0 - dw * .9, d0 + .1),)): G.append((x0 + .04, x1 - .04, .10, T - .04, .10)); [B(u, v, g0, g1, .085, .113) for u, v, g0, g1 in ((x0, x0 + .04, .02, T), (x1 - .04, x1, .02, T), (x0, x1, .02, .10), (x0, x1, T - .05, T))]; hx = x1 - .09 if x0 < d0 else x0 + .09; B(hx - .012, hx + .012, .85, 1.25, .04, .075)
    for x0, x1, h0, h1, y in G: P_ = lambda x, h: S.p(a + x, z0 + h, -d - y); VG.poly([P_(x0, h0), P_(x1, h0), P_(x1, h1), P_(x0, h1)], [(x0, h0), (x1, h0), (x1, h1), (x0, h1)], (1, r, .5))
    return pick
def vitrines_done(ext):
    print('SHOPS', len(VT), 'shutters down', len(SIZES) - len(VT), {k: sum(v[1] == k for v in VT) for k in GOODS}); json.dump(VT, open(OUT + '/windows.json', 'w')); emit('ShopGlassV', VG, 'M_WindowPane'); VG.f and pieces('ShopGlassV', ['ShopGlassV'], 40., False); emit('ShopFrameV', VF, 'M_ShopFrame'); VF.f and pieces('ShopFrameV', ['ShopFrameV'], 40., False)

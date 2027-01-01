"""Lkora Mall: the building of Morocco Mall in Ain Diab at real size, with invented shops. Outside and inside in one place.
/Applications/Blender.app/Contents/MacOS/Blender -b -P blender/mall.py
Real: building, dome and lagoon outlines (OpenStreetMap, maps/lkora_mall.json), aquarium 13.4 m wide and 9.3 m high, three floors. Invented: where the halls lie inside, every shop and sign.
Local frame: x = metres from the front tip along the building, y = towards the road, z up. Written to kit/places/lkora_mall in scene metres (x east, y north)."""
import json, os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); PLACE = 'lkora_mall'; P = json.load(open(ROOT + '/scripts/places.json'))[PLACE]; OUT = f'{ROOT}/kit/places/{PLACE}'; os.makedirs(OUT, exist_ok=True); KERB = .16
exec(open(f'{ROOT}/blender/place_lib.py').read())
sys.path.append(ROOT + '/.pydeps'); import bmesh, shapely, arabic_reshaper; from shapely.geometry import Polygon, Point, LineString, MultiPolygon, box as sbox; from shapely.ops import unary_union; from bidi.algorithm import get_display
O_, DX = np.array(P['axis']['origin'], float), np.array(P['axis']['dir'], float); DX /= np.hypot(*DX); DY = np.array([-DX[1], DX[0]]); TURN = math.degrees(math.atan2(DX[1], DX[0]))
def W2(p): return O_ + DX * p[0] + DY * p[1]
def loc(p): q = np.asarray(p, float) - O_; return np.array([q @ DX, q @ DY])
raw = emit
def emit(name, b, mat, smooth=0, world=False):      # local -> scene metres; smooth = angle below which edges are shaded round
    if not b.f: return
    if not world: v = np.array(b.v, float); b.v = np.c_[O_ + v[:, :1] * DX + v[:, 1:2] * DY, v[:, 2]].tolist()
    raw(name, b, mat); me = meshes[name][0].data
    if smooth: bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.002); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.set_sharp_from_angle(angle=smooth)
PROPS, LIGHTS = [], []
def put(n, x, y, z=0., rz=0., s=1.): q = W2((x, y)); PROPS.append([n, float(q[0]), float(q[1]), float(z), float(rz - (90 - TURN) if 0 else rz + TURN), s])      # turn 0 = model's +x along the building
def lamp(x, y, z, cd, r=12, c=(1, .93, .84)): q = W2((x, y)); LIGHTS.append([float(q[0]), float(q[1]), z, cd, r, list(c)])
R = random.Random(8); A, B_ = np.array([75., -6.]), np.array([187., -6.]); RA, RB = 21., 24.; C_, RC = np.array([246., -12.]), 15.; Z = [0., 5.5, 11.]; TOP = 15.8
# ------------------------------------------------ plan
mid = lambda s: -6 + 5 * math.sin(math.pi * (s - 102) / 55) if s < 157 else -6 - 6 * math.sin(math.pi * (s - 217) / 64) if s > 217 else -6
line = lambda a, b: LineString([(s, mid(s)) for s in np.linspace(a, b, 60)]); strip = lambda a, b, w: line(a, b).buffer(w, cap_style=2)
disk = lambda c, r: Point(*c).buffer(r, quad_segs=32)
hall = unary_union([disk(A, RA + 6.2), disk(B_, RB + 6.2), LineString([(6, -6), (75, -6)]).buffer(10, cap_style=2), strip(98, 162, 8.6), strip(212, 281, 8.6), disk(C_, RC + 6.2)]).buffer(6).buffer(-6)
def tongues(k):      # landings that carry the escalators
    t = []
    for c, sides_ in ((A, (1, -1)), (B_, (1,))):
        for sg in sides_:
            if k == 1: t += [(c[0] - 19.5, 10.9, c[0] - 14.4, 15.4, sg, c), (c[0] + 8.4, 14.9, c[0] + 13, 23.5, sg, c)]
            else: t += [(c[0] - 9, 14.9, c[0] - 4.1, 23.5, sg, c)]
    return unary_union([sbox(a, c[1] + min(sg * b, sg * d), e, c[1] + max(sg * b, sg * d)) for a, b, e, d, sg, c in t])
halls = unary_union([disk(A, RA), disk(B_, RB)]); atr = disk(C_, RC); tonC = {1: unary_union([sbox(C_[0] - 14, C_[1] - 12.3, C_[0] - 5.6, C_[1] - 7.7), sbox(C_[0] + 5.6, C_[1] + 7.7, C_[0] + 14, C_[1] + 12.3)]), 2: sbox(C_[0] - 14, C_[1] + 7.7, C_[0] - 5.6, C_[1] + 12.3)}; wells = unary_union([strip(109, 151, 4.3)]).buffer(-1.5).buffer(1.5, quad_segs=12)
hole = {k: unary_union([halls.difference(tongues(k)).buffer(-.4).buffer(.4), wells, atr.difference(tonC[k]).buffer(-.4).buffer(.4)]) for k in (1, 2)}; hole[3] = unary_union([halls, wells, atr])
def rings(g):
    for q in getattr(g, 'geoms', [g]): yield q
def seg(ring, st):      # points about st apart on a closed ring, counter-clockwise
    l = LineString(ring.coords) if ring.is_ccw else LineString(list(ring.coords)[::-1]); n = max(8, round(l.length / st)); return np.array([l.interpolate(i * l.length / n).coords[0] for i in range(n)])
bays = seg(hall.exterior, 8.4); HALL = Polygon(bays)
CELL = 14.
def tiles(g):      # cut along the 14 m grid, so that every piece stays small (Unreal's indirect light needs that)
    x0, y0, x1, y1 = g.bounds
    for i in range(math.floor(x0 / CELL), math.ceil(x1 / CELL)):
        for j in range(math.floor(y0 / CELL), math.ceil(y1 / CELL)):
            for q in rings(g.intersection(sbox(i * CELL, j * CELL, (i + 1) * CELL, (j + 1) * CELL))):
                if q.geom_type == 'Polygon' and q.area > .003: yield shapely.geometry.polygon.orient(q)
def slab(B, g, z, down=False, c=(1, 0, .5)):
    for q in tiles(g):
        n0 = len(B.f); B.flat([np.array(q.exterior.coords)[:-1]] + [np.array(h.coords)[:-1] for h in q.interiors], z, c)
        if down: B.f[n0:] = [f[::-1] for f in B.f[n0:]]
def sweep(B, ring, prof, c=(1, 0, .5), flip=False):      # profile [(towards the void, height)] along a ring, seen from the void
    Q = [(offset(ring, d) if d else ring, z) for d, z in prof]; u = np.r_[0, np.cumsum(np.hypot(*(np.roll(ring, -1, 0) - ring).T))]; n = len(ring); v = 0
    for (p, z0), (q, z1) in zip(Q, Q[1:]):
        dv = max(.02, float(np.hypot(*(p[0] - q[0]))), abs(z1 - z0))
        for i in range(n):
            j = (i + 1) % n; f = [(*p[j], z0), (*p[i], z0), (*q[i], z1), (*q[j], z1)]; t = [(u[i + 1], v), (u[i], v), (u[i], v + dv), (u[i + 1], v + dv)]; B.poly(f[::-1] if flip else f, t[::-1] if flip else t, c)
        v += dv
ringt = lambda B, ring, z, r, k=6: tube(B, [(*q, z) for q in np.r_[ring, ring[:2]]], r, k)
# ------------------------------------------------ floors, balconies, rails, planting, columns
OaG, OaC = Buf(), Buf(); FL, CE, WH, GL, HR, LED, LV, BK, ST, HG = [Buf() for _ in range(10)]; g3 = np.random.default_rng(3)
slab(FL, HALL, 0)
for k in (1, 2, 3):
    z = Z[k] if k < 3 else TOP; g = HALL.difference(hole[k])
    if k < 3: slab(FL, g, z)
    slab(CE, g, z - .55 if k < 3 else z, down=True)
    for q in rings(hole[k]):
        r = seg(q.exterior, .9)
        if k < 3:
            sweep(WH, r, [(0, z - .55), (.06, z - .95), (.22, z - 1.0), (.30, z - .8), (.30, z + .18), (.12, z + .24), (.0, z + .24), (.0, z)]); sweep(LED, r, [(-.35, z - .57), (-.12, z - .57)], flip=True); sweep(LED, r, [(.02, z - .62), (.05, z - .80)])
            sweep(OaG if q.contains(Point(*C_)) else GL, r, [(.16, z + .22), (.16, z + 1.15)]); ringt(HR, offset(r, .16), z + 1.18, .032)
            for i in range(0, len(r), 2): p = offset(r, .13)[i]; HR.wall(np.array([p + (-.02, -.02), p + (.02, -.02), p + (.02, .02), p + (-.02, .02)]), z + .2, z + 1.16)
        rr = offset(r, .34); e = np.roll(rr, -1, 0) - rr
        if q.area > 900 and k < 3:      # greenery hanging over the balconies of the two halls
            sweep(HG, r, [(.33, z - .62), (.40, z - .45), (.40, z + .16), (.33, z + .26), (.20, z + .27)], (.012, .028, .008)); rr = offset(r, .40)
            for i in range(len(rr)):
                dens = max(0, .5 + .5 * math.sin(i * .21 + k) + .4 * math.sin(i * .07))
                for _ in range(int(150 + 60 * dens)):
                    p = rr[i] + e[i] * g3.random(); h = z + (g3.uniform(-.68, .36) if g3.random() < .85 else -.5 - abs(g3.normal(0, .35 * dens + .05))); n = np.array([-e[i][1], e[i][0]]); n /= np.hypot(*n); o = np.array([*(p + n * g3.uniform(0, .22)), h]); a = g3.uniform(0, 6.28); d = np.array([math.cos(a) * .6, math.sin(a) * .6, -.7]); w = np.array([-math.sin(a), math.cos(a), 0]) * g3.uniform(.03, .055); l = g3.uniform(.12, .27); LV.poly([o, o + d * l * .5 + w, o + d * l, o + d * l * .5 - w], [(0, 0), (1, 0), (1, 1), (0, 1)], (1, 0, float(g3.random() * .6)))
for q in rings(hole[3]):      # columns under the balcony edges
    r = seg(q.buffer(1.5).exterior, 8.5)
    for p in r:
        if not HALL.buffer(-2).contains(Point(*p)): continue
        if q.area > 900: [lathe(WH, p, [(.42, a), (.42, b)], 24) for a, b in ((0, Z[1] - .5), (Z[1], Z[2] - .5), (Z[2], TOP))]
        elif q.contains(Point(*C_)): [lathe(OaC, p, [(.52, a), (.52, a + .12), (.46, a + .16), (.46, b)], 28, (.030, .014, .006)) for a, b in ((0, Z[1] - .5), (Z[1], Z[2] - .5), (Z[2], TOP))]
        else:      # galleries: square columns in black glass with a lit dotted panel
            S4 = [Side(a, b) for a, b in zip(*(lambda s_: (s_, np.roll(s_, -1, 0)))(np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]) * .55 + p))]
            for S in S4:
                S.quad(BK, 0, S.l, 0, TOP)
                for z in Z: S.quad(ST, .2, .9, z + .5, z + 2.0, .012, (.62, .72, .70)); S.quad(ST, .2, .9, z + 2.5, z + 4.2, .012, (.62, .72, .70))
emit('Floor', FL, 'M_MallFloor'); emit('Ceiling', CE, 'M_MallCeiling'); emit('Balcony', WH, 'M_WhitePaint', .7); emit('RailGlass', GL, 'M_GlassRail'); emit('OaRailGlass', OaG, 'M_GlassGreen'); emit('OaColumns', OaC, 'M_VCSatin', .8); emit('Handrail', HR, 'M_Steel', .9); emit('LedStrip', LED, 'M_LedPurple'); emit('Hanging', LV, 'M_PalmLeaf'); emit('Hedge', HG, 'M_VCMatte'); emit('BlackGlass', BK, 'M_BlackGloss'); emit('DottedPanels', ST, 'M_LitPanel')
# down-lights in the ceilings
DL = Buf()
for k in (1, 2, 3):
    z = (Z[k] - .55 if k < 3 else TOP) - .01; g = HALL.difference(hole[k]).buffer(-.7); x0, y0, x1, y1 = g.bounds
    for x in np.arange(x0, x1, 2.6):
        for y in np.arange(y0, y1, 2.6):
            if g.contains(Point(x, y)): DL.poly([(x + .09 * math.cos(-t), y + .09 * math.sin(-t), z) for t in np.linspace(0, 5.5, 8)], [(0, 0)] * 8)
emit('Downlights', DL, 'M_LampWarm')
# ------------------------------------------------ hall roofs: white drum, ring of daylight, dark blue ceiling with stars; glass vault over the galleries
DR, MU, SK, BL, SR, SP = [Buf() for _ in range(6)]
for c, r_, wav in ((A, RA, 0), (B_, RB, 1)):
    ring = seg(disk(c, r_).exterior, .9); sweep(DR, ring, [(0, TOP), (.25, TOP + .5), (.1, TOP + 1.6), (-.4, TOP + 2.6), (-.45, TOP + 3.0)]); H = np.linspace(0, 2 * math.pi, 73); ri = lambda h: (r_ - 5.2) + (1.6 * math.sin(3 * h) + .9 * math.sin(5 * h + 1) if wav else 0); o = lambda h: np.array([c[0] + (r_ + .4) * math.cos(h), c[1] + (r_ + .4) * math.sin(h), TOP + 3.0]); i_ = lambda h: np.array([c[0] + ri(h) * math.cos(h), c[1] + ri(h) * math.sin(h), TOP + 5.0])
    for a, b in zip(H, H[1:]):
        SK.poly([o(b), o(a), i_(a), i_(b)], [(0, 0), (1, 0), (1, 1), (0, 1)]); tube(MU, [o(a), i_(a)], .06, 6); tube(MU, [o(a), i_(b)], .035, 5)
        for t in (0, .33, .66): tube(MU, [o(a) * (1 - t) + i_(a) * t, o(b) * (1 - t) + i_(b) * t], .035 if t else .09, 5)
    HH = np.linspace(0, 2 * math.pi, 145); dome = lambda f, h: (c[0] + ri(h) * 1.05 * f * math.cos(h), c[1] + ri(h) * 1.05 * f * math.sin(h), TOP + 4.3 + 1.6 * (1 - f * f))
    for f0, f1 in zip(np.linspace(0, 1, 9), np.linspace(0, 1, 9)[1:]):
        for a, b in zip(HH, HH[1:]): BL.poly([dome(f0, b), dome(f0, a), dome(f1, a), dome(f1, b)], [(0, 0)] * 4, (1, 0, f1))
    rim = [np.array(dome(1, h)) for h in HH]
    for a, b in zip(rim, rim[1:]): BL.poly([tuple(b), tuple(a), tuple(a + (0, 0, .7)), tuple(b + (0, 0, .7))][::-1], [(0, 0)] * 4, (1, 0, 1.))
    for _ in range(520):
        f, h = math.sqrt(g3.random()) * .97, g3.uniform(0, 6.28); q = np.array(dome(f, h)) - (0, 0, .03); s = g3.choice((.018, .03, .045), p=(.6, .3, .1)); SR.poly([q + (-s, 0, 0), q + (0, s, 0), q + (s, 0, 0), q + (0, -s, 0)], [(0, 0)] * 4)
    for h in np.linspace(0, 6.28, 9)[:-1]: q = np.array(dome(.8, h)); box(SP, q[:2], .22, .22, q[2] - .75, q[2] - .35, h); tube(SP, [q, q - (0, 0, .4)], .02, 5)
    for h in np.linspace(.3, 6.58, 9)[:-1]: tube(MU, [(c[0] + (r_ - .9) * math.cos(h), c[1] + (r_ - .9) * math.sin(h), Z[2] if h % 3.14 > .4 else Z[2]), (c[0] + (r_ - .9) * math.cos(h), c[1] + (r_ - .9) * math.sin(h), TOP + 3.3)], .13, 12)
for q in rings(wells):
    ring = seg(q.exterior, .9); sweep(DR, ring, [(0, TOP), (.12, TOP + .4), (0, TOP + 1.4)]); xs = np.linspace(q.bounds[0], q.bounds[2], int((q.bounds[2] - q.bounds[0]) / 1.6)); prev = None
    for x in xs:
        cut_ = q.intersection(LineString([(x, -60), (x, 60)]))
        if cut_.is_empty or cut_.length < .3: continue
        y0, y1 = cut_.bounds[1], cut_.bounds[3]; arc = [np.array([x, (y0 + y1) / 2 - (y1 - y0) / 2 * math.cos(t), TOP + 1.4 + 1.5 * math.sin(t)]) for t in np.linspace(0, math.pi, 9)]; tube(MU, arc, .05, 6)
        if prev is not None:
            for j in range(8): SK.poly([prev[j], prev[j + 1], arc[j + 1], arc[j]], [(0, 0), (1, 0), (1, 1), (0, 1)]); tube(MU, [prev[j], arc[j]], .025, 5)
        prev = arc
emit('Drum', DR, 'M_WhitePaint', .7); emit('Mullions', MU, 'M_WhitePaint', .9); emit('SkyGlass', SK, 'M_SkyGlass'); emit('StarCeiling', BL, 'M_NightBlue', .8); emit('Stars', SR, 'M_Star'); emit('Spots', SP, 'M_BlackGloss')
RF = Buf(); drums = unary_union([disk(A, RA + .7), disk(B_, RB + .7), wells.buffer(.4), atr.buffer(.4)]); shell = HALL.buffer(9.6); slab(RF, shell.difference(drums), TOP + .6); ro = seg(shell.exterior, 6.); [RF.wall(np.array([a_, b_]), -.1, TOP + .6) for a_, b_ in zip(ro, np.roll(ro, -1, 0)) if not ((a_ + b_)[0] / 2 < 6 and -17 < (a_ + b_)[1] / 2 < 5)]
for q in rings(drums): RF.wall(seg(q.exterior, .9), TOP + .6, TOP + (3.05 if q.area > 900 else 1.4))
slab(RF, shell, -.06, down=True); emit('Roof', RF, 'M_MallRoof')
# ------------------------------------------------ letters
FONT = {}; SYS = '/System/Library/Fonts/'
def letters(txt, fam=0):      # flat letter shapes one unit high, centred: [(outline triangles)], width
    if (txt, fam) in FONT: return FONT[(txt, fam)]
    ar = any('؀' <= ch <= 'ۿ' for ch in txt); cu = bpy.data.curves.new('t', 'FONT'); cu.body = get_display(arabic_reshaper.reshape(txt)) if ar else txt; cu.font = bpy.data.fonts.load(SYS + ('Supplemental/Arial Unicode.ttf' if ar else ('Supplemental/Futura.ttc', 'Avenir Next.ttc', 'Supplemental/Didot.ttc', 'Supplemental/GillSans.ttc', 'Supplemental/Copperplate.ttc')[fam % 5]), check_existing=True); cu.align_x = 'CENTER'; cu.offset = .012 if ar else .004; cu.extrude = .03
    o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V = np.array([v.co for v in me.vertices]).reshape(-1, 3); F = [tuple(p.vertices) for p in me.polygons]; bpy.data.objects.remove(o)
    V[:, 0] -= (V[:, 0].min() + V[:, 0].max()) / 2; V[:, 1] -= (V[:, 1].min() + V[:, 1].max()) / 2; FONT[(txt, fam)] = (V, F, np.ptp(V[:, 0]), np.ptp(V[:, 1])); return FONT[(txt, fam)]
def write(B, S, txt, x, z, h, d, c, fam=0, wmax=9e9):
    V, F, w, hh = letters(txt, fam); k = min(h / hh, wmax / w); Q = [S.p(x + v[0] * k, z + v[1] * k, d + .03 + v[2]) for v in V]
    for f in F: B.poly([Q[i] for i in f], [(0, 0)] * len(f), c)
# ------------------------------------------------ shops
TX = json.load(open(ROOT + '/scripts/sign_texts.json')); SW, GD, SG, SL, FR, PA = [Buf() for _ in range(6)]      # walls, goods, glass, lights, frames/fascia, signs
PAL = dict(clothes=[(.05, .05, .06), (.55, .52, .46), (.16, .20, .32), (.42, .12, .10), (.30, .33, .24), (.70, .68, .64)], shoes=[(.6, .6, .6), (.10, .10, .11), (.45, .22, .10), (.55, .08, .07), (.12, .25, .45)], beauty=[(.75, .55, .52), (.70, .62, .42), (.62, .60, .66), (.30, .12, .18)], food=[(.50, .26, .10), (.62, .42, .18), (.40, .10, .07), (.65, .60, .48)], books=[(.45, .10, .08), (.10, .22, .35), (.55, .45, .20), (.16, .30, .18), (.6, .58, .5)], home=[(.55, .42, .28), (.65, .62, .56), (.25, .34, .34), (.5, .25, .15)], toys=[(.65, .10, .08), (.08, .30, .6), (.75, .55, .06), (.12, .42, .16)], tech=[(.04, .04, .045), (.55, .57, .6), (.1, .1, .12)], jewels=[(.6, .42, .12), (.10, .03, .05), (.7, .66, .6)])
GR = Buf()      # everything round or soft: shaded smooth
def grid(B, Q, c, close=False):      # quads through a grid of points
    n = len(Q[0])
    for a, b in zip(Q, Q[1:]):
        for j in range(n if close else n - 1): k = (j + 1) % n; B.poly([a[j], a[k], b[k], b[j]], [(0, 0), (1, 0), (1, 1), (0, 1)], c)
def turned(S, x, z, d, prof, c, n=12):      # a turned thing standing at (x, d)
    grid(GR, [[S.p(x + r_ * math.cos(t), z + h, d + r_ * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)] for r_, h in prof], c, True)
SHAPE = dict(shirt=[(.07, 0), (.20, -.045), (.235, -.12), (.20, -.26), (.19, -.45), (.20, -.68)], dress=[(.06, 0), (.18, -.04), (.19, -.14), (.15, -.38), (.20, -.70), (.27, -1.12)], coat=[(.08, 0), (.22, -.05), (.26, -.16), (.23, -.40), (.235, -.70), (.25, -1.0)], trousers=[(.15, 0), (.16, -.06), (.17, -.22), (.16, -.5), (.145, -.75), (.14, -.98)])
def garment(S, x, z, d, kind, c, side, r):      # hanging from (x, z, d); side = seen edge-on along the wall
    ph, am = r.uniform(0, 6.28), r.uniform(.008, .02); th = .035 if kind != 'coat' else .055
    for sg in (1, -1):
        Q = []
        for w, h in SHAPE[kind]:
            row = []
            for t in np.linspace(-1, 1, 9): u = w * t; v = sg * th * math.sqrt(max(0, 1 - t * t)) + am * min(1, -h * 2.2) * math.sin(t * 9 + ph + h * 2); row.append(S.p(x + v, z + h - .03 * abs(t) * (h == 0), d + u) if side else S.p(x + u, z + h - .03 * abs(t) * (h == 0), d + v))
            Q.append(row)
        grid(GR, Q, c)
    S.box(GR, *((x - .006, x + .006) if side else (x - .18, x + .18)), z, z + .012, *((d - .18, d + .18) if side else (d - .006, d + .006)), (.30, .22, .14)); S.box(GR, x - .004, x + .004, z, z + .07, d - .004, d + .004, (.5, .5, .5))
def folded(S, x, z, d, n, cs, r):      # a pile of folded clothes
    for i in range(n): w, l = r.uniform(.125, .14), r.uniform(.145, .165); q = z + i * .042; c = r.choice(cs); grid(GR, [[S.p(x + a * k, q + h, d + b * k) for a, b in ((-w, -l), (w, -l), (w, l), (-w, l))] for k, h in ((.94, .002), (1, .012), (1, .030), (.94, .041), (0, .042))], c, True)
def shoe(S, x, z, d, c, sole, heel, turn=1):      # toe towards the shop front
    for q, B_c in (((0, .016), sole), ((.016, 1), c)):
        Q = []
        for t in np.linspace(0, 1, 7):
            w = .030 + .018 * math.sin(math.pi * min(1, .15 + t * .8)); top = .045 + .055 * max(0, (.62 - t)) / .62 if t < .62 else .045 + .012 * (1 - t); lift = heel * max(0, .55 - t) / .55; y = d - .13 + .27 * t; lo, hi = (0, .016) if q[1] < 1 else (.016, top + .012)
            Q.append([S.p(x + w * a, z + lift + lo + (hi - lo) * b, y) for a, b in ((-1, 0), (-1.02, .45), (-.62, .95), (0, 1), (.62, .95), (1.02, .45), (1, 0))])
        grid(GR, Q, B_c); [GR.poly(e, [(0, 0)] * 7, B_c) for e in (Q[0], Q[-1])]
    GR.poly([S.p(x + .021 * math.cos(h), z + heel * max(0, .55 - (.27 + .17 * math.sin(h))) / .55 + .045 + .055 * (.62 - (.27 + .17 * math.sin(h))) / .62 + .0135, d - .13 + .27 * (.27 + .17 * math.sin(h))) for h in np.linspace(0, 6.28, 11)[:-1]], [(0, 0)] * 10, (.03, .025, .02))      # the opening for the foot
    if heel: S.box(GR, x - .008, x + .008, z, z + heel, d - .128, d - .108, sole)
def bottle(S, x, z, d, c, r):
    k, w = r.uniform(.10, .22), r.uniform(.022, .042); n = r.choice((4, 12, 12)); turned(S, x, z, d, [(0, 0), (w, .001), (w, k * .72), (w * .45, k * .82), (w * .42, k * .84)], c, n); turned(S, x, z, d, [(w * .55, k * .84), (w * .55, k * 1.08), (0, k * 1.08)], r.choice(((.03, .03, .03), (.65, .5, .22), (.7, .7, .7))), n)
def vase(S, x, z, d, c, r):
    k, w = r.uniform(.16, .34), r.uniform(.05, .10); a, b = r.uniform(.6, 1), r.uniform(.3, .8); turned(S, x, z, d, [(0, 0), (w * .6, 0), (w * a, k * .25), (w, k * .5), (w * b, k * .8), (w * b * .9, k * .92), (w * b * 1.1, k), (w * b * .8, k * .97), (w * b * .7, k * .6)], c, 16)
def ball(S, x, z, d, w, c, sq=1.): turned(S, x, z, d, [(w * math.sin(t), w * sq * (1 - math.cos(t))) for t in np.linspace(0.01, math.pi - .01, 8)], c)
def bear(S, x, z, d, k, c): ball(S, x, z, d, .10 * k, c, 1.15); ball(S, x, z + .20 * k, d, .075 * k, c); [ball(S, x + a * .06 * k, z + .32 * k, d, .026 * k, c) for a in (-1, 1)]; [ball(S, x + a * .10 * k, z + .09 * k, d + .03 * k, .035 * k, c, 1.6) for a in (-1, 1)]; [ball(S, x + a * .07 * k, z, d + .09 * k, .042 * k, c) for a in (-1, 1)]; ball(S, x, z + .23 * k, d + .065 * k, .03 * k, tuple(min(1, v * 1.5) for v in c))
def item(S, x, z, d, kind, pal, jit, r):      # one thing on a shelf; returns the room it takes
    c = jit(r.choice(pal))
    if kind == 'clothes': folded(S, x + .15, z, d, r.randint(3, 7), [c, jit(r.choice(pal)), c], r); return .33
    if kind == 'shoes': he = r.choice((0, 0, 0, .055)); so = r.choice(((.75, .74, .70), (.04, .04, .04), c)); [shoe(S, x + a, z, d, c, so, he) for a in (.055, .165)]; return .26
    if kind in ('beauty', 'jewels') and r.random() < .8: bottle(S, x + .05, z, d + r.uniform(-.05, .08), c, r); return r.uniform(.09, .13)
    if kind == 'books':
        for i in range(r.randint(4, 11)): q = r.uniform(.016, .042); S.box(GD, x, x + q, z, z + r.uniform(.19, .29), d - .10, d + r.uniform(.05, .08), jit(r.choice(pal))); x += q + .001
        return .04 + .03 * 9
    if kind == 'home': q = r.random(); (vase(S, x + .11, z, d, c, r) if q < .55 else folded(S, x + .15, z, d, r.randint(2, 5), [c], r) if q < .75 else turned(S, x + .13, z, d, [(0, 0), (.05, 0), (.10, .05), (.125, .10), (.115, .10), (.09, .05), (0, .02)], c, 16)); return .30
    if kind == 'food':
        if r.random() < .55: w = r.uniform(.04, .055); turned(S, x + .06, z, d, [(0, 0), (w, 0), (w, .11), (w * .8, .13)], c); turned(S, x + .06, z, d, [(w * .88, .13), (w * .88, .155), (0, .155)], (.6, .45, .15)); return .13
        for i in range(5): ball(S, x + .05 + (i % 3) * .075, z + (i // 3) * .05, d + .03 * (i % 2), .042, jit((.55, .30, .10)), .7)
        return .28
    if kind == 'toys': q = r.random(); (bear(S, x + .13, z, d, r.uniform(.8, 1.05), jit((.36, .20, .09))) if q < .45 else ball(S, x + .10, z, d, .09, c) if q < .65 else [S.box(GD, x + .02 + (i % 2) * .1, x + .11 + (i % 2) * .1, z + (i // 2) * .09, z + .088 + (i // 2) * .09, d - .05, d + .05, jit(r.choice(pal))) for i in range(r.randint(2, 5))]); return .29
    if kind == 'tech' and r.random() < .6: w = r.choice((.08, .20, .30)); S.box(GD, x, x + w, z + .01, z + .01 + w * .66 + .04, d - .02, d - .008, (.02, .02, .024)); S.box(GD, x + .008, x + w - .008, z + .018, z + w * .66 + .04, d - .008, d - .007, r.choice(((.05, .22, .42), (.45, .20, .30), (.12, .32, .26)))); return w + .08
    w = r.uniform(.08, .2); S.box(GD, x, x + w, z, z + r.uniform(.05, .22), d - .08, d + .08, c); return w + .03
def dummy(S, x, z, d, c, r):      # a dress form with a garment on it
    turned(S, x, z, d, [(0, .02), (.16, .02), (.16, .035), (.014, .04), (.012, .80)], (.10, .09, .085)); el = lambda pr, cc: grid(GR, [[S.p(x + a * math.cos(t), z + h, d + b * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 18, endpoint=False)] for a, b, h in pr], cc, True)
    long = r.random() < .5; el(([(.26, .22, .42), (.235, .19, .62)] if long else [(.20, .145, .76)]) + [(.185, .125, .92), (.145, .10, 1.10), (.175, .125, 1.28), (.20, .115, 1.42), (.165, .085, 1.50), (.07, .06, 1.535)], c); el([(.055, .055, 1.53), (.05, .05, 1.62), (.025, .025, 1.66), (.002, .002, 1.665)], (.62, .56, .47))
def goods(S, x0, x1, z, dep, kind):      # shelves on the back and side walls, tables and rails in the middle
    pal = PAL[kind]; r = R; wood = r.choice(((.30, .19, .10), (.62, .60, .56), (.10, .09, .085), (.42, .30, .18))); w = x1 - x0; box_ = lambda a, b, h0, h1, d0, d1, c: S.box(GD, a, b, z + h0, z + h1, d0, d1, c); jit = lambda c: tuple(min(1, max(0, v * r.uniform(.7, 1.25))) for v in c); back = -dep + .02; steel = (.35, .34, .32)
    wear = lambda: r.choice(('shirt', 'shirt', 'dress', 'coat', 'trousers')); top = 1.35 if kind == 'clothes' else 0
    hs = (1.75, 2.15) if kind == 'clothes' else (.35, .80, 1.25, 1.70, 2.15)
    for h in hs:
        box_(x0 + .3, x1 - .3, h - .035, h, back, back + .40, wood); x = x0 + .42
        while h < 2.1 + .1 * (kind == 'clothes') and x < x1 - .7: x += item(S, x, z + h, back + .20, kind, pal, jit, r) if r.random() < .9 else .2
    for x in np.linspace(x0 + .3, x1 - .34, max(2, int(w / 1.6))): box_(x, x + .035, 0, 2.2, back, back + .40, wood)
    if kind == 'clothes':
        box_(x0 + .3, x1 - .3, 1.60, 1.625, back + .24, back + .265, steel); x = x0 + .7
        while x < x1 - .7: (r.random() < .9) and garment(S, x, z + 1.54, back + .25, wear(), jit(r.choice(pal)), False, r); x += r.uniform(.44, .58)
    for side_x, sg in ((x0 + .06, 1), (x1 - .06, -1)):      # side walls: hanging rail or shelves, seen in perspective
        a, b = sorted((side_x, side_x + sg * .40))
        if kind == 'clothes':
            m = side_x + sg * .30; box_(m - .012, m + .012, 1.72, 1.745, -dep + .7, -.8, steel); d = -.95; k, c = wear(), r.choice(pal)
            while d > -dep + .75:
                if r.random() < .16: k, c = wear(), r.choice(pal)
                garment(S, m, z + 1.66, d, k, jit(c), False, r); d -= r.uniform(.085, .15)
            box_(a, b, 2.05, 2.085, -dep + .7, -.8, wood)
        else:
            T_ = Turned(S, side_x, sg)
            for h in (.35, .80, 1.25, 1.70, 2.15):
                box_(a, b, h - .035, h, -dep + .7, -.8, wood); x = .9
                while h < 2.1 and x < dep - 1.0: x += item(T_, x, z + h, .20, kind, pal, jit, r) if r.random() < .9 else .2
    for n in range(2 if w > 6 else 1):
        if w < 3.6: break
        a = r.uniform(x0 + 1.0, x1 - 2.4); d = r.uniform(-dep + 2.6, -1.9)
        if kind == 'clothes' and r.random() < .6:      # free-standing rack
            [box_(q, q + .025, 0, 1.5, d - .012, d + .012, steel) for q in (a, a + 1.4)]; [box_(q - .0, q + .025, 0, .03, d - .25, d + .25, steel) for q in (a, a + 1.4)]; box_(a, a + 1.42, 1.48, 1.505, d - .012, d + .012, steel); x = a + .10; k, c = wear(), r.choice(pal)
            while x < a + 1.35: garment(S, x, z + 1.42, d, k, jit(c), True, r); x += r.uniform(.05, .11)
            continue
        box_(a, a + 1.5, .74, .78, d - .8, d, wood); [box_(a + q, a + q + .05, 0, .74, d - e, d - e + .05, (.08, .08, .08)) for q in (.03, 1.42) for e in (.77, .08)]
        for dd in (.22, .58):
            x = a + .07
            while x < a + 1.18: x += item(S, x, z + .78, d - dd, kind, pal, jit, r) + .03
    if kind in ('clothes', 'jewels', 'shoes'):      # window: forms, or a plinth with goods
        for x in (x0 + .55, x1 - .55) + ((x0 + 1.25,) if w > 6 else ()):
            if kind == 'clothes': dummy(S, x, z, -.62, jit(r.choice(pal)), r)
            else: h = r.choice((.6, .8, 1.0)); box_(x - .22, x + .22, 0, h, -.85, -.42, (.70, .68, .64)); item(S, x - .10, z + h, -.62, kind, pal, jit, r)
class Turned:      # the same shop seen from a side wall: x runs into the shop, d away from the wall
    def __init__(s, S, x, sg): s.S, s.x, s.g = S, x, sg
    def p(s, x, z, d): return s.S.p(s.x + s.g * d, z, -x)
    def box(s, B, a, b, z0, z1, d0, d1, c): q = sorted((s.x + s.g * d0, s.x + s.g * d1)); s.S.box(B, q[0], q[1], z0, z1, -b, -a, c)
def shopbox(S, z, i):
    r = R; w = S.l; t = TX['shops'][(i * 7 + int(z)) % len(TX['shops'])]; kind = t[2]; dep = min(8.5, max(4.0, r.uniform(6, 8.5))); lo, hi = z, z + 3.2; top = (z + Z[1] - .55 if z < 10 else TOP); dark = r.random() < .5; c = (.035, .033, .032) if dark else r.choice(((.68, .66, .62), (.62, .55, .45), (.30, .20, .13), (.55, .10, .08), (.08, .16, .20))); wall = r.choice(((.70, .68, .64), (.62, .57, .50), (.16, .15, .15), (.55, .52, .48)))
    S.box(PA, 0, w, hi, z + 4.15, -.25, .06, c); S.quad(FR, 0, w, z + 4.15, top, 0)
    for a, b in ((0, .32), (w - .32, w)): S.box(BKP, a, b, lo, hi, -.3, .1)
    h = .52 if len(t[0]) < 9 else .40; write(SGN, S, t[0], w / 2, z + 3.68, h, .07, (1, .97, .9) if sum(c) < 1.2 else (.05, .05, .05), i, w - 1.2)
    m = w / 2 + r.uniform(-.8, .8); a, b = .32, w - .32
    for x0, x1 in ((a, m - 1.3), (m + 1.3, b)):
        if x1 - x0 > .3: S.quad(SG, x0, x1, lo, hi, -.12); [S.box(BKP, q - .02, q + .02, lo, hi, -.15, -.09) for q in (x0, x1)]; S.box(BKP, x0, x1, lo, lo + .10, -.16, -.08)
    P_ = S.p; f = lambda q, c_: SW.poly(q, [(0, 0), (1, 0), (1, 1), (0, 1)], c_); fl = r.choice(((.42, .28, .16), (.55, .53, .5), (.30, .20, .12))); f([P_(0, lo + .01, -dep), P_(w, lo + .01, -dep), P_(w, lo + .01, -.25), P_(0, lo + .01, -.25)], fl); f([P_(0, hi, -.2), P_(w, hi, -.2), P_(w, hi, -dep), P_(0, hi, -dep)], (.6, .59, .57)); f([P_(0, lo, -dep), P_(w, lo, -dep), P_(w, hi, -dep), P_(0, hi, -dep)], wall); f([P_(0, lo, -.2), P_(0, lo, -dep), P_(0, hi, -dep), P_(0, hi, -.2)], wall); f([P_(w, lo, -.2), P_(w, lo, -dep), P_(w, hi, -dep), P_(w, hi, -.2)], wall)
    n = max(2, int(w / 1.5))
    for k in range(n): x = w * (k + .5) / n; [SL.poly([P_(x - .3, hi - .02, -d), P_(x - .3, hi - .02, -d - .9), P_(x + .3, hi - .02, -d - .9), P_(x + .3, hi - .02, -d)], [(0, 0)] * 4) for d in (1.0, 3.2, 5.4) if d + 1 < dep]
    goods(S, .1, w - .1, z, dep, kind)
BKP, SGN = Buf(), Buf(); GE = Buf(); nshop = 0
for i, (p, q) in enumerate(zip(bays, np.roll(bays, -1, 0))):
    S = Side(q, p); m = (p + q) / 2
    if m[0] < 8:      # the entrance: a glass front, two floors high
        for z in Z: S.quad(GE, 0, S.l, z, z + 4.9); [S.box(BKP, x - .04, x + .04, z, z + 4.95, -.08, .08) for x in np.linspace(0, S.l, max(2, int(S.l / 1.6)))]; S.box(BKP, 0, S.l, z + 2.6, z + 2.7, -.08, .08)
        continue
    for z in Z: shopbox(S, z, i + nshop); nshop += 1
DK = Buf(); r = np.array(HALL.exterior.coords)[:-1]
for z in Z: sweep(DK, r, [(0, z + .012), (.55, z + .012)], flip=True)      # dark stone edge along the shopfronts
emit('ShopWalls', SW, 'M_VCMatte'); emit('ShopGoods', GD, 'M_VCSatin'); emit('ShopRound', GR, 'M_VCSatin', .9); emit('ShopGlass', SG, 'M_ShopGlass'); emit('ShopLights', SL, 'M_LampShop'); emit('ShopTop', FR, 'M_WhitePaint'); emit('ShopFascia', PA, 'M_VCSatin'); emit('ShopFrames', BKP, 'M_BlackGloss'); emit('ShopSigns', SGN, 'M_SignLit'); emit('EntranceGlass', GE, 'M_ShopGlass'); emit('StoneEdge', DK, 'M_DarkStone')
# ------------------------------------------------ escalators: 30 degrees, bottom at x0, climbing towards -x
SC, SB, HB = Buf(), Buf(), Buf()
def escalator(x0, y, z0, rise=5.5, w=1.0):
    run = rise / math.tan(math.radians(30)); X = [x0 + 1.4, x0, x0 - run, x0 - run - 1.4]; path = lambda off: [(X[0], z0 + off), (X[1], z0 + off), (X[2], z0 + rise + off), (X[3], z0 + rise + off)]
    for sg in (1, -1):
        ye = y + sg * (w / 2 + .22); lo, up = path(-.95), path(.28)
        for (a, b), (c, d) in zip(zip(lo, lo[1:]), zip(up, up[1:])):
            q = [(a[0], ye, max(a[1], z0 + .02)), (b[0], ye, max(b[1], z0 + .02)), (d[0], ye, d[1]), (c[0], ye, c[1])]; t = [(a[0], a[1]), (b[0], b[1]), (d[0], d[1]), (c[0], c[1])]; SC.poly(q if sg > 0 else q[::-1], t if sg > 0 else t[::-1])
        yi = y + sg * (w / 2 + .06)
        for off0, off1, B in ((.28, 1.0, GLE),):
            g0, g1 = path(off0), path(off1)
            for (a, b), (c, d) in zip(zip(g0, g0[1:]), zip(g1, g1[1:])): B.poly([(a[0], yi, a[1]), (b[0], yi, b[1]), (d[0], yi, d[1]), (c[0], yi, c[1])], [(0, 0), (1, 0), (1, 1), (0, 1)])
        h = path(1.03); e = [(h[0][0] + .25, h[0][1] - .35), (h[0][0] + .32, h[0][1] - .15)] + h + [(h[3][0] - .32, h[3][1] - .15), (h[3][0] - .25, h[3][1] - .35)]; tube(HB, [(a, yi, b) for a, b in e], .045, 8)
        g = path(.285); [SB.poly([(a[0], min(yi, ye), a[1]), (b[0], min(yi, ye), b[1]), (b[0], max(yi, ye), b[1]), (a[0], max(yi, ye), a[1])][::-1], [(0, 0)] * 4) for a, b in zip(g, g[1:])]
    lo = path(-.95); [SB.poly([(a[0], y - w / 2 - .22, max(a[1], z0 + .02)), (b[0], y - w / 2 - .22, max(b[1], z0 + .02)), (b[0], y + w / 2 + .22, max(b[1], z0 + .02)), (a[0], y + w / 2 + .22, max(a[1], z0 + .02))], [(0, 0)] * 4) for a, b in zip(lo, lo[1:])]
    n = round(rise / .2)
    for k in range(n): x = x0 - run * k / n; zz = z0 + rise * (k + 1) / n; d = run / n; SB.poly([(x, y + w / 2, zz - rise / n), (x, y - w / 2, zz - rise / n), (x, y - w / 2, zz), (x, y + w / 2, zz)][::-1], [(0, 0)] * 4, (1, 0, .2)); SB.poly([(x, y + w / 2, zz), (x, y - w / 2, zz), (x - d, y - w / 2, zz), (x - d, y + w / 2, zz)][::-1], [(0, 0)] * 4, (1, 0, .35))
    for a, b, z in ((X[0], X[1], z0 + .01), (X[2], X[3], z0 + rise + .01)): SB.poly([(b, y - w / 2, z), (a, y - w / 2, z), (a, y + w / 2, z), (b, y + w / 2, z)], [(0, 0)] * 4, (1, 0, .4))
GLE = Buf()
for c, ss in ((A, (1, -1)), (B_, (1,))):
    for sg in ss:
        for o in (-.95, .95): escalator(c[0] - 4.8, c[1] + sg * 13.1 + o, 0); escalator(c[0] + 7.0, c[1] + sg * 17.2 + o, Z[1])
emit('EscSides', SC, 'M_Scales'); emit('EscSteps', SB, 'M_StepMetal'); emit('EscGlass', GLE, 'M_GlassRail'); emit('EscHandrail', HB, 'M_Rubber', .9)
exec(open(f'{ROOT}/blender/mall_oasis.py').read())
# ------------------------------------------------ the two planted columns of the escalator hall
CO, IV = Buf(), Buf()
for sg in (1, -1):
    p = A + (11, sg * 5.5); lathe(CO, p, [(.62, 0), (.62, 11.2), (.0, 11.2)], 24); lathe(DLT := Buf(), p, [(.2, 14.9), (.2, 15.3)], 12); emit(f'ColumnLamp{sg}', DLT, 'M_LampCool'); tube(CO, [(*p, 11.2), (*p, 15.0)], .06, 8); lamp(*p, 14.6, 5200, 40, (.85, .92, 1))
    for _ in range(9000): h = 11.4 * g3.random() ** .9; a = g3.uniform(0, 6.283); rr = .64 + abs(g3.normal(0, .22)) * (1 + .5 * math.sin(h * 2.1 + a * 2)); o = np.array([p[0] + rr * math.cos(a), p[1] + rr * math.sin(a), h]); b = a + g3.normal(0, .8); d = np.array([math.cos(b) * .75, math.sin(b) * .75, g3.uniform(-.9, .1)]); w = np.array([-math.sin(b), math.cos(b), 0]) * g3.uniform(.03, .07); l = g3.uniform(.14, .34); IV.poly([o, o + d * l * .5 + w, o + d * l, o + d * l * .5 - w], [(0, 0), (1, 0), (1, 1), (0, 1)], (1, 0, float(g3.random() * .6)))
emit('PlantColumns', CO, 'M_BlackGloss', .8); emit('Ivy', IV, 'M_PalmLeaf')
# ------------------------------------------------ aquarium
c = B_; AQ, AB, AS, AI, RO, RG = [Buf() for _ in range(6)]; ra = 6.7
lathe(AQ, c, [(ra, .7), (ra, 9.35)], 96); lathe(AS, c, [(ra + .35, 0), (ra + .35, .55), (ra + .2, .7), (ra - .3, .7)], 96); lathe(AB, c, [(ra - .3, 9.3), (ra + .05, 9.3), (ra + .75, 9.42), (ra + .85, 9.6), (ra + .85, 11.35), (ra + .6, 11.45), (ra - .2, 11.45)], 96); lathe(AB, c, [(ra - .2, 11.45), (2.5, 11.45)], 96); lathe(AI, c, [(1.7, .7), (1.7, 9.5)], 48); lathe(RG, c, [(ra + .72, 11.45), (ra + .72, 12.55)], 96); lathe(RG, c, [(2.4, 11.45), (2.4, 15.3)], 48); lathe(AB, c, [(2.55, 15.3), (2.55, 15.6), (0, 15.6)], 48); lathe(AS, c, [(1.75, 11.45), (1.75, 13.9), (0, 13.9)], 24)
q = [(c[0] + (ra + .72) * math.cos(t), c[1] + (ra + .72) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 97)]; tube(AS, [(*p, 12.58) for p in q], .035, 6); q = [(c[0] + (ra + 1.5) * math.cos(t), c[1] + (ra + 1.5) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 97)]
for z in (.45, 1.0): tube(AS, [(*p, z) for p in q], .025, 6)
for p in q[::4]: tube(AS, [(*p, 0), (*p, 1.0)], .025, 6)
for h in np.linspace(0, 6.283, 25)[:-1]: a = np.array([math.cos(h), math.sin(h)]); t = np.array([-a[1], a[0]]) * .02; o = c + a * (ra + .862); AS.poly([(*(o - t), 9.6), (*(o + t), 9.6), (*(o + t), 11.35), (*(o - t), 11.35)], [(0, 0)] * 4)      # joints of the white band
def lump(B, p, s, col, seed, n=14):      # a noisy boulder or coral head
    r = np.random.default_rng(seed); k = r.uniform(1.5, 5, (5, 3)); ph = r.uniform(0, 6.28, 5); f = lambda u: 1 + .13 * sum(math.sin(float(k[i] @ u) * (1.0 + .55 * i) + ph[i]) / (1 + .45 * i) for i in range(5)) + .05 * abs(math.sin(float(k[0] @ u) * 5 + 3 * math.sin(float(k[1] @ u) * 3))); V = [[None] * (2 * n + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        for j in range(2 * n + 1): t, a = math.pi * i / n, 2 * math.pi * (j % (2 * n)) / (2 * n); u = np.array([math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)]); V[i][j] = np.array(p) + u * np.array(s) * f(u)
    for i in range(n):
        for j in range(2 * n): v = r.uniform(.93, 1.07) * (.75 + .45 * math.cos(math.pi * i / n) ** 2); B.poly([V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]], [(j * .12, i * .12), (j * .12, i * .12 + .12), (j * .12 + .12, i * .12 + .12), (j * .12 + .12, i * .12)], tuple(min(1, x * v) for x in col))
ROCKS = []      # drawn first, then set down from the lowest up, so that every rock rests on the floor or on another rock
for i in range(70):
    h, rr, z = g3.uniform(0, 6.28), g3.uniform(2.0, 5.6), .7 + abs(g3.normal(0, 1.1)); rr = min(rr, 5.7 - z * .5); s = g3.uniform(.35, 1.1); col = [(.20, .17, .13), (.26, .20, .14), (.36, .15, .12), (.34, .25, .10), (.17, .11, .22), (.12, .24, .19)][g3.choice(6, p=(.4, .25, .1, .1, .07, .08))]; ROCKS.append([z, c[0] + rr * math.cos(h), c[1] + rr * math.sin(h), s, s * g3.uniform(.6, 1.5), col, i])
ROCKS.sort(key=lambda r: r[0]); down = []
for z, x, y, s, sz, col, i in ROCKS:
    top = max([.72] + [Z + hz * math.sqrt(1 - q) for X, Y, Z, w, hz in down if (q := ((x - X) ** 2 + (y - Y) ** 2) / (w * .85) ** 2) < 1]); z = min(z, top + sz * .35); down.append((x, y, z, s, sz)); lump(RO, (x, y, z), (s, s, sz), col, i, 22)
from mathutils.bvhtree import BVHTree; ROCK = BVHTree.FromPolygons([tuple(map(float, v)) for v in RO.v], RO.f)
for i in range(130):      # branching corals and sea fans
    h, rr, z = g3.uniform(0, 6.28), g3.uniform(3.0, 5.7), .72; hit = ROCK.ray_cast(Vector((c[0] + rr * math.cos(h), c[1] + rr * math.sin(h), 9.)), Vector((0, 0, -1)))[0]; z = max(.72, hit.z - .04) if hit else z; b = np.array([c[0] + rr * math.cos(h), c[1] + rr * math.sin(h), z]); col = [(.42, .16, .11), (.46, .31, .12), (.27, .15, .25), (.55, .50, .40), (.16, .34, .22)][g3.integers(5)]
    def branch(p, d, l, w, lev):
        q = p + d * l * .5 + g3.normal(0, .03, 3) * l; e = p + d * l; tip = tuple(min(1, v * (1 + .22 * lev)) for v in col); tube(RO, [p, q, e] + ([e + d * w * .7, e + d * w] if lev == 2 else []), [w, w * .85, w * .72] + ([w * .5, w * .05] if lev == 2 else []), 7, tip)
        if lev < 2:
            for _ in range(3 if lev else 2): n_ = d + g3.normal(0, .5, 3); n_[2] = abs(n_[2]) * .7 + .25; branch(e, n_ / np.linalg.norm(n_), l * g3.uniform(.55, .85), w * .72, lev + 1)
    for _ in range(4): d = g3.normal(0, .45, 3); d[2] = abs(d[2]) + .6; branch(b, d / np.linalg.norm(d), g3.uniform(.2, .42), g3.uniform(.03, .05), 0)
lathe(RO, c, [(6.6, .72), (0.1, .72)], 48, (.40, .34, .24))
emit('AquaGlass', AQ, 'M_AquaWater', .8); emit('AquaBand', AB, 'M_WhitePaint', .5); emit('AquaSteel', AS, 'M_Steel', .5); emit('AquaCore', AI, 'M_AquaCore', .8); emit('AquaReef', RO, 'M_Reef', 1.2); emit('AquaRail', RG, 'M_GlassRail', .8)
def fish(B, p, a, L, col, kind, r, tilt=0.):      # one fish: body along its heading a
    f, s = np.array([math.cos(a) * math.cos(tilt), math.sin(a) * math.cos(tilt), math.sin(tilt)]), np.array([-math.sin(a), math.cos(a), 0]); up = np.cross(f, s); T = lambda x, y, z: tuple(np.array(p) + f * x * L + s * y * L + up * z * L); dk = tuple(v * .45 for v in col); lt = tuple(min(1, v * 1.5 + .12) for v in col)
    if kind == 'ray':
        prof = [(.5, .02), (.42, .16), (.2, .46), (0, .62), (-.2, .34), (-.36, .08), (-.42, .015)]
        for (x0, w0), (x1, w1) in zip(prof, prof[1:]):
            for sg in (1, -1): th = lambda w: .07 * (1 - w / .7); fl = lambda w: .10 * w * w * 2; q = [T(x0, 0, .05), T(x0, sg * w0, fl(w0)), T(x1, sg * w1, fl(w1)), T(x1, 0, .05)]; B.poly(q, [(0, 0)] * 4, dk); q = [T(x0, 0, -.05), T(x0, sg * w0, fl(w0) - .005), T(x1, sg * w1, fl(w1) - .005), T(x1, 0, -.05)]; B.poly(q, [(0, 0)] * 4, (.6, .6, .58))
        B.poly([T(-.4, -.01, 0), T(-.4, .01, 0), T(-1.1, 0, .03)], [(0, 0)] * 3, dk); return
    tall, wide = dict(slim=(.13, .07), deep=(.25, .07), shark=(.11, .10))[kind]; xs = .5 - .88 * np.linspace(0, 1, 17) ** 1.25; hh = lambda x: max(0, (.5 - x) / .3) ** .55 if x > .2 else 1 - .86 * ((.2 - x) / .58) ** 1.5; bend = lambda x: .05 * math.sin(x * 5 + r); K = 14
    def tone(m, x): a = min(1, max(0, (m + .5) / 1.0)); q = tuple(l * (1 - a) + (c_ * (1 - (a - .5) * 2) + k_ * (a - .5) * 2 if a > .5 else c_) * a for l, c_, k_ in zip(lt, col, dk)); return tuple(v * (.55 if kind == 'deep' and (abs(x - .22) < .04 or abs(x + .05) < .035) else 1) for v in q)
    pt = lambda x, t: T(x, bend(x) + math.cos(t) * wide * hh(x), math.sin(t) * tall * hh(x) * (1 if math.sin(t) > 0 else .85))
    for x0, x1 in zip(xs, xs[1:]):
        for k in range(K): q0, q1 = k * 2 * math.pi / K, (k + 1) * 2 * math.pi / K; B.poly([pt(x0, q0), pt(x1, q0), pt(x1, q1), pt(x0, q1)], [(0, 0)] * 4, tone(math.sin((q0 + q1) / 2), (x0 + x1) / 2))
    for sg in (1, -1):      # eyes
        e = np.array([.36, bend(.36) + sg * wide * hh(.36) * .93, tall * .18]); w = .020 if kind != 'shark' else .010; [B.poly([T(e[0] + a_ * math.cos(h), e[1] + sg * o_, e[2] + a_ * math.sin(h)) for h in np.linspace(0, 6.28, 9)[:-1]], [(0, 0)] * 8, c_) for a_, o_, c_ in ((w * 1.6, .004, (.7, .68, .55)), (w, .007, (.01, .01, .01)))]
    def fin(P0, P1, P2, P3, c_):      # a curved sheet between two edges
        U = np.linspace(0, 1, 6); E0, E1 = [[(1 - u) ** 2 * np.array(a) + 2 * u * (1 - u) * np.array(m) + u * u * np.array(b) for u in U] for a, m, b in (P0 + (P1[0],), (P2, P3, P1[1]))]
        for a, b, d, e in zip(E0, E0[1:], E1[1:], E1): B.poly([T(*a), T(*b), T(*d), T(*e)], [(0, 0)] * 4, c_)
    b = bend(-.4); kt = 1.9 if kind == 'shark' else 1.35; ft = tuple(v * .7 for v in col)
    for sg, l in ((1, 1.), (-1, .85)): fin(((-.36, b, sg * .015), (-.45, b * 1.3, sg * tall * .55)), ((-.62, b * 1.7, sg * tall * 1.05 * l), (-.57, b * 1.6, sg * tall * 1.0 * l)), (-.38, b, 0), (-.49, b * 1.4, sg * tall * .25), ft)
    fin(((.16, bend(.16), tall * .88), (.06, bend(.06), tall * kt)), ((-.14, bend(-.14), tall * kt), (-.20, bend(-.2), tall * .95)), (.12, bend(.1), tall * .8), (-.05, bend(-.05), tall * .85), ft)
    fin(((-.05, bend(-.05), -tall * .75), (-.12, bend(-.12), -tall * 1.15)), ((-.24, bend(-.24), -tall * 1.05), (-.26, bend(-.26), -tall * .6)), (-.10, bend(-.1), -tall * .65), (-.18, bend(-.18), -tall * .6), ft)
    for sg in (1, -1): y0 = bend(.18) + sg * wide * .85; fin(((.20, y0, -.02), (.12, y0 + sg * wide * 1.1, -.05)), ((.0, y0 + sg * wide * 1.5, -.10), (-.02, y0 + sg * wide * .9, -.12)), (.17, y0, -.05), (.08, y0 + sg * wide * .4, -.10), ft)
KINDS = [('slim', (.30, .36, .40), 90, (.35, .6), (3.4, 6.2)), ('deep', (.62, .44, .06), 46, (.25, .45), (3.2, 6.0)), ('deep', (.08, .20, .45), 40, (.3, .5), (3.0, 6.1)), ('slim', (.42, .40, .36), 26, (.7, 1.1), (3.6, 5.9)), ('ray', (.12, .14, .17), 5, (1.1, 1.6), (4.0, 5.4)), ('shark', (.24, .26, .29), 4, (1.5, 1.9), (3.9, 5.2))]
for j, (kind, col, n, (l0, l1), (r0, r1)) in enumerate(KINDS):      # each school is one mesh around the tank's axis, so a material can swim it round
    FB_ = Buf(); w = 1 if j % 2 else -1; ctr = [(g3.uniform(0, 6.28), g3.uniform(2.6, 8.2)) for _ in range(5)]
    for i in range(n):
        if n > 30: h0, z0 = ctr[i % 5]; h, z = h0 + g3.normal(0, .35), min(8.9, max(1.6, z0 + g3.normal(0, .55)))
        else: h, z = g3.uniform(0, 6.28), g3.uniform(2.2, 8.6)
        rr = g3.uniform(r0, r1); fish(FB_, (rr * math.cos(h), rr * math.sin(h), z), h + w * math.pi / 2 + g3.normal(0, .15), g3.uniform(l0, l1), col, kind, g3.uniform(0, 6), g3.normal(0, .08))
    emit(f'P_School{j}', FB_, f'M_Fish{"A" if w > 0 else "B"}', 1.2, world=True); put(f'P_School{j}', *c, 0, 0)
for h in np.linspace(0, 6.28, 7)[:-1]: lamp(c[0] + 4.3 * math.cos(h), c[1] + 4.3 * math.sin(h), 9.0, 5200, 11, (.62, .86, 1.))
for x, y in ((A[0] - 9, A[1]), (A[0] + 9, A[1]), (B_[0] - 13, B_[1] - 9), (B_[0] + 13, B_[1] + 9), (B_[0] + 13, B_[1] - 9), (B_[0] - 13, B_[1] + 9)): lamp(x, y, TOP + 2.5, 5200, 40, (1, .95, .88))
for s in range(104, 160, 14): lamp(s, mid(s), TOP - .6, 1800, 22)
# ------------------------------------------------ palms, planters, benches, kiosks, people
own, emit = emit, raw; feather('P_Date1', 1, 7.4, .24, 60, 3.4, 1.4, 1.7, .52, .03); feather('P_Date2', 2, 6.2, .24, 54, 3.2, 1.35, 1.8, .5, .03); emit = own; PT, BN = Buf(), Buf()
def tree(x, y, n, s=1.):
    lathe(PT, (x, y), [(.75, 0), (.85, .55), (.78, .58), (.7, .5), (0, .5)], 32); [put(f'P_Date{n}{q}', x, y, .4, R.uniform(0, 360), s) for q in ('_Leaves', '_Trunk')]
for i, s in enumerate((113, 122, 131, 140, 148)): tree(s, mid(s) + (1.4 if i % 2 else -1.4), 1 + i % 2, .95 + .1 * (i % 3))
for x, y, a in [(118, .6, 0), (127, 1.0, .1), (136, .8, 0), (144, -.6, -.2)] + [(B_[0] + 14 * math.cos(h), B_[1] + 14 * math.sin(h), h + 1.57) for h in (.9, 2.1, 3.9, 5.2)]:
    y = mid(x) + (y - 0) if x < 157 else y; box(BN, np.array([x, y]), 2.0, .5, .38, .46, a, (.36, .23, .13)); box(BN, np.array([x, y]), 1.8, .35, 0, .38, a, (.05, .05, .05))
emit('Planters', PT, 'M_WhitePaint', .8); emit('Benches', BN, 'M_VCSatin')
PEOPLE = []; near_ = []
def person(w, x, y, a, z=0.):      # MetaHuman w at (x, y), walking towards the angle a (degrees, 0 = along the building)
    q = W2((x, y)); PEOPLE.append([w, float(q[0]), float(q[1]), float(z), float(a + TURN + 90)]); near_.append((x, y, z))
def ped(x, y, z, a):      # passer-by further away
    if all(math.hypot(x - q[0], y - q[1]) > .75 or abs(z - q[2]) > 1 for q in near_): put(f'X_ped{R.randint(1, 6)}', x, y, z, a - 90); near_.append((x, y, z))
to_tank = lambda x, y: math.degrees(math.atan2(B_[1] - y, B_[0] - x))
for w, h, rr in ((8, 176, 8.9), (4, 164, 9.3), (7, 152, 8.8), (5, 141, 9.6), (9, 190, 9.1), (6, 203, 9.4), (10, 128, 9.0), (3, 215, 10.2), (4, 118, 9.5), (8, 228, 9.2)):      # families in front of the aquarium
    x, y = B_[0] + rr * math.cos(math.radians(h)), B_[1] + rr * math.sin(math.radians(h)); person(w, x, y, to_tank(x, y) + R.uniform(-22, 22))
for w, x, y, a in ((5, 171.5, -1.5, 200), (7, 172.3, -2.4, 195), (6, 169.5, -11, 25), (10, 173.5, 3.4, 240)): person(w, x, y, a)
for w, x, y, a in ((8, 60.0, -9.3, 3), (4, 60.6, -8.3, -2), (7, 62.8, -3.4, 178), (6, 66.5, -10.6, 172), (10, 68.0, -4.4, 5), (5, 70.5, -7.6, 186), (9, 73.0, -2.2, 184), (3, 76.0, -9.6, 8)): person(w, x, y, a)      # crossing the escalator hall
for w, x, y, a in ((7, 112.5, -3.6, 176), (5, 113.2, -4.5, 181), (8, 119, 3.6, 5), (6, 125, -5.4, 178), (10, 133, 4.9, 185)): person(w, x, y, a)      # in the shop gallery
for i in range(20): h = R.uniform(0, 6.28); rr = ra + R.uniform(1.9, 3.2); x, y = B_[0] + rr * math.cos(h), B_[1] + rr * math.sin(h); ped(x, y, 0, to_tank(x, y) + R.uniform(-25, 25))
for i in range(38): h, rr = R.uniform(0, 6.28), R.uniform(11, 27); ped(B_[0] + rr * math.cos(h), B_[1] + rr * math.sin(h), 0, R.uniform(0, 360))
for i in range(26):
    x, y = A[0] + R.uniform(3, 26), A[1] + R.uniform(-9, 9)
    if (abs(x - A[0] - 11) > 1.6 or abs(abs(y - A[1]) - 5.5) > 1.6): ped(x, y, 0, R.choice((0, 180)) + R.uniform(-30, 30))
for i in range(16): s = R.uniform(122, 158); ped(s, mid(s) + R.choice((-1, 1)) * R.uniform(4.5, 7), 0, R.choice((0, 180)) + R.uniform(-15, 15))
for w, x, y, a in ((8, 9.5, 8.6, 200), (4, 8.6, 7.6, 190), (7, 1.5, -7.2, 10), (6, -3.5, -6.6, 185), (9, 11.5, -3.0, 95)): person(w, C_[0] + x, C_[1] + y, a)
for i in range(16): h, rr = R.uniform(0, 6.28), R.uniform(11.2, 19.5); x, y = C_[0] + rr * math.cos(h), C_[1] + rr * math.sin(h); abs(abs(y - C_[1]) - 10) > 2.6 and ped(x, y, 0, math.degrees(h) + 90 + R.uniform(-30, 30))
g = HALL.difference(hole[1]).buffer(-1.0)
for k in (1, 2):
    n = 0
    while n < 34:
        x, y = R.uniform(48, 260), R.uniform(-38, 28)
        if g.contains(Point(x, y)) and HALL.difference(hole[2]).buffer(-1).contains(Point(x, y)) and math.hypot(x - 161.5, y - 4.5) > 6: ped(x, y, Z[k], R.uniform(0, 360)); n += 1
if os.path.exists(f'{ROOT}/blender/mall_outside.py'): exec(open(f'{ROOT}/blender/mall_outside.py').read())
# small pieces: everything fixed is cut into cells of the building, one mesh per cell with several materials
def pieces(new, names, cell, floors=True):
    data = []
    for n in names:
        if n not in meshes: continue
        o, mat = meshes.pop(n); me = o.data; nl, np_ = len(me.loops), len(me.polygons); co = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); lv = np.empty(nl, 'i'); me.loops.foreach_get('vertex_index', lv); ls = np.empty(np_, 'i'); me.polygons.foreach_get('loop_start', ls); lt = np.empty(np_, 'i'); me.polygons.foreach_get('loop_total', lt); uv = np.empty(nl * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', uv); cl = np.empty(nl * 4, 'f'); me.color_attributes[0].data.foreach_get('color', cl); no = np.empty(nl * 3, 'f'); me.corner_normals.foreach_get('vector', no)
        pc = np.add.reduceat(co[lv], ls, axis=0) / lt[:, None]; q = pc[:, :2] - O_; lx, ly = q @ DX, q @ DY; fz = np.digitize(pc[:, 2], [5.0, 10.5, TOP + .1]) if floors else 0 * lx.astype(int); key = np.stack([np.floor(lx / cell).astype(int), np.floor(ly / cell).astype(int), fz], 1); data.append((mat, co, lv, ls, lt, uv.reshape(-1, 2), cl.reshape(-1, 4), no.reshape(-1, 3), key)); bpy.data.objects.remove(o)
    for k in sorted({tuple(map(int, u)) for d in data for u in np.unique(d[-1], axis=0)}):
        V, F, U, C, N_, MI, ms, base = [], [], [], [], [], [], [], 0
        for mat, co, lv, ls, lt, uv, cl, no, key in data:
            sel = np.where((key == k).all(1))[0]
            if not len(sel): continue
            if mat not in ms: ms.append(mat)
            li = np.concatenate([np.arange(a, a + b) for a, b in zip(ls[sel], lt[sel])]); u, inv = np.unique(lv[li], return_inverse=True); V.append(co[u]); e = np.r_[0, np.cumsum(lt[sel])]; inv = (inv + base).tolist(); F += [inv[a:b] for a, b in zip(e, e[1:])]; U.append(uv[li]); C.append(cl[li]); N_.append(no[li]); MI += [ms.index(mat)] * len(sel); base += len(u)
        me = bpy.data.meshes.new('m'); me.from_pydata(np.concatenate(V).tolist(), [], F); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.concatenate(U).ravel()); a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', np.concatenate(C).ravel()); me.color_attributes.active_color = a; me.polygons.foreach_set('material_index', MI)
        for m_ in ms: me.materials.append(bpy.data.materials.get(m_) or bpy.data.materials.new(m_))
        me.normals_split_custom_set(np.concatenate(N_)); nm = f'{new}_{k[0]}_{k[1]}_{k[2]}'.replace('-', 'n'); o = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(o); meshes[nm] = (o, '*')
pieces('Shell', ['Floor', 'Ceiling', 'Balcony', 'ShopTop', 'ShopFascia', 'Drum', 'StarCeiling', 'BlackGlass', 'DottedPanels', 'Hedge', 'StoneEdge', 'LedStrip', 'Downlights'], CELL)
pieces('Shops', ['ShopWalls', 'ShopGoods', 'ShopRound', 'ShopLights', 'ShopFrames'], CELL); pieces('Esc', ['EscSides', 'EscSteps', 'EscHandrail'], CELL, False); pieces('Roof', ['Roof'], 42., False)
for n in ('ShopSigns', 'RailGlass', 'ShopGlass', 'EntranceGlass', 'EscGlass', 'SkyGlass', 'Hanging', 'Handrail', 'Mullions'): pieces(n, [n], 28., False)
EXT = list(dict.fromkeys(globals().get('EXT', []))); CLR = {'ExtDoors'}; pieces('Ext', [n for n in EXT if n not in CLR and n not in ('ExtSea', 'ExtFar', 'ExtShrubs', 'ExtTotemSign')], 70., False); pieces('ExtShrubs', ['ExtShrubs'], 70., False); pieces('ExtTotemSign', ['ExtTotemSign'], 1500., False); [pieces(n, [n], 1500., False) for n in EXT if n in CLR or n in ('ExtSea', 'ExtFar')]
for f_ in os.listdir(OUT):
    if f_.endswith('.fbx') and f_[:-4] not in meshes: os.remove(f'{OUT}/{f_}')      # generated files of an earlier run
export()
import hashlib
def sig(o, m):      # changes only when the piece changes, so Unreal re-imports just what is new
    me = o.data; h = hashlib.md5((m + ','.join(x.name for x in me.materials if x)).encode())
    for seq, attr, k, t in ((me.vertices, 'co', 3, 'f'), (me.loops, 'vertex_index', 1, 'i'), (me.polygons, 'material_index', 1, 'i'), (me.uv_layers[0].data, 'uv', 2, 'f'), (me.color_attributes[0].data, 'color', 4, 'f'), (me.corner_normals, 'vector', 3, 'f')): a = np.empty(len(seq) * k, t); seq.foreach_get(attr, a); h.update((np.round(a, 4) if t == 'f' else a).tobytes())
    return h.hexdigest()
json.dump(dict(meshes={n: m for n, (o, m) in meshes.items()}, sig={n: sig(o, m) for n, (o, m) in meshes.items()}, props=PROPS, people=PEOPLE, lights=LIGHTS, shots={k: dict(v, eye=[*map(float, W2(v['eye'])), v['eye'][2]], look=[*map(float, W2(v['look'])), v['look'][2]]) for k, v in P['shots'].items()}), open(OUT + '/layout.json', 'w'))
print('PLACE DONE', PLACE, 'shops', nshop, 'props', len(PROPS), 'meshes', len(meshes), 'faces', sum(len(o.data.polygons) for o, m in meshes.values()))

if os.environ.get('PREVIEW'):      # quick clay pictures: PREVIEW=out/prefix SHOTS='{"name": [[eye], [look], focal]}' in local metres
    sc = bpy.context.scene; C = dict(Glass=(.35, .55, .6), Curtain=(.2, .45, .5), Dome=(.62, .6, .54), Asphalt=(.12, .12, .13), Paving=(.6, .58, .55), RedPav=(.6, .3, .24), Lawn=(.2, .35, .12), Leaf=(.12, .3, .08), Black=(.03, .03, .03), Lagoon=(.1, .4, .6), Sea=(.05, .2, .35), White=(.9, .9, .88), Screen=(.6, .2, .6), Trunk=(.35, .25, .15), Night=(.05, .06, .3), Glow=(.8, .6, .35), RoadPaint=(.95, .95, .95))
    for o, m in list(meshes.values()):
        if not o.data.materials: o.data.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    for m in bpy.data.materials: m.diffuse_color = (*next((c for k, c in C.items() if k in m.name), (.7, .69, .66)), 1)
    for n in [n for n in meshes if n.startswith('P_')]: meshes[n][0].hide_render = True
    for n, x, y, z, rz, s_ in PROPS:
        if n in meshes: o = bpy.data.objects.new('i', meshes[n][0].data); sc.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler[2] = math.radians(rz); o.scale = [s_] * 3
        elif n.startswith('X_') and 'ped' not in n: q = Buf(); box(q, np.array([0, 0]), 1.8, 4.2, .2, 1.4); me = bpy.data.meshes.new('c'); me.from_pydata(q.v, [], q.f); o = bpy.data.objects.new('i', me); sc.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler[2] = math.radians(rz)
    for x, y, z in [(q[1], q[2], q[3]) for q in PEOPLE] + [(q[1], q[2], q[3]) for q in PROPS if 'ped' in q[0]]: q = Buf(); box(q, np.array([0, 0]), .45, .3, 0, 1.7); me = bpy.data.meshes.new('c'); me.from_pydata(q.v, [], q.f); o = bpy.data.objects.new('i', me); sc.collection.objects.link(o); o.location = (x, y, z)
    r_ = sc.render; r_.engine = 'BLENDER_WORKBENCH'; r_.resolution_x, r_.resolution_y = 1376, 768; sh = sc.display.shading; sh.light = 'STUDIO'; sh.show_shadows = True; sh.color_type = os.environ.get('PREVIEW_COL', 'MATERIAL'); sh.show_cavity = True; sc.display.light_direction = (-.4, .3, .85); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_width = 36; cam.data.clip_end = 6000
    for n, (e, l, f) in json.loads(os.environ['SHOTS']).items(): a, b = Vector((*W2(e), e[2])), Vector((*W2(l), l[2])); cam.location = a; cam.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; r_.filepath = os.environ['PREVIEW'] + n + '.png'; bpy.ops.render.render(write_still=True)

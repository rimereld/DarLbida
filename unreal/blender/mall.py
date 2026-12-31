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
R = random.Random(8); A, B_ = np.array([75., -6.]), np.array([187., -6.]); RA, RB = 21., 24.; Z = [0., 5.5, 11.]; TOP = 15.8
# ------------------------------------------------ plan
mid = lambda s: -6 + 5 * math.sin(math.pi * (s - 102) / 55) if s < 157 else -6 - 6 * math.sin(math.pi * (s - 217) / 64) if s > 217 else -6
line = lambda a, b: LineString([(s, mid(s)) for s in np.linspace(a, b, 60)]); strip = lambda a, b, w: line(a, b).buffer(w, cap_style=2)
disk = lambda c, r: Point(*c).buffer(r, quad_segs=32)
hall = unary_union([disk(A, RA + 6.2), disk(B_, RB + 6.2), LineString([(6, -6), (75, -6)]).buffer(10, cap_style=2), strip(98, 162, 8.6), strip(212, 281, 8.6)]).buffer(6).buffer(-6)
def tongues(k):      # landings that carry the escalators
    t = []
    for c, sides_ in ((A, (1, -1)), (B_, (1,))):
        for sg in sides_:
            if k == 1: t += [(c[0] - 19.5, 10.9, c[0] - 14.4, 15.4, sg, c), (c[0] + 8.4, 14.9, c[0] + 13, 23.5, sg, c)]
            else: t += [(c[0] - 9, 14.9, c[0] - 4.1, 23.5, sg, c)]
    return unary_union([sbox(a, c[1] + min(sg * b, sg * d), e, c[1] + max(sg * b, sg * d)) for a, b, e, d, sg, c in t])
halls = unary_union([disk(A, RA), disk(B_, RB)]); wells = unary_union([strip(109, 151, 4.3), strip(223, 268, 4.3)]).buffer(-1.5).buffer(1.5, quad_segs=12)
hole = {k: unary_union([halls.difference(tongues(k)).buffer(-.4).buffer(.4), wells]) for k in (1, 2)}; hole[3] = unary_union([halls, wells])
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
FL, CE, WH, GL, HR, LED, LV, BK, ST = [Buf() for _ in range(9)]; g3 = np.random.default_rng(3)
slab(FL, HALL, 0)
for k in (1, 2, 3):
    z = Z[k] if k < 3 else TOP; g = HALL.difference(hole[k])
    if k < 3: slab(FL, g, z)
    slab(CE, g, z - .55 if k < 3 else z, down=True)
    for q in rings(hole[k]):
        r = seg(q.exterior, .9)
        if k < 3:
            sweep(WH, r, [(0, z - .55), (.06, z - .95), (.22, z - 1.0), (.30, z - .8), (.30, z + .18), (.12, z + .24), (.0, z + .24), (.0, z)]); sweep(LED, r, [(-.35, z - .57), (-.12, z - .57)], flip=True); sweep(LED, r, [(.02, z - .62), (.05, z - .80)])
            sweep(GL, r, [(.16, z + .22), (.16, z + 1.15)]); ringt(HR, offset(r, .16), z + 1.18, .032)
            for i in range(0, len(r), 2): p = offset(r, .13)[i]; HR.wall(np.array([p + (-.02, -.02), p + (.02, -.02), p + (.02, .02), p + (-.02, .02)]), z + .2, z + 1.16)
        rr = offset(r, .34); e = np.roll(rr, -1, 0) - rr
        if q.area > 900 and k < 3:      # greenery hanging over the balconies of the two halls
            for i in range(len(rr)):
                dens = .5 + .5 * math.sin(i * .21 + k) + .4 * math.sin(i * .07)
                for _ in range(int(max(0, 75 * dens))):
                    p = rr[i] + e[i] * g3.random(); h = z + .3 - abs(g3.normal(0, .42)); n = np.array([-e[i][1], e[i][0]]); n /= np.hypot(*n); o = np.array([*(p + n * g3.uniform(0, .22)), h]); a = g3.uniform(0, 6.28); d = np.array([math.cos(a) * .6, math.sin(a) * .6, -.7]); w = np.array([-math.sin(a), math.cos(a), 0]) * .035; l = g3.uniform(.09, .2); LV.poly([o, o + d * l * .5 + w, o + d * l, o + d * l * .5 - w], [(0, 0), (1, 0), (1, 1), (0, 1)], (1, 0, float(g3.random() * .6)))
for q in rings(hole[3]):      # columns under the balcony edges
    r = seg(q.buffer(1.5).exterior, 8.5)
    for p in r:
        if not HALL.buffer(-2).contains(Point(*p)): continue
        if q.area > 900: [lathe(WH, p, [(.42, a), (.42, b)], 24) for a, b in ((0, Z[1] - .5), (Z[1], Z[2] - .5), (Z[2], TOP))]
        else:      # galleries: square columns in black glass with a lit dotted panel
            S4 = [Side(a, b) for a, b in zip(*(lambda s_: (s_, np.roll(s_, -1, 0)))(np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]) * .55 + p))]
            for S in S4:
                S.quad(BK, 0, S.l, 0, TOP)
                for z in Z: S.quad(ST, .2, .9, z + .5, z + 2.0, .012, (.62, .72, .70)); S.quad(ST, .2, .9, z + 2.5, z + 4.2, .012, (.62, .72, .70))
emit('Floor', FL, 'M_MallFloor'); emit('Ceiling', CE, 'M_MallCeiling'); emit('Balcony', WH, 'M_WhitePaint', .7); emit('RailGlass', GL, 'M_GlassRail'); emit('Handrail', HR, 'M_Steel', .9); emit('LedStrip', LED, 'M_LedPurple'); emit('Hanging', LV, 'M_PalmLeaf'); emit('BlackGlass', BK, 'M_BlackGloss'); emit('DottedPanels', ST, 'M_LitPanel')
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
RF = Buf(); drums = unary_union([disk(A, RA + .7), disk(B_, RB + .7), wells.buffer(.4)]); shell = HALL.buffer(9.6); slab(RF, shell.difference(drums), TOP + .6); ro = seg(shell.exterior, 6.); [RF.wall(np.array([a_, b_]), -.1, TOP + .6) for a_, b_ in zip(ro, np.roll(ro, -1, 0)) if not ((a_ + b_)[0] / 2 < 6 and -17 < (a_ + b_)[1] / 2 < 5)]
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
def goods(S, x0, x1, z, dep, kind):      # shelves on the back and side walls, tables and rails in the middle
    pal = PAL[kind]; r = R; wood = r.choice(((.30, .19, .10), (.62, .60, .56), (.10, .09, .085), (.42, .30, .18))); w = x1 - x0; box_ = lambda a, b, h0, h1, d0, d1, c: S.box(GD, a, b, z + h0, z + h1, d0, d1, c); jit = lambda c: tuple(min(1, max(0, v * r.uniform(.7, 1.25))) for v in c); back = -dep + .02
    for h in (.35, .85, 1.35, 1.85, 2.3): box_(x0 + .3, x1 - .3, h - .04, h, back, back + .42, wood)
    for h in (.35, .85, 1.35, 1.85):
        x = x0 + .4
        while x < x1 - .6:
            if kind == 'clothes' and h > .5: ww, hh = .34, r.uniform(.08, .26)
            elif kind == 'books': ww, hh = r.uniform(.10, .3), r.uniform(.24, .36)
            else: ww, hh = r.uniform(.14, .34), r.uniform(.1, .34)
            if r.random() < .85: box_(x, x + ww, h, h + hh, back + .06, back + .34, jit(r.choice(pal)))
            x += ww + r.uniform(.03, .14)
    for side_x, sg in ((x0 + .06, 1), (x1 - .06, -1)):      # side walls: hanging rail or shelves, seen in perspective
        d = -.9
        while d > -dep + .7:
            a, b = sorted((side_x, side_x + sg * .42))
            if kind == 'clothes': box_(a, b, .75, 1.75, d - .045, d, jit(r.choice(pal))); d -= r.uniform(.07, .13)
            else:
                l = r.uniform(.2, .4)
                for h in (.4, .95, 1.5, 2.0): box_(a, b, h - .04, h, d - l - .06, d, wood); (r.random() < .85) and box_(a + .05, b - .05, h, h + r.uniform(.12, .36), d - l, d, jit(r.choice(pal)))
                d -= l + .06
    for _ in range(2 if w > 6 else 1):
        a = r.uniform(x0 + 1.0, x1 - 2.4); d = r.uniform(-dep + 2.6, -1.6); box_(a, a + 1.5, .72, .78, d - .8, d, wood); [box_(a + q, a + q + .06, 0, .72, d - e, d - e + .06, (.08, .08, .08)) for q in (.03, 1.41) for e in (.77, .09)]
        for i in range(4):
            for j in range(2): (r.random() < .9) and box_(a + .08 + i * .36, a + .36 + i * .36, .78, .78 + r.uniform(.05, .28), d - .74 + j * .38, d - .46 + j * .38, jit(r.choice(pal)))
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
emit('ShopWalls', SW, 'M_VCMatte'); emit('ShopGoods', GD, 'M_VCSatin'); emit('ShopGlass', SG, 'M_ShopGlass'); emit('ShopLights', SL, 'M_LampShop'); emit('ShopTop', FR, 'M_WhitePaint'); emit('ShopFascia', PA, 'M_VCSatin'); emit('ShopFrames', BKP, 'M_BlackGloss'); emit('ShopSigns', SGN, 'M_SignLit'); emit('EntranceGlass', GE, 'M_ShopGlass'); emit('StoneEdge', DK, 'M_DarkStone')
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
    r = np.random.default_rng(seed); k = r.uniform(1.5, 5, (5, 3)); ph = r.uniform(0, 6.28, 5); f = lambda u: 1 + .22 * sum(math.sin(float(k[i] @ u) * 1.6 + ph[i]) / (1 + .4 * i) for i in range(5)); V = [[None] * (2 * n + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        for j in range(2 * n + 1): t, a = math.pi * i / n, 2 * math.pi * (j % (2 * n)) / (2 * n); u = np.array([math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)]); V[i][j] = np.array(p) + u * np.array(s) * f(u)
    for i in range(n):
        for j in range(2 * n): v = r.uniform(.75, 1.2); B.poly([V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]], [(0, 0)] * 4, tuple(min(1, x * v) for x in col))
for i in range(70):
    h, rr, z = g3.uniform(0, 6.28), g3.uniform(2.0, 5.6), .7 + abs(g3.normal(0, 1.1)); rr = min(rr, 5.7 - z * .5); s = g3.uniform(.35, 1.1); col = [(.20, .17, .13), (.26, .20, .14), (.42, .14, .12), (.40, .28, .08), (.20, .10, .30), (.12, .26, .20)][g3.choice(6, p=(.4, .25, .1, .1, .07, .08))]; lump(RO, (c[0] + rr * math.cos(h), c[1] + rr * math.sin(h), z), (s, s, s * g3.uniform(.6, 1.5)), col, i, 10)
for i in range(130):      # branching corals and sea fans
    h, rr, z = g3.uniform(0, 6.28), g3.uniform(3.2, 5.8), g3.uniform(.8, 3.6); b = np.array([c[0] + rr * math.cos(h), c[1] + rr * math.sin(h), z]); col = [(.55, .16, .10), (.60, .38, .10), (.42, .16, .40), (.55, .50, .40), (.16, .34, .22)][g3.integers(5)]
    for _ in range(9): d = g3.normal(0, .5, 3); d[2] = abs(d[2]) + .5; d /= np.linalg.norm(d); l = g3.uniform(.3, .9); tube(RO, [b, b + d * l * .6, b + d * l + (0, 0, .1)], [.05, .035, .012], 5, col)
lathe(RO, c, [(6.6, .72), (0.1, .72)], 48, (.40, .34, .24))
emit('AquaGlass', AQ, 'M_AquaWater', .8); emit('AquaBand', AB, 'M_WhitePaint', .5); emit('AquaSteel', AS, 'M_Steel', .5); emit('AquaCore', AI, 'M_AquaCore', .8); emit('AquaReef', RO, 'M_VCMatte', 1.2); emit('AquaRail', RG, 'M_GlassRail', .8)
def fish(B, p, a, L, col, kind, r, tilt=0.):      # one fish: body along its heading a
    f, s = np.array([math.cos(a) * math.cos(tilt), math.sin(a) * math.cos(tilt), math.sin(tilt)]), np.array([-math.sin(a), math.cos(a), 0]); up = np.cross(f, s); T = lambda x, y, z: tuple(np.array(p) + f * x * L + s * y * L + up * z * L); dk = tuple(v * .45 for v in col); lt = tuple(min(1, v * 1.5 + .12) for v in col)
    if kind == 'ray':
        prof = [(.5, .02), (.42, .16), (.2, .46), (0, .62), (-.2, .34), (-.36, .08), (-.42, .015)]
        for (x0, w0), (x1, w1) in zip(prof, prof[1:]):
            for sg in (1, -1): th = lambda w: .07 * (1 - w / .7); fl = lambda w: .10 * w * w * 2; q = [T(x0, 0, .05), T(x0, sg * w0, fl(w0)), T(x1, sg * w1, fl(w1)), T(x1, 0, .05)]; B.poly(q, [(0, 0)] * 4, dk); q = [T(x0, 0, -.05), T(x0, sg * w0, fl(w0) - .005), T(x1, sg * w1, fl(w1) - .005), T(x1, 0, -.05)]; B.poly(q, [(0, 0)] * 4, (.6, .6, .58))
        B.poly([T(-.4, -.01, 0), T(-.4, .01, 0), T(-1.1, 0, .03)], [(0, 0)] * 3, dk); return
    tall, wide = dict(slim=(.13, .07), deep=(.25, .07), shark=(.11, .10))[kind]; xs = np.linspace(.5, -.38, 9); hh = lambda x: math.sin(math.pi * min(1, max(0, (.5 - x) / .95)) ** .62) + .06; bend = lambda x: .05 * math.sin(x * 5 + r)
    for x0, x1 in zip(xs, xs[1:]):
        for k in range(8):
            q0, q1 = k * math.pi / 4, (k + 1) * math.pi / 4; pt = lambda x, t: T(x, bend(x) + math.cos(t) * wide * hh(x), math.sin(t) * tall * hh(x)); m = math.sin((q0 + q1) / 2); B.poly([pt(x0, q0), pt(x1, q0), pt(x1, q1), pt(x0, q1)], [(0, 0)] * 4, dk if m > .5 else lt if m < -.5 else col)
    b = bend(-.4); B.poly([T(-.36, b, .02), T(-.56, b * 1.6, tall * .95), T(-.47, b * 1.3, 0)], [(0, 0)] * 3, dk); B.poly([T(-.36, b, -.02), T(-.47, b * 1.3, 0), T(-.56, b * 1.6, -tall * .85)], [(0, 0)] * 3, dk); B.poly([T(.12, bend(.1), tall * .9), T(-.12, bend(-.1), tall * (1.9 if kind == 'shark' else 1.35)), T(-.2, bend(-.2), tall * .7)], [(0, 0)] * 3, dk); [B.poly([T(.18, sg * wide * .9, -.02), T(.02, sg * wide * 2.6, -.10), T(.06, sg * wide * .9, -.05)], [(0, 0)] * 3, dk) for sg in (1, -1)]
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
for i, s in enumerate((113, 122, 131, 140, 148, 228, 240, 252, 263)): tree(s, mid(s) + (1.4 if i % 2 else -1.4), 1 + i % 2, .95 + .1 * (i % 3))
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
pieces('Shell', ['Floor', 'Ceiling', 'Balcony', 'ShopTop', 'ShopFascia', 'Drum', 'StarCeiling', 'BlackGlass', 'DottedPanels', 'StoneEdge', 'LedStrip', 'Downlights'], CELL)
pieces('Shops', ['ShopWalls', 'ShopGoods', 'ShopLights', 'ShopFrames', 'ShopSigns'], CELL); pieces('Esc', ['EscSides', 'EscSteps', 'EscHandrail'], CELL, False); pieces('Roof', ['Roof'], 42., False)
for n in ('RailGlass', 'ShopGlass', 'EntranceGlass', 'EscGlass', 'SkyGlass', 'Hanging', 'Handrail', 'Mullions'): pieces(n, [n], 28., False)
EXT = list(dict.fromkeys(globals().get('EXT', []))); CLR = {'ExtDoors'}; pieces('Ext', [n for n in EXT if n not in CLR and n not in ('ExtSea', 'ExtFar')], 70., False); [pieces(n, [n], 1500., False) for n in EXT if n in CLR or n in ('ExtSea', 'ExtFar')]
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
    r_ = sc.render; r_.engine = 'BLENDER_WORKBENCH'; r_.resolution_x, r_.resolution_y = 1376, 768; sh = sc.display.shading; sh.light = 'STUDIO'; sh.show_shadows = True; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sc.display.light_direction = (-.4, .3, .85); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_width = 36; cam.data.clip_end = 6000
    for n, (e, l, f) in json.loads(os.environ['SHOTS']).items(): a, b = Vector((*W2(e), e[2])), Vector((*W2(l), l[2])); cam.location = a; cam.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; r_.filepath = os.environ['PREVIEW'] + n + '.png'; bpy.ops.render.render(write_still=True)

"""Everyday clothes for the MetaHumans, cut to each body, draped with Blender's cloth solver while the person drops the arms and walks.
blender -b --python blender/streetwear.py -- <who> [preview dir]     who and "wear" (hoodie, shirt, jacket, sweater, tunic, djellaba) come from scripts/men.json
-> people/SM_Top_<who>.fbx, SM_Legs_<who>.fbx, SM_Shoes_<who>.fbx (headscarf: blender/scarf.py, run afterwards). Space: metres, person faces -Y."""
import sys, os, json, math
ARG = sys.argv[sys.argv.index('--') + 1:]; WHO = ARG[0]; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CFG = json.load(open(ROOT + '/scripts/men.json'))[WHO]; WEAR = CFG['wear']; SFX = 'M' if os.environ.get('SHOP') else ''      # SHOP=1: on a dummy that stands still, for shops
sys.argv = ['x', '--', '2', str(CFG['step']), WHO]; src = open(ROOT + ('/blender/djellaba_shop.py' if os.environ.get('SHOP') else '/blender/djellaba.py')).read(); exec(compile(src[:src.index('# ---------------------------------------------------------------- pattern')], 'body', 'exec'))      # body, poses, collision mesh
from mathutils.bvhtree import BVHTree
B0 = lbs(co, wt, TP); BE = lbs(co, wt, pose(END)); HZ = TP[ix['hand_l'], 2, 3]; HX = abs(TP[ix['hand_l'], 0, 3]); AZ = TP[ix['upperarm_l'], 2, 3]; HEADTOP = B0[:, 2].max(); T0B = BVHTree.FromPolygons(B0.tolist(), fc); TEB = BVHTree.FromPolygons(BE.tolist(), fc)
armw = wt[:, [i for i, n in enumerate(names) if any(k in n for k in ('arm', 'hand', 'index', 'middle', 'ring_', 'pinky', 'thumb'))]].sum(1); TR = B0[armw < .3]      # trunk, legs and head without the arms
def hull(p):
    p = sorted(map(tuple, p)); r = []
    for q in (p, p[::-1]):
        h = []
        for a in q:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (a[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (a[0] - h[-2][0]) <= 0: h.pop()
            h.append(a)
        r += h[:-1]
    return np.array(r)
band = lambda z, x0=-.3, x1=.3, d=.018: TR[(abs(TR[:, 2] - z) < d) & (TR[:, 0] > x0) & (TR[:, 0] < x1), :2]
def girth(z): h = hull(band(z)); return np.linalg.norm(h - np.roll(h, 1, 0), axis=1).sum()
def smooth_ring(p, n, ease, c=None):      # n points round the hull of a slice, pushed out by ease
    h = hull(p); c = h.mean(0) if c is None else c; e = np.roll(h, -1, 0) - h; out = []
    for a in np.arange(n) / n * 2 * math.pi - math.pi / 2:
        d = np.array((math.cos(a), math.sin(a))); best = 0
        for q, s in zip(h, e):
            den = d[0] * s[1] - d[1] * s[0]
            if abs(den) > 1e-9:
                w = q - c; t = (w[0] * s[1] - w[1] * s[0]) / den; u = (w[0] * d[1] - w[1] * d[0]) / den
                if t > 0 and -1e-6 <= u <= 1 + 1e-6: best = max(best, t)
        out.append(best)
    out = np.array(out)
    for _ in range(2): out = (np.roll(out, 1) + out * 2 + np.roll(out, -1)) / 4
    a = np.arange(n) / n * 2 * math.pi - math.pi / 2; return c + (out + ease)[:, None] * np.c_[np.cos(a), np.sin(a)]
print('SIZE', WHO, 'height', round(HEADTOP, 3), 'girths', {z: round(girth(z), 2) for z in (.85, .95, 1.05, 1.15, 1.25, 1.32)}, 'arm z', round(AZ, 3))
import time
def nearest_weights(P): 
    t = BVHTree.FromPolygons(B0.tolist(), fc); w = []
    for p in P: f = t.find_nearest(Vector(p)); w.append(wt[list(fc[f[2]])].mean(0))
    return np.array(w)
TPI = np.linalg.inv(TP)
def follow(V, w, P): return np.einsum('vb,bij,vj->vi', w, P @ TPI, np.c_[V, np.ones(len(V))], optimize=True)[:, :3]      # from the T-pose the clothes are cut in
def sim(name, V, F, rest, pin=None, stiff=1., bend=1., mass=.12, shrink=None, gap=.004):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], F); g = bpy.data.objects.new(name, me); sc.collection.objects.link(g); g.shape_key_add(name='Basis')
    if pin is not None:      # pinned points ride on the skin
        W_ = nearest_weights(V); ks = []
        for f in frames: k = g.shape_key_add(name=f'p{f}'); k.data.foreach_set('co', follow(V, W_, pose(f)).astype('f').ravel()); ks.append(k)
        for i, k in enumerate(ks):
            for j, v in ((i - 1, 0), (i, 1), (i + 1, 0)):
                if 0 <= j < len(frames): k.value = v; k.keyframe_insert('value', frame=frames[j])
        an = g.data.shape_keys.animation_data.action; fcs = an.fcurves if hasattr(an, 'fcurves') else an.layers[0].strips[0].channelbag(an.slots[0]).fcurves
        for c in fcs:
            for kp in c.keyframe_points: kp.interpolation = 'LINEAR'
    fk = g.shape_key_add(name='flat', from_mix=False); fk.value = 0; fk.data.foreach_set('co', np.asarray(rest, 'f').ravel())
    m = g.modifiers.new('cloth', 'CLOTH'); c = m.settings; c.quality = 10; c.mass = mass; c.tension_stiffness = c.compression_stiffness = 22 * stiff; c.shear_stiffness = 7 * stiff; c.bending_stiffness = bend; c.tension_damping = c.compression_damping = 8; c.shear_damping = 5; c.bending_damping = .6; c.air_damping = 1.6; c.rest_shape_key = fk
    if pin is not None:
        vg = g.vertex_groups.new(name='pin'); [vg.add([int(i)], float(w), 'REPLACE') for i, w in enumerate(pin) if w > 0]; c.vertex_group_mass = 'pin'; c.pin_stiffness = 8
    if shrink is not None:
        vg = g.vertex_groups.new(name='sh'); [vg.add([int(i)], float(w), 'REPLACE') for i, w in enumerate(shrink[0]) if w > 0]; c.vertex_group_shrink = 'sh'; c.shrink_min = 0; c.shrink_max = shrink[1]
    k = m.collision_settings; k.collision_quality = 5; k.distance_min = gap; k.use_self_collision = True; k.self_distance_min = .003; k.self_friction = 6
    m.point_cache.frame_start = 1; m.point_cache.frame_end = END; sc.frame_start = 1; sc.frame_end = END; t0 = time.time()
    for f in range(1, END + 1): sc.frame_set(f)
    r = np.array([v.co for v in g.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices]); print('SIM', name, len(V), 'points', round(time.time() - t0), 's', np.round(r.min(0), 2), np.round(r.max(0), 2), flush=True); bpy.data.objects.remove(g); return r
def outside(V, tree, gap):      # nothing may sink into what lies under it
    V = V.copy(); g = gap if hasattr(gap, '__len__') else [gap] * len(V)
    for _ in range(3):
        for i, v in enumerate(V):
            p, n, f, d = tree.find_nearest(Vector(v), .06)
            if p is None: continue
            s = (Vector(v) - p).dot(n)
            if s < g[i]: V[i] = v + np.array(n) * (g[i] - s)
    return V
# ================================================================ trousers
N2 = 36; K = N2 // 2; ZW = AZ - .40 * (AZ / 1.45); LEGC = [TP[ix[b], 0, 3] for b in ('calf_l', 'calf_r')]; fem = WHO in ('7', '8', '9', '10')
cr = [z for z in np.arange(.6, 1.0, .005) if len(band(z, -.012, .012, .004)) > 0]; ZC = min(cr) - .012; ZL = .035 if not fem else .06; nw = 9; nl = int(round((ZC - ZL) / .021)); print('TROUSERS waist', round(ZW, 3), 'crotch', round(ZC, 3))
V, UVv, idx = [], [], {}
for j in range(nw + 1):
    z = ZW + (ZC + .012 - ZW) * j / nw; r = smooth_ring(band(z), N2, .008 + .010 * j / nw)
    for a in range(N2): idx['p', j, a] = len(V); V.append((*r[a], z)); UVv.append((a / N2 * 1.0, z))
# columns: 0 = front middle, K = back middle; +x half = columns 0..K
br = 6      # bridge under the crotch, front middle to back middle
P0, P1 = np.array(V[idx['p', nw, 0]]), np.array(V[idx['p', nw, K]])
for b in range(1, br): t = b / br; p = P0 * (1 - t) + P1 * t; p[2] = ZC - .012 - .02 * math.sin(math.pi * t); idx['b', b] = len(V); V.append(tuple(p)); UVv.append((t * .1, p[2]))
F, FUV, TAG = [], [], []
def quad_(q, uv, t): F.append(q); FUV.append(uv); TAG.append(t)
for j in range(nw):
    for a in range(N2): quad_([idx['p', j + 1, a], idx['p', j + 1, (a + 1) % N2], idx['p', j, (a + 1) % N2], idx['p', j, a]], [((a + d) / N2, V[idx['p', j + e, 0]][2]) for d, e in ((0, 1), (1, 1), (1, 0), (0, 0))], ('w', j, a))
easeL = lambda t: (.014 + .020 * t if not fem else .012 + .026 * t) + (.012 if WEAR in ('tunic', 'jacket') else 0)
for s, sg in enumerate((1, -1)):
    top = ([idx['p', nw, a] for a in range(0, K + 1)] if sg > 0 else [idx['p', nw, a % N2] for a in range(K, N2 + 1)]); brd = [idx['b', b] for b in (range(br - 1, 0, -1) if sg > 0 else range(1, br))]; ring0 = top + brd; n = len(ring0); prev = ring0
    for j in range(1, nl + 1):
        t = j / nl; z = ZC - .012 + (ZL - ZC + .012) * t; pts = band(z, 0.002 if sg > 0 else -.3, .3 if sg > 0 else -.002); m_ = min(1, t * 9); r = smooth_ring(pts, 72, easeL(t)); c = r.mean(0)
        if z < .16: q = band(.16, 0.002 if sg > 0 else -.3, .3 if sg > 0 else -.002); r = smooth_ring(q, 72, easeL(t)); r = r + (0, -.0)
        pr = np.array([V[i][:2] for i in ring0]); ang = np.arctan2(pr[:, 1] - pr.mean(0)[1], pr[:, 0] - pr.mean(0)[0]); a0 = ang[0]; even = a0 + np.arange(n) / n * 2 * math.pi; ang = np.unwrap(ang); u = min(1, t * 4); ang = ang * (1 - u) + even * u; k = (ang + math.pi / 2) / (2 * math.pi) * 72; i0 = np.floor(k).astype(int); fr = (k - i0)[:, None]; tgt = r[i0 % 72] * (1 - fr) + r[(i0 + 1) % 72] * fr; xy = pr * (1 - m_) + tgt * m_; cur = []
        if m_ < 1: xy[:, 0] = np.where(xy[:, 0] * sg < .004, .004 * sg, xy[:, 0])
        for i in range(n): cur.append(len(V)); V.append((*xy[i], z)); UVv.append((0, 0))
        for i in range(n):
            a, b = i, (i + 1) % n; quad_([cur[a], cur[b], prev[b], prev[a]], [(1.2 + s + (i + d) * .021, z + e) for d, e in ((0, 0), (1, 0), (1, .021), (0, .021))], ('l', sg, j - 1, i))
        prev = cur
V = np.array(V); rest = V.copy(); low = rest[:, 2] < .5; rest[low, 2] -= (.5 - rest[low, 2]) * .06      # a little too long, so the cloth breaks over the shoe
pin = np.clip((V[:, 2] - (ZW - .05)) / .03, 0, 1); LEGS = sim('legs', V, F, rest, pin, stiff=1.6, bend=2.2 if not fem else 1.2, mass=.16); LF, LUV, LTAG = F, FUV, TAG; LEGS = outside(LEGS, TEB, .006)
legtree = BVHTree.FromPolygons(LEGS.tolist(), LF)
# ================================================================ top
S_ = dict(hoodie=dict(ease=.17, hem=.83, hip=.05, cuff=.095, cuffx=-.005, arm=.255, hood=1, nk=.085), shirt=dict(ease=.15, hem=.76, hip=.13, cuff=.115, cuffx=-.01, arm=.235, hood=0, nk=.05), jacket=dict(ease=.20, hem=.80, hip=.12, cuff=.13, cuffx=0, arm=.255, hood=0, nk=.045),
    sweater=dict(ease=.13, hem=.85, hip=.05, cuff=.09, cuffx=-.01, arm=.215, hood=0, nk=.055), tunic=dict(ease=.16, hem=.52, hip=.30, cuff=.125, cuffx=0, arm=.23, hood=0, nk=.06), djellaba=dict(ease=.24, hem=.09, hip=.72, cuff=.17, cuffx=.0, arm=.27, hood=1, nk=.09))[WEAR]
sh = B0[(abs(abs(B0[:, 0]) - .12) < .012) & (B0[:, 2] < AZ + .13), 2].max(); ZT = sh + .028; big = max(0, max(girth(z) for z in np.arange(AZ - .28, AZ - .12, .02)) - 1.05); ZU = ZT - S_['arm'] - .16 * big; ZH = S_['hem'] * (AZ / 1.45); nkw = min(np.abs(band(z, d=.006)[:, 0]).max() for z in np.arange(AZ + .06, HEADTOP - .15, .008)); NR = nkw + (.018 if WEAR == 'sweater' else .024 if WEAR != 'shirt' else .013); gc = max(girth(z) for z in np.arange(AZ - .28, AZ - .12, .02)); gh = max(girth(z) for z in np.arange(max(ZH, .72 * AZ / 1.45), AZ - .4, .02))
WU = (gc + S_['ease'] + .35 * big) / 4; WH = (max(gh, gc * .9) + S_['hip']) / 4; XC = HX + S_['cuffx']; CU = S_['cuff'] + .05 * big; print('TOP', WEAR, 'neck', round(NR, 3), 'chest', round(gc, 2), 'hip', round(gh, 2), 'shoulder', round(ZT, 3))
ztop = lambda x, front: ZT - .035 * max(0, abs(x) - NR) / (WU - NR) - ((S_['nk'] if front else .012) * math.sqrt(max(0, 1 - (x / NR) ** 2)))
def depth(z, side): b = TR[(abs(TR[:, 2] - z) < .02) & (abs(TR[:, 0]) < .2), 1]; return (max(.08, -b.min()) if side < 0 else max(.07, b.max())) + .025
nx = int(round(2 * WU / CELL / 2)) * 2; nzl = int(round((ZU - ZH) / CELL)); nzu = int(round((ZT - ZU) / CELL)); ns = int(round((XC - WU) / CELL)); DEP = {(j, s): depth(max(ZH, .3) + (ZU - max(ZH, .3)) * min(1, j / nzl), s) for j in range(nzl + nzu + 1) for s in (-1, 1)}
verts, flat, idx, F, FUV, TAG = [], [], {}, [], [], []
def add(key, fx, fz, y):
    if key not in idx: idx[key] = len(verts); verts.append((fx, y, fz)); flat.append((fx, 0., fz))
    return idx[key]
def tv(i, j, side):
    u = 2 * i / nx - 1; front = side < 0
    if j <= nzl: z = ZH + (ZU - ZH) * j / nzl; w = WU + (WH - WU) * ((ZU - z) / (ZU - ZH)) ** 1.1
    else: w = WU; z = ZU + (ztop(u * w, front) - ZU) * (j - nzl) / nzu
    x = u * w; neck = j == nzl + nzu and abs(x) < NR - 1e-6; seam = (abs(u) == 1 and j <= nzl) or (j == nzl + nzu and not neck); dep = DEP[min(j, nzl), side]; a = max(0, 1 - abs(u) ** 2.6) ** .5; top = min(1, max(0, (nzl + nzu - j) / nzu * 1.5)) ** .5 if j > nzl else 1
    if j > nzl: a = max(a, .55 * (1 - ((2 * (j - nzl) / nzu) - 1) ** 2) ** .5 if 0 < j - nzl < nzu else 0)
    y = side * (dep * a * (top if not neck else .5) + (0 if seam else .004))
    if neck: y = side * (NR * 1.12 if front else NR * .95) * math.sqrt(1 - (x / NR) ** 2) + .004
    return add(('t', i, j, 0 if seam else side), x, z, y)
ARM = B0[(armw > .5)]; SL = {}
for sg in (1, -1):      # sleeves are cut round the real arm: middle line, height and depth of the arm at every step
    row = []
    for k in range(ns + 1):
        x = WU + (XC - WU) * k / ns; q = ARM[abs(ARM[:, 0] * sg - min(max(x, abs(TP[ix['upperarm_l'], 0, 3]) + .05), HX - .012)) < .014]; y0, y1, z0, z1 = q[:, 1].min(), q[:, 1].max(), q[:, 2].min(), q[:, 2].max(); row.append(((y0 + y1) / 2, (z0 + z1) / 2, (y1 - y0) / 2, (z1 - z0) / 2))
    row = np.array(row)
    for _ in range(4): row[1:-1] = (row[:-2] + 2 * row[1:-1] + row[2:]) / 4
    SL[sg] = row
def sv(sg, k, j, side):
    if k == 0: return tv(nx if sg > 0 else 0, nzl + j, side)
    t = k / ns; x = WU + (XC - WU) * t; h0, l0 = ztop(WU, True), ZU; ay, az, ry, rz = SL[sg][k]; e = min(1, t * 2.2); e = e * e * (3 - 2 * e); hw = max((h0 - l0) / 2 * (1 - t) ** 1.3 + CU / 2 * (1 - (1 - t) ** 1.3), math.pi / 4 * (ry + rz) + .012 + .012 * (1 - t)); mz = (h0 + l0) / 2 * (1 - e) + az * e; seam = j in (0, nzu); h = 2 * j / nzu - 1; z3 = mz + h * max(hw * .82, rz + .009) if t > .12 else mz + h * hw
    key = ('s', sg, k, j, 0 if seam else side)
    if key not in idx: idx[key] = len(verts); verts.append((sg * x, ay * e + .003 + side * (0 if seam else max(hw * .75, ry + .012) * math.sqrt(1 - h * h) + .004), z3)); flat.append((sg * x, 0., mz + h * hw))
    return idx[key]
def face(q, flip, uv, t): F.append(q[::-1] if flip else q); FUV.append(uv[::-1] if flip else uv); TAG.append(t)
for side in (-1, 1):
    for i in range(nx):
        for j in range(nzl + nzu): q = [tv(i, j, side), tv(i + 1, j, side), tv(i + 1, j + 1, side), tv(i, j + 1, side)]; face(q, side > 0, [(flat[v][0] + (1.5 if side > 0 else 0), flat[v][2]) for v in q], ('t', i, j, side))
    for sg in (-1, 1):
        for k in range(ns):
            for j in range(nzu): q = [sv(sg, k, j, side), sv(sg, k + 1, j, side), sv(sg, k + 1, j + 1, side), sv(sg, k, j + 1, side)]; face(q, side * sg > 0, [(flat[v][2] + 3, flat[v][0]) for v in q], ('s', k, j, side, sg))
nk = [i for i in range(nx + 1) if abs((2 * i / nx - 1) * WU) < NR - 1e-6]; J = nzl + nzu; left, right = nk[0] - 1, nk[-1] + 1; mid = nx // 2
ring = [tv(i, J, -1) for i in range(mid, right)] + [tv(right, J, -1)] + [tv(i, J, 1) for i in range(right - 1, left, -1)] + [tv(left, J, -1)] + [tv(i, J, -1) for i in range(left + 1, mid + 1)]; nr = len(ring) - 1; nh = 0; HB = len(verts)
if S_['hood']:
    HL = .42 if WEAR == 'hoodie' else .44; nh = int(round(HL / CELL)); hv = {}; dz = ZT - 1.565
    for a in range(nr + 1):
        P = np.array(verts[ring[a]]); th = a / nr; bk = 1 - abs(2 * th - 1); sg = 1 if th < .5 else -1
        for b in range(nh + 1):
            t = b / nh
            if b == 0: hv[a, b] = ring[a]; continue
            if b == nh and a > nr // 2: hv[a, b] = hv[nr - a, b]; continue
            A1 = P + np.array((0, .03 + .06 * bk, .11)); A2 = np.array((sg * (.20 - .20 * bk ** 2), .26 + .03 * bk, 1.60 + dz - .07 * bk)); A3 = np.array((0, .32 - .04 * bk, 1.40 + dz - .08 * bk)); p = (1 - t) ** 3 * P + 3 * (1 - t) ** 2 * t * A1 + 3 * (1 - t) * t * t * A2 + t ** 3 * A3; hv[a, b] = len(verts); verts.append(tuple(p)); flat.append(tuple(p))
    for a in range(nr):
        for b in range(nh):
            q = [hv[a, b], hv[a + 1, b], hv[a + 1, b + 1], hv[a, b + 1]]
            if len(set(q)) == 4: face(q, False, [(5 + (a + d) / nr * .55, (b + e) / nh * HL) for d, e in ((0, 0), (1, 0), (1, 1), (0, 1))], ('h', a, b))
V = np.array(verts); sw = np.zeros(len(V)); sw[HB:] = 1
nb = [set() for _ in V]      # start fully outside the body: any skin that begins outside the cloth would slip out of it when the arms drop
for f in F:
    for a, b in zip(f, f[1:] + f[:1]): nb[a].add(b); nb[b].add(a)
for it in range(12):
    n0 = 0
    for i in range(HB):
        p_, n_, _f, d_ = T0B.find_nearest(Vector(V[i]), .12)
        if p_ is not None and (Vector(V[i]) - p_).dot(n_) < .010: V[i] = np.array(p_) + np.array(n_) * .012; n0 += 1
    if it < 11: V[:HB] = np.array([V[i] * .6 + np.mean([V[j] for j in nb[i]], 0) * .4 if V[i][2] > ZH + .1 and it % 3 == 0 else V[i] for i in range(HB)])
ct = BVHTree.FromPolygons(V.tolist(), F); arm_ = [i for i in range(len(B0)) if armw[i] > .5 and abs(B0[i, 0]) < XC - .03]; out_ = 0
for i in arm_[::7]:
    h = ct.find_nearest(Vector(B0[i])); out_ += (Vector(B0[i]) - h[0]).dot(h[1]) > .002 if h[0] is not None else 0
print('TOP start: cloth points still touching', n0, 'arm points outside', out_, 'of', len(arm_[::7]))
gp = np.zeros(len(V))      # buttoned or knitted cuffs stay on the wrist and lead the sleeve; the rest hangs freely
for key, i in idx.items():
    if key[0] == 's': gp[i] = (1. if WEAR != 'djellaba' else .35) if key[2] >= ns - 1 else .06 * min(1, key[2] / 4)
soft = dict(hoodie=(1.1, 2.6, .2), shirt=(1., .7, .10), jacket=(1.6, 3.5, .2), sweater=(.8, 1.4, .17), tunic=(1., .5, .10), djellaba=(1., .9, .12))[WEAR]
TOP = sim('top', V, F, np.array(flat), gp, *soft, shrink=(sw, -.12)); HF = sc.objects['col']
lift = np.full(len(TOP), .011); TOP = outside(TOP, TEB, lift); TOP = outside(TOP, legtree, .007); TOP = outside(TOP, TEB, .009); TF, TUV, TTAG = F, FUV, TAG; toptree = BVHTree.FromPolygons(TOP.tolist(), TF); hemz = np.percentile(TOP[[idx['t', i, 0, s if 0 < i < nx else 0] for i in range(nx + 1) for s in (-1, 1)], 2], 10)
NECK = TOP[ring]
# ================================================================ finishing: thickness, hems, collars, buttons, shoes
M_ = {n: bpy.data.materials.new(n) for n in ('top', 'trim', 'button', 'legs', 'shoe', 'sole', 'scarf')}
def mk(name, v, f, uv=None, mat='top', sub=2, thick=.0022, off=1.):
    m = bpy.data.meshes.new(name); m.from_pydata(np.asarray(v, float).tolist(), [], f); o = bpy.data.objects.new(name, m); sc.collection.objects.link(o); m.materials.append(M_[mat]); m.polygons.foreach_set('use_smooth', [True] * len(m.polygons))
    if uv is not None: m.uv_layers.new(name='UV').data.foreach_set('uv', np.array([p for q in uv for p in q], 'f').ravel())
    else: m.uv_layers.new(name='UV')
    bm = bmesh.new(); bm.from_mesh(m); lone = [x for x in bm.verts if not x.link_faces]; bmesh.ops.delete(bm, geom=lone, context='VERTS'); bm.to_mesh(m); bm.free()
    if sub: s = o.modifiers.new('s', 'SUBSURF'); s.levels = sub
    if thick: s = o.modifiers.new('t', 'SOLIDIFY'); s.thickness = thick; s.offset = off
    bpy.context.view_layer.objects.active = o
    for x in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=x.name)
    return o
def pick(v, f, uv, tags, want, name, mat, thick, sub=3): k = [i for i, t in enumerate(tags) if want(t)]; return mk(name, v, [f[i] for i in k], [uv[i] for i in k], mat, sub, thick)
top_ = [mk('g', TOP, TF, TUV, 'top')]; cx = float(NECK[:, 0].mean()); cy = float(NECK[:, 1].mean())
hemrow = 3 if WEAR in ('hoodie', 'jacket', 'sweater') else 1; cuffrow = 3 if WEAR in ('hoodie', 'jacket', 'sweater', 'shirt') else 1
top_.append(pick(TOP, TF, TUV, TTAG, lambda t: (t[0] == 't' and t[2] < hemrow) or (t[0] == 's' and t[1] >= ns - cuffrow), 'hem', 'trim' if WEAR in ('hoodie', 'sweater', 'jacket') else 'top', .0045))
if WEAR == 'hoodie': top_.append(pick(TOP, TF, TUV, TTAG, lambda t: t[0] == 't' and t[3] < 0 and hemrow <= t[2] < hemrow + 9  and abs(t[1] - mid + .5) < 7, 'pocket', 'top', .0065)); top_.append(pick(TOP, TF, TUV, TTAG, lambda t: t[0] == 'h' and t[1] in (0, nr - 1), 'hoodedge', 'top', .006))
if WEAR in ('shirt', 'tunic', 'jacket'): top_.append(pick(TOP, TF, TUV, TTAG, lambda t: t[0] == 't' and t[3] < 0 and t[1] in ((mid - 1, mid) if WEAR != 'shirt' else (mid - 1, mid)) and (t[2] >= (J - 13 if WEAR == 'tunic' else 0)), 'placket', 'top', .0042))
if WEAR == 'shirt': top_.append(pick(TOP, TF, TUV, TTAG, lambda t: t[0] == 't' and t[3] < 0 and mid + 4 <= t[1] < mid + 10 and J - 13 <= t[2] < J - 6, 'pocket', 'top', .004))
if WEAR == 'djellaba': top_.append(pick(TOP, TF, TUV, TTAG, lambda t: (t[0] == 't' and t[3] < 0 and t[1] in (mid - 1, mid) and t[2] >= J - 20) or (t[0] == 'h' and t[1] in (0, nr - 1)) or (t[0] == 's' and t[1] >= ns - 1), 'braid', 'trim', .0055))
if WEAR in ('shirt', 'tunic', 'jacket', 'djellaba'):      # buttons (djellaba: the row of silk knots)
    col_ = sorted((t[2], i) for i, t in enumerate(TTAG) if t[0] == 't' and t[3] < 0 and t[1] == mid and t[2] >= (J - 20 if WEAR == 'djellaba' else J - 13 if WEAR == 'tunic' else 1)); Pp = np.array([TOP[TF[i][0]] for _, i in col_]); Nn = np.array([np.cross(TOP[TF[i][1]] - TOP[TF[i][0]], TOP[TF[i][3]] - TOP[TF[i][0]]) for _, i in col_]); Nn /= np.linalg.norm(Nn, axis=1, keepdims=True); Nn *= np.sign(-Nn[:, 1].mean()); seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Pp, axis=0), axis=1))]
    for d in np.arange(.012, seg[-1], dict(shirt=.095, tunic=.05, jacket=.012, djellaba=.02)[WEAR]):
        k = min(max(np.searchsorted(seg, d) - 1, 0), len(Nn) - 1); n_ = Nn[k]; p = np.array([np.interp(d, seg, Pp[:, q]) for q in range(3)]) + n_ * (.0072 if WEAR != 'djellaba' else .0105)
        if WEAR == 'djellaba': bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=.0052, location=p.tolist())
        elif WEAR == 'jacket': bpy.ops.mesh.primitive_cube_add(size=1, location=p.tolist()); bpy.context.object.scale = (.007, .010, .003)
        else: bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=.0055, depth=.0022, location=p.tolist())
        o = bpy.context.object; o.rotation_euler = Vector(n_).to_track_quat('Z', 'Y').to_euler(); o.data.materials.append(M_['trim' if WEAR == 'djellaba' else 'button']); bpy.ops.object.shade_smooth(); top_.append(o)
def collar(rows, thick, mat, gap):      # strip built up from the neckline; rows give (outward, up, extra drop at the front points)
    P = NECK.copy()
    for _ in range(3): P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    if not gap: P[0] = P[-1] = (P[0] + P[-1] + P[1] + P[-2]) / 4
    out = P - np.array((cx, cy, 0)); out[:, 2] = 0; out /= np.linalg.norm(out, axis=1, keepdims=True); vs, fs, uv = [], [], []
    for o_, u_, dr in rows:
        for a in range(nr + 1): e = max(0, 1 - min(a, nr - a) / 4.) ** 1.5; p = P[a] + out[a] * o_ + np.array((0, 0, u_ - dr * e)); p[1] -= dr * e * .35; p[0] += (gap * e * (1 if a < nr / 2 else -1)) if gap else 0; vs.append(p)
    for r in range(len(rows) - 1):
        for a in range(nr): fs.append([r * (nr + 1) + a, r * (nr + 1) + a + 1, (r + 1) * (nr + 1) + a + 1, (r + 1) * (nr + 1) + a]); uv.append([((a + d) * .02 + 7, (r + e) * .015) for d, e in ((0, 0), (1, 0), (1, 1), (0, 1))])
    return mk('collar', vs, fs, uv, mat, 2, thick, 0)
if WEAR == 'shirt': top_.append(collar([(.001, -.006, 0), (-.003, .014, 0), (-.002, .030, 0), (.005, .033, 0), (.013, .020, .004), (.021, -.002, .012), (.026, -.014, .030)], .0025, 'top', .010))
if WEAR == 'jacket': top_.append(collar([(.002, -.008, 0), (.0, .012, 0), (-.001, .032, 0), (.002, .048, 0)], .006, 'trim', .006))
if WEAR == 'sweater': top_.append(collar([(.003, -.006, 0), (-.001, .006, 0), (-.007, .018, 0)], .005, 'trim', 0))
if WEAR == 'tunic': top_.append(collar([(.002, -.006, 0), (-.001, .010, 0), (-.003, .024, 0)], .0035, 'top', .005))
def join(obs, name):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join() if len(obs) > 1 else None; obs[0].name = name; return obs[0]
OUTS = [join(top_, 'SM_Top_' + WHO + SFX)]
cut = hemz + .10; keepL = [i for i, f in enumerate(LF) if min(LEGS[f, 2]) < cut]; LEGO = [mk('l', LEGS, [LF[i] for i in keepL], [LUV[i] for i in keepL], 'legs')]; LEGO.append(pick(LEGS, LF, LUV, LTAG, lambda t: t[0] == 'l' and t[2] == nl - 1, 'lhem', 'legs', .004)); OUTS.append(join(LEGO, 'SM_Legs_' + WHO + SFX))
# trainers: closed upper lofted round each bare foot, thick sole, laces
PM = pose(END); REFR = np.asarray(W['ref']); shoes = []
for s in 'lr':
    foot, ball = PM[ix['foot_' + s], :3, 3], PM[ix['ball_' + s], :3, 3]; near = BE[(np.linalg.norm(BE - foot, axis=1) < .26) & (BE[:, 2] < foot[2] + .14)]; r = REFR[ix['foot_' + s], 3:7]; q = Quaternion((r[3], r[0], r[1], r[2])).to_matrix(); S3 = np.diag([1., -1, 1]); Rf = PM[ix['foot_' + s], :3, :3] @ (S3 @ np.array(q) @ S3).T; an = REFR[ix['foot_' + s], 2] / 100
    loc = ((near - foot) @ Rf) * np.array((1, -1, 1)); loc = loc[(np.abs(loc[:, 0]) < .08) & (loc[:, 1] > -.10) & (loc[:, 2] < .05)]; low = loc[loc[:, 2] < -an + .07]; yb, ye = low[:, 1].min(), low[:, 1].max(); zb = low[:, 2].min(); ny, na_ = 36, 32; LL = ye - yb; vs, so = [], []; back = lambda p: np.asarray(p) * np.array((1, -1, 1)) @ Rf.T + foot
    for i in range(ny):
        t = i / (ny - 1); y = yb - .008 + (LL + .020) * t; sl = low[np.abs(low[:, 1] - min(max(y, yb + .012), ye - .015)) < .014]; xa, xb, zt = sl[:, 0].min() - .006, sl[:, 0].max() + .006, sl[:, 2].max() + .009; k = 1.
        if t > .78: k = max(.10, (1 - ((t - .78) / .22) ** 2.6) ** .6)
        if t < .10: k = max(.45, (t / .10) ** .4)
        cx_, hw = (xa + xb) / 2, (xb - xa) / 2 * k; h_ = np.interp(t, [0, .08, .30, .40, .55, .75, .9, 1], [.070, .078, .092, .090, .070, .052, .046, .026]); fc_ = []
        for a in range(na_): th = 2 * math.pi * a / na_; cz, sz = math.cos(th), math.sin(th); p = 2.5 if sz < 0 else 2.0; rr = (abs(cz) ** p + abs(sz) ** p) ** (-1 / p); nar = 1 - .34 * max(0, sz) ** 1.5 * (1 if t < .55 else .5); vs.append((cx_ + hw * rr * cz * nar, y, zb + h_ / 2 + h_ / 2 * rr * sz))
        so.append((cx_, hw + .005, y))
    fs = [[i * na_ + a, i * na_ + (a + 1) % na_, (i + 1) * na_ + (a + 1) % na_, (i + 1) * na_ + a] for i in range(ny - 1) for a in range(na_)] + [list(range(na_))[::-1], [(ny - 1) * na_ + a for a in range(na_)]]; vs = np.array(vs)
    fs = [f for f in fs if not (.10 < (vs[f].mean(0)[1] - yb) / LL < .40 and vs[f].mean(0)[2] > zb + .074)]; ftree = BVHTree.FromPolygons(BE.tolist(), fc); shoes.append(mk('up', outside(back(vs), ftree, .006), fs, None, 'shoe', 2, .003, 0))
    ov = [(c - w, y) for c, w, y in so] + [(c + w, y) for c, w, y in so[::-1]]; no = len(ov); lv = []
    for z, g_ in ((-.022, -.004), (-.020, 0), (.004, .001), (.009, -.002), (.009, -.02)):
        c_ = np.mean(ov, 0); lift_ = lambda y: .010 * max(0, (y - (yb + LL * .8)) / (LL * .2)) ** 2
        for x, y in ov: d = np.array((x, y)) - c_; d = d * (1 + g_ / max(np.linalg.norm(d), .02)); lv.append((*(c_ + d), zb + z + lift_(y)))
    sf = [[r_ * no + a, r_ * no + (a + 1) % no, (r_ + 1) * no + (a + 1) % no, (r_ + 1) * no + a] for r_ in range(4) for a in range(no)] + [list(range(no))[::-1]]; shoes.append(mk('sole', back(lv), sf, None, 'sole', 0, 0))
    for li in range(5):      # laces
        y = yb + LL * (.44 + .055 * li); i = int(round((y - yb + .008) / (LL + .02) * (ny - 1))); arc = [vs[i * na_ + a] for a in range(5, 12)]; pts = back(np.array(arc) + (0, 0, .003)); cu = bpy.data.curves.new('lace', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1); [setattr(sp.points[j], 'co', (*p, 1)) for j, p in enumerate(pts)]; cu.bevel_depth = .0025; cu.bevel_resolution = 2; o = bpy.data.objects.new('lace', cu); sc.collection.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.convert(target='MESH'); o = bpy.context.object; o.data.materials.append(M_['sole']); shoes.append(o)
OUTS.append(join(shoes, 'SM_Shoes_' + WHO + SFX)); 
np.save(D + f'pose_{WHO}{SFX}.npy', PM)
if SFX:      # the shop dummy itself
    me = bpy.data.meshes.new('man'); me.from_pydata(lbs(co, wt, pose(END)).tolist(), [], fc); me.shade_smooth(); me.materials.append(bpy.data.materials.new('dummy')); o = bpy.data.objects.new(f'SM_Man_{WHO}{SFX}', me); sc.collection.objects.link(o); OUTS.append(o)
for o in OUTS:
    if o.name.startswith('SM_Shoes'):
        for p in o.data.uv_layers[0].data if o.data.uv_layers else []: pass
        ul = o.data.uv_layers[0] if o.data.uv_layers else o.data.uv_layers.new(name='UV')
        for l in o.data.loops: c = o.data.vertices[l.vertex_index].co; ul.data[l.index].uv = (c.x + c.z * .6, c.y + c.z * .3)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]) if o.name.startswith('SM_Shoes') else 0; bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free(); print('OUT', o.name, len(o.data.polygons), [m.name for m in o.data.materials])
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.export_scene.fbx(filepath=D + o.name + '.fbx', use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Y', axis_up='Z', mesh_smooth_type='OFF', use_mesh_modifiers=False, bake_anim=False)
if len(ARG) > 1:
    sc.frame_set(1); [bpy.data.objects.remove(o) for o in list(sc.objects) if o not in OUTS]; sk = bpy.data.materials.new('skin'); m = bpy.data.meshes.new('b'); m.from_pydata(BE.tolist(), [], fc); b = bpy.data.objects.new('b', m); sc.collection.objects.link(b); m.materials.append(sk); m.polygons.foreach_set('use_smooth', [True] * len(m.polygons))
    for n, c in dict(top=(.25, .30, .36), trim=(.12, .13, .16), button=(.7, .68, .6), legs=(.10, .14, .24), shoe=(.35, .35, .36), sole=(.75, .74, .7), scarf=(.55, .38, .36)).items(): M_[n].diffuse_color = (*c, 1)
    sk.diffuse_color = (.6, .38, .27, 1); sc.render.engine = 'BLENDER_WORKBENCH'; sh_ = sc.display.shading; sh_.light = 'STUDIO'; sh_.color_type = 'MATERIAL'; sh_.show_cavity = True; sh_.show_shadows = True; sc.render.resolution_x, sc.render.resolution_y = 520, 900; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 60
    for i, (d, dist, z) in enumerate((((.35, -1, .02), 4.3, .92), ((-.6, 1, .1), 4.3, .92), ((.3, -1, .08), 1.7, 1.40), ((.9, -.6, .4), 1.5, .15))):
        t = Vector((0, 0, z)); d = Vector(d).normalized(); cam.location = t + d * dist; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'{ARG[1]}/wear_{WHO}_{i}.png'; bpy.ops.render.render(write_still=True)
print('DONE', WHO)

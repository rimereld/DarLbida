"""Made from djellaba.py: the same pattern draped on a body that stands still, for shop windows (names S1, S7).
Cuts a djellaba as a real flat pattern (front, back, sleeves, hood), drapes it over the MetaHuman man with
Blender's cloth solver while he lowers his arms and walks, and exports the frozen result plus babouches.
blender -b --python blender/djellaba.py -- [cell_cm] [stop_time_s] [name]
Space: Blender metres, man faces -Y. Unreal component space = (x, -y, z) * 100."""
import bpy, bmesh, sys, os, json, math, numpy as np
from mathutils import Quaternion, Vector
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
CELL = float(A[0]) / 100 if A else .02; STOP = float(A[1]) if len(A) > 1 else 1.0; NAME = A[2] if len(A) > 2 else '1'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = ROOT + '/people/'
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30
W = json.load(open(D + f'walk{NAME}.json')); names = W['names']; ix = {n: i for i, n in enumerate(names)}
def mats(rows):     # UE rows -> 4x4 in Blender metres (mirror Y)
    r = np.asarray(rows, float); q = r[:, 3:7]; x, y, z, w = q.T; M = np.zeros((len(r), 4, 4)); M[:, 3, 3] = 1
    M[:, 0, 0] = 1 - 2 * (y * y + z * z); M[:, 0, 1] = 2 * (x * y - z * w); M[:, 0, 2] = 2 * (x * z + y * w); M[:, 1, 0] = 2 * (x * y + z * w); M[:, 1, 1] = 1 - 2 * (x * x + z * z); M[:, 1, 2] = 2 * (y * z - x * w)
    M[:, 2, 0] = 2 * (x * z - y * w); M[:, 2, 1] = 2 * (y * z + x * w); M[:, 2, 2] = 1 - 2 * (x * x + y * y); M[:, :3, 3] = r[:, :3] / 100
    S = np.diag([1., -1, 1, 1]); return S @ M @ S
REF = mats(W['ref']); WALK = [mats(f) for f in W['frames']]
# ---------------------------------------------------------------- body + head as one collision mesh with bone weights
def imp(f):
    b = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=D + f, use_anim=False); n = [o for o in bpy.data.objects if o not in b]
    return next(o for o in n if o.type == 'MESH'), next(o for o in n if o.type == 'ARMATURE')
body, arm = imp(f'man{NAME}_body.fbx'); head, harm = imp(f'man{NAME}_head.fbx'); parent = {b.name: (b.parent.name if b.parent else 'root') for b in arm.data.bones}
def grab(o, keep=None, ratio=1.):
    me = o.data; me.transform(o.matrix_world); o.matrix_world.identity(); o.parent = None
    for m in list(o.modifiers): o.modifiers.remove(m)
    if keep is not None:
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index not in keep], context='FACES'); bm.to_mesh(me); bm.free()
    if ratio < 1:
        bpy.context.view_layer.objects.active = o; m = o.modifiers.new('d', 'DECIMATE'); m.ratio = ratio; bpy.ops.object.modifier_apply(modifier='d')
    vg = {g.index: g.name for g in o.vertex_groups}; n = len(me.vertices); w = np.zeros((n, len(names))); co = np.array([v.co for v in me.vertices])
    for v in me.vertices:
        for g in v.groups:
            b = vg[g.group]; w[v.index, ix.get(b, ix['head'])] += g.weight
    w /= np.maximum(w.sum(1, keepdims=True), 1e-6); return co, w, [tuple(p.vertices) for p in me.polygons]
skin = [i for i, m in enumerate(head.data.materials) if m and 'Skin_Baked_LOD0' in m.name]
fullco, fullw, fullf = grab(body.copy() if False else body, None, 1.); hco, hw, hf = grab(head, skin, .35)
BI = np.linalg.inv(REF)
def lbs(co, w, P):
    T = P @ BI; h = np.c_[co, np.ones(len(co))]; return np.einsum('vb,bij,vj->vi', w, T, h, optimize=True)[:, :3]
# ---------------------------------------------------------------- poses: T-pose -> walk
def desc(b): 
    r = []
    for n in names:
        p = n
        while p in parent and p != b: p = parent[p] if parent[p] != p else None
        if p == b: r.append(ix[n])
    return r
def rot_to(P, joint, child, target):
    o = P[ix[joint], :3, 3]; d = P[ix[child], :3, 3] - o; q = Vector(d).rotation_difference(Vector(target)).to_matrix(); R = np.eye(4); R[:3, :3] = q; R[:3, 3] = o - np.array(q) @ o; k = desc(joint); P[k] = R @ P[k]
TP = REF.copy()
for s, sg in (('l', 1), ('r', -1)):
    sg = np.sign(REF[ix['hand_' + s], 0, 3]); rot_to(TP, 'upperarm_' + s, 'lowerarm_' + s, (sg, 0, -.02)); rot_to(TP, 'lowerarm_' + s, 'hand_' + s, (sg, 0, -.02)); rot_to(TP, 'hand_' + s, 'middle_01_' + s, (sg, 0, -.02))
order = [];
def visit(n):
    if n not in order: (parent.get(n, 'root') != n and n in parent and visit(parent[n])); order.append(n)
for n in names: visit(n)
def local(P):
    L = P.copy()
    for n in names:
        if n in parent: L[ix[n]] = np.linalg.inv(P[ix[parent[n]]]) @ P[ix[n]]
    return L
def blend(LA, LB, t):
    G = np.zeros_like(LA)
    for n in order:
        i = ix[n]; a, b = LA[i], LB[i]; qa, qb = Quaternion(), Quaternion(); from mathutils import Matrix
        q = Matrix(a[:3, :3].tolist()).to_quaternion().slerp(Matrix(b[:3, :3].tolist()).to_quaternion(), t); m = np.eye(4); m[:3, :3] = np.array(q.to_matrix()); m[:3, 3] = a[:3, 3] * (1 - t) + b[:3, 3] * t
        G[i] = (G[ix[parent[n]]] @ m) if n in parent else m
    return G
LT = local(TP); LW = [local(w) for w in WALK]
def walk_local(t):
    k = (t / W['step']) % 60; i = int(k); return LW[i], LW[i + 1], k - i
HOLD, LOWER, N = 12, 45, int(round(STOP * 30)) + 45; T0 = STOP - (N / 30)
def pose(f):        # f from 1
    if f <= HOLD: return TP
    P = STAND
    if f < HOLD + LOWER: t = (f - HOLD) / LOWER; t = t * t * (3 - 2 * t); return blend(LT, local(P), t)
    return P
END = HOLD + LOWER + N
STAND = REF.copy()      # a shop bust: standing still, arms hanging a little away from the body
for s_ in 'lr': sg = np.sign(REF[ix['hand_' + s_], 0, 3]); rot_to(STAND, 'upperarm_' + s_, 'lowerarm_' + s_, (sg * .30, .04, -1)); rot_to(STAND, 'lowerarm_' + s_, 'hand_' + s_, (sg * .22, -.06, -1))
# collision mesh
bco, bw, bf = fullco, fullw, fullf
co = np.r_[bco, hco]; wt = np.r_[bw, hw]; fc = bf + [tuple(i + len(bco) for i in p) for p in hf]
me = bpy.data.meshes.new('col'); me.from_pydata(lbs(co, wt, TP).tolist(), [], fc); col = bpy.data.objects.new('col', me); sc.collection.objects.link(col)
print('SHOULDER top near neck', [round(lbs(co, wt, TP)[(abs(lbs(co, wt, TP)[:, 0] - x) < .01), 2].max(), 3) for x in (.08, .11, .15, .2, .4)], 'wrist x', TP[ix['hand_l'], 0, 3], 'hand z', TP[ix['hand_l'], 2, 3])
col.shape_key_add(name='Basis')
frames = list(range(1, END + 1, 2)) + ([END] if END % 2 == 0 else [])
for f in frames:
    k = col.shape_key_add(name=f'f{f}'); k.data.foreach_set('co', lbs(co, wt, pose(f)).ravel()); i = frames.index(f)
    for j, v in ((i - 1, 0), (i, 1), (i + 1, 0)):
        if 0 <= j < len(frames): k.value = v; k.keyframe_insert('value', frame=frames[j])
an = col.data.shape_keys.animation_data.action
fcs = an.fcurves if hasattr(an, 'fcurves') else an.layers[0].strips[0].channelbag(an.slots[0]).fcurves
for c in fcs:
    for kp in c.keyframe_points: kp.interpolation = 'LINEAR'
col.modifiers.new('c', 'COLLISION'); col.collision.thickness_outer = .006; col.collision.thickness_inner = .02; col.collision.cloth_friction = 5; col.collision.damping = .3
# ---------------------------------------------------------------- pattern (flat = rest shape, inflated = start)
ZT, ZU, ZH, WU, WH, XC, CB = 1.565, 1.275, .075, .325, .50, .755, 1.365      # shoulder line, underarm, hem, half widths, cuff x, cuff bottom
DZ = TP[ix['upperarm_l'], 2, 3] - 1.453; ZT += DZ; ZU += DZ; CB += DZ; XC += abs(TP[ix['hand_l'], 0, 3]) - .7246; print('FIT shoulder', round(DZ, 3), 'cuff', round(XC, 3))      # cut to his own height and arm length
NR = .083       # neck half width
ztop = lambda x, front: ZT - .035 * max(0, abs(x) - NR) / (WU - NR) - ((.085 if front else .012) * math.sqrt(max(0, 1 - (x / NR) ** 2)))
verts, flat, uv, idx, faces, tag = [], [], [], {}, [], []
nx = int(round(2 * WU / CELL / 2)) * 2; nzl = int(round((ZU - ZH) / CELL)); nzu = int(round((ZT - ZU) / CELL)); ns = int(round((XC - WU) / CELL))
def add(key, fx, fz, y, side):
    if key not in idx: idx[key] = len(verts); verts.append((fx, y, fz)); flat.append((fx, 0., fz)); uv.append((fx + (1.2 if side > 0 else 0), fz))
    return idx[key]
def tv(i, j, side):     # torso column i (0..nx), row j (0..nzl+nzu)
    u = 2 * i / nx - 1; front = side < 0
    if j <= nzl: z = ZH + (ZU - ZH) * j / nzl; t = (ZU - z) / (ZU - ZH); w = WU + (WH - WU) * t ** 1.1
    else: w = WU; z = ZU + (ztop(u * w, front) - ZU) * (j - nzl) / nzu
    x = u * w; neck = j == nzl + nzu and abs(x) < NR - 1e-6; seam = (abs(u) == 1 and j <= nzl) or (j == nzl + nzu and not neck)
    dep = (.17 if front else .15); a = max(0, 1 - abs(u) ** 2.6) ** .5; top = min(1, max(0, (nzl + nzu - j) / nzu * 1.5)) ** .5 if j > nzl else 1
    if j > nzl: a = max(a, .60 * (1 - ((2 * (j - nzl) / nzu) - 1) ** 2) ** .5 if 0 < j - nzl < nzu else 0)
    y = side * (dep * a * (top if not neck else .5) + (0 if seam else .004)) - .005
    if neck: y = side * (.098 if front else .075) * math.sqrt(1 - (x / NR) ** 2) + .0
    return add(('t', i, j, 0 if seam else side), x, z, y, side)
def sv(sg, k, j, side):   # sleeve column k (0..ns), row j (0..nzu)
    if k == 0: return tv(nx if sg > 0 else 0, nzl + j, side)
    t = k / ns; x = WU + (XC - WU) * t; hi = ztop(WU, True) - .01 * t; lo = ZU + (CB - ZU) * (1 - (1 - t) ** 1.8); z = lo + (hi - lo) * j / nzu; seam = j in (0, nzu); h = 2 * j / nzu - 1
    return add(('s', sg, k, j, 0 if seam else side), sg * x, z, side * (0 if seam else .60 * .15 * (1 - .15 * t) * math.sqrt(1 - h * h) + .004) - .005, side)
for side in (-1, 1):
    for i in range(nx):
        for j in range(nzl + nzu):
            q = [tv(i, j, side), tv(i + 1, j, side), tv(i + 1, j + 1, side), tv(i, j + 1, side)]; faces.append(q if side < 0 else q[::-1]); tag.append(('t', i, j, side))
    for sg in (-1, 1):
        for k in range(ns):
            for j in range(nzu):
                q = [sv(sg, k, j, side), sv(sg, k + 1, j, side), sv(sg, k + 1, j + 1, side), sv(sg, k, j + 1, side)]; faces.append(q if side * sg < 0 else q[::-1]); tag.append(('s', k, j, side, sg))
# hood, thrown back: columns run from the neckline to the tip; the slit between first and last column is the face opening
nk = [i for i in range(nx + 1) if abs((2 * i / nx - 1) * WU) < NR - 1e-6]; J = nzl + nzu; left, right = nk[0] - 1, nk[-1] + 1; mid = nx // 2
ring = [tv(i, J, -1) for i in range(mid, right)] + [tv(right, J, -1)] + [tv(i, J, 1) for i in range(right - 1, left, -1)] + [tv(left, J, -1)] + [tv(i, J, -1) for i in range(left + 1, mid + 1)]
nr = len(ring) - 1; HL = .46; nh = int(round(HL / CELL)); base = len(verts); hv = {}
for a in range(nr + 1):
    P = np.array(verts[ring[a]]); th = a / nr; bk = 1 - abs(2 * th - 1); sg = 1 if th < .5 else -1
    for b in range(nh + 1):
        t = b / nh
        if b == 0: hv[a, b] = ring[a]; continue
        if b == nh and a > nr // 2: hv[a, b] = hv[nr - a, b]; continue
        A0 = P; A1 = P + np.array((0, .03 + .06 * bk, .11)); A2 = np.array((sg * (.21 - .21 * bk ** 2), .26 + .03 * bk, 1.60 + DZ - .07 * bk)); A3 = np.array((0, .33 - .04 * bk, 1.40 + DZ - .10 * bk))
        p = (1 - t) ** 3 * A0 + 3 * (1 - t) ** 2 * t * A1 + 3 * (1 - t) * t * t * A2 + t ** 3 * A3
        hv[a, b] = len(verts); verts.append(tuple(p)); flat.append(tuple(p)); uv.append((3 + (th - .5) * .55, t * HL))
HB = base
for a in range(nr):
    for b in range(nh):
        q = [hv[a, b], hv[a + 1, b], hv[a + 1, b + 1], hv[a, b + 1]]
        if len(set(q)) == 4: faces.append(q); tag.append(('h', a, b))
V = np.array(verts); F2 = np.array(flat); print('PATTERN verts', len(V), 'faces', len(faces), 'ring', nr)
gm = bpy.data.meshes.new('djellaba'); gm.from_pydata(V.tolist(), [], faces); g = bpy.data.objects.new('djellaba', gm); sc.collection.objects.link(g)
ul = gm.uv_layers.new(name='UV'); li = np.zeros(len(gm.loops), int); gm.loops.foreach_get('vertex_index', li); UV = np.array(uv)[li]
for p in gm.polygons:       # keep every panel's seam UVs on its own side
    t = tag[p.index]; ls = list(p.loop_indices)
    if t[0] in 'ts': UV[ls, 0] = np.array([F2[li[l], 0] for l in ls]) + (1.2 if t[3] > 0 else 0)
    elif t[0] == 'h': UV[ls] = [(3 + ((t[1] + da) / nr - .5) * .55, (t[2] + db) / nh * HL) for da, db in ((0, 0), (1, 0), (1, 1), (0, 1))]
ul.data.foreach_set('uv', UV.ravel()); g.shape_key_add(name='Basis'); fk = g.shape_key_add(name='flat'); fk.value = 0; R = F2.copy(); R[:HB] = F2[:HB]; fk.data.foreach_set('co', R.ravel())
hg = g.vertex_groups.new(name='full'); hg.add([int(i) for i in range(HB, len(V))], 1., 'REPLACE')
m = g.modifiers.new('cloth', 'CLOTH'); c = m.settings; c.quality = 10; c.mass = .12 * (CELL / .02) ** 2; c.tension_stiffness = 22; c.compression_stiffness = 22; c.shear_stiffness = 7; c.bending_stiffness = 1.0; c.tension_damping = 8; c.compression_damping = 8; c.shear_damping = 5; c.bending_damping = .6; c.air_damping = 1.6
c.rest_shape_key = fk; c.vertex_group_shrink = 'full'; c.shrink_min = 0; c.shrink_max = -.16
k = m.collision_settings; k.collision_quality = 5; k.distance_min = .004; k.use_self_collision = True; k.self_distance_min = .004; k.self_friction = 6
m.point_cache.frame_start = 1; m.point_cache.frame_end = END; sc.frame_start = 1; sc.frame_end = END
import time; t0 = time.time()
for f in range(1, END + 1):
    sc.frame_set(f)
    if f % 15 == 0: print('SIM', f, '/', END, round(time.time() - t0), 's', flush=True)
dg = bpy.context.evaluated_depsgraph_get(); r = np.array([v.co for v in g.evaluated_get(dg).data.vertices]); print('BBOX', r.min(0), r.max(0))
np.savez(D + f'drape_{NAME}.npz', v=r, faces=np.array(faces, dtype=object), uv=UV, tag=np.array([repr(t) for t in tag]), body=lbs(co, wt, pose(END)), nx=nx, nzl=nzl, nzu=nzu, ns=ns, nr=nr, nh=nh, allow_pickle=True)
json.dump([list(p) for p in fc], open(D + f'body_faces_{NAME}.json', 'w')); np.save(D + f'pose_{NAME}.npy', pose(END))
bpy.ops.wm.save_as_mainfile(filepath=D + f'drape_{NAME}.blend')

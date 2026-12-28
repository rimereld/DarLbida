"""Headscarf modelled on the finished head and clothes: a smooth cap round the face, and a loose length wrapped round the neck in soft folds.
blender -b --python blender/scarf.py -- <who> [preview dir]     run after streetwear.py, needs people/SM_Top_<who>.fbx -> people/SM_Scarf_<who>.fbx"""
import sys, os, json, math
ARG = sys.argv[sys.argv.index('--') + 1:]; WHO = ARG[0]; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CFG = json.load(open(ROOT + '/scripts/men.json'))[WHO]
sys.argv = ['x', '--', '2', str(CFG['step']), WHO]; src = open(ROOT + '/blender/djellaba.py').read(); exec(compile(src[:src.index('# ---------------------------------------------------------------- pattern')], 'body', 'exec'))
from mathutils.bvhtree import BVHTree
B0 = lbs(co, wt, TP); PM = pose(END); BE = lbs(co, wt, PM); TEB = BVHTree.FromPolygons(BE.tolist(), fc)
bpy.ops.import_scene.fbx(filepath=D + f'SM_Top_{WHO}.fbx', axis_forward='-Y', axis_up='Z'); topo = bpy.context.selected_objects[0]; tv = np.array([topo.matrix_world @ v.co for v in topo.data.vertices]); toptree = BVHTree.FromPolygons(tv.tolist(), [list(p.vertices) for p in topo.data.polygons]); print('TOP', np.round(tv.min(0), 2), np.round(tv.max(0), 2), 'BODY', np.round(BE.min(0), 2), np.round(BE.max(0), 2))
AZ = TP[ix['upperarm_l'], 2, 3]; top = B0[:, 2].max(); hb = TP[ix['head'], :3, 3]; zch = min(z for z in np.arange(AZ + .05, top - .1, .003) if B0[(abs(B0[:, 2] - z) < .004) & (abs(B0[:, 0]) < .02), 1].min() < hb[1] - .085)
hd = B0[(B0[:, 2] > zch + .06)]; C0 = np.array((0, (hd[:, 1].min() + .018 + hd[:, 1].max()) / 2, (top + zch) / 2)); M = PM[ix['head']] @ np.linalg.inv(TP[ix['head']]); C = (M @ np.r_[C0, 1])[:3]; R3 = M[:3, :3]; chin = (M @ np.r_[0, C0[1], zch, 1])[:3]; print('HEAD', round(zch, 3), round(top, 3), np.round(C, 3))
sm = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
def fold(q): p = q % 1; return np.where(p < .72, sm(p / .72), sm((1 - p) / .28))      # a soft roll with one steeper side
def blur(A, n, wrap):      # rows x columns
    for _ in range(n):
        B = A.copy(); B[1:-1] = (A[:-2] + 2 * A[1:-1] + A[2:]) / 4; A = B; A = (np.roll(A, 1, 1) + 2 * A + np.roll(A, -1, 1)) / 4 if wrap else A
    return A
def ray(o, d, dist, trees): h = [t.ray_cast(Vector(o), Vector(d), dist) for t in trees]; h = [x[0] for x in h if x[0] is not None]; return h
# ---------------- cap: rings round the face, from the hem at the face to the back of the head
na, nt = 120, 44; phi = np.arange(na) / na * 2 * math.pi; up, si = np.cos(phi), np.sin(phi)      # 0 = forehead, pi = under the chin
th0 = np.radians(np.interp(np.abs((phi + math.pi) % (2 * math.pi) - math.pi), np.radians([0, 45, 90, 125, 155, 180]), CFG.get('face', [41, 50, 61, 60, 57, 57]))); T = np.linspace(0, 1, nt)[:, None]; TH = th0 + (math.pi - th0) * T
Dl = np.stack([np.sin(TH) * si, -np.cos(TH) * np.ones(na), np.sin(TH) * up], -1); Dw = Dl @ R3.T; RR = np.zeros((nt, na))
for i in range(nt):
    for k in range(na): h = ray(C + Dw[i, k] * .19, -Dw[i, k], .19, [TEB]); r = np.linalg.norm(np.array(h[0]) - C) if h else 0; RR[i, k] = r if r > .06 else .09
low = Dl[..., 2] < -.62; RR[low] = np.minimum(RR[low], .118); body = RR.copy()
for _ in range(9): RR = np.maximum(RR, blur(RR, 5, True))      # bridges the ears and the hollows
RR = blur(RR, 14, True); RR = np.maximum(RR, blur(body, 2, True)); back = sm((TH - 1.0) / 1.2); bun = np.exp(-(((Dl[..., 1] - .86) / .30) ** 2 + ((Dl[..., 2] + .10) / .45) ** 2 + (Dl[..., 0] / .55) ** 2))
FD = fold((TH - th0) * 3.4 + .22 * np.sin(phi * 2 + .6) + .12 * np.sin(phi * 3)) * sm((TH - th0) / .25) * (1 - sm((TH - 1.9) / .8)) * (.35 + .65 * sm(.6 - up)); OFF = .006 + .011 * back + .022 * bun + .0055 * FD; OFF[0] = .0035; OFF[1] = .0065
CAP = C + Dw * (RR + OFF)[..., None]
# ---------------- wrap: hugs the jaw, falls round the neck, lies on the shoulders and the chest
nb, nj = 132, 60; a = np.arange(nb) / nb * 2 * math.pi; f, s_, b_ = np.maximum(np.cos(a), 0), np.sin(a), np.maximum(-np.cos(a), 0); sd = int(WHO) * 1.7      # a = 0 front
ct = BVHTree.FromPolygons(CAP.reshape(-1, 3).tolist(), [[i * na + k, i * na + (k + 1) % na, (i + 1) * na + (k + 1) % na, (i + 1) * na + k] for i in range(nt - 1) for k in range(na)])
X = np.array((C[0], C[1] + .012)); zt = chin[2] + .004 * f + .052 * s_ ** 2 + .035 * b_ + .012 * np.sin(a); zb = chin[2] - .055 - .185 * f ** 1.4 - .035 * s_ ** 2 - (.045 if CFG['wear'] == 'djellaba' else .125) * b_; tt = np.linspace(0, 1, nj); W_ = np.zeros((nj, nb, 3)); hit = np.zeros((nj, nb))
for j, t in enumerate(tt):
    for k in range(nb):
        z = zt[k] + (zb[k] - zt[k]) * t; d = np.array((math.sin(a[k]), -math.cos(a[k]), 0)); h = ray((X[0] + d[0] * .35, X[1] + d[1] * .35, z), -d, .35, [TEB, ct, toptree] if t < .45 or abs(math.cos(a[k])) > .55 else [TEB, ct]); r = max([(np.array(p)[:2] - X) @ d[:2] for p in h] + [.05]); hit[j, k] = min(r, .125 if t < .45 else .20)
ro = .108 * f ** 2 + .170 * s_ ** 2 + (.105 if CFG['wear'] == 'djellaba' else .120) * b_ ** 2
for j, t in enumerate(tt): W_[j, :, 0] = 0
prof = np.array([np.maximum(hit[:max(1, int(j * .4) + 1)].max(0) if j < 6 else hit[j], hit[0] * (1 - .25 * sm(t / .5))) + .007 + .010 * sm(t / .3) for j, t in enumerate(tt)]); prof = prof + (np.maximum(ro, prof) - prof) * sm((tt[:, None] - .30) / .70); prof = blur(prof, 10, True)
Z = zt + (zb - zt) * tt[:, None]
for j in range(nj):
    for k in range(nb):
        x, y = X[0] + prof[j, k] * math.sin(a[k]), X[1] - prof[j, k] * math.cos(a[k])
        if tt[j] > .25: h = ray((x, y, chin[2] - .012), (0, 0, -1), .5, [toptree]); Z[j, k] = max([Z[j, k]] + [p.z + .010 for p in h])
        W_[j, k] = x, y, Z[j, k]
W_ = np.stack([blur(W_[..., c], 6, True) for c in range(3)], -1)
def normals(P): du = np.roll(P, -1, 1) - np.roll(P, 1, 1); dv = np.gradient(P, axis=0); n = np.cross(dv, du); n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9; return n
N = normals(W_); out = np.stack([np.sin(a), -np.cos(a), a * 0 + .3], -1); N *= np.sign((N * out).sum(-1).mean()); t2 = tt[:, None]
q = t2 * (4.6 + .8 * np.cos(a)) + .55 * np.sin(a + .7 + .25 * math.sin(sd)) + .22 * np.sin(2 * a + 1.9 + sd) + .10 * np.sin(5 * a + sd); amp = (.010 + .006 * f + .003 * np.sin(3 * a + 2)) * sm(t2 / .10) * (1 - .75 * sm((t2 - .82) / .18)); W_ = W_ + N * (fold(q) * amp)[..., None]
def outside(P, tree, gap):
    P = P.reshape(-1, 3).copy()
    for _ in range(3):
        for i, v in enumerate(P):
            p, n, _f, _d = tree.find_nearest(Vector(v), .05)
            if p is not None and (Vector(v) - p).dot(n) < gap: P[i] = v + np.array(n) * (gap - (Vector(v) - p).dot(n))
    return P
W_ = outside(outside(W_, TEB, .006), toptree, .010).reshape(nj, nb, 3); W_ = np.concatenate([np.stack([blur(W_[..., c], 1, True) for c in range(3)], -1)])
# ---------------- out
mt = bpy.data.materials.new('scarf'); obs = []
def grid(P, uv, name, thick):
    r, c = P.shape[:2]; fs = [[i * c + k, i * c + (k + 1) % c, (i + 1) * c + (k + 1) % c, (i + 1) * c + k] for i in range(r - 1) for k in range(c)]; us = [(uv[0] * (k + e), uv[1] * (i + g)) for i in range(r - 1) for k in range(c) for e, g in ((0, 0), (1, 0), (1, 1), (0, 1))]
    if (np.cross(P[2, 1] - P[2, 0], P[3, 0] - P[2, 0]) @ (P[2, 0] - (C if name == 'cap' else np.r_[X, P[2, 0, 2]]))) < 0: fs = [x[::-1] for x in fs]; us = [us[4 * i + 3 - j] for i in range(len(fs)) for j in range(4)]
    m = bpy.data.meshes.new(name); m.from_pydata(P.reshape(-1, 3).tolist(), [], fs); o = bpy.data.objects.new(name, m); sc.collection.objects.link(o); m.materials.append(mt); m.uv_layers.new(name='UV').data.foreach_set('uv', np.array(us, 'f').ravel()); m.polygons.foreach_set('use_smooth', [True] * len(fs))
    s = o.modifiers.new('s', 'SUBSURF'); s.levels = 1; s = o.modifiers.new('t', 'SOLIDIFY'); s.thickness = thick; s.offset = 1; bpy.context.view_layer.objects.active = o; [bpy.ops.object.modifier_apply(modifier=x.name) for x in list(o.modifiers)]; obs.append(o)
grid(CAP, (.0052, .0052), 'cap', .0022); grid(W_, (.0060, .0050), 'wrap', .0022)
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); o = obs[0]; o.name = 'SM_Scarf_' + WHO
bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free(); print('OUT', o.name, len(o.data.polygons))
bpy.ops.export_scene.fbx(filepath=D + o.name + '.fbx', use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Y', axis_up='Z', mesh_smooth_type='OFF', use_mesh_modifiers=False, bake_anim=False)
if len(ARG) > 1:
    sc.frame_set(1); [bpy.data.objects.remove(x) for x in list(sc.objects) if x not in (o, topo)]; sk = bpy.data.materials.new('skin'); m = bpy.data.meshes.new('b'); m.from_pydata(BE.tolist(), [], fc); b = bpy.data.objects.new('b', m); sc.collection.objects.link(b); m.materials.append(sk); m.polygons.foreach_set('use_smooth', [True] * len(m.polygons)); mt.diffuse_color = (.55, .38, .36, 1); sk.diffuse_color = (.6, .38, .27, 1)
    for x in topo.data.materials: x.diffuse_color = (.25, .30, .36, 1)
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.show_shadows = True; sc.render.resolution_x = sc.render.resolution_y = 700; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 60
    for i, d in enumerate(((.3, -1, .08), (1, -.15, .1), (-.5, 1, .2))):
        t = Vector((C[0], C[1], C[2] - .10)); d = Vector(d).normalized(); cam.location = t + d * 1.15; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'{ARG[1]}/scarf_{WHO}_{i}.png'; bpy.ops.render.render(write_still=True)
print('DONE', WHO)

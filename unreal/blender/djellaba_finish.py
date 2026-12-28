"""Turns the draped cloth into the final djellaba: smooth folds, cloth thickness, braided sfifa trim with knots, babouches.
blender -b --python blender/djellaba_finish.py -- <name>   -> people/SM_Djellaba_<name>.fbx (slot 0 wool, 1 braid), SM_Babouches_<name>.fbx (0 leather, 1 sole)"""
import bpy, bmesh, sys, os, json, math, numpy as np
NAME = sys.argv[-1]; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = ROOT + '/people/'
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; Z = np.load(D + f'drape_{NAME}.npz', allow_pickle=True)
V, F, UV, T = Z['v'], [list(map(int, f)) for f in Z['faces']], Z['uv'], [eval(t) for t in Z['tag']]; nx, nzl, nzu, ns, nr, nh = (int(Z[k]) for k in ('nx', 'nzl', 'nzu', 'ns', 'nr', 'nh')); J = nzl + nzu
# keep the cloth a finger's width off the skin, so muscles that Unreal bulges out never show through
from mathutils.bvhtree import BVHTree
from mathutils import Vector
SK = BVHTree.FromPolygons(Z['body'].tolist(), json.load(open(D + f'body_faces_{NAME}.json')))
sh0, cx0 = [(p[2], p[0]) for p in [np.load(D + f'pose_{NAME}.npy')[json.load(open(D + f'walk{NAME}.json'))['names'].index('neck_01'), :3, 3]]][0]
for _ in range(2):
    for i, v in enumerate(V):
        p, n, _f, dist = SK.find_nearest(Vector(v), .05)
        if p is None or v[2] < .35: continue
        d = (Vector(v) - p).dot(n)
        gap = .013 + .019 * min(1, max(0, (v[2] / sh0 - .66) / .08)) * min(1, max(0, (.93 - v[2] / sh0) / .06)) * min(1, max(0, (.24 - abs(v[0] - cx0)) / .06))      # more over the chest
        if d < gap: V[i] = v + np.array(n) * (gap - d)
wool, braid = bpy.data.materials.new('wool'), bpy.data.materials.new('braid')
def mk(name, v, f, uv=None, mats=(wool,)):
    m = bpy.data.meshes.new(name); m.from_pydata(np.asarray(v).tolist(), [], f); o = bpy.data.objects.new(name, m); sc.collection.objects.link(o)
    if uv is not None: m.uv_layers.new(name='UV').data.foreach_set('uv', np.asarray(uv).ravel())
    for x in mats: m.materials.append(x)
    m.polygons.foreach_set('use_smooth', [True] * len(m.polygons)); return o
def apply(o):
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    o.select_set(False)
g = mk('g', V, F, UV, (wool, braid))
bm = bmesh.new(); bm.from_mesh(g.data); bm.verts.ensure_lookup_table(); c = sum((v.co for v in bm.verts), bm.verts[0].co * 0) / len(bm.verts); out = sum((1 if f.normal.dot(f.calc_center_median() - c) > 0 else -1) for f in bm.faces if T[f.index][0] == 't') ; print('OUTWARD', out)
if out < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
# trims follow the pattern: placket, neckline, cuffs, hem of the hood
mid = nx // 2; cell = abs(UV[4 * 0][0] - UV[1][0]); pl = int(.40 / ((Z['v'].shape[0] and .29) / nzu)); pick = set()
for i, t in enumerate(T):
    if t[0] == 't' and t[3] < 0 and t[1] in (mid - 1, mid) and t[2] >= J - pl: pick.add(i)
    if t[0] == 's' and t[1] == ns - 1: pick.add(i)
    if t[0] == 'h' and t[1] in (0, nr - 1): pick.add(i)
nm = np.zeros((len(V), 3))
bm.verts.ensure_lookup_table(); bm.normal_update()
bm.to_mesh(g.data); bm.free(); g.data.update(); s = g.modifiers.new('s', 'SUBSURF'); s.levels = 2; s.render_levels = 2; s.uv_smooth = 'NONE' if hasattr(s, 'uv_smooth') else s.uv_smooth
apply(g); so = g.modifiers.new('t', 'SOLIDIFY'); so.thickness = .0035; so.offset = 1
trim = mk('trim', V, F, UV, (braid,)); bm = bmesh.new(); bm.from_mesh(trim.data)
if out < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in pick], context='FACES'); bm.to_mesh(trim.data); bm.free()
ts = trim.modifiers.new('s', 'SUBSURF'); ts.levels = 3; tt = trim.modifiers.new('t', 'SOLIDIFY'); tt.thickness = .0055; tt.offset = 1; apply(trim)
# knots down the placket
f0 = [i for i, t in enumerate(T) if t[0] == 't' and t[3] < 0 and t[1] == mid and t[2] >= J - pl]; pts = [];
for i in sorted(f0, key=lambda i: T[i][2]): pts.append((V[F[i][0]], i))
P = np.array([p for p, _ in pts] + [V[F[pts[-1][1]][3]]]); seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; kn = []
nrm = [np.cross(V[F[i][1]] - V[F[i][0]], V[F[i][3]] - V[F[i][0]]) for _, i in pts]; N0 = np.array(nrm); N0 /= np.linalg.norm(N0, axis=1, keepdims=True); N0 *= 1 if N0[:, 1].mean() < 0 else -1
for d in np.arange(.012, seg[-1] - .005, .021):
    k = min(np.searchsorted(seg, d) - 1, len(N0) - 1); p = np.array([np.interp(d, seg, P[:, a]) for a in range(3)]) + N0[max(k, 0)] * .0105
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=.0052, location=p.tolist()); o = bpy.context.object; o.scale = (1.25, 1, .9); o.data.materials.append(braid); bpy.ops.object.shade_smooth(); o.select_set(False); kn.append(o)
def join(obs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join(); obs[0].name = name; obs[0].data.name = name; return obs[0]
apply(g); g = join([g, trim] + kn, 'SM_Djellaba_' + NAME)
# babouches: a hull around each bare foot, pointed at the toe, open at the heel
body = Z['body']; faces = json.load(open(D + f'body_faces_{NAME}.json')); W = json.load(open(D + f'walk{NAME}.json')); ix = {n: i for i, n in enumerate(W['names'])}; PM = np.load(D + f'pose_{NAME}.npy')
def refm(b): return None
shoes = []; lea, sole = bpy.data.materials.new('leather'), bpy.data.materials.new('sole')
REFR = np.asarray(W['ref'])
for s in 'lr':
    foot, ball = PM[ix['foot_' + s], :3, 3], PM[ix['ball_' + s], :3, 3]; fwd = ball - foot; L = np.linalg.norm(body - foot, axis=1); near = body[(L < .26) & (body[:, 2] < foot[2] + .10)]
    # foot frame: x across, y toward toes, z up, from the reference foot rotated by the foot bone
    r = REFR[ix['foot_' + s], 3:7]; from mathutils import Quaternion; q = Quaternion((r[3], r[0], r[1], r[2])).to_matrix(); S3 = np.diag([1., -1, 1]); R0 = S3 @ np.array(q) @ S3; Rf = PM[ix['foot_' + s], :3, :3] @ R0.T
    loc = (near - foot) @ Rf; loc = loc * np.array((1, -1, 1)); an = REFR[ix['foot_' + s], 2] / 100; loc = loc[(loc[:, 2] < -an + .075) & (np.abs(loc[:, 0]) < .075) & (loc[:, 1] > -.09)]
    yb, ye = loc[:, 1].min(), loc[:, 1].max(); zb = loc[:, 2].min(); ny, na = 34, 28; vs = []
    for i in range(ny):
        t = i / (ny - 1); y = yb - .006 + (ye - yb + .040) * t; sl = loc[np.abs(loc[:, 1] - min(max(y, yb + .012), ye - .015)) < .014]; xa, xb, zt = sl[:, 0].min() - .007, sl[:, 0].max() + .007, sl[:, 2].max() + .008
        k = 1.; 
        if t > .80: k = max(.05, 1 - ((t - .80) / .20) ** 2.8)
        if t < .08: k = max(.35, (t / .08) ** .5)
        cx, hw = (xa + xb) / 2, (xb - xa) / 2 * k; cx += 0 if t < .8 else (np.median(loc[loc[:, 1] > ye - .06][:, 0]) - cx) * (t - .8) / .2; top = min(zt, zb + .062) if t > .42 else zb + .030 + .012 * max(0, 1 - t / .1); top = zb + (top - zb) * (1 if t < .8 else 1 - .40 * ((t - .8) / .2) ** 2) + (.008 * ((t - .8) / .2) ** 2 if t > .8 else 0)
        for a in range(na):
            th = 2 * math.pi * a / na; cz, sz = math.cos(th), math.sin(th); p = 2.6; r = (abs(cz) ** p + abs(sz) ** p) ** (-1 / p); vs.append((cx + hw * r * cz, y, (zb - .006 + top) / 2 + (top - zb + .006) / 2 * r * sz))
    vs = np.array(vs); fs = [[i * na + a, i * na + (a + 1) % na, (i + 1) * na + (a + 1) % na, (i + 1) * na + a] for i in range(ny - 1) for a in range(na)] + [list(range(na))[::-1], [(ny - 1) * na + a for a in range(na)]]
    # opening for the heel and instep
    ctr = np.array([vs[f].mean(0) for f in fs]); keep = [f for f, c0 in zip(fs, ctr) if not (c0[1] < yb + (ye - yb) * .50 and c0[2] > zb + .022)]
    vs = vs * np.array((1, -1, 1)) @ Rf.T + foot; o = mk('shoe', vs, keep, None, (lea, sole)); zz = ctr
    for p in o.data.polygons: p.material_index = 1 if (np.array(p.normal) @ Rf)[2] < -.75 or (np.array(p.normal) @ Rf)[2] > 2 else 0
    ul = o.data.uv_layers.new(name='UV')
    for l in o.data.loops: w0 = (vs[l.vertex_index] - foot) @ Rf; ul.data[l.index].uv = (w0[0] + w0[2] * .6, w0[1])
    a = o.modifiers.new('t', 'SOLIDIFY'); a.thickness = .003; a.offset = 0; b = o.modifiers.new('s', 'SUBSURF'); b.levels = 2; apply(o); shoes.append(o)
sh = join(shoes, 'SM_Babouches_' + NAME)
# knitted taqiyah, fitted to his own skull by casting rays out from the middle of the head
from mathutils.bvhtree import BVHTree
from mathutils import Vector
hb = PM[ix['head']]; q = Quaternion((REFR[ix['head'], 6], *REFR[ix['head'], 3:6])).to_matrix(); S3 = np.diag([1., -1, 1]); RH = hb[:3, :3] @ (S3 @ np.array(q) @ S3).T
hv = (body - hb[:3, 3]) @ RH; top = hv[:, 2].max(); k = top / .198; tree = BVHTree.FromPolygons(body.tolist(), faces); c0 = np.array((0, .012, .098)) * k; nt, npz = 72, 16; cv = []
for i in range(npz + 1):
    for a in range(nt):
        th = 2 * math.pi * a / nt; fr = -math.cos(th); rim = math.radians(9 * max(fr, 0) - 13 * max(-fr, 0) + 4); el = rim + (math.pi / 2 - rim) * (i / npz) ** .92; d = np.array((math.sin(th) * math.cos(el), math.cos(th) * math.cos(el), math.sin(el))); dw = RH @ d
        o0 = RH @ c0 + hb[:3, 3]; hit = tree.ray_cast(Vector(o0), Vector(dw)); r = 0; 
        while hit[0] is not None: r += hit[3] + 1e-4; hit = tree.ray_cast(Vector(o0 + dw * r), Vector(dw))
        cv.append((r or .1 * k) + .0065 + .004 * math.sin(el) ** 3)
R0 = np.array(cv).reshape(npz + 1, nt)
for _ in range(4): R0 = (R0 + np.roll(R0, 1, 1) + np.roll(R0, -1, 1) + np.r_[R0[:1], R0[:-1]] + np.r_[R0[1:], R0[-1:]]) / 5
vs = []
for i in range(npz + 1):
    for a in range(nt):
        th = 2 * math.pi * a / nt; fr = -math.cos(th); rim = math.radians(9 * max(fr, 0) - 13 * max(-fr, 0) + 4); el = rim + (math.pi / 2 - rim) * (i / npz) ** .92
        vs.append(RH @ (c0 + R0[i, a] * np.array((math.sin(th) * math.cos(el), math.cos(th) * math.cos(el), math.sin(el)))) + hb[:3, 3])
fs = [[i * nt + a, i * nt + (a + 1) % nt, (i + 1) * nt + (a + 1) % nt, (i + 1) * nt + a] for i in range(npz) for a in range(nt)]
cap = mk('SM_Taqiyah_' + NAME, vs, fs, [(((a + da) / nt) * .58, ((i + di) / npz) * .15) for i in range(npz) for a in range(nt) for da, di in ((0, 0), (1, 0), (1, 1), (0, 1))], (bpy.data.materials.new('knit'),))
a = cap.modifiers.new('t', 'SOLIDIFY'); a.thickness = .003; a.offset = 0; a = cap.modifiers.new('s', 'SUBSURF'); a.levels = 1; apply(cap)
for o in (g, sh, cap):
    bm = bmesh.new(); bm.from_mesh(o.data); 
    if o is not g: bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(o.data); bm.free(); print('OUT', o.name, len(o.data.vertices), [m.name for m in o.data.materials], [tuple(round(x, 2) for x in b) for b in (o.bound_box[0], o.bound_box[6])])
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=D + o.name + '.fbx', use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Y', axis_up='Z', mesh_smooth_type='OFF', use_mesh_modifiers=False, bake_anim=False)
b = mk('body', body, faces); wool.diffuse_color = (.62, .55, .44, 1); braid.diffuse_color = (.25, .16, .08, 1); lea.diffuse_color = (.75, .5, .12, 1); sole.diffuse_color = (.1, .07, .05, 1); sk = bpy.data.materials.new('skin'); sk.diffuse_color = (.6, .35, .25, 1); b.data.materials.clear(); b.data.materials.append(sk)
sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'MATERIAL'; sc.display.shading.show_cavity = True; sc.render.resolution_x = 700; sc.render.resolution_y = 900
from mathutils import Vector
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 60
for i, (d, dist, z) in enumerate((((.35, -1, 0), 4.2, .93), ((.25, -1, .1), 1.6, 1.42), ((.8, -.8, .35), 1.6, .12), ((-.5, 1, .25), 2.0, 1.4))):
    t = Vector((0, 0, z)); p = t + Vector(d).normalized() * dist; cam.location = p; cam.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = D + f'look{i}.png'; bpy.ops.render.render(write_still=True)

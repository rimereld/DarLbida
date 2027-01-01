"""Opens the windows of the cars and builds what is behind them: lining, door panels, dashboard, wheel, seats, belts, mirror; the glass becomes a mesh of its own.
-> kit/cars/X_<name>_car.fbx (body + inside) and X_<name>_glass.fbx      Blender -b -P blender/cars_inside.py [-- view folder]      (after cars_fine.py, scripts/car_panel.py and scripts/car_windows.py)"""
import os, sys, math, json
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); exec(open(ROOT + '/blender/place_lib.py').read())
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
import bmesh
R = ROOT + '/kit/cars'; V3 = lambda *a: np.array(a, float); unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9); sm = lambda a, lo, hi: (lambda t: t * t * (3 - 2 * t))(np.clip((a - lo) / (hi - lo), 0, 1))
# hip point of the front seats (y, z), seat spacing, rear seat hip, roof a seat may reach, cloth, second cloth, hard plastic
CARS = dict(sedan=dict(hip=(-.06, .50), cx=.37, rear=-.86, cloth=(.060, .062, .068), insert=(.095, .100, .115), hard=(.030, .030, .032)),
    taxi_b=dict(hip=(-.16, .54), cx=.37, rear=-.94, cloth=(.045, .045, .048), insert=(.10, .055, .040), hard=(.034, .034, .035)),
    taxi_a=dict(hip=(-.20, .47), cx=.33, rear=-.92, cloth=(.085, .070, .055), insert=(.13, .105, .080), hard=(.040, .037, .034)),
    truck=None, van=dict(hip=(-.06, .60), cx=.37, rear=None, cloth=(.040, .043, .050), insert=(.060, .070, .095), hard=(.036, .037, .040)))
LINING = (.34, .325, .29); CARPET = (.018, .018, .019)
def clean_inner(P, others):      # leaves only the faces that can be seen from outside (the older taxi came with a scrambled inside)
    T = BVHTree.FromPolygons([tuple(p) for p in np.concatenate([P, others]).reshape(-1, 3)], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(P) + len(others))]); C = P.mean(1); D = [unit(V3(*d)) for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (1, .6, .4), (-1, .6, .4), (1, -.6, .4), (-1, -.6, .4), (1, 0, .7), (-1, 0, .7), (0, 1, .7), (0, -1, .7), (1, .5, -.3), (-1, .5, -.3), (1, -.5, -.3), (-1, -.5, -.3), (.5, 1, -.2), (-.5, 1, -.2))]
    return np.array([any(T.ray_cast(Vector(c + d * .004), Vector(d))[0] is None for d in D) for c in C])
def pad(B, o, ax, ay, az, L, W, T, col, n=(18, 26), e=(.45, .55), shape=None, tex=1.):      # soft block: o = centre, ax along L, ay across W, az = its face side; shape(u, v) lifts the face and returns (lift, colour)
    nu, nv = n; U = np.linspace(-math.pi / 2, math.pi / 2, nu); W_ = np.linspace(-math.pi, math.pi, nv + 1); sp = lambda a, k: np.sign(a) * np.abs(a) ** k; G, C = [], []
    for u in U:
        row, cr = [], []
        for w in W_:
            x, y, z = sp(math.sin(u), e[0]), sp(math.cos(u), e[0]) * sp(math.sin(w), e[1]), sp(math.cos(u), e[0]) * sp(math.cos(w), e[1]); lift, c = shape(x, y) if shape else (0, col); k = max(0, z) ** .5; row.append(o + ax * x * L / 2 + ay * y * W / 2 + az * (z * T / 2 + lift * k)); cr.append(c if z > .15 else col)
        G.append(row); C.append(cr)
    for i in range(nu - 1):
        for j in range(nv): q = [G[i][j], G[i][j + 1], G[i + 1][j + 1], G[i + 1][j]]; uv = [((p - o) @ ay * tex, (p - o) @ ax * tex) for p in q]; B.poly(q[::-1], uv[::-1], tuple(C[i][j]))
def sheet(B, G, col, flip=False, uvk=None):      # surface through a grid of points; col = colour or function (i, j)
    for i in range(len(G) - 1):
        for j in range(len(G[0]) - 1): q = [G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]]; uv = [uvk(p) if uvk else (p[0], p[1]) for p in q]; B.poly(q[::-1] if flip else q, uv[::-1] if flip else uv, col(i, j) if callable(col) else col)
def block(B, x0, x1, y0, y1, z0, z1, col): box(B, V3((x0 + x1) / 2, (y0 + y1) / 2), x1 - x0, y1 - y0, z0, z1, 0, col); B.flat([np.array([(x0, y0), (x0, y1), (x1, y1), (x1, y0)])[::-1]], z0, col)
def face(B, o, ax, ay, w, h, cell, c=(1, 1, 1)): u0, v0, u1, v1 = cell; B.poly([o - ax * w / 2 - ay * h / 2, o + ax * w / 2 - ay * h / 2, o + ax * w / 2 + ay * h / 2, o - ax * w / 2 + ay * h / 2], [(u0, 1 - v1), (u1, 1 - v1), (u1, 1 - v0), (u0, 1 - v0)], c)
WINS = json.load(open(R + '/windows.json'))
class Win:      # one pane: outline in the flat view, sheet depth = quadratic
    def __init__(s, w, sg):
        s.kind, s.sg = w['kind'], sg if w['kind'] == 'side' else 1 if w['kind'] == 'front' else -1; s.ax = 0 if s.kind == 'side' else 1; s.p = np.array(w['poly']); f = w['fit']; s.c, s.c0, s.s = [np.array(f[k]) for k in ('c', 'c0', 's')]; s.mid = s.p.mean(0); s.p = s.p if area(s.p) > 0 else s.p[::-1]; t = unit(np.roll(s.p, -1, 0) - np.roll(s.p, 1, 0)); s.o = np.stack([t[:, 1], -t[:, 0]], 1); s.len = np.r_[0, np.cumsum(np.hypot(*np.diff(s.p, axis=0).T))]; s.ccw = (s.sg > 0) == (s.kind == 'side')
    def uv(s, q): return np.stack([q[:, 1] if s.kind == 'side' else q[:, 0], q[:, 2]], 1)
    def _k(s, u): p = (u - s.c0) / s.s if s.kind == 'side' else (np.stack([np.abs(u[:, 0]), u[:, 1]], 1) - s.c0) / s.s; return p
    def depth(s, u): p, c = s._k(u), s.c; d = c[0] + c[1] * p[:, 0] + c[2] * p[:, 1] + c[3] * p[:, 0] ** 2 + c[4] * p[:, 1] ** 2 + c[5] * p[:, 0] * p[:, 1]; return d * s.sg if s.kind == 'side' else d
    def nor(s, u):
        e = .004; a = (s.depth(u + [e, 0]) - s.depth(u - [e, 0])) / 2 / e; b = (s.depth(u + [0, e]) - s.depth(u - [0, e])) / 2 / e; n = np.zeros((len(u), 3)); n[:, s.ax] = 1; n[:, 1 - s.ax] = -a; n[:, 2] = -b; return unit(n) * s.sg
    def at(s, u, h=0.): q = np.zeros((len(u), 3)); q[:, s.ax] = s.depth(u); q[:, 1 - s.ax] = u[:, 0]; q[:, 2] = u[:, 1]; return q + s.nor(u) * h
    def sd(s, q):      # distance to the outline, positive inside
        u = s.uv(q); A, B = s.p, np.roll(s.p, -1, 0); out = np.empty(len(u))
        for i in range(0, len(u), 20000):
            v = u[i:i + 20000, None]; AB = B - A; t = np.clip(((v - A) * AB).sum(2) / (AB ** 2).sum(1), 0, 1); d = np.linalg.norm(v - A - t[..., None] * AB, axis=2).min(1); x, y = v[..., 0], v[..., 1]; c = ((A[:, 1] > y) != (B[:, 1] > y)) & (x < A[:, 0] + (y - A[:, 1]) / np.where(B[:, 1] == A[:, 1], 1e-9, B[:, 1] - A[:, 1]) * AB[:, 0]); out[i:i + 20000] = np.where(c.sum(1) % 2 == 1, d, -d)
        return out
    def sheet(s):      # the pane as a fine net: position, uv, normal
        lo, hi = s.p.min(0), s.p.max(0); g = np.stack(np.meshgrid(np.arange(lo[0], hi[0], .025), np.arange(lo[1], hi[1], .025)), -1).reshape(-1, 2); q3 = np.zeros((len(g), 3)); q3[:, 1 if s.kind == 'side' else 0] = g[:, 0]; q3[:, 2] = g[:, 1]; g = g[s.sd(q3) > .012]; n = len(s.p); r = delaunay_2d_cdt([Vector(p) for p in np.concatenate([s.p, g])], [(i, (i + 1) % n) for i in range(n)], [], 1, 1e-6); v = np.array([tuple(p) for p in r[0]]); T = np.array([f if s.ccw else f[::-1] for f in r[2]]); q, m = s.at(v, -.002), s.nor(v); return np.concatenate([q[T], v[T], m[T]], 2)
CELL = dict(dials=(0, 0, 1, .5), radio=(0, .5, .5, .75), heat=(0, .75, .5, 1), meter=(.5, .5, .75, .75), sticker1=(.75, .5, .875, .625), sticker2=(.875, .5, 1, .625), sticker3=(.75, .625, .875, .75), vent=(.5, .75, .75, 1), label=(.75, .75, 1, 1))      # kit/cars/car_panel.png
def add(name, T, flip=False):
    b = BB.setdefault(name, [[], [], [], []]); b[0].append(T[..., :3]); b[1].append(T[..., 3:5]); b[2].append(unit(T[..., 5:8])); b[3].append(T[..., 8:11] if T.shape[2] > 8 else np.ones((*T.shape[:2], 3)))
def buf(name, B, ang):      # shaded round below this angle
    if not B.f: return
    me_ = bpy.data.meshes.new('t'); me_.from_pydata(B.v, [], B.f); me_.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(B.uv, 'f').ravel()); a = me_.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', np.array(B.c, 'f').ravel()); bm = bmesh.new(); bm.from_mesh(me_); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0004); bm.to_mesh(me_); bm.free(); me_.shade_smooth(); me_.set_sharp_from_angle(angle=ang); me_.calc_loop_triangles(); T = np.array([t.loops for t in me_.loop_triangles]); v = np.array([tuple(x.co) for x in me_.vertices]); lv = np.empty(len(me_.loops), 'i'); me_.loops.foreach_get('vertex_index', lv); nn = np.array([tuple(c.vector) for c in me_.corner_normals]); u = np.empty(len(me_.loops) * 2, 'f'); me_.uv_layers[0].data.foreach_get('uv', u); c = np.empty(len(me_.loops) * 4, 'f'); me_.color_attributes[0].data.foreach_get('color', c); add(name, np.concatenate([v[lv[T]], u.reshape(-1, 2)[T], nn[T], c.reshape(-1, 4)[T][..., :3]], 2))
def write(path, BB):
    me_ = bpy.data.meshes.new(path); cat = lambda i: np.concatenate([np.concatenate(b[i]) for b in BB.values()]); p, u, nn, c = [cat(i) for i in range(4)]; nt = len(p); me_.vertices.add(nt * 3); me_.vertices.foreach_set('co', p.astype('f').ravel()); me_.loops.add(nt * 3); me_.loops.foreach_set('vertex_index', np.arange(nt * 3)); me_.polygons.add(nt); me_.polygons.foreach_set('loop_start', np.arange(nt) * 3); mi = np.concatenate([np.full(sum(len(q) for q in b[0]), i) for i, b in enumerate(BB.values())])
    for m in BB: me_.materials.append(bpy.data.materials.get(m) if m in bpy.data.materials and m.startswith('body') else bpy.data.materials.new(m) if m not in bpy.data.materials else bpy.data.materials[m])
    me_.update(calc_edges=True); me_.polygons.foreach_set('material_index', mi); me_.uv_layers.new(name='UVMap').data.foreach_set('uv', u.astype('f').ravel()); a = me_.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', np.concatenate([c, np.ones((*c.shape[:2], 1))], 2).astype('f').ravel()); me_.color_attributes.active_color = a; me_.polygons.foreach_set('use_smooth', [True] * nt); me_.normals_split_custom_set([tuple(x) for x in nn.reshape(-1, 3)]); me_.update(); ob = bpy.data.objects.new(path, me_); bpy.context.scene.collection.objects.link(ob); bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob; bm = bmesh.new(); 
    bpy.ops.export_scene.fbx(filepath=f'{R}/{path}.fbx', use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Y', axis_up='Z', mesh_smooth_type='FACE', bake_anim=False, colors_type='LINEAR'); print('  WROTE', path, nt, {m: sum(len(q) for q in b[0]) for m, b in BB.items()}); return ob
exec(open(ROOT + '/blender/car_wheels.py').read())
def shoot(n, ob1, ob2):
    out_ = sys.argv[-1]; sc = bpy.context.scene
    for m_ in ob1.data.materials:
        m_.use_nodes = True; t = m_.node_tree; [t.nodes.remove(x) for x in list(t.nodes) if x.type in ('TEX_IMAGE', 'NORMAL_MAP')]; b = t.nodes['Principled BSDF']
        if m_.name == 'M_CarTyre': i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(f'{R}/tyre_diff.png'); t.links.new(i.outputs[0], b.inputs['Base Color']); j = t.nodes.new('ShaderNodeTexImage'); j.image = bpy.data.images.load(f'{R}/tyre_nor.png'); j.image.colorspace_settings.name = 'Non-Color'; k = t.nodes.new('ShaderNodeNormalMap'); t.links.new(j.outputs[0], k.inputs['Color']); t.links.new(k.outputs[0], b.inputs['Normal']); b.inputs['Roughness'].default_value = .7
        elif m_.name.startswith('body') or m_.name == 'M_CarPanel': i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(f'{R}/X_{n}_base.png' if m_.name.startswith('body') else f'{R}/car_panel.png'); t.links.new(i.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .3
        else: i = t.nodes.new('ShaderNodeVertexColor'); i.layer_name = 'Col'; t.links.new(i.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .25 if 'Chrome' in m_.name else .6; b.inputs['Metallic'].default_value = 1. if 'Chrome' in m_.name else .5 if 'Rim' in m_.name else 0.
    if ob2: ob2.hide_render = True
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.75, .85, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.6; s_ = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); s_.data.energy = 6; s_.rotation_euler = (.7, .3, .9); sc.collection.objects.link(s_); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 1000, 620; cam.data.clip_start = .02
    VIEWS = list((((-1.9, 1.9, 1.6), (0, .0, .95), 45), ((1.6, -.1, 1.45), (-.2, .25, .85), 30), ((.0, -.72, 1.25), (-.12, .8, .88), 20), ((-.1, 1.9, 1.5), (0, -.2, .95), 40))); c = np.array(WC[0]); sg = np.sign(c[0]); VIEWS += [((c[0] + sg * .75, c[1] + .42, .50), tuple(c), 42), ((c[0] + sg * .42, c[1] + .22, .42), (c[0] + sg * .05, c[1] + .02, c[2] + .06), 42)]
    if n == 'truck': VIEWS[:4] = []
    for i, (e, l, f) in enumerate(VIEWS): e, l = Vector(e), Vector(l); cam.location = e; cam.data.lens = f; cam.rotation_euler = (l - e).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'{out_}/in_{n}_{i + 4 * (n == "truck")}.png'; bpy.ops.render.render(write_still=True)

for n, K in CARS.items():
    if os.environ.get('ONLY', n) != n: continue
    bpy.ops.wm.read_factory_settings(use_empty=True); meshes.clear(); bpy.ops.import_scene.fbx(filepath=f'{R}/X_{n}_fine.fbx'); o = [o for o in bpy.data.objects if o.type == 'MESH'][0]; me = o.data; me.calc_loop_triangles(); MW = np.array(o.matrix_world); mats = [m.name.split('.')[0] for m in me.materials]
    LT = np.array([t.loops for t in me.loop_triangles]); MI = np.array([t.material_index for t in me.loop_triangles]); vi = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', vi); co = np.array([v.co for v in me.vertices]) @ MW[:3, :3].T + MW[:3, 3]; uv = np.empty(len(me.loops) * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2).astype(float); LN = unit(np.array([tuple(c.vector) for c in me.corner_normals]) @ np.linalg.inv(MW[:3, :3])); P, UV, N = co[vi[LT]], uv[LT], LN[LT]; body = np.array([mats[i].startswith('body') for i in MI]); pane_ = np.array([mats[i] == 'M_CarGlass' for i in MI])
    if n == 'taxi_a': P = P - np.array([.042, 0, 0])      # that scan sits off centre
    P, UV, N, MI, body, pane_, WB = wheels(n, P, UV, N, MI, body, pane_, mats)
    if n == 'truck':
        BB = {}; [add(mats[i] if not mats[i].startswith('body') else 'body_' + n, np.concatenate([P[MI == i], UV[MI == i], N[MI == i]], 2)) for i in np.unique(MI)]; [buf(*w) for w in WB]; bpy.data.objects.remove(o); ob1 = write('X_truck_car', BB); ob2 = None; '--' in sys.argv and shoot(n, ob1, ob2); continue
    if n == 'taxi_a': ok = np.ones(len(P), bool); ok[body] = clean_inner(P[body], P[pane_]); keep = ok | (P[..., 2].max(1) < .30) | (np.abs(P.mean(1)[:, 1]) > 1.35); print('INNER faces dropped', int((~keep).sum())); P, UV, N, MI, body, pane_ = [a[keep] for a in (P, UV, N, MI, body, pane_)]
    # the windows: clean outlines on a smooth sheet each (scripts/car_windows.py); the scan is cut along them, its ragged edge is laid flat on the sheet
    WN = [Win(w, sg) for w in WINS[n] for sg in ((1, -1) if w['kind'] == 'side' else (1,))]; bp, bu, bn = P[body], UV[body], N[body]
    def depth_gap(w, q): return (q[:, w.ax] - w.depth(w.uv(q))) * w.sg
    def cutf(q):      # > 0 inside a pane and close to its sheet; the same for every face that shares the point, so no cracks open
        f = np.full(len(q), -1.)
        for w in WN:
            i = np.flatnonzero((q[:, w.ax] * w.sg > .05) & (np.abs(w.uv(q) - w.mid) < np.ptp(w.p, axis=0) / 2 + .09).all(1)); g = depth_gap(w, q[i]); sd_ = w.sd(q[i]); f[i] = np.maximum(f[i], np.minimum.reduce([sd_, (.034 if w.kind == 'side' else .06 + 1.8 * np.clip(sd_, 0, .06)) - g, g + (.11 if w.kind == 'side' else .04)]))
        return np.where(np.abs(f) < 1e-5, -1e-5, f)
    D = np.concatenate([bp, bu, bn], 2); ids = lambda D: np.unique(np.round(D[..., :3].reshape(-1, 3) / .0004).astype(np.int64), axis=0, return_index=True, return_inverse=True)
    for lev in range(6):      # finer triangles round the windows; an edge is split for both its faces at once
        _, fi, inv = ids(D); inv = inv.reshape(-1, 3); q = D[..., :3].reshape(-1, 3)[fi]; f = cutf(q); near = f > -.055; e = np.linalg.norm(D[..., :3] - np.roll(D[..., :3], -1, 1), axis=2); nb = np.roll(inv, -1, 1); mk_ = (near[inv] | near[nb]) & (e > .013) & ~((f[inv] > .03) & (f[nb] > .03)); k = mk_.sum(1)
        if not k.any() or lev == 5: break
        out = [D[k == 0]]; r3 = lambda D, mk_, s: (np.take_along_axis(D, ((np.arange(3)[None] + s[:, None]) % 3)[..., None], 1))
        d = D[k == 3]; m = (d + np.roll(d, -1, 1)) / 2; out += [np.stack(t, 1) for t in ((d[:, 0], m[:, 0], m[:, 2]), (m[:, 0], d[:, 1], m[:, 1]), (m[:, 2], m[:, 1], d[:, 2]), (m[:, 0], m[:, 1], m[:, 2]))]
        d = r3(D[k == 1], None, np.argmax(mk_[k == 1], 1)); m = (d[:, 0] + d[:, 1]) / 2; out += [np.stack([d[:, 0], m, d[:, 2]], 1), np.stack([m, d[:, 1], d[:, 2]], 1)]
        d = r3(D[k == 2], None, (np.argmin(mk_[k == 2], 1) + 1) % 3); m0, m1 = (d[:, 0] + d[:, 1]) / 2, (d[:, 1] + d[:, 2]) / 2; out += [np.stack([m0, d[:, 1], m1], 1), np.stack([d[:, 0], m0, m1], 1), np.stack([d[:, 0], m1, d[:, 2]], 1)]; D = np.concatenate(out)
    f = f[inv]; pos = (f > 0).sum(1); out = [D[pos == 0]]
    for t in np.flatnonzero((pos == 1) | (pos == 2)):
        d, s = D[t], f[t]; lone = int(np.flatnonzero((s > 0) == (pos[t] == 1))[0]); a, b, c = [(lone + i) % 3 for i in range(3)]; ab = d[a] + (d[b] - d[a]) * s[a] / (s[a] - s[b]); ac = d[a] + (d[c] - d[a]) * s[a] / (s[a] - s[c]); out.append(np.stack([np.stack([ab, d[b], d[c]]), np.stack([ab, d[c], ac])]) if s[a] > 0 else np.stack([d[a], ab, ac])[None])
    BD = np.concatenate(out); _, fi, key = ids(BD); key = key.ravel(); q = BD[..., :3].reshape(-1, 3); uq = q[fi]; mv = np.zeros_like(uq); QN = BD[..., 5:].reshape(-1, 3).copy()
    for w in WN:
        i = np.flatnonzero((np.abs(w.uv(uq) - w.mid) < np.ptp(w.p, axis=0) / 2 + .06).all(1) & (np.abs(depth_gap(w, uq)) < .05)); s = w.sd(uq[i]); df = -depth_gap(w, uq[i]) * w.sg; mv[i, w.ax] += df * (1 - sm(-s, .008, .05)) * (1 - sm(np.abs(df), .025, .05))
        g = np.zeros(len(uq)); g[i] = (1 - sm(-s, .004, .03)) * (1 - sm(np.abs(df), .025, .05)); h = g[key]; i = np.flatnonzero(h > 0); m = w.nor(w.uv(q[i])); al = (QN[i] * m).sum(1) > .3; i, m = i[al], m[al]; QN[i] = unit(QN[i] * (1 - h[i, None]) + m * h[i, None])
    BD[..., :3] = (q + mv[key]).reshape(-1, 3, 3); BD[..., 5:] = QN.reshape(-1, 3, 3); gls = []
    # foot of the windscreen: the scan has melted wipers there; they are cut away and a black grille goes from the glass to the bonnet
    fw = [w for w in WN if w.kind == 'front'][0]; lowp = fw.p[fw.p[:, 1] < fw.p[:, 1].min() + .05]; WG = np.abs(lowp[:, 0]).max() - .025; fx = lambda x: fw.at(np.stack([x, np.interp(x, *(lambda o: (lowp[o, 0], lowp[o, 1]))(np.argsort(lowp[:, 0])))], 1)); DG = .14; vz = BD[..., :3].reshape(-1, 3); vz = vz[(vz[:, 2] > fw.p[:, 1].min() - .2) & (vz[:, 2] < fw.p[:, 1].min() + .08) & (np.abs(vz[:, 0]) < WG + .05)]; X_ = np.linspace(-WG, WG, 45); Y_ = fx(X_)[:, 1] + DG
    Zm = np.array([np.median(vz[(np.abs(vz[:, 0] - a) < .035) & (np.abs(vz[:, 1] - b) < .03), 2]) if ((np.abs(vz[:, 0] - a) < .035) & (np.abs(vz[:, 1] - b) < .03)).sum() > 2 else np.nan for a, b in zip(X_, Y_)]); ok_ = ~np.isnan(Zm)
    for _ in range(4): cf = np.polyfit(np.abs(X_[ok_]), Zm[ok_], 3); e_ = np.abs(np.polyval(cf, np.abs(X_)) - Zm); ok_ = ok_ & (e_ < max(.005, 2 * np.nanmedian(e_[ok_])))
    def grille(x, t): a = fx(x); b = np.stack([x, a[:, 1] + DG, np.polyval(cf, np.abs(x)) + .003], 1); a = a + [0, -.004, .002]; g_ = a + (b - a) * t[:, None]; g_[:, 2] += .010 * np.sin(np.pi * np.clip(t, 0, 1)) * 0 + .004 * (1 - t); return g_
    v_ = BD[..., :3].reshape(-1, 3); t_ = (v_[:, 1] - np.interp(v_[:, 0], X_, fx(X_)[:, 1])) / DG; zz_ = grille(np.clip(v_[:, 0], -WG, WG), np.clip(t_, 0, 1))[:, 2]; inn = (np.abs(v_[:, 0]) < WG + .01) & (t_ > -.35) & (t_ < .97) & (v_[:, 2] > zz_ - .03) & (v_[:, 2] < zz_ + .09); drop = inn.reshape(-1, 3).all(1); BD = BD[~drop]; print('  grille: cut', int(drop.sum()), 'faces, half width', round(float(WG), 2), 'bonnet', np.round(cf[-1], 3))
    PIL = []      # the older taxi: torn scan between rear door window and quarter glass goes, a plain black pillar plate closes the gap
    if n == 'taxi_a':
        for sg in (1, -1):
            a, b = sorted([w for w in WN if w.kind == 'side' and w.sg == sg], key=lambda w: w.mid[0])[:2]; zs = np.linspace(.872, 1.312, 23)
            def side_y(w, far):      # edge of the pane at each height
                out_ = []
                for z in np.clip(zs, w.p[:, 1].min() + .03, w.p[:, 1].max() - .03): A, B = w.p, np.roll(w.p, -1, 0); k = (A[:, 1] > z) != (B[:, 1] > z); y = A[k, 0] + (z - A[k, 1]) / (B[k, 1] - A[k, 1]) * (B[k, 0] - A[k, 0]); out_.append(y.max() if far else y.min())
                return np.array(out_)
            y0, y1 = side_y(a, True), side_y(b, False); v = BD[..., :3].reshape(-1, 3); inz = (v[:, 0] * sg > .4) & (v[:, 1] > np.interp(v[:, 2], zs, y0) - .012) & (v[:, 1] < np.interp(v[:, 2], zs, y1) + .012) & (v[:, 2] > .878) & (v[:, 2] < 1.308) & (np.abs(depth_gap(b, v)) < .07); k = inz.reshape(-1, 3).any(1); BD = BD[~k]; print('  pillar: cut', int(k.sum())); PIL.append((b, b.at(np.stack([y0 - .012, zs], 1), .0022), b.at(np.stack([y1 + .012, zs], 1), .0022)))
    def tuck(q):      # lining that would stick out through the side is pushed back behind it; across an opening it is left out
        for w in WN:
            if w.kind == 'side' and (q[:, 0] * w.sg > .3).all() and (np.abs(w.uv(q) - w.mid) < np.ptp(w.p, axis=0) / 2 + .07).all(1).any():
                g = depth_gap(w, q) + .012
                if (g > .002).any():
                    if (w.sd(q) > .004).any(): return None, True
                    q = q.copy(); q[:, 0] -= np.maximum(g, 0) * w.sg; return q, True
        return q, False
    for w in WN: gls.append(w.sheet())
    GL = np.concatenate(gls); pane_ &= False if n != 'taxi_a' else True
    gc = GL[..., :3].mean(1); print('CAR', n, 'body', len(BD), 'glass', len(GL), 'windows', len(WN)); allT = BVHTree.FromPolygons([tuple(p) for p in np.concatenate([BD[..., :3], GL[..., :3]]).reshape(-1, 3)], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(BD) + len(GL))])
    def cast(p, d, far=3.): h = allT.ray_cast(Vector(p), Vector(d), far); return np.array(h[0]) if h[0] is not None else None
    hy, hz = K['hip']; cx = K['cx']; y_r = K['rear'] if K['rear'] is not None else hy - .55
    def half(y, z, sg): h = cast((sg * .05, y, z), (sg, 0, 0)); return abs(h[0]) if h is not None and abs(h[0]) > .4 else .70
    fr = GL[(np.abs(gc[:, 0]) < .35) & (gc[:, 1] > .1)][..., :3].reshape(-1, 3); lowf = fr[fr[:, 2] < np.percentile(fr[:, 2], 2)].mean(0); yW, zW = lowf[1], lowf[2]; sd = np.concatenate([g[..., :3].reshape(-1, 3) for g, w in zip(gls, WN) if w.kind == 'side']); sd = sd[np.abs(sd[:, 0]) > .5]; ys = np.arange(-1.6, 1.2, .05); wl = [np.percentile(sd[np.abs(sd[:, 1] - y) < .05][:, 2], 4) if (np.abs(sd[:, 1] - y) < .05).sum() > 6 else np.nan for y in ys]; wl = np.array(wl); gd = ~np.isnan(wl) & (wl < np.nanmedian(wl) + .09); waist = lambda y: float(np.interp(y, ys[gd], wl[gd])); zr = cast((0, hy, hz + .3), (0, 0, 1)); zr = zr[2] if zr is not None else 1.45; print('  windscreen foot', yW.round(2), zW.round(2), 'waist', round(waist(hy), 2), 'roof', round(float(zr), 2))
    CL, PL, LR, CR, FC, RB = Buf(), Buf(), Buf(), Buf(), Buf(), Buf(); hard, cloth, ins = K['hard'], K['cloth'], K['insert']; dark = tuple(np.array(hard) * .45); YB = min(-1.75, y_r - .75) if n != 'van' else hy - .62
    # lining: the bodywork again, seen from inside and a little further in
    C = BD[..., :3].mean(1); NM = unit(BD[..., 5:].mean(1)); gn = np.cross(BD[:, 1, :3] - BD[:, 0, :3], BD[:, 2, :3] - BD[:, 0, :3]); inb = (C[:, 1] < yW + .12) & (C[:, 1] > YB) & (C[:, 2] > .2); wst = np.array([waist(y) for y in C[:, 1]])
    for t, nm, c, w in zip(BD[inb], NM[inb], C[inb], wst[inb]):
        q = t[:, :3] - unit(t[:, 5:]) * .020; q = q[::-1]
        q, tk = tuck(q) if n == 'taxi_a' else (q, False)
        if q is None: continue
        lo = tk or c[2] < w - .012; k = CARPET if nm[2] < -.4 or c[2] < .36 else hard if lo else LINING; ax = int(np.argmax(np.abs(nm))); i, j = [a for a in range(3) if a != ax]; (CL if not lo or k is CARPET else PL).poly(q, [(p[i], p[j]) for p in q], k)
    for w, a, b in PIL:
        for i in range(len(a) - 1): q = [a[i], b[i], b[i + 1], a[i + 1]]; q = q if w.sg > 0 else q[::-1]; RB.poly(q, [(p[1], p[2]) for p in q], (.012, .012, .012)); RB.poly(q[::-1], [(p[1], p[2]) for p in q], (.012, .012, .012))
    for w in WN:      # a rubber seal round every window, and the edge of the steel behind it
        ring = lambda o, h: w.at(w.p - w.o * o, h); BLK = (.012, .012, .012); R_ = [ring(o, h) for o, h in ((-.014, -.005), (-.013, .0030), (-.005, .0048), (.007, .0042), (.014, .0020), (.015, -.006))]; u = w.len; m = len(w.p)
        for a, b in zip(R_, R_[1:]):
            for i in range(m): j = (i + 1) % m; q = [a[i], a[j], b[j], b[i]]; RB.poly(q if w.ccw else q[::-1], [(u[i], 0), (u[i] + .012, 0), (u[i] + .012, .01), (u[i], .01)], BLK)
        a, b, c = ring(-.002, -.001), ring(-.006, -.030), ring(-.030, -.034)
        for a, b in ((a, b), (b, c)):
            for i in range(m): j = (i + 1) % m; q = [a[i], a[j], b[j], b[i]]; [PL.poly(q_, [(u[i], 0), (u[i] + .012, 0), (u[i] + .012, .03), (u[i], .03)], hard) for q_ in (q, q[::-1])]
    F_ = [w for w in WN if w.kind == 'front'][0]; zf = F_.p[:, 1].min()      # wipers, lying low on the windscreen
    for x0, x1, xa in ((-.60, -.02, -.34), (-.06, .50, .22)):
        G_ = lambda x, z, h: F_.at(np.array([[x, z]]), h)[0]; zl_ = lambda x: zf + .035 + .020 * (x - x0) + .012 * abs(x / .6) ** 2; pv = G_(x0 - .02, zf - .012, .012); tube(PL, [pv - V3(0, .0, .02), pv + V3(0, 0, .012)], [.014, .012], 10, dark); tube(PL, [pv, G_(x0 + .10, zl_(x0 + .1) + .004, .030), G_(xa, zl_(xa) + .002, .022)], [.007, .006, .004], 8, dark)
        for h, r_ in ((.016, .0042), (.009, .0028), (.004, .0016)): tube(PL if h > .01 else RB, [G_(x, zl_(x), h) for x in np.linspace(x0 + .02, x1, 14)], r_, 6, dark)
    xs_, ts_ = np.linspace(-WG, WG, 181), np.r_[0, np.linspace(.12, .88, 9), 1.]; Gg = np.array([grille(xs_, np.full(len(xs_), t)) for t in ts_]); slot = lambda i, j: 2 <= i <= 7 and (i % 2 == 0) and 6 < j < 174 and (j // 2) % 15 != 0 and abs(j - 90) > 6; Gg = Gg.transpose(1, 0, 2)
    sheet(PL, Gg, lambda j, i: (.004, .004, .004) if slot(i, j) else hard, flip=False); sheet(PL, [[p, p - V3(0, 0, .03)] for p in Gg[:, -1]], hard, flip=True)
    # door panels
    y0d, y1d = (y_r - .15 if K['rear'] is not None else hy - .45), yW - .34; split = hy - .30
    for sg in (1, -1):
        Y, V = np.arange(y0d, y1d + .01, .02), np.linspace(0, 1, 46); G, CC = [], []
        for y in Y:
            top = waist(y) + .004; row, cr = [], []; xs = np.array([half(y, max(.34, .34 + (top - .02 - .34) * v), sg) for v in np.linspace(0, 1, 8)])
            for v in V:
                z = .33 + (top - .33) * v; x = float(np.interp(v, np.linspace(0, 1, 8), xs)) - .045; yy = (y - split) if y > split else (y - y0d); ln = (y1d - split) if y > split else (split - y0d); s = yy / max(ln, .1)
                arm = math.exp(-((z - (hz + .17)) / .035) ** 4) * sm(s, .10, .16) * (1 - sm(s, .72, .80)); pock = math.exp(-((z - .42) / .06) ** 4) * sm(s, .14, .18) * (1 - sm(s, .80, .86)); x -= .050 * arm + .030 * pock + .012 * math.exp(-((v - 1) / .05) ** 2); inset = hz + .23 < z < top - .07 and .08 < s < .90; x += .006 * inset; gap = abs(y - split) < .012; x += .02 * gap
                row.append(V3(sg * x, y, z)); cr.append(dark if gap else ins if inset else tuple(np.array(hard) * (1.25 if arm > .5 else 1)))
            G.append(row); CC.append(cr)
        for i in range(len(G) - 1):
            for j in range(len(V) - 1):
                q = [G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]]; q = q if sg < 0 else q[::-1]; c = CC[i][j]; (CL if c is ins else PL).poly(q, [(p[1], p[2]) for p in q], c)
        xt = lambda y: [sg * (half(y, waist(y) - .02, sg) - e) for e in (.05, .0)]; sheet(PL, [[V3(x, y, waist(y) + .004) for x in xt(y)] for y in Y], hard, flip=sg < 0)
        for a, b in ((split + .18, hy + .34), (y0d + .14, y_r + .30)) if K['rear'] is not None else ((split + .18, hy + .34),):      # inner handle, window winder, loudspeaker
            x = lambda y, z: sg * (half(y, z, sg) - .052); p = V3(x(b, hz + .28), b, hz + .28); tube(CR, [p, p + V3(-sg * .016, -.03, 0), p + V3(-sg * .018, -.09, 0)], [.006, .008, .005], 8, (.5, .5, .5)); w = V3(x(b - .16, hz + .09), b - .16, hz + .09); tube(PL, [w, w - V3(sg * .03, 0, 0)], .017, 10, dark); tube(PL, [w - V3(sg * .026, 0, 0), w - V3(sg * .034, -.05, .07)], [.010, .007], 8, dark); tube(PL, [w - V3(sg * .03, -.05, .07), w - V3(sg * .068, -.05, .07)], .011, 10, dark)
            s_ = V3(x(b + .10, .46) - sg * .004, b + .10, .46)
    # dashboard: a soft cross-section drawn from the windscreen to the knees, across the whole width
    yt = yW - .05; zt = zW - .035; yf = max(yW - .50, hy + .50); PR = [(yt + .05, zt - .01), (yt - .06, zt + .005), (yt - .5 * (yt - yf), zt + .012), (yf + .05, zt + .004), (yf + .012, zt - .018), (yf, zt - .055), (yf + .012, zt - .16), (yf + .03, zt - .26), (yf + .075, zt - .36), (yf + .16, zt - .42), (yf + .30, zt - .44)]; X = np.linspace(-1, 1, 41); G = []
    for y, z in PR:
        h = [half(min(y, yW - .03), min(z, waist(min(y, hy + .6)) - .03), sg) - .025 for sg in (-1, 1)]; G.append([V3((h[1] if s > 0 else h[0]) * s, y + .035 * s ** 4 * (y < yt - .1), z - .014 * s ** 2) for s in X])
    sheet(PL, G, lambda i, j: hard if i < 5 else tuple(np.array(hard) * 1.35) if i < 7 else hard, flip=True, uvk=lambda p: (p[0], p[1] + p[2]))
    dx = -cx; wy, wz = hy + .44, hz + .36; tl = math.radians(26); wn = V3(0, -math.cos(tl), math.sin(tl)); wu = V3(0, math.sin(tl), math.cos(tl)); wr = V3(1, 0, 0); wc = V3(dx, wy, min(wz, zt + .01))      # steering wheel
    fx = V3(1, 0, 0); cl = V3(dx, yf + .045, zt + .035); hood = [cl + fx * .185 * math.cos(a) + V3(0, -.05, 0) + V3(0, 0, .075 * math.sin(a)) for a in np.linspace(0, math.pi, 21)]; back = [q + V3(0, .16, -.012) for q in hood]; inn = [cl + (q - cl) * (.93, 1, .90) for q in hood]; deep = [q + V3(0, .055, 0) for q in inn]
    for a, b, c in ((hood, back, hard), (inn, hood, hard), (deep, inn, dark)): sheet(PL, [a, b], c); sheet(PL, [a, b], c, flip=True)
    up = unit(V3(0, .25, 1)); face(FC, cl + V3(0, .004, .022), fx, up, .325, .108, CELL['dials']); PL.poly([cl + V3(-.18, .008, -.045), cl + V3(.18, .008, -.045), cl + V3(.18, .012, .08), cl + V3(-.18, .012, .08)], [(0, 0)] * 4, dark)
    nf = unit(V3(0, -1, .10)); fu = unit(V3(0, .10, 1)); yz = lambda z: float(np.interp(z, [zt - .36, zt - .26, zt - .16, zt - .055], [yf + .075, yf + .03, yf + .012, yf]))
    for x, z, w, h, c in ((.0, zt - .10, .150, .050, 'vent'), (.0, zt - .175, .182, .058, 'radio'), (.0, zt - .255, .182, .070, 'heat'), (-.62, zt - .09, .10, .055, 'vent'), (.60, zt - .09, .10, .055, 'vent')): q = V3(x, yz(z) - .010, z); block(PL, x - w / 2 - .010, x + w / 2 + .010, q[1] + .002, q[1] + .04, z - h / 2 - .010, z + h / 2 + .010, tuple(np.array(hard) * .7)); face(FC, q, fx, fu, w, h, CELL[c])
    gx0, gx1 = .17, .56; zq = zt - .20
    for a, b in (((gx0, zq + .055), (gx1, zq + .055)), ((gx0, zq - .075), (gx1, zq - .075)), ((gx0, zq + .055), (gx0, zq - .075)), ((gx1, zq + .055), (gx1, zq - .075))): tube(PL, [V3(a[0], yz(a[1]) - .001, a[1]), V3(b[0], yz(b[1]) - .001, b[1])], .0028, 6, (.006, .006, .006))      # glove box
    block(PL, .33, .41, yz(zq + .03) - .012, yz(zq + .03) + .01, zq + .020, zq + .036, dark)
    T_ = [wc + .182 * (math.cos(a) * wr + math.sin(a) * wu) for a in np.linspace(0, 2 * math.pi, 49)]; tube(LR, T_, [.0145 + .0015 * (abs(math.sin(a)) < .35) for a in np.linspace(0, 2 * math.pi, 49)], 12, (.022, .021, .021)); pad(LR, wc + wn * -.012, wu, wr, wn, .135, .15, .055, (.028, .027, .027), (12, 20), (.6, .7))
    for a in (-.12, math.pi + .12, -math.pi / 2): d = math.cos(a) * wr + math.sin(a) * wu; s_ = np.cross(wn, d); [LR.poly(q, [(0, 0), (.1, 0), (.1, .03), (0, .03)], (.03, .03, .03)) for q in ([wc + d * .05 - s_ * .024 - wn * .006, wc + d * .178 - s_ * .016, wc + d * .178 + s_ * .016, wc + d * .05 + s_ * .024 - wn * .006],) for q in (q, q[::-1])]
    tube(PL, [wc - wn * .03, wc - wn * .24], [.045, .055], 14, hard); [tube(PL, [wc - wn * .07 + wr * s * .03, wc - wn * .075 + wr * s * .11 + wu * .01, wc - wn * .07 + wr * s * .175 + wu * .02], [.008, .006, .009], 8, dark) for s in (1, -1)]
    # tunnel, gear stick, hand brake
    G = [[V3(s * (.085 + .02 * (k == 0)), y, z) for s, k, z in ((-1, 0, .30), (-1, 1, hz - .12), (-.8, 1, hz - .095), (.8, 1, hz - .095), (1, 1, hz - .12), (1, 0, .30))] for y in np.linspace(yf + .12, hy - .36, 8)]; sheet(PL, G, tuple(np.array(hard) * .9), uvk=lambda p: (p[0] + p[2], p[1])); gs = V3(0, hy + .33, hz - .095); [lathe(LR, gs[:2], [(.055, gs[2]), (.050, gs[2] + .018), (.034, gs[2] + .035), (.030, gs[2] + .05), (.016, gs[2] + .07), (.009, gs[2] + .08)], 14, (.02, .019, .019))]; tube(CR, [gs + V3(0, 0, .07), gs + V3(0, -.012, .15)], .006, 8, (.5, .5, .5)); pad(PL, gs + V3(0, -.014, .172), V3(0, 0, 1), V3(1, 0, 0), V3(0, -1, 0), .058, .044, .044, dark, (10, 14), (.8, .9)); tube(PL, [V3(.02, hy - .05, hz - .09), V3(.02, hy + .10, hz - .035), V3(.02, hy + .17, hz - .03)], [.014, .012, .015], 10, dark)
    # seats
    def seat(x, hy, hz, w, rear=False, heads=(0,), leg=.50):
        tb, tc = math.radians(23), math.radians(9); f = V3(0, math.cos(tc), math.sin(tc)); un = V3(0, -math.sin(tc), math.cos(tc)); b = V3(0, -math.sin(tb), math.cos(tb)); bn = V3(0, math.cos(tb), math.sin(tb)); bol = 0 if rear else 1
        def shp(k0, pitch):
            def s(u, v):
                q = abs(v); lift = bol * .034 * float(sm(q, .58, .84)) * k0 - .007 * math.exp(-((q - .56) / .035) ** 2) * bol; cen = q < .55 or rear and min(abs(v - c) for c in (-.5, .5)) < .36
                if cen: lift += -.0065 * math.exp(-(((u * pitch) % 1 - .5) / .09) ** 2)
                if rear: lift += -.008 * math.exp(-(v / .03) ** 2) + .012 * math.cos(v * 2 * math.pi) * -1
                return lift, ins if cen and abs(u) < .86 else cloth
            return s
        pad(CL, V3(x, hy, hz - .075) + f * (leg / 2 - .12), f, V3(1, 0, 0), un, leg + .02, w, .15, cloth, (34, 44), (.32, .42), shp(.8, 2.5)); L_ = .60 if not rear else .58; pad(CL, V3(x, hy, hz - .05) - bn * .075 + b * (L_ / 2), b, V3(1, 0, 0), bn, L_, w * .97, .13, cloth, (38, 44), (.32, .42), shp(1., 3.))
        for h in heads: c = V3(x + h, hy, hz - .05) - bn * .075 + b * (L_ + (.085 if not rear else .055)); pad(CL, c, b, V3(1, 0, 0), bn, .17 if not rear else .13, .255 if not rear else .23, .095, cloth, (16, 22), (.5, .6)); [tube(CR, [c + V3(s * .055, 0, 0) - b * .15, c + V3(s * .055, 0, 0) - b * .03], .0055, 8, (.55, .55, .55)) for s in (1, -1)]
        if not rear: pad(PL, V3(x, hy, hz - .05) - bn * .135 + b * .27, b, V3(1, 0, 0), -bn, .50, w * .86, .03, hard, (12, 18), (.25, .3)); [block(PL, x + s * w * .40 - .012, x + s * w * .40 + .012, hy - .12, hy + .32, .29, hz - .13, dark) for s in (1, -1)]; pad(PL, V3(x + (1 if x > 0 else -1) * (w / 2 - .005), hy - .02, hz - .09), V3(0, 1, 0), V3(0, 0, 1), V3(1 if x > 0 else -1, 0, 0), .26, .09, .03, hard, (8, 12), (.5, .5))
    sw = min(.52, (half(hy, hz, 1) - .07 - .09) * 1.0); [seat(s * cx, hy, hz, sw) for s in (1, -1)]
    if K['rear'] is not None:
        wr_ = 2 * (min(half(y_r, hz, 1), half(y_r, hz, -1)) - .07); seat(0, y_r, hz + .02, wr_, True, (-.33, .33), .48); ysh = y_r - .28; zs = waist(y_r) - .01; yb_ = cast((0, ysh, zs + .02), (0, -1, 0)); yb_ = yb_[1] if yb_ is not None else ysh - .4; hs = [half(y, zs, 1) - .03 for y in (ysh, yb_ + .05)]; PL.poly([V3(-hs[0], ysh, zs), V3(-hs[1], yb_ + .02, zs), V3(hs[1], yb_ + .02, zs), V3(hs[0], ysh, zs)][::-1], [(-.6, 0), (-.5, .4), (.5, .4), (.6, 0)], tuple(np.array(hard) * 1.2)); [lathe(PL, (s * .45, (ysh + yb_) / 2), [(.085, zs), (.085, zs + .012), (.07, zs + .014), (.0, zs + .010)], 20, dark) for s in (1, -1)]
    else:      # the van: a steel wall behind the seats
        y = hy - .56; Gz = np.linspace(.3, zr - .03, 30); G = [[V3(s * (half(y, z, 1 if s > 0 else -1) - .03), y + .008 * (int(z * 14) % 2), z) for s in np.linspace(-1, 1, 9)] for z in Gz]; sheet(PL, G, (.16, .16, .155), uvk=lambda p: (p[0], p[2])); sheet(PL, G, (.16, .16, .155), flip=True, uvk=lambda p: (p[0], p[2]))
    for s in (1, -1):      # belts on the pillars
        yb = hy - .30; zb = min(zr - .22, hz + .66); pt = [V3(s * (half(yb, z, s) - d), yb + e, z) for z, d, e in ((zb, .035, 0), (zb - .22, .045, .005), (waist(yb) - .02, .075, .01), (hz - .02, .075, .02))]
        for a, b in zip(pt, pt[1:]): [CL.poly(q, [(0, a[2] * 3), (.14, a[2] * 3), (.14, b[2] * 3), (0, b[2] * 3)], (.018, .018, .020)) for q in ([a - V3(0, .024, 0), a + V3(0, .024, 0), b + V3(0, .024, 0), b - V3(0, .024, 0)],) for q in (q, q[::-1])]
        pad(PL, pt[0], V3(0, 0, 1), V3(0, 1, 0), V3(-s, 0, 0), .075, .06, .025, (.2, .19, .17), (8, 12), (.6, .6))
    # mirror, visors, lamp, what people hang and keep in a car
    gl = fr[np.abs(fr[:, 0]) < .2]; topf = gl[gl[:, 2] > np.percentile(gl[:, 2], 97)].mean(0); nW = unit(V3(0, zr - zW, yW - topf[1])); mr = V3(.02, topf[1] - .075, topf[2] - .085); md = unit(V3(-.28, -1, -.10)); mu = unit(V3(0, 0, 1) - md * md[2]); mx = np.cross(mu, -md); pad(PL, mr, mx, mu, md, .245, .068, .032, dark, (14, 16), (.35, .5)); face(FC, mr + md * .0172, mx, mu, .222, .052, CELL['label'], (.0, 0, 0)); MIR = [mr + md * .0178 + mx * a * .108 + mu * b * .024 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; CR.poly(MIR, [(0, 0)] * 4, (.75, .76, .77)); CR.poly(MIR[::-1], [(0, 0)] * 4, (.75, .76, .77)); tube(PL, [mr, mr + V3(-.01, .03, .03), V3(.0, topf[1] + .01, topf[2] - .01)], [.009, .008, .013], 8, dark)
    for s in (1, -1): h = cast((s * cx, topf[1] - .16, zr - .25), (0, 0, 1)); zv = h[2] - .038 if h is not None and abs(h[2] - zr) < .12 else zr - .05; pad(CL, V3(s * cx, topf[1] - .105, zv - .012), unit(V3(0, 1, -.28)), V3(1, 0, 0), V3(0, 0, -1), .16, .40, .020, (.30, .285, .255), (10, 16), (.3, .35))
    face(FC, V3(.0, hy + .1, zr - .030), V3(1, 0, 0), V3(0, 1, 0), .001, .001, CELL['label']); pad(PL, V3(0, hy + .12, zr - .034), V3(0, 1, 0), V3(1, 0, 0), V3(0, 0, -1), .07, .14, .022, (.45, .44, .40), (8, 12), (.4, .4))
    r = np.random.default_rng(len(n)); bd = mr - mu * .034 + V3(0, .0, 0); cb = dict(sedan=(.05, .16, .10), taxi_a=(.16, .05, .02), taxi_b=(.03, .07, .20), van=(.16, .10, .03))[n]
    for s in (1, -1):      # a string of beads on the mirror
        for i in range(12): a = i / 11; c = bd + V3(s * .016 * math.sin(math.pi * a), 0, -.13 * a); lathe(LR, c[:2], [(.0005, c[2] - .0052), (.0042, c[2] - .003), (.0054, c[2]), (.0042, c[2] + .003), (.0005, c[2] + .0052)], 8, cb)
    e = bd - V3(0, 0, .138); lathe(CR, e[:2], [(.001, e[2] + .004), (.006, e[2]), (.006, e[2] - .006), (.001, e[2] - .008)], 8, (.55, .42, .16)); [tube(CL, [e - V3(0, 0, .007), e + V3(.006 * math.cos(h), .006 * math.sin(h), -.055)], .0012, 4, cb) for h in np.arange(0, 6.2, .5)]
    if 'taxi' in n: q = V3(.10, yf + .12, zt + .045); block(PL, q[0] - .085, q[0] + .085, q[1], q[1] + .06, zt + .005, zt + .078, dark); face(FC, q + V3(0, -.002, -.002), fx, V3(0, 0, 1), .150, .056, CELL['meter'])      # the meter
    q = V3(.42, yt - .17, zt + .045); block(CL, q[0] - .11, q[0] + .11, q[1] - .055, q[1] + .055, zt + .0, zt + .075, dict(sedan=(.20, .03, .035), taxi_a=(.06, .12, .05), taxi_b=(.05, .08, .22), van=(.25, .20, .12))[n]); lathe(CL, q[:2], [(.030, zt + .074), (.018, zt + .088), (.022, zt + .104), (.036, zt + .122), (.030, zt + .126)], 22, (.72, .71, .68), .35, 7); lathe(CL, q[:2], [(.030, zt + .126), (.014, zt + .104), (.001, zt + .09)], 22, (.60, .59, .57), .35, 7)      # box of tissues under a cloth
    for i, c in enumerate(('sticker1', 'sticker2', 'sticker3')):      # tax and insurance stickers, low in the corner of the windscreen
        p = np.array((half(yW - .2, zW - .05, 1) - .18 - i * .085, 0, zW + .075)); h = cast((p[0], yW - .30, p[2]), (0, 1, 0)); h is not None and face(FC, h + V3(0, -.006, 0), V3(1, 0, 0), unit(V3(0, -(yW - topf[1]), topf[2] - zW)), .066, .066, CELL[c])
    # body, inside and glass as two meshes
    OT = ~(body | pane_); BB = {}
    add('body_' + n, BD); [add(mats[i], np.concatenate([P[OT & (MI == i)], UV[OT & (MI == i)], N[OT & (MI == i)]], 2)) for i in np.unique(MI[OT])]
    for nm, B, a in (*WB, ('M_CarCloth', CL, .9), ('M_CarPlastic', PL, .6), ('M_CarLeather', LR, .9), ('M_CarChrome', CR, .7), ('M_CarPanel', FC, .3), ('M_CarRubber', RB, .5)): buf(nm, B, a)
    bpy.data.objects.remove(o); ob1 = write(f'X_{n}_car', BB)
    # glass: dust where the wipers do not reach and along the lower edges
    G_ = GL
    for _ in range(1):
        e = np.linalg.norm(G_[..., :3] - np.roll(G_[..., :3], 1, 1), axis=2).max(1); big_ = e > .022; a = G_[big_]; m1, m2, m3 = (a[:, 0] + a[:, 1]) / 2, (a[:, 1] + a[:, 2]) / 2, (a[:, 2] + a[:, 0]) / 2; G_ = np.concatenate([G_[~big_]] + [np.stack(q, 1) for q in ((a[:, 0], m1, m3), (m1, a[:, 1], m2), (m3, m2, a[:, 2]), (m1, m2, m3))])
    p = G_[..., :3]; front = (G_[..., 6] > .25) & (p[..., 1] > 0); W2_ = np.hypot(p[..., 1] - yW, p[..., 2] - zW); w1 = [np.hypot(p[..., 0] - x0, W2_ + .05) for x0 in (-.60, -.02)]; ang = [np.arctan2(W2_ + .05, p[..., 0] - x0) for x0 in (-.60, -.02)]; wiped = np.max([sm(d, .14, .16) * (1 - sm(d, .60, .615)) * sm(a, .10, .14) * (1 - sm(a, 2.45, 2.5)) for d, a in zip(w1, ang)], 0); zl = np.array([waist(y) for y in p[..., 1].ravel()]).reshape(p.shape[:2]); low = 1 - sm(p[..., 2] - np.where(front, zW, zl), .0, .22); dust = np.where(front, .55 + .45 * low - .5 * wiped * (1 - .3 * low), .30 + .55 * low); q = G_.copy(); q = np.concatenate([q, np.stack([np.clip(dust, 0, 1), front.astype(float), np.zeros_like(dust)], 2)], 2); fn = np.cross(q[:, 1, :3] - q[:, 0, :3], q[:, 2, :3] - q[:, 0, :3]); bad = (fn * q[..., 5:8].mean(1)).sum(1) < 0; print('  turned', bad.sum(), 'of', len(q)); q[bad] = q[bad][:, ::-1]; qi = q[:, ::-1].copy(); qi[..., 5:8] *= -1; BB = {}; add('M_CarWindowIn', qi); add('M_CarWindow', q); ob2 = write(f'X_{n}_glass', BB)
    '--' in sys.argv and shoot(n, ob1, ob2)

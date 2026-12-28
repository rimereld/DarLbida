"""Finishes the five vehicles made with image-to-3D (raw/cars/*.glb): real size, front to the north, round tyres, window glass, taxi roof box and sign, lettering and number plates.
python3 scripts/car_decals.py && blender -b -P blender/cars.py      -> kit/cars/X_<name>.fbx + textures + info.json"""
import bpy, bmesh, sys, os, json, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); OUT = ROOT + '/kit/cars'; os.makedirs(OUT, exist_ok=True); AT = json.load(open(OUT + '/decals.json')); INFO = {}
# length in metres; tyre radius/width and wheel centres; plates [y, z, half width, half height] front and rear, all in model units (length = 1, x to the front)
CARS = dict(
    taxi_a=dict(L=3.72, r=.0777, w=.043, wheels=[(.3115, .1705, -.140), (.3115, -.1935, -.140), (-.339, .170, -.140), (-.339, -.1925, -.140)], front=(-.011, -.101, .066, .0155), rear=(-.014, -.041, .062, .0150)),
    taxi_b=dict(L=4.04, r=.0777, w=.042, wheels=[(.302, .186, -.1355), (.302, -.186, -.1355), (-.3325, .186, -.1355), (-.3325, -.186, -.1355)], front=(-.001, -.0925, .066, .0145), rear=(0, .0015, .066, .0145)),
    sedan=dict(L=4.26, r=.0750, w=.042, wheels=[(.316, .178, -.1072), (.316, -.178, -.1072), (-.308, .178, -.1072), (-.3075, -.178, -.1072)], front=(-.001, -.0645, .062, .0140), rear=(0, .0250, .062, .0140)),
    van=dict(L=4.05, r=.0740, w=.043, wheels=[(.3105, .178, -.1547), (.311, -.178, -.1547), (-.322, .178, -.1550), (-.322, -.178, -.1550)], front=(-.001, -.1110, .066, .0145), rear=(.005, -.067, .064, .0145)),
    truck=dict(L=5.9, r=.0745, w=.034, wheels=[(.3126, .155, -.1890), (.3126, -.158, -.1890), (-.239, .169, -.1890), (-.239, -.167, -.1890)], front=(-.001, -.1605, .044, .0098), rear=(.05, -.166, .044, .0098)))
M = lambda n: bpy.data.materials.get(n) or bpy.data.materials.new(n)
def obj(name, v, f, uv, mat, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, p)) for p in v], [], f); l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', np.array(uv, 'f').ravel()); me.materials.append(M(mat)); me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons)); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def tyre(c, r, w, sgn, L, dual=False):      # round tyre over the model's own hub: tread with grooves, shoulder, bulged sidewall down to the rim edge
    mm = .001 / L; R = r + 2 * mm; out, rim, n = w / 2 + 3 * mm, r * .665, 64
    prof = [(rim, out - 9 * mm), (rim + 3 * mm, out - 3 * mm), (rim + 12 * mm, out + 1 * mm), (r * .80, out + 4 * mm), (r * .90, out + 1 * mm), (R - 6 * mm, out - 8 * mm), (R, out - 20 * mm)]
    for k in (.45, 0, -.45): g = out * k; prof += [(R, g + 5 * mm), (R - 7 * mm, g + 3 * mm), (R - 7 * mm, g - 3 * mm), (R, g - 5 * mm)]
    prof += [(R, -out + 20 * mm), (R - 6 * mm, -out + 8 * mm), (r * .85, -out), (r * .6, -out + 6 * mm)]; v, f, uv = [], [], []
    for i in range(n):
        a = 2 * math.pi * i / n; v += [(c[0] + p * math.cos(a), c[1] + sgn * y, c[2] + p * math.sin(a)) for p, y in prof]
    m = len(prof); d = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(prof), axis=0).T))] * L
    for i in range(n):
        for j in range(m - 1): q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; q = q if sgn > 0 else q[::-1]; f.append([(a % n) * m + b for a, b in q]); uv += [(a / n * 6, d[b] * 3) for a, b in q]
    return obj('tyre', v, f, uv, 'M_Tyre')
def cuv(name, s, t): x0, y0, x1, y1 = AT['cells'][name]; return ((x0 + (x1 - x0) * s) / AT['size'][0], 1 - (y0 + (y1 - y0) * (1 - t)) / AT['size'][1])
def quad(name, P): return obj('decal', P, [[0, 1, 2, 3]], [cuv(name, *q) for q in ((0, 0), (1, 0), (1, 1), (0, 1))], 'M_CarDecal', False)
def slab(x0, x1, y0, y1, z0, z1, mat): v = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; f = [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]; return obj('slab', v, f, [(0, 0), (1, 0), (1, 1), (0, 1)] * 6, mat, False)
def inside(poly, x, y):
    c = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) / (y1 - y0) * (x1 - x0): c = not c
    return c
def fill(mask):      # whatever shows through a window (seat, wheel) is behind the pane: only bodywork joined to the outside stays uncovered
    out = np.zeros_like(mask); todo = [(i, j) for i in range(mask.shape[0]) for j in range(mask.shape[1]) if (i in (0, mask.shape[0] - 1) or j in (0, mask.shape[1] - 1)) and not mask[i, j]]
    while todo:
        i, j = todo.pop()
        if not (0 <= i < mask.shape[0] and 0 <= j < mask.shape[1]) or out[i, j] or mask[i, j]: continue
        out[i, j] = True; todo += [(i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)]
    return ~out
def glass(tree, U, Z, ray, open_, P, poly):      # panes in the open window holes, bent like the bodywork around them
    D = np.full((len(U), len(Z)), np.nan)
    for i, u in enumerate(U):
        for j, z in enumerate(Z): h = tree.ray_cast(*ray(u, z)); D[i, j] = P(h[0]) if h[0] is not None else np.nan
    mask = np.array([[open_(D[i, j], z, U[i]) and inside(poly, U[i], z) for j, z in enumerate(Z)] for i in range(len(U))]); mask[0] = mask[-1] = False; mask[:, 0] = mask[:, -1] = False; mask = fill(mask); free = mask | np.array([[bool(open_(D[i, j], z, u)) for j, z in enumerate(Z)] for i, u in enumerate(U)]); near = mask.copy()
    for _ in range(5): near = near | np.roll(near, 1, 0) | np.roll(near, -1, 0) | np.roll(near, 1, 1) | np.roll(near, -1, 1)
    near &= ~free & ~np.isnan(D); u, z = np.meshgrid(U, Z, indexing='ij'); B = np.stack([np.ones_like(u), u, z, u * u, z * z, u * z], -1); w = near.copy()      # smooth curved pane through the window frames
    for _ in range(4): c = np.linalg.lstsq(B[w], D[w], rcond=None)[0]; e = np.abs(B @ c - D); w = near & (e < max(.004, 1.8 * np.median(e[w])))
    E = B @ c; print('PANE fit', np.round(c, 3), 'error mm', round(float(np.median(e[w])) * 3720, 1))
    return mask, E
def pane(mask, E, pt, flip):
    v, f, idx = [], [], {}
    def add(i, j):
        if (i, j) not in idx: idx[i, j] = len(v); v.append(pt(i, j, E[i, j]))
        return idx[i, j]
    for i in range(mask.shape[0] - 1):
        for j in range(mask.shape[1] - 1):
            if mask[i:i + 2, j:j + 2].any(): q = [add(i, j), add(i + 1, j), add(i + 1, j + 1), add(i, j + 1)]; f.append(q[::-1] if flip else q)
    return obj('glass', v, f, [(0, 0)] * sum(map(len, f)), 'M_CarGlass') if f else None
for n, K in CARS.items():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{ROOT}/raw/cars/{n}.glb'); o = [o for o in bpy.context.scene.objects if o.type == 'MESH'][0]; o.data.materials[0].name = 'body_' + n; L, r = K['L'], K['r']; parts = []; T = {}
    for im in bpy.data.images:
        k = im.name.split('_')[0]; k = dict(Color='diff', NormalGL='nor', ORM='mr').get(k)
        if k: im.filepath_raw = f'{OUT}/X_{n}_{k}.png'; im.file_format = 'PNG'; im.save(); T[k] = f'X_{n}_{k}.png'
    if n == 'taxi_a':
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z > .1545], context='FACES'); bm.to_mesh(o.data); bm.free()
    if n == 'taxi_b':      # the aerial stood where the roof sign goes
        bm = bmesh.new(); bm.from_mesh(o.data); t0 = BVHTree.FromBMesh(bm); top = max(t0.ray_cast((x, sy * .06, 1), (0, 0, -1))[0].z for x in np.linspace(-.2, .1, 13) for sy in (-1, 1)) + .003; k_ = [f for f in bm.faces if f.calc_center_median().z > top or (abs((c := f.calc_center_median()).y) < .016 and 0 < c.x < .12 and c.z > t0.ray_cast((c.x, .03, 1), (0, 0, -1))[0].z + .003)]; print('AERIAL faces', len(k_)); bmesh.ops.delete(bm, geom=k_, context='FACES'); bm.to_mesh(o.data); bm.free()
    tree = BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
    for c in K['wheels']: parts.append(tyre(c, r, K['w'], 1 if c[1] > 0 else -1, L))
    for side, key in ((1, 'front'), (-1, 'rear')):
        y, z, hw, hh = K[key]; xs = []
        H = []
        for dz in np.linspace(-hh, hh, 9):
            for dy in np.linspace(-hw, hw, 25):
                h = tree.ray_cast((side * 2, y + dy, z + dz), (-side, 0, 0))[0]
                if h is not None: H.append((dz, side * h.x))
        H = np.array(H); k = float(np.clip(np.polyfit(H[:, 0], H[:, 1], 1)[0], -.25, .25)); c = (H[:, 1] - k * H[:, 0]).max() + .004 / L; xs = [c - k * hh, c + k * hh]; m_ = max(xs); print('PLATE', n, key, 'gap mm', round((c - np.median(H[:, 1])) * L * 1000))
        parts.append(quad('plate_' + n, [(side * xs[0], y - side * hw, z - hh), (side * xs[0], y + side * hw, z - hh), (side * xs[1], y + side * hw, z + hh), (side * xs[1], y - side * hw, z + hh)])); parts.append(slab(*sorted((side * (min(xs) - .012), side * (min(xs) - .0008))), y - hw, y + hw, z - hh, z + hh, 'M_SignalBlack'))
    if n == 'taxi_a':
        U, Z = np.arange(-.34, .15, .0035), np.arange(.015, .150, .0035)
        for sg in (1, -1):
            mask, E = glass(tree, U, Z, lambda u, z: ((u, sg * 1., z), (0, -sg, 0)), lambda d, z, x: not d > (min(.149, .115 + max(0, .1 - z) * .8) if x > -.26 else .115), lambda p: sg * p.y, [(-.335, .012), (.150, .012), (.150, .022), (.034, .131), (-.250, .131), (-.335, .075)]); print('GLASS side', sg, int(mask.sum())); parts.append(pane(mask, E - .005, lambda i, j, e: (U[i], sg * e, Z[j]), sg > 0))
        Y, Z = np.arange(-.165, .165, .0035), np.arange(.012, .150, .0035); ex = lambda z: -.472 + (z - .03) * 1.27
        mask, E = glass(tree, Y, Z, lambda u, z: ((-1., u, z), (1, 0, 0)), lambda d, z, x: not d < ex(z) + .035, lambda p: p.x, [(-.172, .018), (.152, .018), (.128, .140), (-.146, .140)]); print('GLASS rear', int(mask.sum())); parts.append(pane(mask, E + .004, lambda i, j, e: (e, Y[i], Z[j]), True))
        m = 1 / L; x0, x1, y0, y1, z0, z1 = -.300, .015, -.137, .137, .1545 + .055 * m, .1545 + .235 * m; t = .012 * m; yc = -.010; y0 += yc; y1 += yc
        parts += [slab(x0, x1, y0, y0 + t, z0, z1, 'M_SignalBlack'), slab(x0, x1, y1 - t, y1, z0, z1, 'M_SignalBlack'), slab(x0, x0 + t, y0, y1, z0, z1, 'M_SignalBlack'), slab(x1 - t, x1, y0, y1, z0, z1, 'M_SignalBlack')]
        parts += [slab(x0, x1, yy - .012 * m, yy + .012 * m, z0 + .01 * m, z0 + .025 * m, 'M_GreyMetal') for yy in np.linspace(y0 + .1 * m, y1 - .1 * m, 6)] + [slab(xx - .02 * m, xx + .02 * m, y0 - .02 * m, y1 + .02 * m, z0 - .022 * m, z0 + .008 * m, 'M_SignalBlack') for xx in (x0 + .22 * m, x1 - .2 * m)] + [slab(xx - .018 * m, xx + .018 * m, yy - .02 * m, yy + .02 * m, .1545 - .03 * m, z0, 'M_SignalBlack') for xx in (x0 + .22 * m, x1 - .2 * m) for yy in (y0 + .05 * m, y1 - .05 * m)]
        e = .003 * m; parts += [quad('box_side', [(x1, y1 + e, z0), (x0, y1 + e, z0), (x0, y1 + e, z1), (x1, y1 + e, z1)]), quad('box_side', [(x0, y0 - e, z0), (x1, y0 - e, z0), (x1, y0 - e, z1), (x0, y0 - e, z1)]), quad('box_front', [(x1 + e, y0, z0), (x1 + e, y1, z0), (x1 + e, y1, z1), (x1 + e, y0, z1)]), quad('box_front', [(x0 - e, y1, z0), (x0 - e, y0, z0), (x0 - e, y0, z1), (x0 - e, y1, z1)])]
    if n == 'taxi_b':
        m = 1 / L; zt = max(tree.ray_cast((-.02, sy * .05, 1), (0, 0, -1))[0].z for sy in (-1, 1)); a, b, h = .075 * m, .25 * m, .16 * m; zb = zt + .02 * m; k = .7      # wedge roof sign, lit side to the front and back
        parts.append(slab(-.02 - a, -.02 + a, -b, b, zt - .02 * m, zb, 'M_SignalBlack')); q = lambda s, y, z: (-.02 + s * a * (1 if z == 0 else .45), y * b * (1 if z == 0 else .92), zb + z * h)
        parts += [quad('sign', [q(1, -1, 0), q(1, 1, 0), q(1, 1, 1), q(1, -1, 1)]), quad('sign', [q(-1, 1, 0), q(-1, -1, 0), q(-1, -1, 1), q(-1, 1, 1)])]
        parts += [obj('cap', [q(1, s, 0), q(-1, s, 0), q(-1, s, 1), q(1, s, 1)], [[0, 1, 2, 3] if s > 0 else [3, 2, 1, 0]], [cuv('sign', .02, .02)] * 4, 'M_CarDecal', False) for s in (1, -1)] + [obj('cap', [q(1, -1, 1), q(1, 1, 1), q(-1, 1, 1), q(-1, -1, 1)], [[0, 1, 2, 3]], [cuv('sign', .02, .02)] * 4, 'M_CarDecal', False)]
        for sg in (1, -1):      # round mark on the front doors, following the panel
            cx, cz, R = .065, -.050, .19 * m; v, f, uv = [], [], []; ns, nr = 40, 6
            for i in range(nr + 1):
                for j in range(ns): a_ = 2 * math.pi * j / ns; dx, dz = R * i / nr * math.cos(a_), R * i / nr * math.sin(a_); h_ = tree.ray_cast((cx + dx, sg * 1., cz + dz), (0, -sg, 0))[0]; v.append((cx + dx, h_.y + sg * .003 * m, cz + dz))
            for i in range(nr):
                for j in range(ns):
                    q_ = [(i, j), (i + 1, j), (i + 1, (j + 1) % ns), (i, (j + 1) % ns)]; q_ = q_[::-1] if sg > 0 else q_; f.append([a * ns + b for a, b in q_]); uv += [cuv('door', .5 - sg * .5 * a / nr * .97 * math.cos(2 * math.pi * b / ns), .5 + .5 * a / nr * .97 * math.sin(2 * math.pi * b / ns)) for a, b in q_]
            parts.append(obj('door', v, f, uv, 'M_CarDecal'))
    parts = [p for p in parts if p]; [setattr(l, 'name', 'UVMap') for l in o.data.uv_layers[:1]]; bpy.ops.object.select_all(action='DESELECT'); [p.select_set(True) for p in parts + [o]]; bpy.context.view_layer.objects.active = o; bpy.ops.object.join()
    A_ = np.array([v.co for v in o.data.vertices]); zmin = min(c[2] for c in K['wheels']) - r - .002 / L; B = np.stack([-A_[:, 1], A_[:, 0], A_[:, 2] - zmin], 1) * L; o.parent = None; o.matrix_world.identity(); o.data.vertices.foreach_set('co', B.astype('f').ravel()); o.data.update(); o.name = 'X_' + n; print('CAR', n, 'size', np.round(np.ptp(B, axis=0), 2), 'tris', sum(len(p.vertices) - 2 for p in o.data.polygons), [m.name for m in o.data.materials])
    bpy.ops.export_scene.fbx(filepath=f'{OUT}/X_{n}.fbx', use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Y', axis_up='Z', mesh_smooth_type='FACE', bake_anim=False); INFO['X_' + n] = dict(tex=T, slots=[m.name for m in o.data.materials])
    if '--view' in sys.argv:
        bpy.data.images.load(OUT + '/decals.png'); COL = dict(M_Tyre=(.03, .03, .03), M_SignalBlack=(.02, .02, .02), M_GreyMetal=(.2, .2, .2), M_CarGlass=(.03, .035, .04))
        for m_ in o.data.materials:
            m_.use_nodes = True; b = m_.node_tree.nodes.get('Principled BSDF')
            if m_.name in COL: b.inputs['Base Color'].default_value = (*COL[m_.name], 1); b.inputs['Roughness'].default_value = .08 if 'Glass' in m_.name else .7
            if m_.name == 'M_CarDecal': t = m_.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images['decals.png']; m_.node_tree.links.new(t.outputs[0], b.inputs['Base Color'])
        sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.7, .78, .9, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7; l = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); l.data.energy = 3; l.rotation_euler = (.8, .2, .9); sc.collection.objects.link(l)
        cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 60; sc.render.engine = 'CYCLES'; sc.cycles.samples = 20; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 1000, 700; sc.view_settings.view_transform = 'Standard'
        for i, d in enumerate(((.75, 1, .35), (-.8, -1, .3), (0, 1, .12), (0, -1, .12))): d = Vector(d).normalized(); t = Vector((0, 0, L * .19)); cam.location = t + d * L * 1.9; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'{sys.argv[-1]}/fin_{n}_{i}.png'; bpy.ops.render.render(write_still=True)
json.dump(INFO, open(OUT + '/info.json', 'w'))

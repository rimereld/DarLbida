"""Shop window displays made of scanned things. Every display is one prop: P_Win_<kind>_<width in dm>, origin on the pavement side of the glass, in the middle, x along the window, +y into the shop.
Blender -b -P blender/shop_goods.py -- preview <out.png> <kind:width> [...]     or     -- export <kind:width:depth> ...   -> kit/goods: one mesh for each display, the see-through shelves apart (_Pane), lamp light kept in the vertex colours, goods.json with the materials
Sources (source/goods): gso_* Google Scanned Objects, CC BY 4.0; ph_* Poly Haven, CC0. Clothes: people/SM_Top_*, SM_Djellaba_* (own cloth simulations). Walls, floors, cloth: Poly Haven textures."""
import bpy, bmesh, sys, os, json, math, glob
import numpy as np
from mathutils import Matrix, Vector, Euler
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); SRC = ROOT + '/source/goods/'; TEX = ROOT + '/textures/'; ARG = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True); g = np.random.default_rng(12); LIB = {}; MAT = {}; EXPORT = ARG[0] == 'export'; DET = .42 if EXPORT else 1.; TOPH = [2.62]
def image(path, data=False): i = bpy.data.images.load(path, check_existing=True); i.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return i
def material(name, diff=None, nor=None, arm=None, tint=(1, 1, 1), scale=1., rough=.5, metal=0., glass=False, glow=0., grey=0.):      # grey = gain on a colourless copy of the cloth photo, so that the tint alone gives the dye; MAT keeps the recipe for Unreal
    if name in MAT: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); MAT[name] = dict(diff=diff, nor=nor, arm=arm, tint=tint, scale=scale, rough=rough, metal=metal, glass=glass, glow=glow, grey=grey); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; I = b.inputs; I['Roughness'].default_value = rough; I['Metallic'].default_value = metal; I['Base Color'].default_value = (*tint, 1)
    uv = t.nodes.new('ShaderNodeUVMap'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3; t.links.new(uv.outputs[0], mp.inputs[0])
    def tex(p, data): n = t.nodes.new('ShaderNodeTexImage'); n.image = image(p, data); t.links.new(mp.outputs[0], n.inputs[0]); return n
    if diff: mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; mx.inputs[7].default_value = (*tint, 1); src_ = tex(diff, False).outputs[0]; hs = t.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 0 if grey else 1; hs.inputs['Value'].default_value = grey or 1; t.links.new(src_, hs.inputs['Color']); t.links.new(hs.outputs[0], mx.inputs[6]); t.links.new(mx.outputs[2], I['Base Color'])
    if nor:
        q = tex(nor, True); k = t.nodes.new('ShaderNodeNormalMap'); s = q.outputs[0]
        if 'nor_dx' in nor: sp, cb, iv = t.nodes.new('ShaderNodeSeparateColor'), t.nodes.new('ShaderNodeCombineColor'), t.nodes.new('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1; t.links.new(s, sp.inputs[0]); t.links.new(sp.outputs[0], cb.inputs[0]); t.links.new(sp.outputs[1], iv.inputs[1]); t.links.new(iv.outputs[0], cb.inputs[1]); t.links.new(sp.outputs[2], cb.inputs[2]); s = cb.outputs[0]
        t.links.new(s, k.inputs['Color']); t.links.new(k.outputs[0], I['Normal'])
    if arm: sp = t.nodes.new('ShaderNodeSeparateColor'); t.links.new(tex(arm, True).outputs[0], sp.inputs[0]); t.links.new(sp.outputs[1], I['Roughness']); t.links.new(sp.outputs[2], I['Metallic'])
    if glass: I['Transmission Weight'].default_value = 1; I['Roughness'].default_value = .02; I['IOR'].default_value = 1.1
    if glow: I['Emission Color'].default_value = (*tint, 1); I['Emission Strength'].default_value = glow
    return m
def gain(n):      # brings the average of the photo to 0.8, linear
    i = image(TEX + n + '_diff.jpg'); px = np.array(i.pixels[:4 * 200000], 'f').reshape(-1, 4)[:, :3]; lin = ((px + .055) / 1.055) ** 2.4; return float(.8 / max(.02, lin.mean()))
def dyed(n, scale, tint): return material('MG_' + n + '_dye%02x%02x%02x' % tuple(int(v * 255) for v in tint), TEX + n + '_diff.jpg', TEX + n + '_nor_dx.jpg', TEX + n + '_arm.jpg' if os.path.exists(TEX + n + '_arm.jpg') else None, tint, scale, grey=gain(n))
def surf(n, scale=1., tint=(1, 1, 1)): a = lambda s: TEX + f'{n}_{s}.jpg' if os.path.exists(TEX + f'{n}_{s}.jpg') else None; return material('MG_' + n + ('' if tint == (1, 1, 1) else '_%02x%02x%02x' % tuple(int(min(1, v) * 255) for v in tint)), a('diff'), a('nor_dx'), a('arm'), tint, scale)
def finish_mesh(o, name, tris, turn=0., up=True):      # one mesh, standing on z = 0, centred, at most this many triangles
    me = o.data; me.transform(o.matrix_world); o.matrix_world = Matrix(); o.parent = None; me.transform(Matrix.Rotation(math.radians(turn), 4, 'Z')); n = sum(len(p.vertices) - 2 for p in me.polygons)
    tris *= DET
    if n > tris: bpy.context.view_layer.objects.active = o; m = o.modifiers.new('d', 'DECIMATE'); m.ratio = tris / n; bpy.ops.object.modifier_apply(modifier='d'); me = o.data
    co = np.array([v.co for v in me.vertices]); lo, hi = co.min(0), co.max(0); me.transform(Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))); me.shade_smooth() if not name.startswith('ph_') else None
    while len(me.uv_layers) > 1: me.uv_layers.remove(me.uv_layers[-1])
    if me.uv_layers: me.uv_layers[0].name = 'UVMap'
    for c in bpy.context.scene.collection.objects:
        if c == o: bpy.context.scene.collection.objects.unlink(o); break
    LIB[name] = (me, hi - lo); return LIB[name]
def join(objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
        for m in list(o.modifiers): o.modifiers.remove(m)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    return objs[0]
def heel_back(me):      # shoes are scanned at any angle: sole's long side along y, toe towards the street (-y); the ankle end is the higher one
    co = np.array([v.co for v in me.vertices]); c = co[:, :2] - co[:, :2].mean(0); w, v = np.linalg.eigh(c.T @ c); d = v[:, 1]; s = c @ d; lo, hi = np.quantile(s, [.25, .75]); d = d if np.quantile(co[s > hi, 2], .9) > np.quantile(co[s < lo, 2], .9) else -d; me.transform(Matrix.Rotation(math.pi / 2 - math.atan2(d[1], d[0]), 4, 'Z'))
def gso(key, turn=0., tris=9000, shoe=False):
    if 'gso_' + key in LIB: return LIB['gso_' + key]
    d = sorted(glob.glob(SRC + f'gso_{key}*'))[0]; s = set(bpy.data.objects); bpy.ops.wm.obj_import(filepath=d + '/meshes/model.obj', forward_axis='Y', up_axis='Z'); o = join([q for q in bpy.data.objects if q not in s]); o.data.materials.clear(); o.data.materials.append(material('MG_gso_' + key, glob.glob(d + '/materials/textures/*.png')[0], rough=.45)); shoe and (o.data.transform(o.matrix_world), setattr(o, 'matrix_world', Matrix()), heel_back(o.data)); return finish_mesh(o, 'gso_' + key, tris, turn)
def ph(key, turn=0., tris=12000):      # a file may hold several things side by side: ph('vases.2') takes the third
    nm = 'ph_' + key
    if nm in LIB: return LIB[nm]
    k, _, part = key.partition('.'); d = SRC + 'ph_' + k + '/'; s = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=glob.glob(d + '*.gltf')[0]); O = [q for q in bpy.data.objects if q not in s]; M = [q for q in O if q.type == 'MESH']
    for q in M: q.data = q.data.copy(); mw = q.matrix_world.copy(); q.parent = None; q.matrix_world = mw
    if part: M.sort(key=lambda q: q.name); [bpy.data.objects.remove(q) for i, q in enumerate(M) if i != int(part)]; M = [M[int(part)]]
    T_ = lambda s_: next((f for f in sorted(glob.glob(d + 'textures/*')) if s_ in os.path.basename(f)), None)
    o = join(M); gl = [i for i, m in enumerate(o.data.materials) if 'glass' in m.name.lower()]
    if gl and len(gl) < len(o.data.materials): bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in gl], context='FACES'); bm.to_mesh(o.data); bm.free()      # the small panes over dials and pictures would hide them
    for i, m in enumerate(o.data.materials):      # textures by material name when a model has several
        b = m.name.split('.')[0]; fs = [f for f in sorted(glob.glob(d + 'textures/*')) if os.path.basename(f).startswith(b + '_')] or sorted(glob.glob(d + 'textures/*')); f_ = lambda s_: next((f for f in fs if os.path.basename(f).startswith(b + s_)), None) or next((f for f in fs if s_ in os.path.basename(f)), None); o.data.materials[i] = material('MG_ph_' + b, f_('_diff'), f_('_nor_gl') or f_('_nor'), f_('_arm') or f_('_rough'), rough=.5)
    for q in list(bpy.data.objects):
        if q not in s and q != o: bpy.data.objects.remove(q)
    return finish_mesh(o, nm, tris, turn)
def cloth(key, mats, tris=40000, turn=0.):      # people/SM_<key>.fbx with other fabrics: mats = one (texture, tint, repeat) for each slot
    nm = f'cl_{key}_{len([k for k in LIB if k.startswith("cl_" + key)])}'; s = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=ROOT + f'/people/SM_{key}.fbx'); o = join([q for q in bpy.data.objects if q not in s and q.type == 'MESH'])
    for i in range(len(o.data.materials)): n, t, k = mats[min(i, len(mats) - 1)]; o.data.materials[i] = dyed(n, k, t) if t else surf(n, k)
    return finish_mesh(o, nm, tris, turn) + (nm,)
OUT_ = []
def put(name, x, y, z, a=0., s=1., tilt=0., mirror=False):      # a = degrees, 0 = facing the street
    me = LIB[name][0]; M_ = Matrix.Translation((x, y, z)) @ Euler((math.radians(tilt), 0, math.radians(a))).to_matrix().to_4x4() @ Matrix.Diagonal((-s if mirror else s, s, s, 1)); OUT_.append((me, M_))
def grid(bm, lo, hi, st=.085):      # cuts a board into small squares, so that the light kept in its corners has somewhere to sit
    for k in range(3):
        n = int((hi[k] - lo[k]) / st); no = [0, 0, 0]; no[k] = 1
        for i in range(1, n + 1):
            co = [0, 0, 0]; co[k] = lo[k] + (hi[k] - lo[k]) * i / (n + 1); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no)
def board(mat, x0, x1, y0, y1, z0, z1, rot=False, bev=.004):      # a real board: rounded edges, grain along its length, its own piece of the texture
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(x1 - x0, y1 - y0, z1 - z0), verts=bm.verts); bev and bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bev, (z1 - z0) / 3, (x1 - x0) / 3, (y1 - y0) / 3), segments=2, affect='EDGES', profile=.5); bmesh.ops.translate(bm, vec=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), verts=bm.verts); EXPORT and not MAT[mat.name]['glass'] and grid(bm, (x0, y0, z0), (x1, y1, z1)); u = bm.loops.layers.uv.new('UVMap'); off = g.uniform(0, 4, 2)
    for f in bm.faces:
        n = f.normal; k = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops: c = l.vert.co; a = (c.y, c.z) if k == 0 else (c.x, c.z) if k == 1 else (c.x, c.y); a = a[::-1] if rot else a; l[u].uv = (a[0] + off[0], a[1] + off[1])
    me = bpy.data.meshes.new('board'); bm.to_mesh(me); bm.free(); me.materials.append(mat); me.shade_smooth(); me.set_sharp_from_angle(angle=.9); OUT_.append((me, Matrix()))
def rod(mat, a, b, r, n=12):
    a, b = Vector(a), Vector(b); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r, depth=(b - a).length, calc_uvs=True); me = bpy.data.meshes.new('rod'); bm.to_mesh(me); bm.free(); me.materials.append(mat); me.shade_smooth(); me.set_sharp_from_angle(angle=.9); OUT_.append((me, Matrix.Translation((a + b) / 2) @ (b - a).to_track_quat('Z', 'Y').to_matrix().to_4x4()))
def card(mat, x, y, z, w, h, a=0., tilt=-18, uv=(0, 0, 1, 1), flat=False):      # paper: price tag, poster, sticker
    me = bpy.data.meshes.new('card'); n = 5; bend = 0 if flat else g.uniform(-.004, .006); V = [(w * (i / n - .5), -bend * 4 * (i / n) * (1 - i / n), h * j) for j in (0, 1) for i in range(n + 1)]; me.from_pydata(V, [], [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)]); L = me.uv_layers.new(name='UVMap').data
    for p in me.polygons:
        for l in p.loop_indices: v = me.loops[l].vertex_index; L[l].uv = (uv[0] + (uv[2] - uv[0]) * (v % (n + 1)) / n, uv[1] + (uv[3] - uv[1]) * (v // (n + 1)))
    me.materials.append(mat); OUT_.append((me, Matrix.Translation((x, y, z)) @ Euler((math.radians(tilt), 0, math.radians(a))).to_matrix().to_4x4()))
LOWP = [False]
def prices():      # sheet of 32 handwritten and printed price tags
    p = TEX + ('goods_pricesmall_diff.png' if LOWP[0] else 'goods_prices_diff.png')
    if not os.path.exists(p):
        import subprocess; subprocess.run(['python3', ROOT + '/scripts/price_tags.py', p] + ['small'] * LOWP[0], check=True)
    return material('MG_pricesmall' if LOWP[0] else 'MG_prices', p, rough=.6)
def tag(x, y, z, a=0., w=.055): i = int(g.integers(32)); u, v = i % 8 / 8, i // 8 / 4; card(prices(), x, y, z, w, w * .62, a + g.uniform(-9, 9), -20, (u + .004, v + .004, u + .121, v + .246))
steel = lambda: material('MG_steel', rough=.22, metal=1., tint=(.62, .61, .59)); brass = lambda: material('MG_brass', rough=.3, metal=1., tint=(.60, .42, .20)); pane = lambda: material('MG_shelfglass', tint=(.80, .92, .88), glass=True); lampm = lambda: material('MG_lamp', tint=(1, .82, .60), glow=30)
def room(w, wall, floor, deep=1.45, top=None, rot=False, wtint=(1, 1, 1), ws=.5):      # back, sides, floor, ceiling with a strip of spotlights; the front part of the sides is open so the next window does not show
    top = top or TOPH[0]; W = surf(wall, ws, wtint); board(W, -w / 2, w / 2, deep, deep + .03, 0, top, rot, 0); [board(W, x - .015, x + .015, 0.02, deep, 0, top, rot, 0) for x in (-w / 2 - .015, w / 2 + .015)]; board(surf(floor, .6), -w / 2, w / 2, 0.02, deep, -.02, .0, False, 0); board(surf('white_plaster_02', .5), -w / 2, w / 2, .02, deep, top, top + .02, False, 0)
    board(surf(wall, ws, tuple(v * .5 for v in wtint)), -w / 2, w / 2, deep - .014, deep, 0, .09, True, .004)      # skirting
    rod(steel(), (-w / 2 + .1, .38, top - .07), (w / 2 - .1, .38, top - .07), .012); n = max(2, int(w / .75))
    for i in range(n): x = (i + .5) / n * w - w / 2; d = Vector((g.uniform(-.25, .25), .55, -1)).normalized(); c = Vector((x, .40, top - .12)); rod(steel(), c - d * .05, c + d * .06, .032, 20); rod(lampm(), c + d * .0605, c + d * .062, .027, 20); SPOT.append((c + d * .07, d))
SPOT, DOOR = [], [0, 0]
def pair(name, x, y, z, a, gap=.105): a += g.uniform(-7, 7); r = math.radians(a); dx = gap / 2; put(name, x - dx * math.cos(r), y - dx * math.sin(r), z, a + g.uniform(-4, 4)); put(name, x + dx * math.cos(r) + g.uniform(-.006, .006), y + dx * math.sin(r) + g.uniform(-.02, .02), z, a + g.uniform(-4, 4), mirror=True)
exec(open(ROOT + '/blender/shop_displays.py').read()); exec(open(ROOT + '/blender/shop_rooms.py').read()); exec(open(ROOT + '/blender/shop_rooms2.py').read()); NAME_S = dict(shoes='SEBBAT ZWIN', clothes='HWAYEJ', books='KTABI', cakes='BNINA', glasses='CHOUF', watches='LMAGANA', decor='DARNA')
def build(kind, w, top=3.0, D=7.):
    TOPH[0] = HT[0] = top; OUT_.clear(); SPOT.clear(); LED.clear(); LOWP[0] = kind == 'cakes'; DISPLAY[kind](w, D, NAME_S[kind]); bm = bmesh.new(); ms = []; me = bpy.data.meshes.new(f'P_Win_{kind}_{round(w * 10)}'); u = bm.loops.layers.uv.new('UVMap')
    for src, M_ in OUT_:
        t = src.copy(); t.transform(M_); M_.determinant() < 0 and t.flip_normals(); mp = []
        for m in src.materials: mp.append(ms.index(m) if m in ms else (ms.append(m), len(ms) - 1)[1])
        for p in t.polygons: p.material_index = mp[p.material_index]
        bm.from_mesh(t); bpy.data.meshes.remove(t)
    for _ in range(3):      # large flat parts of a model (a painting in its frame) need points for the light too
        E_ = [e for e in bm.edges if e.calc_length() > .14] if EXPORT else []; E_ and bmesh.ops.subdivide_edges(bm, edges=E_, cuts=2, use_grid_fill=True)
    bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in ms]; o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o); print('WINDOW', me.name, 'faces', len(me.polygons), 'materials', len(ms), flush=True); return o, list(SPOT)
if ARG[0] == 'preview':
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 90; sc.cycles.use_denoising = True; sc.cycles.transparent_max_bounces = 12; x = 0; L = []
    try: pf = bpy.context.preferences.addons['cycles'].preferences; pf.compute_device_type = 'METAL'; pf.get_devices(); [setattr(d, 'use', True) for d in pf.devices]; sc.cycles.device = 'GPU'
    except Exception as e: print('CPU', e)
    for a in ARG[2:]:
        k, w = a.split(':'); w = float(w); o, S = build(k, w); o.location = (x + w / 2, 0, .45)
        for p, d in S: l = bpy.data.lights.new('s', 'SPOT'); l.energy = 150; l.color = (1, .80, .58); l.spot_size = 1.25; l.spot_blend = .7; l.shadow_soft_size = .025; q = bpy.data.objects.new('s', l); sc.collection.objects.link(q); q.location = p + o.location; q.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        f = bpy.data.lights.new('f', 'AREA'); f.shape = 'RECTANGLE'; f.size, f.size_y = w * .9, .25; f.energy = 26 * w; f.color = (1, .9, .78); q = bpy.data.objects.new('f', f); sc.collection.objects.link(q); q.location = (x + w / 2, .2, .45 + 2.58)
        x += w + .35
    OUT_.clear(); wall = surf('painted_plaster_wall', .5); [board(wall, a, b, -.16, .0, 0, 3.6) for a, b in [(-.35, 0)] + []]; bx = 0
    for a in ARG[2:]: w = float(a.split(':')[1]); board(wall, bx, bx + w, -.14, .0, 0, .45); board(wall, bx, bx + w, -.14, 0, 3.05, 3.6); board(material('MG_frame', tint=(.03, .03, .032), rough=.35, metal=.4), bx, bx + w, -.06, -.02, .45, .50); board(material('MG_glassfront', tint=(.93, .96, .95), glass=True), bx, bx + w, -.045, -.037, .5, 3.05, False, 0); board(wall, bx + w, bx + w + .35, -.16, 0, 0, 3.6); bx += w + .35
    board(surf('square_concrete_pavers', .5), -3, bx + 3, -5, -.1, -.03, 0)
    for me, M_ in OUT_: o = bpy.data.objects.new('wall', me); o.matrix_world = M_; sc.collection.objects.link(o)
    wd = bpy.data.worlds.new('w'); wd.use_nodes = True; b = wd.node_tree.nodes['Background']; b.inputs[0].default_value = (.55, .68, .9, 1); b.inputs[1].default_value = .8; sc.world = wd
    c = bpy.data.cameras.new('c'); c.lens = float(os.environ.get('LENS', 32)); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); cx = json.loads(os.environ.get('CAM', 'null')) or [[bx / 2 - .9, -bx * .95 - .4, 1.65], [bx / 2 - .15, 0, 1.6]]; o.location = cx[0]; o.rotation_euler = (Vector(cx[1]) - Vector(cx[0])).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o; sc.render.resolution_x, sc.render.resolution_y = 1700, 1000; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .3; sc.render.filepath = ARG[1]; bpy.ops.render.render(write_still=True); print('PREVIEW DONE')
def lit(o, S, LD):      # lamp light with bounces, worked out by Cycles for every corner of the shop and kept as colour; 1 = a white wall right under a spot
    me = o.data; sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('SAMPLES', 48)); sc.cycles.max_bounces = 5; sc.cycles.diffuse_bounces = 5; X = []
    try: pf = bpy.context.preferences.addons['cycles'].preferences; pf.compute_device_type = 'METAL'; pf.get_devices(); [setattr(d, 'use', True) for d in pf.devices]; sc.cycles.device = 'GPU'
    except Exception as e: print('CPU', e)
    while len(me.color_attributes): me.color_attributes.remove(me.color_attributes[0])      # some models bring colours of their own
    at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = at
    for p, d in S: l = bpy.data.lights.new('s', 'SPOT'); l.energy = 190; l.color = (1, .90, .76); l.spot_size = 1.3; l.spot_blend = .7; l.shadow_soft_size = .03; q = bpy.data.objects.new('s', l); q.location = p; q.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); X.append(q)
    for x0, x1, y0, y1, z in LD:
        f = bpy.data.lights.new('f', 'AREA'); f.shape = 'RECTANGLE'; f.size, f.size_y = x1 - x0, y1 - y0; f.energy = (75 if z > 2.5 else 9) * max(x1 - x0, y1 - y0); f.color = (1, .95, .88); q = bpy.data.objects.new('f', f); q.location = ((x0 + x1) / 2, (y0 + y1) / 2, z - .006); X.append(q)
    [sc.collection.objects.link(q) for q in X]
    for m in me.materials:
        t = m.node_tree; I_ = t.nodes['Principled BSDF'].inputs; [t.links.remove(l) for k in ('Metallic', 'Normal', 'Roughness') for l in list(I_[k].links)]; I_['Metallic'].default_value = 0; I_['Specular IOR Level'].default_value = 0; I_['Emission Strength'].default_value = 0
        if m.name in MAT and MAT[m.name]['glow']: I_['Transmission Weight'].default_value = 0
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='VERTEX_COLORS')
    at = me.color_attributes['Col']; n = len(me.loops); c = np.empty(n * 4, 'f'); at.data.foreach_get('color', c); c = c.reshape(-1, 4)[:, :3]; lv = np.empty(n, 'i'); me.loops.foreach_get('vertex_index', lv); fn = np.empty(n * 3, 'f'); me.corner_normals.foreach_get('vector', fn); key = lv.astype('i8') * 8 + (fn.reshape(-1, 3) > 0) @ np.array([1, 2, 4]); _, iv = np.unique(key, return_inverse=True); cnt = np.bincount(iv)      # the corners of one point that look the same way share their light: less grain
    c = np.stack([np.bincount(iv, c[:, k]) / cnt for k in range(3)], 1)[iv]; print('LIGHT', [round(float(v), 3) for v in np.quantile(c[:, 1], (.1, .5, .9, .98))]); c = 1 - np.exp(-np.maximum(c, 0) / 3.); at.data.foreach_set('color', np.c_[c, np.ones(n)].astype('f').ravel())
    for q in X: d = q.data; bpy.data.objects.remove(q); bpy.data.lights.remove(d)
    return float(c.mean())
def export(names):
    import subprocess, time; OUT = ROOT + '/kit/goods'; os.makedirs(OUT + '/tex', exist_ok=True); J = OUT + '/goods.json'; I = json.load(open(J)) if os.path.exists(J) else dict(meshes={}, mats={}); TX = {}
    def tx(p):      # copies of at most 1024 points, each file once
        if not p: return None
        b = os.path.basename(p); par = os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(p)))) if b == 'texture.png' else ''; n = ''.join(c if c.isalnum() else '_' for c in (par or os.path.splitext(b)[0])); f = f'{OUT}/tex/{n}.jpg'
        if not os.path.exists(f): subprocess.run(['sips', '-Z', '2048' if 'goods_' in n else '1024', '-s', 'format', 'jpeg', '-s', 'formatOptions', '92', p, '--out', f], check=True, stdout=subprocess.DEVNULL)
        return n
    for a in names:
        q = a.split(':'); k, w, D = q[0], float(q[1]), float(q[2]); t0 = time.time(); o, S = build(k, w, 3.12, D); nm = f'P_Shop_{k}_{round(w * 100)}_{round(D * 10)}'; dr = list(DOOR); parts = {}; rec = {m.name: m for m in o.data.materials}
        for part in ('', '_Pane'):
            bm = bmesh.new(); bm.from_mesh(o.data); gl = {i for i, m in enumerate(o.data.materials) if MAT[m.name]['glass']}; bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.material_index in gl) != bool(part)], context='FACES')
            if not bm.faces: bm.free(); continue
            x = bpy.data.meshes.new(nm + part); bm.to_mesh(x); bm.free(); [x.materials.append(m) for m in o.data.materials]; e = bpy.data.objects.new(nm + part, x); bpy.context.scene.collection.objects.link(e); bpy.ops.object.select_all(action='DESELECT'); e.select_set(True); bpy.context.view_layer.objects.active = e; bpy.ops.object.material_slot_remove_unused(); parts[part] = e
        me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me); '_Pane' in parts and setattr(parts['_Pane'], 'hide_render', True); m_ = lit(parts[''], S, list(LED))
        for part, e in parts.items():
            x = e.data; used = [m.name for m in x.materials]; e.hide_render = False; bpy.ops.object.select_all(action='DESELECT'); e.select_set(True); bpy.context.view_layer.objects.active = e
            bpy.ops.export_scene.fbx(filepath=f'{OUT}/{nm + part}.fbx', use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Y', axis_up='Z', mesh_smooth_type='FACE', colors_type='LINEAR', bake_anim=False); I['meshes'][nm + part] = dict(kind=k, w=w, D=D, top=3.12, door=dr, mats=used, tris=sum(len(p.vertices) - 2 for p in x.polygons), made=int(time.time())); bpy.data.objects.remove(e); bpy.data.meshes.remove(x)
            for m in used: d = MAT[m]; I['mats'][m] = dict(d, diff=tx(d['diff']), nor=tx(d['nor']), arm=tx(d['arm']), gl=bool(d['nor'] and 'nor_dx' not in d['nor']), rough_only=bool(d['arm'] and '_arm' not in os.path.basename(d['arm'])))
        json.dump(I, open(J, 'w'), indent=0); print('EXPORTED', nm, I['meshes'][nm]['tris'], 'triangles', len(I['meshes'][nm]['mats']), 'materials, light', round(m_, 3), round(time.time() - t0), 's', flush=True)
if EXPORT: export(ARG[1:]); print('GOODS DONE')
if ARG[0] == 'shop':      # a whole shop from the street: -- shop <out.png> <kind:width:depth:front(black|marble)>
    k, w, D, fr = ARG[2].split(':'); w, D = float(w), float(D); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('SAMPLES', 110)); sc.cycles.use_denoising = True; sc.cycles.transparent_max_bounces = 16; sc.cycles.max_bounces = 7
    try: pf = bpy.context.preferences.addons['cycles'].preferences; pf.compute_device_type = 'METAL'; pf.get_devices(); [setattr(d, 'use', True) for d in pf.devices]; sc.cycles.device = 'GPU'
    except Exception as e: print('CPU', e)
    o, S = build(k, w, 3.0, D); S, LD = list(S), list(LED); FZ = .16; o.location.z = FZ
    for p, d in S: l = bpy.data.lights.new('s', 'SPOT'); l.energy = 190; l.color = (1, .91, .78); l.spot_size = 1.3; l.spot_blend = .7; l.shadow_soft_size = .03; q = bpy.data.objects.new('s', l); sc.collection.objects.link(q); q.location = p + o.location; q.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    for x0, x1, y0, y1, z in LD:
        if z > 2.5: f = bpy.data.lights.new('f', 'AREA'); f.shape = 'RECTANGLE'; f.size, f.size_y = x1 - x0, y1 - y0; f.energy = 75 * max(x1 - x0, y1 - y0); f.color = (1, .96, .9); q = bpy.data.objects.new('f', f); sc.collection.objects.link(q); q.location = ((x0 + x1) / 2, (y0 + y1) / 2, z + FZ - .004)
    OUT_.clear(); M_ = mard() if fr == 'marble' else black(); W2_ = w / 2; board(M_, -W2_ - .55, -W2_, -.30, .06, 0, 3.9, False, .006); board(M_, W2_, W2_ + .55, -.30, .06, 0, 3.9, False, .006); board(M_, -W2_, W2_, -.30, .06, FZ + 3.0, 3.9, False, .006); board(surf('granite_tile', .6), -W2_ - .55, W2_ + .55, -.5, .02, 0, FZ, False, .006); text(NAME_S[k] + (' CASA' if fr != 'marble' else ''), 0, -.34, FZ + 3.16, .34, lacq() if fr != 'marble' else brass(), deep=.05, font='Supplemental/Futura.ttc'); wall = surf('painted_plaster_wall', .5); board(wall, -9, -W2_ - .55, -.1, .2, 0, 6, False, 0); board(wall, W2_ + .55, 9, -.1, .2, 0, 6, False, 0); board(wall, -W2_ - .55, W2_ + .55, -.1, .2, 3.9, 6, False, 0); board(surf('square_concrete_pavers', .5), -9, 9, -7, -.1, -.03, 0, False, 0)
    board(wall, -14, 14, -16, -15.6, 0, 11, False, 0)
    for me, m in OUT_: q = bpy.data.objects.new('w', me); q.matrix_world = m; sc.collection.objects.link(q)
    wd = bpy.data.worlds.new('w'); wd.use_nodes = True; b = wd.node_tree.nodes['Background']; b.inputs[0].default_value = (.62, .74, .92, 1); b.inputs[1].default_value = 1.1; sc.world = wd
    V_ = json.loads(os.environ.get('CAM', 'null')) or [[[.9, -4.6, 1.65], [-.1, 0, 1.72], 26]]
    for i, (e, t, f) in enumerate(V_): c = bpy.data.cameras.new('c'); c.lens = f; q = bpy.data.objects.new('c', c); sc.collection.objects.link(q); q.location = e; q.rotation_euler = (Vector(t) - Vector(e)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = q; sc.render.resolution_x, sc.render.resolution_y = 1600, 1000; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = float(os.environ.get('EXPO', .2)); sc.render.filepath = ARG[1].replace('.png', f'_{i}.png'); bpy.ops.render.render(write_still=True)
    print('SHOP DONE')

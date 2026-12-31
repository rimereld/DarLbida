"""Turns the game's own cars, people, palm and street props into FBX + textures for Unreal (kit/shared). blender -b -P scripts/place_props.py"""
import bpy, os, math, json
from mathutils import Matrix, Vector
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); G = ROOT + '/..'; OUT = ROOT + '/kit/shared'; os.makedirs(OUT, exist_ok=True); info = {}
PEDS = (1, 2, 3, 4, 5, 6)
import sys
def load(f): bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); return list(bpy.data.objects)
def bake(o): dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); return me
def out(name, parts, M=Matrix()):      # parts: meshes; keeps material slots, saves their pictures
    objs = []
    for me in parts: me.transform(M); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); objs.append(o)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name; mats = []
    for k, s in enumerate(o.material_slots):
        m = s.material; t = {}
        if m and m.node_tree:
            b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            def img(sock, d=0):
                if d > 6: return None
                for l in sock.links:
                    if l.from_node.type == 'TEX_IMAGE': return l.from_node.image
                    for i in l.from_node.inputs:
                        r = img(i, d + 1)
                        if r: return r
            for ch, sk in (('diff', 'Base Color'), ('nor', 'Normal'), ('mr', 'Roughness')):
                im = img(b.inputs[sk]) if b else None
                if im:
                    f = f'{name}_{k}_{ch}.png'; im.filepath_raw = f'{OUT}/{f}'; im.file_format = 'PNG'; im.save(); t[ch] = f
            t['color'] = list(b.inputs['Base Color'].default_value)[:3] if b else [.5] * 3; t['rough'] = b.inputs['Roughness'].default_value if b else .6; t['metal'] = b.inputs['Metallic'].default_value if b else 0; t['name'] = m.name
        mats.append(t)
    info[name] = mats; bpy.ops.export_scene.fbx(filepath=f'{OUT}/{name}.fbx', use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Y', axis_up='Z', mesh_smooth_type='FACE', bake_anim=False); print('PROP', name, [round(v, 2) for v in o.dimensions], len(o.data.polygons), [(m.get('name'), list(m)[:4]) for m in mats])
for n, f in dict(X_FanPalm='palm', X_ficus='ficus', X_kiosk='kiosk', X_busstop='busstop').items():
    ob = [o for o in load(f'{G}/art-raw/artlist/{f}.glb') if o.type == 'MESH'][0]; bpy.context.view_layer.update(); me = bake(ob); z = min(v.co.z for v in me.vertices); out(n, [me], Matrix.Translation((0, 0, -z)))
# people: the web game's Rocketbox passers-by (MIT), skinned here in a frame of their recorded walk
import numpy as np, struct
from mathutils import Quaternion
MV = json.load(open(ROOT + '/source/people/moves.json')); BIN = open(ROOT + '/source/people/moves.bin', 'rb').read(); WOMEN = {'ped2', 'ped4', 'ped6', 'ped9', 'ped12'}
Y2Z = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
for k in PEDS:
    f = f'{ROOT}/source/models/ped{k}/model.glb'; raw = open(f, 'rb').read(); n = struct.unpack('<I', raw[12:16])[0]; J = json.loads(raw[20:20 + n]); N = J['nodes']; par = {c: i for i, q in enumerate(N) for c in q.get('children', [])}
    cl = [c for c in MV['clips'] if c['state'] == 'walk' and c['sex'] == ('f' if f'ped{k}' in WOMEN else 'm')]; c = cl[k % len(cl)]; nb = len(MV['bones']); fr = int(c['n'] * ((k * .37) % 1)); Q = np.frombuffer(BIN, '<i2', c['n'] * nb * 4, c['quat']).reshape(c['n'], nb, 4)[fr] / 32767; pose = {b: Q[i] for i, b in enumerate(MV['bones'])}
    def loc(i, posed):
        q = N[i]; r = q.get('rotation', [0, 0, 0, 1]); nm = q.get('name', '').replace('mixamorig:', '').replace('mixamorig', '')
        if posed and nm in pose: r = pose[nm]
        return Matrix.LocRotScale(Vector(q.get('translation', [0, 0, 0])), Quaternion((r[3], r[0], r[1], r[2])).normalized(), Vector(q.get('scale', [1, 1, 1])))
    def glob(i, posed): m = loc(i, posed); return glob(par[i], posed) @ m if i in par else m
    D_ = {N[i].get('name', '').replace('mixamorig:', '').replace('mixamorig', ''): Y2Z @ glob(i, True) @ glob(i, False).inverted() @ Y2Z.inverted() for i in J['skins'][0]['joints']}
    obs = load(f); ob = next(o for o in obs if o.type == 'MESH' and o.name.startswith('ped')); me = ob.data.copy(); names = [g.name.replace('mixamorig:', '').replace('mixamorig', '') for g in ob.vertex_groups]; me.transform(ob.matrix_world)
    co = []
    for v in me.vertices:
        t = sum(g.weight for g in v.groups) or 1; p = Vector((0, 0, 0))
        for g in v.groups:
            if names[g.group] in D_: p += (D_[names[g.group]] @ v.co) * (g.weight / t)
        co.append(p if v.groups else v.co.copy())
    if me.shape_keys: tmp = bpy.data.objects.new('t', me); tmp.shape_key_clear()
    for v, p in zip(me.vertices, co): v.co = p
    me.update(); z = min(p.z for p in co); mx = sum(co, Vector()) / len(co); out(f'X_ped{k}', [me], Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation((-mx.x, -mx.y, -z)))
# traffic cars: one mesh per kind with wheels fitted; slot 0 body, 1 tyre, 2 rim
SZ = json.load(open(ROOT + '/source/traffic/sizes.json'))
for kind in ('hatch', 'sedan', 'taxi', 'van'):
    obs = {o.name: o for o in load(ROOT + '/source/traffic/cars.glb')}; sz = SZ['hatch' if kind == 'taxi' else kind]; body = bake(obs[kind]); mt = {q: bpy.data.materials.new(q) for q in ('body', 'tyre', 'rim')}; parts = []
    body.materials.clear(); body.materials.append(mt['body']); parts.append(body)
    for x in (-1, 1):
        for z in (sz['zf'], sz['zr']):
            for q in ('tyre', 'rim'): me = bake(obs[q]); me.transform(Matrix.Translation((x * (sz['W'] / 2 - .125), -z, .325))); me.materials.clear(); me.materials.append(mt[q]); parts.append(me)
    out('X_' + kind, parts, Matrix.Rotation(math.pi, 4, 'Z'))
# a plain white box lorry on the van's cab
obs = {o.name: o for o in load(ROOT + '/source/traffic/cars.glb')}; bpy.context.view_layer.update(); body = bake(obs['van']); bpy.ops.mesh.primitive_cube_add(size=1); cube = bpy.context.object.data.copy(); cube.transform(Matrix.Translation((0, 1.65, 1.75)) @ Matrix.Diagonal((2.15, 4.3, 2.3, 1))); mt = {q: bpy.data.materials.new(q) for q in ('body', 'tyre', 'rim', 'box')}
for me, q in ((body, 'body'), (cube, 'box')): me.materials.clear(); me.materials.append(mt[q])
parts = [body, cube]; sz = SZ['van']
for x in (-1, 1):
    for y in (-sz['zf'], 2.7):
        for q in ('tyre', 'rim'): me = bake(obs[q]); me.transform(Matrix.Translation((x * .84, y, .36)) @ Matrix.Scale(1.1, 4)); me.materials.clear(); me.materials.append(mt[q]); parts.append(me)
out('X_truck', parts, Matrix.Rotation(math.pi, 4, 'Z'))
json.dump(info, open(OUT + '/info.json', 'w'), indent=1); print('PROPS DONE')

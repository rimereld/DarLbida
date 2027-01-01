"""Seats four of the passers-by of kit/shared behind a steering wheel -> kit/cars/X_driver<j>.fbx, origin = hip point, looking along +y, hands on a wheel .44 m in front and .36 m above it      Blender -b -P blender/drivers.py [-- view folder]"""
import bpy, os, sys, math, numpy as np, bmesh
from mathutils import Vector, Matrix
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); R = ROOT + '/kit/shared'; V = lambda *a: np.array(a, float); unit = lambda v: v / np.linalg.norm(v)
# joints read off the walking models: shoulder, elbow, wrist, finger tips, hip, knee, ankle, toes for left (+x) and right (-x)
J = {1: dict(L=[(.19, -.06, 1.45), (.255, .03, 1.17), (.22, .20, .90), (.20, .29, .76), (.09, -.03, .95), (.10, -.10, .52), (.10, -.37, .18), (.10, -.33, .03)], R=[(-.19, -.08, 1.45), (-.235, -.115, 1.14), (-.25, -.14, .88), (-.23, -.14, .71), (-.09, -.03, .95), (-.06, .08, .50), (-.04, .13, .10), (-.04, .27, .03)]),
     2: dict(L=[(.165, -.08, 1.36), (.205, -.12, 1.10), (.225, -.135, .86), (.22, -.12, .70), (.08, -.02, .92), (.07, .13, .50), (.06, .25, .12), (.06, .40, .03)], R=[(-.165, -.05, 1.36), (-.205, -.02, 1.10), (-.22, .05, .86), (-.21, .09, .70), (-.08, -.03, .92), (-.08, -.08, .50), (-.08, -.30, .18), (-.07, -.27, .04)]),
     3: dict(L=[(.20, -.07, 1.49), (.27, -.03, 1.20), (.27, .04, .94), (.20, .11, .78), (.09, -.02, .97), (.09, -.04, .52), (.08, -.17, .11), (.08, -.05, .03)], R=[(-.20, -.11, 1.49), (-.245, -.10, 1.20), (-.25, -.06, .94), (-.24, -.04, .78), (-.09, -.02, .97), (-.10, .04, .52), (-.10, -.02, .10), (-.10, .12, .03)]),
     5: dict(L=[(.19, -.05, 1.46), (.27, -.04, 1.17), (.26, .03, .90), (.24, .07, .74), (.09, -.03, .96), (.09, -.14, .52), (.10, -.38, .18), (.11, -.37, .03)], R=[(-.19, -.10, 1.46), (-.225, -.13, 1.15), (-.21, -.11, .88), (-.20, -.11, .72), (-.09, -.02, .96), (-.09, .07, .50), (-.08, .05, .10), (-.08, .20, .03)])}
SPINE = lambda H: [(0, -.02, .53 * H), (0, -.035, .66 * H), (0, -.05, .835 * H), (0, -.02, .875 * H), (0, .01, 1.0 * H)]      # pelvis, waist, neck, head, crown
sig = math.radians(14); S = .955
def rot(a, b): a, b = unit(a), unit(b); return np.array(Vector(a).rotation_difference(Vector(b)).to_matrix())
OUT = []
for j, (k, jt) in enumerate(J.items()):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f'{R}/X_ped{k}.fbx'); o = [o for o in bpy.data.objects if o.type == 'MESH'][0]; me = o.data; o.parent = None; me.transform(o.matrix_world); o.matrix_world = Matrix(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0008); bm.to_mesh(me); bm.free(); P = np.array([v.co for v in me.vertices]); H = P[:, 2].max(); sp = [V(*p) for p in SPINE(H)]
    B = {'pelvis': (sp[0], sp[1], None), 'chest': (sp[1], sp[2], 'pelvis'), 'neck': (sp[2], sp[3], 'chest'), 'head': (sp[3], sp[4], 'neck')}
    for s, q in jt.items(): q = [V(*p) for p in q]; B.update({'arm' + s: (q[0], q[1], 'chest'), 'fore' + s: (q[1], q[2], 'arm' + s), 'hand' + s: (q[2], q[3], 'fore' + s), 'leg' + s: (q[4], q[5], 'pelvis'), 'shin' + s: (q[5], q[6], 'leg' + s), 'foot' + s: (q[6], q[7], 'shin' + s)})
    arm = bpy.data.armatures.new('a'); ao = bpy.data.objects.new('a', arm); bpy.context.scene.collection.objects.link(ao); bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT')
    for n, (a, b, p) in B.items(): e = arm.edit_bones.new(n); e.head, e.tail = a, b
    for n, (a, b, p) in B.items(): arm.edit_bones[n].parent = arm.edit_bones[p] if p else None
    bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); ao.select_set(True); bpy.context.view_layer.objects.active = ao; bpy.ops.object.parent_set(type='ARMATURE_AUTO'); N = list(B); W = np.zeros((len(P), len(N)))
    for v in me.vertices:
        for g in v.groups: W[v.index, N.index(o.vertex_groups[g.group].name)] = g.weight
    bare = W.sum(1) < .01; print('DRIVER', j, 'no weight', int(bare.sum()), 'of', len(P))
    seg = lambda a, b: np.linalg.norm(P - a - np.clip(((P - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)[:, None] * (b - a), axis=1); D = np.stack([seg(a, b) for a, b, _ in B.values()], 1); near = np.exp(-(D - D.min(1, keepdims=True)) / .02); near /= near.sum(1, keepdims=True); W[bare] = near[bare]
    W /= W.sum(1, keepdims=True); up = V(0, -math.sin(sig), math.cos(sig)); wheel = V(0, .44, .36) / S
    # the sitting pose: where every bone points
    hip = (B['legL'][0] + B['legR'][0]) / 2; T = {}
    def put(n, head, R_): T[n] = (R_, head)
    Rt = rot(sp[2] - sp[0], up); tail = lambda n, p: T[n][0] @ (p - B[n][0]) + T[n][1]; put('pelvis', Rt @ (sp[0] - hip), Rt); put('chest', tail('pelvis', sp[1]), Rt); put('neck', tail('chest', sp[2]), rot(sp[3] - sp[2], V(0, .25, 1)) ); put('head', tail('neck', sp[3]), np.array(Matrix.Rotation(math.radians(-3), 3, 'X') @ Matrix.Rotation(math.radians((8, -12, 5, 0)[j]), 3, 'Z')))
    for s, sg in (('L', 1), ('R', -1)):
        a, b, _ = B['leg' + s]; hp = V(a[0], *(a - hip)[1:]); R1 = rot(b - a, V(sg * .16, .96, .20)); put('leg' + s, hp, R1); kn = tail('leg' + s, b); c, d, _ = B['shin' + s]; R2 = rot(d - c, V(-sg * .05, .50, -.86)) @ np.eye(3); put('shin' + s, kn, R2); e, f, _ = B['foot' + s]; put('foot' + s, tail('shin' + s, e), rot(f - e, V(0, .88, .1)))
        a, b, _ = B['arm' + s]; sh = tail('chest', a); c, d, _ = B['fore' + s]; l1, l2 = np.linalg.norm(b - a), np.linalg.norm(d - c); t = wheel + V(sg * .165, -.055, .085); v = t - sh; L = min(np.linalg.norm(v), (l1 + l2) * .985); v = unit(v); m = (l1 * l1 - l2 * l2 + L * L) / 2 / L; h = math.sqrt(max(0, l1 * l1 - m * m)); pole = V(sg * .75, -.05, -.8); pole = unit(pole - v * (pole @ v)); el = sh + v * m + pole * h
        put('arm' + s, sh, rot(b - a, el - sh)); put('fore' + s, el, rot(d - c, sh + v * L - el)); e, f, _ = B['hand' + s]; put('hand' + s, sh + v * L, rot(f - e, V(-sg * .45, .55, .35)))
    Q = sum(W[:, [i]] * ((P - B[n][0]) @ T[n][0].T + T[n][1]) for i, n in enumerate(N)) * S; o.modifiers.clear(); o.parent = None; o.matrix_world = Matrix(); me.vertices.foreach_set('co', Q.astype('f').ravel()); me.shade_smooth(); me.update(); bpy.data.objects.remove(ao)
    if me.has_custom_normals: bpy.context.view_layer.objects.active = o; bpy.ops.mesh.customdata_custom_splitnormals_clear()
    for i, m in enumerate(me.materials): m.name = f'ped{k}_{i}'
    print('  size', Q.min(0).round(2), Q.max(0).round(2)); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; o.name = f'X_driver{j}'; bpy.ops.export_scene.fbx(filepath=f'{ROOT}/kit/cars/X_driver{j}.fbx', use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Y', axis_up='Z', mesh_smooth_type='FACE', bake_anim=False)
    if '--' in sys.argv:
        sc = bpy.context.scene
        for i, m in enumerate(me.materials): m.use_nodes = True; t = m.node_tree; q = t.nodes.new('ShaderNodeTexImage'); q.image = bpy.data.images.load(f'{R}/X_ped{k}_{i}_diff.png'); t.links.new(q.outputs[0], t.nodes['Principled BSDF'].inputs['Base Color'])
        bpy.ops.mesh.primitive_torus_add(location=tuple(wheel * S), rotation=(math.radians(90 - 26), 0, 0), major_radius=.18, minor_radius=.014)
        w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.9, .95, 1, 1); sc.world = w; c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 50; sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.cycles.use_denoising = True; sc.render.resolution_x = 560; sc.render.resolution_y = 560
        for i, e in enumerate(((-2.1, 1.3, .8), (0, 2.6, .9))): c.location = e; c.rotation_euler = (Vector((0, .15, .32)) - Vector(e)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'{sys.argv[-1]}/drv{j}_{i}.png'; bpy.ops.render.render(write_still=True)

"""Last check on finished clothes: any point of a top or trousers that lies on or under the skin is pushed just outside it, so no skin shows through.
blender -b --python blender/clothes_fit.py -- <who>      run after streetwear.py; rewrites people/SM_Top_<who>.fbx and SM_Legs_<who>.fbx"""
import sys, os, json, math
ARG = sys.argv[sys.argv.index('--') + 1:]; WHO = ARG[0]; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CFG = json.load(open(ROOT + '/scripts/men.json'))[WHO]
sys.argv = ['x', '--', '2', str(CFG['step']), WHO]; src = open(ROOT + '/blender/djellaba.py').read(); exec(compile(src[:src.index('# ---------------------------------------------------------------- pattern')], 'body', 'exec'))
from mathutils.bvhtree import BVHTree
BE = lbs(co, wt, pose(END)); T = BVHTree.FromPolygons(BE.tolist(), fc); sc.frame_set(1)
for part in ('Top', 'Legs'):
    f = D + f'SM_{part}_{WHO}.fbx'; bpy.ops.object.select_all(action='DESELECT'); bpy.ops.import_scene.fbx(filepath=f, axis_forward='-Y', axis_up='Z'); o = bpy.context.selected_objects[0]; o.name = f'SM_{part}_{WHO}'; M = o.matrix_world.copy(); I = M.inverted(); GAP = .013 if part == 'Top' else .006; push = {}
    # skin points close under or outside the cloth pull the cloth near them out; first the cloth points themselves
    for k in range(4):
        n_ = 0
        for v in o.data.vertices:
            p = M @ v.co; q, n, i, d = T.find_nearest(p, .035)
            if q is not None and (p - q).dot(n) < GAP: v.co = I @ (p + n * (GAP - (p - q).dot(n))); n_ += 1
        push[k] = n_
        if not n_: break
    C = BVHTree.FromPolygons([tuple(M @ v.co) for v in o.data.vertices], [list(p.vertices) for p in o.data.polygons]); poke = 0; lift = {}; kd = __import__('mathutils').kdtree.KDTree(len(o.data.vertices)); [kd.insert(M @ v.co, v.index) for v in o.data.vertices]; kd.balance()
    for b in BE:      # a skin point outside the cloth: there is cloth a little way in along the inward normal
        b = Vector(b); n = T.find_nearest(b)[1]; h = C.ray_cast(b + n * .003, -n, .03)
        if h[0] is not None and h[3] > .001:
            out = C.ray_cast(b + n * .003, n, .06)
            if out[0] is None:
                poke += 1
                for c, i, d in kd.find_range(h[0], .03):
                    k_ = (h[3] + .004) * max(0, 1 - d / .03) ** .5
                    if k_ > lift.get(i, (0,))[0]: lift[i] = (k_, n.copy())      # each point moves once, by its largest need (adding them up threw a flap of cloth half a metre out)
    for i, (k_, n) in lift.items(): v = o.data.vertices[i]; v.co = I @ ((M @ v.co) + n * k_)
    if part == 'Top' and CFG.get('scarf'):      # a thin yoke of the same cloth over the shoulders, under the scarf, so that no gap at the collar shows skin
        zt = max(BE[:, 2]); hd = BE[BE[:, 2] > zt - .20].mean(0); Vn = [T.find_nearest(Vector(b))[1] for b in BE]; keep = [f for f in fc if all(zt - .42 < BE[i][2] < zt - .24 for i in f)]; ids = sorted({int(i) for f in keep for i in f}); at = {i: k for k, i in enumerate(ids)}
        y = bpy.data.meshes.new('yoke'); y.from_pydata([I @ (Vector(BE[i]) + Vn[i] * .006) for i in ids], [], [[at[int(i)] for i in f] for f in keep]); uvl = y.uv_layers.new(name=o.data.uv_layers[0].name); [setattr(uvl.data[l.index], 'uv', (BE[ids[l.vertex_index]][0], BE[ids[l.vertex_index]][1])) for l in y.loops]
        tm = next(m for m in o.data.materials if m.name.split('.')[0] == 'top'); y.materials.append(tm); yo = bpy.data.objects.new('yoke', y); yo.matrix_world = M; sc.collection.objects.link(yo); [setattr(f, 'use_smooth', True) for f in y.polygons]; bpy.ops.object.select_all(action='DESELECT'); yo.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); print('YOKE', WHO, len(keep), 'faces', [m.name for m in o.data.materials])
    print('FIT', WHO, part, 'moved', push, 'skin points showing', poke); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.export_scene.fbx(filepath=f, use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Y', axis_up='Z', mesh_smooth_type='OFF', use_mesh_modifiers=False, bake_anim=False); bpy.data.objects.remove(o)

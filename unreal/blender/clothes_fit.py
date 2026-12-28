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
    C = BVHTree.FromPolygons([tuple(M @ v.co) for v in o.data.vertices], [list(p.vertices) for p in o.data.polygons]); poke = 0; kd = __import__('mathutils').kdtree.KDTree(len(o.data.vertices)); [kd.insert(M @ v.co, v.index) for v in o.data.vertices]; kd.balance()
    for b in BE:      # a skin point outside the cloth: there is cloth a little way in along the inward normal
        b = Vector(b); n = T.find_nearest(b)[1]; h = C.ray_cast(b + n * .003, -n, .03)
        if h[0] is not None and h[3] > .001:
            out = C.ray_cast(b + n * .003, n, .06)
            if out[0] is None:
                poke += 1
                for c, i, d in kd.find_range(h[0], .03): v = o.data.vertices[i]; v.co = I @ ((M @ v.co) + n * (h[3] + .004) * max(0, 1 - d / .03) ** .5)
    print('FIT', WHO, part, 'moved', push, 'skin points showing', poke); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.export_scene.fbx(filepath=f, use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Y', axis_up='Z', mesh_smooth_type='OFF', use_mesh_modifiers=False, bake_anim=False); bpy.data.objects.remove(o)

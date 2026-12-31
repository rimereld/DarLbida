"""Pulls stray cloth points back into the fabric (a corner of a draped tunic that shot out as a blade).   blender -b -P blender/cloth_unspike.py -- 8 9"""
import bpy, sys, os, numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'people')
for w in sys.argv[sys.argv.index('--') + 1:]:
    f = f'{R}/SM_Top_{w}.fbx'; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f, use_custom_normals=False); o = next(o for o in bpy.data.objects if o.type == 'MESH'); me = o.data; n = len(me.vertices); co = np.empty(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); e = np.empty(len(me.edges) * 2, 'i'); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2)
    q, inv = np.unique(np.round(co / np.ptp(co, 0).max(), 5), axis=0, return_inverse=True); inv = inv.ravel(); P = np.zeros((len(q), 3)); np.add.at(P, inv, co); P /= np.bincount(inv)[:, None]; E = np.unique(np.sort(inv[e], 1), axis=0); E = E[E[:, 0] != E[:, 1]]      # split points count as one
    ln = lambda: np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1); med = np.median(ln()); bad = np.zeros(len(P), bool); bad[E[ln() > 2.6 * med].ravel()] = True
    for _ in range(4): bad[E[bad[E].any(1)].ravel()] = True      # and a few rings around them
    deg = np.bincount(E.ravel(), minlength=len(P))[:, None]; print('W', w, 'points', len(P), 'moved', bad.sum(), 'longest before', round(ln().max() / med, 1))
    for _ in range(4000):
        S = np.zeros_like(P); np.add.at(S, E[:, 0], P[E[:, 1]]); np.add.at(S, E[:, 1], P[E[:, 0]]); P[bad] = (S / np.maximum(deg, 1))[bad]
    print('W', w, 'longest after', round(ln().max() / med, 1)); me.vertices.foreach_set('co', P[inv].ravel()); me.update(); me.shade_smooth(); os.path.exists(f + '.orig') or os.rename(f, f + '.orig')
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.export_scene.fbx(filepath=f, use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Y', axis_up='Z', mesh_smooth_type='FACE', bake_anim=False)

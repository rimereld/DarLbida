"""Last touches on the cars: smooth window glass and headlight covers instead of wavy ones, and number plates of their own -> kit/cars/X_<name>_fine.fbx
Blender -b -P blender/cars_fine.py      (after cars.py, cars_points.py and scripts/car_surfaces.py)"""
import bpy, os, json, numpy as np
from mathutils import Vector
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit/cars'); AT = json.load(open(R + '/decals.json'))
def quadfit(U, d, tol, it=6):      # smooth curved sheet through the points, leaving out those that stick out
    c0 = U.mean(0); s = np.ptp(U, axis=0) / 2 + 1e-6; f = lambda P: (lambda p: np.stack([np.ones(len(p)), p[:, 0], p[:, 1], p[:, 0] ** 2, p[:, 1] ** 2, p[:, 0] * p[:, 1]], 1))((P - c0) / s); w = np.ones(len(d), bool)
    for _ in range(it): c = np.linalg.lstsq(f(U[w]), d[w], rcond=None)[0]; e = np.abs(f(U) @ c - d); w = e < max(tol, 1.6 * np.median(e[w]))
    g = lambda P: (lambda p: np.stack([(c[1] + 2 * c[3] * p[:, 0] + c[5] * p[:, 1]) / s[0], (c[2] + 2 * c[4] * p[:, 1] + c[5] * p[:, 0]) / s[1]], 1))((P - c0) / s)
    return (lambda P: f(P) @ c), g, float(np.median(e))
for n in ('sedan', 'taxi_a', 'taxi_b', 'van', 'truck'):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f'{R}/X_{n}.fbx'); o = [o for o in bpy.data.objects if o.type == 'MESH'][0]; me = o.data; im = bpy.data.images.load(f'{R}/X_{n}_seg.png'); W, H = im.size; S = np.array(im.pixels[:], 'f').reshape(H, W, 4); MW = np.array(o.matrix_world)
    nv, nl, nf = len(me.vertices), len(me.loops), len(me.polygons); V = np.empty(nv * 3, 'f'); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3) @ MW[:3, :3].T + MW[:3, 3]; uv = np.empty(nl * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); LV = np.empty(nl, 'i'); me.loops.foreach_get('vertex_index', LV); LN = np.array([tuple(c.vector) for c in me.corner_normals]) @ np.linalg.inv(MW[:3, :3]); LN /= np.linalg.norm(LN, axis=1)[:, None]
    mi = np.empty(nf, 'i'); me.polygons.foreach_get('material_index', mi); st = np.empty(nf, 'i'); me.polygons.foreach_get('loop_start', st); tot = np.empty(nf, 'i'); me.polygons.foreach_get('loop_total', tot); body = [i for i, m in enumerate(me.materials) if m.name.startswith('body')][0]; fl = np.repeat(np.arange(nf), tot)
    px = np.clip((uv[:, 0] % 1 * W).astype(int), 0, W - 1), np.clip((uv[:, 1] % 1 * H).astype(int), 0, H - 1); G, B = S[px[1], px[0], 1], S[px[1], px[0], 2]; fm = lambda a: np.add.reduceat(a, st) / tot; gf, lf = (fm(G) > .55) & (mi == body), (fm(B) > .6) & (mi == body); FN = np.stack([fm(LN[:, i]) for i in range(3)], 1); FC = np.stack([fm(V[LV][:, i]) for i in range(3)], 1); NV, LN2 = V.copy(), LN.copy(); rep = []
    def smooth(faces, ax, tol, lim, name):
        if faces.sum() < 12: return
        L_ = np.flatnonzero(faces[fl]); vs = np.unique(LV[L_]); oth = [i for i in range(3) if i != ax]; F, g, e = quadfit(V[vs][:, oth], V[vs][:, ax], tol); q = F(V[vs][:, oth]);
        P = V[LV[L_]][:, oth]; gr = g(P); nn = np.zeros((len(L_), 3)); nn[:, ax] = 1; nn[:, oth] = -gr; nn /= np.linalg.norm(nn, axis=1)[:, None]; nn *= np.sign((nn * LN[L_]).sum(1).mean()); kl = np.clip(2 - np.abs(F(P) - V[LV[L_]][:, ax]) / lim, 0, 1)[:, None]; kl = np.maximum(kl, .0); nn = nn * kl + LN[L_] * (1 - kl); LN2[L_] = nn / np.linalg.norm(nn, axis=1)[:, None]; rep.append((name, int(faces.sum()), round(e * 1000, 1)))
    # bodywork: dents left by the scan are ironed out of the normals, real edges stay (neighbours count only when they face nearly the same way)
    key = np.unique(np.round(V / .0004).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); nk = key.max() + 1; bl = (mi == body)[fl]; kl_ = key[LV]; VN = np.zeros((nk, 3)); [np.add.at(VN[:, i], kl_[bl], LN[bl, i]) for i in range(3)]; VN /= np.linalg.norm(VN, axis=1)[:, None] + 1e-9; own = VN.copy(); nxt = np.arange(nl) + 1; last = st + tot - 1; nxt[last] = st; E_ = np.stack([kl_[bl], kl_[nxt[bl]]], 1); E_ = np.unique(np.sort(E_, 1), axis=0); E_ = np.r_[E_, E_[:, ::-1]]
    for it in range(36):
        dt = (VN[E_[:, 0]] * VN[E_[:, 1]]).sum(1); w = np.exp(-np.clip(1 - dt, 0, 2) / .018); A = VN * .35; [np.add.at(A[:, i], E_[:, 0], w * VN[E_[:, 1], i]) for i in range(3)]; VN = A / (np.linalg.norm(A, axis=1)[:, None] + 1e-9)
    near_ = ((LN * VN[kl_]).sum(1) > .80) & bl; LN2[near_] = VN[kl_][near_]
    side = np.abs(FN[:, 0]) > .62
    for s in (1, -1): smooth(gf & side & (FC[:, 0] * s > 0), 0, .006, .035, 'side')
    for s in (1, -1): smooth(gf & ~side & (FC[:, 1] * s > (0 if s > 0 else .42 * np.abs(V[:, 1]).max())) & (FN[:, 1] * s > .15), 1, .008, .05, 'front' if s > 0 else 'back')
    for s in (1, -1): smooth(lf & (FC[:, 0] * s > 0) & (FC[:, 1] > 0) & (FN[:, 1] > .35), 1, .006, .03, 'lamp')
    # plates: their own material, one picture cell each
    dec = [i for i, m in enumerate(me.materials) if m.name.startswith('M_CarDecal')][0]; x0, y0, x1, y1 = AT['cells']['plate_' + n]; a = np.array([x0, AT['size'][1] - y1]) / AT['size']; b = np.array([x1, AT['size'][1] - y0]) / AT['size']; t = (uv - a) / (b - a); pf = (mi == dec) & (fm(((t > -.01) & (t < 1.01)).all(1).astype('f')) > .99); pl = pf[fl]; uv[pl] = t[pl].clip(0, 1); me.materials.append(bpy.data.materials.new('M_CarPlate')); mi[pf] = len(me.materials) - 1
    me.uv_layers[0].data.foreach_set('uv', uv.ravel()); me.polygons.foreach_set('material_index', mi); inv = np.linalg.inv(MW); me.vertices.foreach_set('co', (NV @ inv[:3, :3].T + inv[:3, 3]).astype('f').ravel()); me.update(); me.normals_split_custom_set([tuple(x) for x in LN2 @ MW[:3, :3]]); me.update(); print('FINE', n, rep, 'plates', int(pf.sum()))
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.export_scene.fbx(filepath=f'{R}/X_{n}_fine.fbx', use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Y', axis_up='Z', mesh_smooth_type='FACE', bake_anim=False)

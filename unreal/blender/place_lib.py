# Mesh helpers shared by all places. Executed by casa_layout.py and mall.py, which provide ROOT, P and OUT.
import bpy, json, os, sys, math, random
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
def area(p): x, y = p[:, 0], p[:, 1]; return .5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))
class Buf:
    def __init__(s): s.v, s.f, s.uv, s.c = [], [], [], []
    def poly(s, co, uv, c=(1, 0, .5)): n = len(s.v); s.v += [tuple(x) for x in co]; s.f.append(tuple(range(n, n + len(co)))); s.uv += [tuple(x) for x in uv]; s.c += [(*c, 1)] * len(co)
    def flat(s, rings, z, c=(1, 0, .5)):
        al = np.concatenate(rings)
        for t in tessellate_polygon([[Vector((*q, 0)) for q in r] for r in rings]):
            q = al[list(t)]
            if area(q) < 0: q = q[::-1]
            s.poly([(*a, z) for a in q], q, c)
    def wall(s, p, z0, z1, c=(1, 0, .5), u0=0.):      # p counter-clockwise, faces outwards
        u = u0
        for a, b in zip(p, np.roll(p, -1, 0)):
            l = np.hypot(*(b - a)); s.poly([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], [(u, z0), (u + l, z0), (u + l, z1), (u, z1)], c); u += l
    def strip(s, l, w, z, c=(1, 0, .5), off=0.):
        l = np.asarray(l); t = np.gradient(l, axis=0); t /= np.maximum(np.hypot(t[:, 0], t[:, 1]), 1e-6)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1); a, b = l + n * (off - w / 2), l + n * (off + w / 2); u = np.r_[0, np.cumsum(np.hypot(*np.diff(l, axis=0).T))]
        for i in range(len(l) - 1): s.poly([(*a[i], z), (*a[i + 1], z), (*b[i + 1], z), (*b[i], z)], [(u[i], 0), (u[i + 1], 0), (u[i + 1], w), (u[i], w)], c)
def offset(p, d):      # inwards for a counter-clockwise ring
    e = np.roll(p, -1, 0) - p; e /= np.hypot(e[:, 0], e[:, 1])[:, None]; n = np.stack([-e[:, 1], e[:, 0]], 1); m = n + np.roll(n, 1, 0); k = np.maximum((m * n).sum(1), .35); return p + m * (d / k)[:, None]
def halves(b):      # white stripes apart from the dark things drawn on the road in the same buffer
    w, d = Buf(), Buf(); k = 0
    for f in b.f: n = len(f); c = b.c[f[0]]; q_ = np.array([b.v[i] for i in f]); thin = np.hypot(*(np.roll(q_, -1, 0) - q_)[:, :2].T).min() < .10; (w if c[0] > .15 and not thin else d).poly([b.v[i] for i in f], b.uv[k:k + n], tuple(c[:3])); k += n
    return w, d
def stripes(b):      # road paint: a border 4 cm wide round every stripe (colour R 0 at the edge, 1 inside) and B = one number for each stripe, so that edges crumble and no two stripes wear alike
    import bmesh; me = bpy.data.meshes.new('t'); me.from_pydata(b.v, [], b.f); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.001); rim = {v for e in bm.edges if len(e.link_faces) == 1 for v in e.verts}
    bmesh.ops.inset_region(bm, faces=bm.faces[:], thickness=.04, use_boundary=True, use_even_offset=True); rim = {v for e in bm.edges if len(e.link_faces) == 1 for v in e.verts}; seen, o = {}, Buf(); rr = random.Random(5)
    for f in bm.faces:
        if f in seen: continue
        k, st = rr.random(), [f]; seen[f] = k
        while st:
            for e in st.pop().edges:
                for q in e.link_faces:
                    if q not in seen: seen[q] = k; st.append(q)
    for f in bm.faces:
        q = [tuple(v.co) for v in f.verts]; o.poly(q, [(v[0], v[1]) for v in q], (1, 0, seen[f])); o.c[-len(q):] = [(0. if v in rim else 1., 0, seen[f], 1)[:len(o.c[-1])] for v in f.verts]
    bm.free(); return o
meshes, info = {}, {}
def emit(name, b, mat):
    if not b.f: return
    if mat == 'M_RoadPaint': b = stripes(b)
    me = bpy.data.meshes.new(name); me.from_pydata(b.v, [], b.f); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(b.uv, 'f').ravel()); a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', np.array(b.c, 'f').ravel()); me.color_attributes.active_color = a
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); meshes[name] = (o, mat)
bpy.ops.wm.read_factory_settings(use_empty=True)
class Side:      # a wall plane: s along the wall, z up, d outwards
    def __init__(s, a, b): a, b = np.asarray(a, float), np.asarray(b, float); s.a = a; s.l = float(np.hypot(*(b - a))); s.t = (b - a) / s.l; s.n = np.array([s.t[1], -s.t[0]])
    def p(s, x, z, d=0.): q = s.a + s.t * x + s.n * d; return (q[0], q[1], z)
    def quad(s, B, x0, x1, z0, z1, d=0., c=(1, 0, .5), k=1.): B.poly([s.p(x0, z0, d), s.p(x1, z0, d), s.p(x1, z1, d), s.p(x0, z1, d)], [(x0 * k, z0 * k), (x1 * k, z0 * k), (x1 * k, z1 * k), (x0 * k, z1 * k)], c)
    def box(s, B, x0, x1, z0, z1, d0, d1, c=(1, 0, .5)):
        s.quad(B, x0, x1, z0, z1, d1, c); P_ = s.p
        for q in ([P_(x0, z1, d1), P_(x1, z1, d1), P_(x1, z1, d0), P_(x0, z1, d0)], [P_(x0, z0, d0), P_(x1, z0, d0), P_(x1, z0, d1), P_(x0, z0, d1)], [P_(x0, z0, d0), P_(x0, z0, d1), P_(x0, z1, d1), P_(x0, z1, d0)], [P_(x1, z0, d1), P_(x1, z0, d0), P_(x1, z1, d0), P_(x1, z1, d1)]):
            e, f = np.subtract(q[1], q[0]), np.subtract(q[3], q[0]); a, b = float(np.linalg.norm(e)), float(np.linalg.norm(f)); B.poly(q, [(x0, z0), (x0 + a, z0), (x0 + a, z0 + b), (x0, z0 + b)], c)
    def hole(s, B, x0, x1, z0, z1, ox0, ox1, oz0, oz1, dep, c):      # wall cell with an opening and its reveals
        if ox0 > x0: s.quad(B, x0, ox0, z0, z1, 0, c)
        if ox1 < x1: s.quad(B, ox1, x1, z0, z1, 0, c)
        if oz0 > z0: s.quad(B, ox0, ox1, z0, oz0, 0, c)
        if oz1 < z1: s.quad(B, ox0, ox1, oz1, z1, 0, c)
        P_ = s.p; u = [(0, 0), (dep, 0), (dep, 1.5), (0, 1.5)]
        for q in ([P_(ox0, oz0), P_(ox0, oz0, -dep), P_(ox0, oz1, -dep), P_(ox0, oz1)], [P_(ox1, oz0, -dep), P_(ox1, oz0), P_(ox1, oz1), P_(ox1, oz1, -dep)], [P_(ox0, oz0), P_(ox1, oz0), P_(ox1, oz0, -dep), P_(ox0, oz0, -dep)], [P_(ox0, oz1, -dep), P_(ox1, oz1, -dep), P_(ox1, oz1), P_(ox0, oz1)]): B.poly(q, u, c)
def box(B, c, w, l, z0, z1, a=0., col=(1, 0, .5)):
    ca, sa = math.cos(a), math.sin(a); q = np.array([(-w / 2, -l / 2), (w / 2, -l / 2), (w / 2, l / 2), (-w / 2, l / 2)]) @ np.array([[ca, sa], [-sa, ca]]) + c; B.wall(q, z0, z1, col); B.flat([q], z1, col); return q
def tube(B, P_, rad, k=8, col=(1, 0, .5)):
    P_ = np.asarray(P_, float); rad = np.broadcast_to(rad, len(P_)); t = np.gradient(P_, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; up = np.array([0, 0, 1.]) if abs(t[0][2]) < .9 else np.array([1., 0, 0]); R_ = []; u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]
    for q, d, r_ in zip(P_, t, rad): x = np.cross(up, d); x = x if np.linalg.norm(x) > 1e-3 else np.cross([1., 0, 0] if abs(d[0]) < .9 else [0, 1., 0], d); x /= np.linalg.norm(x); y = np.cross(d, x); R_.append([q + r_ * (math.cos(h) * x + math.sin(h) * y) for h in np.linspace(0, 2 * math.pi, k + 1)])
    for i in range(len(P_) - 1):
        for j in range(k): B.poly([R_[i][j], R_[i][j + 1], R_[i + 1][j + 1], R_[i + 1][j]], [(j / k, u[i]), ((j + 1) / k, u[i]), ((j + 1) / k, u[i + 1]), (j / k, u[i + 1])], col)
def lathe(B, c, prof, k=32, col=(1, 0, .5), rib=0., nr=16):
    H = np.linspace(0, 2 * math.pi, k + 1); rr = lambda r_, h: r_ * (1 + rib * abs(math.sin(h * nr / 2)))
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        for a, b in zip(H, H[1:]): B.poly([(c[0] + rr(r0, a) * math.cos(a), c[1] + rr(r0, a) * math.sin(a), z0), (c[0] + rr(r0, b) * math.cos(b), c[1] + rr(r0, b) * math.sin(b), z0), (c[0] + rr(r1, b) * math.cos(b), c[1] + rr(r1, b) * math.sin(b), z1), (c[0] + rr(r1, a) * math.cos(a), c[1] + rr(r1, a) * math.sin(a), z1)], [(a, z0), (b, z0), (b, z1), (a, z1)], col)
def feather(name, seed, trunk, rt, nf, L, up, droop, leaf, lw, boots=True):
    B, Tk = Buf(), Buf(); r = np.random.default_rng(seed); zt = np.linspace(0, trunk, max(4, int(trunk / .16))); tube(Tk, np.stack([.04 * trunk * np.sin(zt / trunk * 1.4), 0 * zt, zt], 1), rt * (1 + (.10 * (np.arange(len(zt)) % 2) if boots else 0) + .35 * np.exp(-zt / .35)), 14); base = np.array([.04 * trunk * math.sin(1.4), 0, trunk])
    if boots: lathe(Tk, base[:2], [(rt, trunk - 1.1), (rt * 1.7, trunk - .35), (rt * 1.2, trunk + .25), (.02, trunk + .5)], 16)
    for i in range(nf):
        az = i * 2.39996 + r.uniform(-.2, .2); e0 = up - (up + .75) * (i / nf) ** .8 + r.uniform(-.08, .08); l = L * r.uniform(.85, 1.08) * (.75 if i < nf * .15 else 1); n = 46; p, th = base.copy(), e0; rib = []; tan = []
        for k in range(n): d = np.array([math.cos(az) * math.cos(th), math.sin(az) * math.cos(th), math.sin(th)]); rib.append(p.copy()); tan.append(d); p = p + d * l / n; th -= droop / n * (.4 + 1.5 * k / n)
        rib, tan = np.array(rib), np.array(tan); tube(B, rib[::3], np.linspace(.028, .006, len(rib[::3])) * (L / 4), 5, (1, 0, .9)); side = np.array([-math.sin(az), math.cos(az), 0]); tone = r.uniform(0, .6) + .35 * (i / nf)
        for k in range(5, n):
            t = k / n; ll = leaf * math.sin(math.pi * min(1, .18 + .85 * t)) ** .7 * r.uniform(.85, 1.1); nor = np.cross(side, tan[k])
            for sg in (1, -1):
                for j in (0, .5):
                    o = rib[k] + tan[k] * l / n * j; v = side * sg * .80 + tan[k] * .55 + nor * -.0 + np.array([0, 0, .32 - .55 * r.random()]); v /= np.linalg.norm(v); w_ = np.cross(v, np.array([0, 0, 1.])); w_ /= np.linalg.norm(w_); w_ = w_ * lw; m = o + v * ll * .55; tip = o + v * ll + np.array([0, 0, -.16 * ll]); cc = (1, 0, min(1, tone))
                    B.poly([o - w_ * .5, o + w_ * .5, m + w_, m - w_], [(0, 0), (1, 0), (1, 1), (0, 1)], cc); B.poly([m - w_, m + w_, tip], [(0, 0), (1, 0), (.5, 1)], cc)
    emit(name + '_Leaves', B, 'M_PalmLeaf'); emit(name + '_Trunk', Tk, 'M_PalmTrunk')
def export():
    for n, (o, m) in meshes.items():
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.fbx(filepath=f'{OUT}/{n}.fbx', use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Y', axis_up='Z', mesh_smooth_type='FACE', colors_type='LINEAR', bake_anim=False)

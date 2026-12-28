"""Lays out one real Casablanca place from the game's OpenStreetMap city: road, kerbs, pavements, parks, tram rails, lane lines and building volumes.
/Applications/Blender.app/Contents/MacOS/Blender -b -P blender/casa_layout.py -- nations_unies
Places are in scripts/places.json (game metres: x east, z south). Writes kit/places/<place>/*.fbx and layout.json. Scene origin = the place's centre, x east, y north.
Map data (c) OpenStreetMap contributors, ODbL. Buildings marked real have mapped footprints; the others are infill and their shape is a guess."""
import bpy, json, os, sys, math, random
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); PLACE = sys.argv[sys.argv.index('--') + 1]
P = json.load(open(ROOT + '/scripts/places.json'))[PLACE]; D = json.load(open(ROOT + '/../src/realcasa/casablanca.json')); OUT = f'{ROOT}/kit/places/{PLACE}'; os.makedirs(OUT, exist_ok=True)
CX, CZ = P['center']; R = P['radius']; KERB, SHOP, FLOOR = .16, 4.2, 3.2
def pts(a): a = np.array(a, float).reshape(-1, 2) / 10; return np.stack([a[:, 0] - CX, CZ - a[:, 1]], 1)
def area(p): x, y = p[:, 0], p[:, 1]; return .5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))
def clip(p, r=R):
    for ax, sg in ((0, 1), (0, -1), (1, 1), (1, -1)):
        q = []
        for a, b in zip(p, np.roll(p, -1, 0)):
            ia, ib = sg * a[ax] <= r, sg * b[ax] <= r
            if ia: q.append(a)
            if ia != ib: q.append(a + (b - a) * (sg * r - a[ax]) / (b[ax] - a[ax]))
        p = np.array(q)
        if len(p) < 3: return None
    return p
def clean(p):
    p = np.array([a for a, b in zip(p, np.roll(p, 1, 0)) if np.hypot(*(a - b)) > .03]); return p if len(p) > 2 and abs(area(p)) > .5 else None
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
meshes, info = {}, {}
def emit(name, b, mat):
    if not b.f: return
    me = bpy.data.meshes.new(name); me.from_pydata(b.v, [], b.f); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(b.uv, 'f').ravel()); a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', np.array(b.c, 'f').ravel()); me.color_attributes.active_color = a
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); meshes[name] = (o, mat)
bpy.ops.wm.read_factory_settings(use_empty=True)
rnd = random.Random(36)

b = Buf(); g = np.linspace(-R - 40, R + 40, 13)      # asphalt under everything
for i in range(12):
    for j in range(12): q = [(g[i], g[j]), (g[i + 1], g[j]), (g[i + 1], g[j + 1]), (g[i], g[j + 1])]; b.poly([(*a, 0) for a in q], q)
emit('Road', b, 'M_Asphalt')
top, kerb = Buf(), Buf()
def cut(rings):      # roads the map lacks, listed in places.json as ground points [metres right of the photo camera, metres ahead]
    if 'cut' not in P: return rings
    import subprocess, shutil; h, (ex, ez) = P['photo']['heading'], P['photo']['eye']; f = np.array([math.sin(h), math.cos(h)]); s = np.array([f[1], -f[0]]); e = np.array([ex - CX, CZ - ez]); C = [(e + f * d + s * r_).tolist() for r_, d in P['cut']]
    env = {k: v for k, v in os.environ.items() if not k.startswith('PYTHON')}; env['PYTHONPATH'] = ROOT + '/.pydeps'; return json.loads(subprocess.run([shutil.which('python3', path=env['PATH']), ROOT + '/scripts/cut_roads.py'], input=json.dumps(dict(rings=rings, cut=C)), capture_output=True, text=True, check=True, env=env).stdout)
ISL = [[r.tolist() for r in [clip(pts(i[0]))] + [clip(pts(h)) for h in i[1:]] if r is not None] for i in D['islands'] if clip(pts(i[0])) is not None]
pk = lambda a: a if isinstance(a[0], list) else [a]
PARK = [[r.tolist()] for q in D['parks'] for r in [clip(pts(pk(q)[0]))] if r is not None]
for isl in cut(ISL):
    ring = np.array(isl[0])
    if ring is None or (ring := clean(ring)) is None: continue
    ring = ring if area(ring) > 0 else ring[::-1]; holes = [clean(np.array(h)) for h in isl[1:]]; holes = [h for h in holes if h is not None]; holes = [h if area(h) < 0 else h[::-1] for h in holes]
    top.flat([offset(ring, .2)] + [offset(h, .2) for h in holes], KERB)
    for r in [ring] + holes:      # kerb stones about a metre long, painted red and white on the busy corners
        ri = offset(r, .2); kerb.wall(r, 0, KERB, (1, 0, .5)); u = 0
        for a, c, ai, ci in zip(r, np.roll(r, -1, 0), ri, np.roll(ri, -1, 0)): l = np.hypot(*(c - a)); kerb.poly([(*a, KERB), (*c, KERB), (*ci, KERB), (*ai, KERB)], [(u, 0), (u + l, 0), (u + l, .2), (u, .2)]); u += l
emit('Pavement', top, 'M_Paving'); emit('Kerb', kerb, 'M_Kerb')
b = Buf()
for q in cut(PARK):
    for r in q[:1]:
        r = clean(np.array(r))
        if r is not None: r = r if area(r) > 0 else r[::-1]; b.flat([r], KERB + .03); b.wall(r, 0, KERB + .03)
emit('Park', b, 'M_Earth')
trams = [pts(t) for t in D['tram']]; b = Buf()
def inside(l): return [s for s in np.split(l, np.where(np.abs(l).max(1) > R)[0]) if len(s) > 1 and np.abs(s[1:]).max() <= R]
def dense(l, st=2.): u = np.r_[0, np.cumsum(np.hypot(*np.diff(l, axis=0).T))]; t = np.linspace(0, u[-1], max(2, int(u[-1] / st))); return np.stack([np.interp(t, u, l[:, 0]), np.interp(t, u, l[:, 1])], 1)
bed = Buf()
for t in trams:
    for s in inside(dense(t)): b.strip(s, .07, KERB + .035, off=.7175); b.strip(s, .07, KERB + .035, off=-.7175); bed.strip(s, 2.6, KERB + .02)
emit('TramRails', b, 'M_Iron'); emit('TramBed', bed, 'M_Stone')
b = Buf()
for e in D['edges']:
    l = dense(pts(e[11]), 1.0); w = e[2]; n = len(l); a0, a1 = int(e[8] + 1), n - int(e[9] + 1)
    if a1 - a0 < 6 or np.abs(l).max(1).min() > R: continue
    l = l[a0:a1]; lanes = max(1, round(w / 3.4))
    for k in range(1, lanes):
        o = -w / 2 + w * k / lanes
        for i in range(0, len(l) - 3, 7):
            if np.abs(l[i]).max() < R: b.strip(l[i:i + 4], .12, .012, off=o)
emit('LaneLines', b, 'M_RoadPaint')
T = np.concatenate([dense(t, 3.) for t in trams]) if trams else np.zeros((1, 2)) + 1e6
exec(open(f'{ROOT}/blender/casa_facades.py').read())
HERO = f'{ROOT}/blender/place_{PLACE}.py'; SKIP, STYLE = (lambda i, q, p: False), {}
if os.path.exists(HERO): exec(open(HERO).read())      # this place's own landmarks, furniture and building overrides
keep, real = [], 0
for i, q in enumerate(D['buildings']):
    p = pts(q[3])
    if np.abs(p.mean(0)).max() > R: continue
    if not q[2] and P['drop_infill_near_tram'] and min(np.hypot(*(T - c).T).min() for c in dense(np.r_[p, p[:1]], 4.)) < P['drop_infill_near_tram']: continue
    p = clean(p)
    if p is None or SKIP(i, q, p): continue
    p = p if area(p) > 0 else p[::-1]; st = dict(floors=q[0], kind='medina' if q[0] <= 3 else 'deco'); st.update(STYLE.get(i, {})); building(p, i, **st); real += q[2]; keep.append(dict(id=i, real=bool(q[2]), **st))
facades_done()
tr = pts(D['trees']); tr = tr[np.abs(tr).max(1) < R]
for n, (o, m) in meshes.items():
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=f'{OUT}/{n}.fbx', use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Y', axis_up='Z', mesh_smooth_type='FACE', colors_type='LINEAR', bake_anim=False)
json.dump(dict(meshes={n: m for n, (o, m) in meshes.items()}, props=globals().get('PROPS', []), trees=np.round(tr, 2).tolist(), buildings=keep), open(OUT + '/layout.json', 'w'))
print('PLACE DONE', PLACE, 'buildings', len(keep), 'real', real, 'trees', len(tr), {n: len(o.data.polygons) for n, (o, m) in meshes.items()})

# R2 medina alley, kit v2. Laid out from measurements of the reference: camera at (0,0,1.3), looking
# along +Y, left wall at X=-1.0, right wall at X=2.6 (metres, Z up). Plaster loss, stone, planks and
# cobbles are real relief, meant for Nanite. Vertex colour: R plaster present, G blue paint, B dirt / tint.
# Run: Blender -b -P unreal/blender/r2_kit.py     -> unreal/kit/*.fbx + unreal/kit/layout.json
import bpy, os, json, math
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); KIT = os.path.join(ROOT, 'kit'); os.makedirs(KIT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
rng = np.random.default_rng(36)
layout = []; objs = {}

# ------------------------------------------------------------ noise
def _h(ix, iy, iz, seed):
    h = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + iz.astype(np.int64) * 2147483647 + seed * 1274126177) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    return ((h ^ (h >> 16)) & 0xffff) / 65535.0
def vnoise(p, seed=0):
    i = np.floor(p); f = p - i; f = f * f * (3 - 2 * f); i = i.astype(np.int64); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if c else 1 - f[:, 2])
                r = r + w * _h(i[:, 0] + a, i[:, 1] + b, i[:, 2] + c, seed)
    return r
def fbm(p, freq, octv=5, seed=0, gain=0.5):
    s = 0; a = 1; t = 0
    for k in range(octv): s = s + a * vnoise(p * freq * 2 ** k + 17.3 * k, seed + k); t += a; a *= gain
    return s / t
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def cracks(u, v, cell, seed, width):
    """Distance to warped Voronoi borders, 1 on the crack."""
    p = np.stack([u, v, np.zeros_like(u)], 1)
    u = u + (fbm(p, 5, 4, seed) - .5) * .35 * cell * 2; v = v + (fbm(p, 5, 4, seed + 9) - .5) * .35 * cell * 2
    U, V = u / cell, v / cell; iu, iv = np.floor(U), np.floor(V); f1 = np.full(len(u), 9.); f2 = f1.copy()
    for a in range(-1, 2):
        for b in range(-1, 2):
            cu, cv = iu + a, iv + b; z = np.zeros_like(cu)
            d = np.hypot(cu + _h(cu, cv, z, seed + 5) - U, cv + _h(cu, cv, z, seed + 6) - V)
            f2 = np.where(d < f1, f1, np.minimum(f2, d)); f1 = np.minimum(f1, d)
    return 1 - ss(0, width / cell, f2 - f1)
def load_h(name):
    im = bpy.data.images.load(os.path.join(ROOT, 'textures', name)); w, h = im.size
    a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[:, :, 0]
    st = max(1, w // 1024); a = a[::st, ::st]; return (a - a.min()) / (a.max() - a.min())
def samp(H, u, v): n, m = H.shape; return H[(np.floor((v % 1) * n)).astype(int) % n, (np.floor((u % 1) * m)).astype(int) % m]
H_BRICK = load_h('rough_plaster_brick_02_disp.jpg'); H_COB = load_h('cobblestone_05_disp.jpg')
def blur(a, k):
    for ax in (0, 1): a = sum(np.roll(a, i, ax) for i in range(-k, k + 1)) / (2 * k + 1)
    return a
H_BLUR = blur(blur(H_BRICK, 4), 4); H_BLUR = (H_BLUR - H_BLUR.min()) / (H_BLUR.max() - H_BLUR.min())
BRICK_T, COB_T = 2.0, 1.5

# ------------------------------------------------------------ mesh out
class Buf:
    def __init__(s): s.v = []; s.f = []; s.uv = []; s.c = []; s.n = 0
    def add(s, v, f, uv, c): s.v.append(v); s.f.append(f + s.n); s.uv.append(uv); s.c.append(c); s.n += len(v)   # uv per vertex
def emit(name, buf, mat, smooth=True, place=((0, 0, 0), 0, 1)):
    if buf is not None:
        V = np.concatenate(buf.v); F = np.concatenate(buf.f); UV = np.concatenate(buf.uv); C = np.concatenate(buf.c)
        me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel())
        me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel())
        me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, F.shape[1], dtype=np.int32))
        me.update(calc_edges=True); me.validate()
        l = me.uv_layers.new(name='UV'); l.data.foreach_set('uv', UV[F.ravel()].astype(np.float32).ravel())
        a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); cc = np.ones((F.size, 4), np.float32); cc[:, :3] = C[F.ravel()]; a.data.foreach_set('color', cc.ravel())
        me.polygons.foreach_set('use_smooth', np.full(len(F), smooth)); m = bpy.data.materials.get(mat) or bpy.data.materials.new(mat); me.materials.append(m)
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); objs[name] = (o, mat)
    if place: layout.append(dict(mesh=name, loc=[float(x) for x in place[0]], rz=float(place[1]), scale=float(place[2])))

def grid_faces(nu, nv, keep=None, flip=False):
    i = np.arange(nu * nv).reshape(nv, nu); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    if keep is not None: q = q[keep.ravel()]
    return q[:, ::-1] if flip else q
def box_into(buf, lo, hi, col=(1, 0, .5)):
    lo, hi = np.array(lo, float), np.array(hi, float)
    for ax in range(3):
        a, b = [k for k in range(3) if k != ax]
        for s in (0, 1):
            v = np.zeros((4, 3)); v[:, ax] = hi[ax] if s else lo[ax]; v[:, a] = [lo[a], hi[a], hi[a], lo[a]]; v[:, b] = [lo[b], lo[b], hi[b], hi[b]]
            f = np.array([[0, 1, 2, 3]]); flip = (s == 0) != (ax == 1)
            buf.add(v, f[:, ::-1] if flip else f, np.stack([v[:, a], v[:, b]], 1), np.tile(col, (4, 1)))

# ------------------------------------------------------------ walls
def wall(name, O, U, N, length, z0, z1, mat, res=.03, holes=(), peel=.0, blobs=(), dado=0, dado_wob=.06, crack=0, seed=0, thick=.4, bulge=.05, relief=None, keepf=None, dirt=.35, back=True, allblue=False, buf=None, pin=''):
    """Relief wall from O along unit U (xy), facing N. holes: (u0,u1,z0,z1,depth). blobs: extra plaster loss (u,z,ru,rz,strength)."""
    own = buf is None; buf = buf or Buf(); O = np.array(O, float); U3 = np.array([*U, 0.]); N3 = np.array([*N, 0.])
    us = np.linspace(0, length, max(2, int(length / res) + 1)); zs = np.linspace(z0, z1, max(2, int((z1 - z0) / res) + 1))
    for h in holes:  # snap grid lines onto openings
        for e in h[:2]: us[np.abs(us - e).argmin()] = e
        for e in h[2:4]: zs[np.abs(zs - e).argmin()] = e
    u, z = [a.ravel() for a in np.meshgrid(us, zs)]
    P0 = O + U3 * u[:, None]; P0[:, 2] = z; q = P0 + seed * 3.1
    d = (fbm(q, .7, 3, seed) - .5) * 2 * bulge + (fbm(q, 9, 4, seed + 3) - .5) * .010
    if relief is not None:
        dd, tint = relief(u, z); d = d * .35 + dd; R = np.ones_like(u); G = np.zeros_like(u); B = tint
    else:
        m = fbm(q * [1, 1, .8], 1.1, 6, seed + 20, .58) + .10 * np.exp(-((z - .1) / .5) ** 2) + peel
        for bu, bz, ru, rz, s in blobs: m = m + s * np.exp(-(((u - bu) / ru) ** 2 + ((z - bz) / rz) ** 2))
        R = 1 - ss(.655, .675, m); edge = np.exp(-((m - .655) / .02) ** 2) * (R > .5)
        br = samp(H_BLUR, u / BRICK_T, z / BRICK_T)
        d = d + R * .024 + (1 - R) * (br - .5) * .03 + edge * .006
        if crack:
            cr = cracks(u + seed, z, crack, seed, .016) * ss(.36, .46, fbm(q, 1.6, 3, seed + 40)); d = d - cr * .012 * R
        else: cr = 0
        G = ss(-.02, .02, dado + (fbm(q, 6, 4, seed + 31) - .5) * dado_wob - z) if dado else np.zeros_like(u)
        G = np.ones_like(u) if allblue else G
        G = G * (1 - ss(.66, .69, fbm(q, 4, 5, seed + 33)))   # paint chips
        streak = fbm(np.stack([u * 5, z * .35, u * 0 + seed], 1), 1, 4, seed + 50)
        B = np.clip(dirt * 1.0 * ss(.45, .75, streak) + .5 * np.exp(-z / .35) + 2.5 * cr + .45 * edge, 0, 1)
    if 'a' in pin: d = d * ss(0, .05, u)     # pinned ends meet the neighbouring face exactly at the corner
    if 'b' in pin: d = d * ss(0, .05, length - u)
    V = P0 + N3 * d[:, None]
    uc, zc = np.meshgrid((us[1:] + us[:-1]) / 2, (zs[1:] + zs[:-1]) / 2); keep = np.ones(uc.shape, bool)
    for h in holes: keep &= ~((uc > h[0]) & (uc < h[1]) & (zc > h[2]) & (zc < h[3]))
    if keepf is not None: keep &= keepf(uc, zc)
    flip = np.dot(np.cross(U3, [0, 0, 1]), N3) < 0
    buf.add(V, grid_faces(len(us), len(zs), keep, flip), np.stack([u, z], 1), np.stack([R, G, B], 1))
    for h in holes:  # reveals: soft plastered returns going into the wall
        D = h[4]
        for (a0, a1, dirn, fixed) in ((h[2], h[3], N3 * 0 + U3, h[0]), (h[2], h[3], -U3, h[1])):
            Ob = O + U3 * fixed - N3 * D
            wall(None, Ob, N3[:2], dirn[:2], D + .03, a0, a1, mat, res=max(res, .03), dado=dado, seed=seed + 7, bulge=.01, back=False, buf=buf, allblue=allblue)
        c = [O + U3 * h[0] - N3 * D, O + U3 * h[1] - N3 * D, O + U3 * h[1] + N3 * .03, O + U3 * h[0] + N3 * .03]
        for zz, fl in ((h[3], True), (h[2], False)):
            if zz <= z0 + .01: continue
            v = np.array(c); v[:, 2] = zz; buf.add(v, np.array([[0, 1, 2, 3]] if (fl == flip) else [[3, 2, 1, 0]]), np.array([[h[0], 0], [h[1], 0], [h[1], D], [h[0], D]]), np.tile([1, 0, .3], (4, 1)))
    if back:  # solid core so light and distance fields don't leak
        br_ = sorted({0, length, *[h[0] for h in holes], *[h[1] for h in holes]})
        for a, b in zip(br_[:-1], br_[1:]):
            mid = (a + b) / 2; spans = [(z0, z1)]
            for h in holes:
                if h[0] < mid < h[1]: spans = [s for sp in spans for s in ((sp[0], min(sp[1], h[2])), (max(sp[0], h[3]), sp[1])) if s[1] - s[0] > .02]
            for s in spans:
                p, r = O + U3 * a - N3 * (.07 + bulge), O + U3 * b - N3 * thick
                lo = np.minimum(p, r); hi = np.maximum(p, r); lo[2], hi[2] = s; box_into(buf, lo, hi, (1, 0, .3))
    if own: emit(name, buf, mat)
    return buf

# ------------------------------------------------------------ hewn stone blocks
def rock(size, res=.025, r=.02, amp=.012, seed=0):
    """Rounded, chipped block centred on 0: verts, quads, face-projected uvs (metres)."""
    size = np.array(size, float); VV, FF, UU = [], [], []; n = 0
    for ax in range(3):
        a, b = [k for k in range(3) if k != ax]
        ga = np.linspace(-size[a] / 2, size[a] / 2, max(2, min(60, int(size[a] / res) + 1))); gb = np.linspace(-size[b] / 2, size[b] / 2, max(2, min(60, int(size[b] / res) + 1)))
        A, B = [t.ravel() for t in np.meshgrid(ga, gb)]
        for s in (-1, 1):
            v = np.zeros((len(A), 3)); v[:, ax] = s * size[ax] / 2; v[:, a] = A; v[:, b] = B
            VV.append(v); FF.append(grid_faces(len(ga), len(gb), None, (s < 0) != (ax == 1)) + n); n += len(v); UU.append(np.stack([A, B] if ax != 2 else [A, B], 1))
    v = np.concatenate(VV); q = v + seed * 7.77
    rr = np.minimum(r * (.5 + 1.6 * fbm(q, 6, 3, seed)), size.min() * .45)[:, None]
    inner = np.clip(v, -size / 2 + rr, size / 2 - rr); dv = v - inner; L = np.linalg.norm(dv, axis=1, keepdims=True) + 1e-9; nrm = dv / L
    v = inner + nrm * rr + nrm * ((fbm(q, 5, 5, seed, .6) - .5) * 2 * amp)[:, None]
    return v, np.concatenate(FF), np.concatenate(UU) + [seed * .37 % 1, seed * .73 % 1]
_seed = [0]
def put_rock(buf, size, loc, rz=0, mapf=None, **kw):
    _seed[0] += 1; v, f, uv = rock(size, seed=_seed[0], **kw)
    if mapf: v = mapf(v); f = f[:, ::-1]   # polar mapping mirrors the block
    else:
        c, s = math.cos(rz), math.sin(rz); v = np.stack([v[:, 0] * c - v[:, 1] * s, v[:, 0] * s + v[:, 1] * c, v[:, 2]], 1) + np.array(loc)
    t = rng.uniform(.15, .85); buf.add(v, f, uv, np.tile([1, 0, t], (len(v), 1)))

def sphere(buf, c, r, squash=(1, 1, 1), n=8, col=(1, 0, .5)):
    th, ph = [a.ravel() for a in np.meshgrid(np.linspace(0, 2 * np.pi, 2 * n + 1), np.linspace(0, np.pi, n + 1))]
    v = np.stack([np.sin(ph) * np.cos(th), np.sin(ph) * np.sin(th), np.cos(ph)], 1) * r * np.array(squash) + c
    buf.add(v, grid_faces(2 * n + 1, n + 1, None, True), np.stack([th * .1, ph * .1], 1), np.tile(col, (len(v), 1)))
def tube(buf, pts, r, n=8, col=(1, 0, .5)):
    p = np.array(pts, float); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    ref = np.where(np.abs(t[:, 2:]) > .9, [[1., 0, 0]], [[0, 0, 1.]]); a = np.cross(t, ref); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(t, a)
    ang = np.linspace(0, 2 * np.pi, n + 1); r = np.broadcast_to(r, (len(p),))
    v = (p[:, None] + (a[:, None] * np.cos(ang)[None, :, None] + b[:, None] * np.sin(ang)[None, :, None]) * r[:, None, None]).reshape(-1, 3)
    L = np.repeat(np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]), n + 1)
    buf.add(v, grid_faces(n + 1, len(p), None, True), np.stack([np.tile(ang * .02, len(p)), L], 1), np.tile(col, (len(v), 1)))
def lathe(buf, prof, c, n=28, col=(1, 0, .5)):
    pr = np.array(prof, float); ang = np.linspace(0, 2 * np.pi, n + 1)
    v = np.stack([(pr[:, 0:1] * np.cos(ang)).ravel(), (pr[:, 0:1] * np.sin(ang)).ravel(), np.repeat(pr[:, 1], n + 1)], 1) + c
    buf.add(v, grid_faces(n + 1, len(pr)), np.stack([np.tile(ang * .15, len(pr)), np.repeat(pr[:, 1], n + 1)], 1), np.tile(col, (len(v), 1)))
def spiral(c, r0, r1, a0, turns, plane=(0, 2), n=30):
    a = np.linspace(a0, a0 + turns * 2 * np.pi, n); r = np.linspace(r0, r1, n); p = np.tile(np.array(c, float), (n, 1)); p[:, plane[0]] += r * np.cos(a); p[:, plane[1]] += r * np.sin(a); return p

# ============================================================ ground
def floor(name, y0, y1, res):
    xs = np.arange(-1.12, 2.72, res); ys = np.arange(y0, y1 + res / 2, res); x, y = [a.ravel() for a in np.meshgrid(xs, ys)]
    w = np.stack([x, y, 0 * x], 1); h = samp(H_COB, x / COB_T, y / COB_T)
    sand = .34 + .30 * (fbm(w, .8, 4, 5) - .35) + .28 * np.exp(-((x + .75) / .28) ** 2) + .22 * np.exp(-((x - 2.1) / .3) ** 2)
    fill = ss(-.10, .06, sand - h); hh = np.maximum(h, sand - .02 + .05 * fbm(w, 14, 3, 6))
    z = (hh - .75) * .034 + .02 * ((x - .8) / 1.8) ** 2 + (fbm(w, .6, 2, 8) - .5) * .03
    b = Buf(); b.add(np.stack([x, y, z], 1), grid_faces(len(xs), len(ys)), np.stack([x, y], 1), np.stack([1 - fill, 0 * x, np.clip(.25 + fbm(w, 1.3, 4, 9) * .6 - .2, 0, 1)], 1)); emit(name, b, 'M_Cobble')
floor('SM_Ground_Near', .5, 10, .0125); floor('SM_Ground_Far', 10, 34, .03)
b = Buf()
y = 1.5
while y < 33:   # left kerb
    l = rng.uniform(.45, .8); put_rock(b, (.24, l - .015, .2), (-.90, y + l / 2, .02 + rng.uniform(-.012, .012)), rng.uniform(-.02, .02), r=.03, res=.025 if y < 10 else .06); y += l
y = 6.7
while y < 21:   # right kerb
    l = rng.uniform(.45, .8); put_rock(b, (.30, l - .015, .22), (2.42 + (.04 if y > 10 else 0), y + l / 2, .02), rng.uniform(-.02, .02), r=.03, res=.025 if y < 10 else .06); y += l
emit('SM_Kerbs', b, 'M_Stone')
b = Buf(); put_rock(b, (.72, 1.25, .46), (2.08, 8.05, .2), .10, r=.05, amp=.02); emit('SM_StepBlock', b, 'M_Stone')

# ============================================================ right: horseshoe portal
CY, CZ, R_ = 4.95, 2.45, 1.05; FX, DX = 2.35, 2.80; PY0, PY1 = 3.15, 6.70; TOP = 4.55; IMP = 2.02; JW = math.sqrt(R_ ** 2 - (CZ - IMP) ** 2)
b = Buf()
def course(y0, y1, x0, x1, z0, z1, hmin=.3, hmax=.52, amp=.012, split=False):
    z = z0
    while z < z1 - .05:
        h = min(rng.uniform(hmin, hmax), z1 - z); h = z1 - z if z1 - z - h < .15 else h
        dx = rng.uniform(-.012, .012); put_rock(b, (x1 - x0, y1 - y0 - .008, h - .008), ((x0 + x1) / 2 + dx, (y0 + y1) / 2, z + h / 2), res=.02, r=.009, amp=amp * .8); z += h
course(PY0, PY0 + .43, 2.17, 2.62, 0, TOP); course(PY1 - .43, PY1, 2.19, 2.62, 0, TOP)                 # piers
course(PY0 + .43, CY - JW, FX, DX + .06, .16, IMP); course(CY + JW, PY1 - .43, FX, DX + .06, .16, IMP)  # jambs
for s in (-1, 1):   # imposts: two stacked mouldings
    for k, (e, h) in enumerate(((.05, .07), (.09, .08))):
        ya, yb = CY + s * (JW - e), CY + s * (PY1 - .43 - CY); put_rock(b, (DX - FX + .02 + e, abs(yb - ya), h), ((FX - e + DX) / 2, (ya + yb) / 2, IMP + .035 + k * .075), res=.015, r=.02, amp=.006)
A0 = math.asin((IMP + .12 - CZ) / R_); nV = 19; dA = (math.pi - 2 * A0) / nV
def polar(rm, am, xm): return lambda v: np.stack([v[:, 0] + xm, CY + np.cos(am + v[:, 1]) * (rm + v[:, 2]), CZ + np.sin(am + v[:, 1]) * (rm + v[:, 2])], 1)
def ring(r0, r1, x0, x1, n, gap=.006, **kw):
    da = (math.pi - 2 * A0) / n; rm = (r0 + r1) / 2
    for i in range(n):
        am = A0 + (i + .5) * da; f = polar(rm, am, (x0 + x1) / 2)
        put_rock(b, (x1 - x0, da * rm - gap, r1 - r0), None, mapf=lambda v, f=f, rm=rm: f(np.stack([v[:, 0], v[:, 1] / rm, v[:, 2]], 1)), **kw)
ring(R_, R_ + .33, FX - .02, DX + .06, nV, res=.02, r=.008, amp=.008)          # voussoirs, full depth so the intrados reads
# scalloped band: one carved relief in polar coordinates, round notches biting into its inner edge, plain hood outside
nL = 25; aa = np.linspace(A0, math.pi - A0, 1100); rr = np.linspace(.325, .62, 62); A, Q = [t.ravel() for t in np.meshgrid(aa, rr)]
st = (math.pi - 2 * A0) / nL; ph = ((A - A0) / st) % 1 - .5; arc = ph * st * (R_ + .42); lobe = .056 - np.hypot(arc, np.maximum(Q - .405, 0) * 1.0)
q = np.stack([A * 1.5, Q, 0 * A], 1); hgt = .012 + .050 * (1 - ss(-.004, .004, lobe)) * ss(.340, .348, Q) + .030 * ss(.515, .523, Q) * (1 - ss(.600, .612, Q)) - .05 * ss(.612, .62, Q)
jv = np.floor((A - A0) / st / 2.0); joint = np.abs(((A - A0) / st / 2.0) % 1 - .5) * st * 2 * R_; hgt = hgt - .010 * (1 - ss(.0, .006, (st * R_) - joint)) + (fbm(q, 9, 5, 5, .6) - .5) * .016
b.add(np.stack([FX + .045 - hgt, CY + np.cos(A) * (R_ + Q), CZ + np.sin(A) * (R_ + Q)], 1), grid_faces(len(aa), len(rr)), np.stack([A * 1.4, Q], 1), np.stack([1 + 0 * A, 0 * A, .3 + .45 * _h(jv, jv * 0, jv * 0, 2)], 1))
emit('SM_Portal_Stone', b, 'M_Stone')
def ashlar(ch=.40, bw=.62):
    def f(u, z):
        r = np.floor(z / ch); uu = u + (r % 2) * bw / 2 + _h(r, r * 0, r * 0, 3) * .2; c = np.floor(uu / bw); fz = (z / ch - r) * ch; fu = (uu / bw - c) * bw
        e = np.minimum(np.minimum(fz, ch - fz), np.minimum(fu, bw - fu)); q = np.stack([u, z, 0 * u], 1)
        return -.014 * (1 - ss(.002, .02, e)) + (_h(r, c, r * 0, 7) - .5) * .012 + (fbm(q, 6, 5, 2, .6) - .5) * .02, .15 + .7 * _h(r, c, r * 0, 11)
    return f
wall('SM_Portal_Spandrel', (FX + .06, PY0 + .3, 0), (0, 1), (-1, 0), PY1 - PY0 - .6, IMP, TOP + .1, 'M_Stone', res=.018, relief=ashlar(), bulge=.01, back=False,
     keepf=lambda u, z: np.hypot(u + PY0 + .3 - CY, z - CZ) > R_ + .2)
b = Buf()   # cornice: corbels and stepped slabs
for i in range(9): put_rock(b, (.2, .16, .2), (2.14, PY0 + .2 + i * (PY1 - PY0 - .4) / 8, TOP + .06), res=.025, r=.03, amp=.008)
for k, (dx, h) in enumerate(((0, .09), (.09, .11), (.2, .13))):
    yy = PY0 - .08 - dx * .4
    while yy < PY1 + .08 + dx * .4: put_rock(b, (.62 + dx, .58, h), (2.06 - dx / 2 + .25, yy + .29, TOP + .2 + k * .11), res=.03, r=.025, amp=.010); yy += .59
for k in range(4): put_rock(b, (.62, .64, .17), (2.36, 3.72 + k * .65, .075), res=.025, r=.03, amp=.012)     # threshold
for k in range(5): put_rock(b, (.34, .74, .12), (2.02, 3.3 + k * .75, .035), res=.025, r=.03, amp=.012)     # outer step
emit('SM_Portal_Cornice', b, 'M_Stone')
b = Buf(); box_into(b, (2.95, PY0, 0), (3.4, PY1, 7.5)); box_into(b, (2.62, PY0, TOP + .2), (3.0, PY1, 7.5)); emit('SM_Portal_Core', b, 'M_Stone')
wall('SM_Portal_Upper', (2.6, PY0, 0), (0, 1), (-1, 0), PY1 - PY0, TOP + .4, 7.5, 'M_Plaster_Lime', seed=61, res=.05)

# ------------------------------------------------------------ doors
def door(name, w, h, plank=.165, studs=(.19, .21), seed=0, rows=None):
    """Plank door in the YZ plane facing -X, hinge corner at origin."""
    b = Buf(); s = Buf(); n = round(w / plank); pw = w / n
    for i in range(n):
        ys = np.linspace(0, pw, 13); zs = np.linspace(0, h, int(h / .03)); yy, zz = [a.ravel() for a in np.meshgrid(ys, zs)]; e = np.minimum(yy, pw - yy)
        q = np.stack([yy + i * 3 + seed, zz * .12, 0 * yy], 1); d = .012 * ss(0, .010, e) + (fbm(q, 22, 4, i) - .5) * .006 + rng.uniform(-.003, .003)
        b.add(np.stack([-d, yy + i * pw, zz], 1), grid_faces(13, len(zs), None, True), np.stack([(yy / pw + i + seed) / 10.5, zz / 2.2 + i * .37], 1), np.tile([1, 0, rng.uniform(.2, .8)], (len(yy), 1)))
    box_into(b, (.002, 0, 0), (.08, w, h))
    for z in np.arange(.16, h - .06, studs[1]):
        for k in range(int(w / studs[0])):
            yy = (k + .5) * w / int(w / studs[0])
            for dd in (-.022, .022) if k % 3 == 1 else (0,): sphere(s, (-.014, yy + dd, z + rng.uniform(-.004, .004)), .021 if dd == 0 else .016, (.75, 1, 1), 6)
    emit(name, b, 'M_Cedar', place=None); emit(name + '_Studs', s, 'M_Iron', place=None)
def place(n, loc, rz=0, s=1): emit(n, None, None, place=(loc, rz, s))
door('SM_Door_Portal', 2.12, 3.65)
for n in ('SM_Door_Portal', 'SM_Door_Portal_Studs'): place(n, (DX, CY - 1.06, .16))
b = Buf()
sphere(b, (-.05, 0, .085), .05, (.8, 1, 1.05), 10); sphere(b, (-.02, 0, .085), .075, (.3, 1, 1), 10); a = np.linspace(0, 2 * np.pi, 41); tube(b, np.stack([0 * a - .055, np.sin(a) * .08, np.cos(a) * .09], 1), .012 + .004 * np.cos(a + np.pi), 10); emit('SM_Knocker', b, 'M_Iron', place=((DX - .02, 4.86, 1.70), 0, 1.15))
# left foreground door, set deep in its frame, facing +X
door('SM_Door_Left', 1.02, 2.75, plank=.2, studs=(.25, .30), seed=5)
for n in ('SM_Door_Left', 'SM_Door_Left_Studs'): place(n, (-1.08, 2.73, 0), 180)
place('SM_Knocker', (-1.05, 2.38, 1.62), 180, 1.1)
b = Buf()
for (y0, y1, z0, z1) in ((2.68, 2.80, 0, 2.95), (1.62, 1.74, 0, 2.95), (1.62, 2.80, 2.75, 2.95)): box_into(b, (-1.12, y0, z0), (-.985, y1, z1), (1, 0, .3))
emit('SM_DoorFrame_Left', b, 'M_Cedar', smooth=False)

# ============================================================ right side walls
wall('SM_Wall_R_Zellige', (2.42, 1.2, 0), (0, 1), (-1, 0), 2.0, 0, 7.0, 'M_Plaster_Lime', res=.012, seed=2, crack=.55, blobs=[(1.35, 2.55, .45, .33, .22), (.5, 3.1, .3, .3, .15)], peel=-.05, dirt=.2)
b = Buf(); v = np.array([[2.345, 3.17, .02], [2.345, 1.2, .02], [2.345, 1.2, 1.88], [2.345, 3.17, 1.88]]); b.add(v, np.array([[0, 1, 2, 3]]), np.array([[0, 0], [1, 0], [1, 1], [0, 1]]), np.tile([1, 0, .3], (4, 1)))
box_into(b, (2.35, 1.2, .02), (2.45, 3.17, 1.88)); emit('SM_Zellige_Panel', b, 'M_Zellige', smooth=False)
wall('SM_Wall_R_A', (2.55, 6.6, 0), (0, 1), (-1, 0), 7.4, 0, 8.6, 'M_Plaster_Lime', res=.02, seed=4, dado=1.72, peel=-.035, dirt=.4,
     holes=[(1.95, 3.55, .28, 3.15, .42), (4.75, 5.15, 2.3, 3.2, .3), (5.2, 6.2, 5.1, 6.7, .25), (.9, 1.8, 5.3, 6.6, .25)], blobs=[(1.6, 1.0, .35, .7, .16), (3.75, 1.2, .3, .6, .14), (1.2, 2.8, .4, .3, .1), (4.6, 1.75, .5, .3, .08)])
wall('SM_Wall_R_B', (2.58, 14.0, 0), (0, 1), (-1, 0), 6.6, 0, 8.0, 'M_Plaster_Lime', res=.035, seed=11, dado=1.75, holes=[(1.2, 2.5, .1, 2.7, .4), (2.0, 2.9, 4.8, 6.2, .25)], blobs=[(4, 2.2, .6, .6, .1)])
wall('SM_Wall_R_C_Front', (1.55, 20.6, 0), (1, 0), (0, -1), 1.3, 0, 3.4, 'M_Plaster_Lime', res=.05, seed=14, pin='a')
wall('SM_Wall_R_C_Low', (1.55, 20.6, 0), (0, 1), (-1, 0), 13, 0, 3.4, 'M_Plaster_Lime', res=.06, seed=15, holes=[(1, 2.1, 0, 2.5, .4), (4, 5, 0, 2.4, .4)])
wall('SM_Wall_R_C_UpFront', (.85, 20.2, 0), (1, 0), (0, -1), 2.1, 3.35, 11.5, 'M_Plaster_Lime', res=.05, pin='a', seed=16, blobs=[(.5, 5.5, .5, .8, .13)], holes=[(.25, .75, 6.2, 7.6, .2)])
wall('SM_Wall_R_C_Up', (.85, 20.2, 0), (0, 1), (-1, 0), 13, 3.35, 11.5, 'M_Plaster_Lime', res=.07, seed=17, pin='a')
b = Buf()
for i in range(8): box_into(b, (.88 + i * .22, 19.95, 3.12), (.98 + i * .22, 21.6, 3.30))
box_into(b, (.80, 19.9, 3.28), (2.6, 33, 3.38)); emit('SM_Joists_R', b, 'M_WoodDark', smooth=False)

# ============================================================ left side walls
wall('SM_Wall_L_Pier', (-1.0, 2.80, 0), (0, 1), (1, 0), .78, 0, 4.6, 'M_Plaster_Lime', res=.006, seed=21, crack=.42, dirt=.5, blobs=[(.70, 1.3, .16, .6, .30), (.72, 2.7, .15, .5, .30), (.1, .25, .3, .3, .2), (.3, 2.2, .1, .2, .2)], peel=-.04, bulge=.03, pin='a')
wall('SM_Wall_L_PierSide', (-1.27, 2.80, 0), (1, 0), (0, -1), .27, 0, 6.5, 'M_Plaster_Lime', res=.02, seed=22, back=False, bulge=.01, pin='b')
wall('SM_Wall_L_Door', (-1.0, .3, 0), (0, 1), (1, 0), 2.52, 2.92, 6.5, 'M_Plaster_Lime', res=.03, seed=23, bulge=.02)
wall('SM_Wall_L_DoorNear', (-1.0, .3, 0), (0, 1), (1, 0), 1.36, 0, 2.95, 'M_Plaster_Lime', res=.03, seed=24, bulge=.02)
b = Buf(); box_into(b, (-1.7, .3, 0), (-1.33, 3.6, 6.5)); emit('SM_Wall_L_DoorCore', b, 'M_Plaster_Lime', smooth=False)
wall('SM_Pilaster_L', (-.95, 3.55, 0), (0, 1), (1, 0), .5, 0, 6.5, 'M_Plaster_Lime', res=.012, seed=25, allblue=True, bulge=.025, peel=-.04, thick=.3, pin='ab')
wall('SM_Pilaster_L_S', (-1.05, 3.55, 0), (1, 0), (0, -1), .10, 0, 6.5, 'M_Plaster_Lime', res=.02, seed=26, allblue=True, bulge=.01, back=False, peel=-.08, pin='b')
wall('SM_Wall_L_Ochre', (-1.0, 4.03, 0), (0, 1), (1, 0), 3.3, 0, 7.0, 'M_Plaster_Ochre', res=.014, seed=30, holes=[(2.25, 2.5, 2.45, 3.4, .25)], blobs=[(.55, .35, .8, .45, .30), (.30, 2.6, .24, .45, .34), (1.5, 3.1, .24, .6, .32), (2.95, 1.7, .30, .8, .30), (2.3, 2.15, .30, .3, .28), (1.1, 1.5, .16, .4, .26), (2.7, 3.9, .3, .4, .3)], dirt=.55, peel=-.02)
wall('SM_Wall_L_White', (-1.03, 7.3, 0), (0, 1), (1, 0), 6.9, 0, 5.9, 'M_Plaster_Lime', res=.022, seed=34, dado=1.72, holes=[(2.6, 3.6, .1, 2.6, .35)], dirt=.45)
wall('SM_Wall_L_White2', (-1.03, 14.2, 0), (0, 1), (1, 0), 2.1, 0, 4.5, 'M_Plaster_Lime', res=.035, seed=35, dado=1.72)
b = Buf(); box_into(b, (-2.2, 4.1, 5.5), (-1.12, 8.55, 8.3)); emit('SM_Roof_L', b, 'M_Plaster_Lime', smooth=False)
wall('SM_Wall_L_Far', (-1.0, 16.3, 0), (0, 1), (1, 0), 17, 0, 5.6, 'M_Plaster_Ochre', res=.06, seed=38, holes=[(2, 3, 0, 2.4, .3), (7, 8, 0, 2.4, .3)])
# jettied ochre upper storey on timber brackets
JX, JY = -.18, 10.6
wall('SM_Jetty_Front', (-1.1, JY, 0), (1, 0), (0, -1), 1.1 + JX, 3.25, 8.2, 'M_Plaster_Ochre', res=.018, seed=41, blobs=[(.55, 3.75, .45, .35, .32), (.3, 5.9, .4, .5, .3)], thick=.3, bulge=.02, pin='b')
wall('SM_Jetty_Side', (JX, JY, 0), (0, 1), (1, 0), 3.6, 3.25, 8.2, 'M_Plaster_Ochre', res=.035, seed=42, blobs=[(.3, 3.6, .5, .4, .2)], thick=.3, bulge=.02, pin='a')
b = Buf(); box_into(b, (-1.1, JY - .06, 3.05), (JX + .06, JY + 3.6, 3.25))
for i in range(4): box_into(b, (-1.1, JY + .02 + i * .95, 2.88), (JX + .10, JY + .16 + i * .95, 3.06))
for i in range(4):
    y0 = JY + .03 + i * .95
    v0 = Buf(); box_into(v0, (-.06, 0, -.65), (.06, .12, .65)); v = np.concatenate(v0.v); c, s = math.cos(.72), math.sin(.72); v = np.stack([v[:, 0] * c + v[:, 2] * s - .62, v[:, 1] + y0, -v[:, 0] * s + v[:, 2] * c + 2.42], 1)
    b.add(v, np.concatenate([f for f in v0.f]), np.concatenate(v0.uv), np.concatenate(v0.c))
emit('SM_Jetty_Timber', b, 'M_WoodDark', smooth=False)
def tin(name, L, W, place_):
    b = Buf(); xs = np.linspace(0, W, 5); ys = np.linspace(0, L, int(L / .012)); x, y = [a.ravel() for a in np.meshgrid(xs, ys)]; z = -.3 * x + .012 * np.sin(y / .076 * 2 * np.pi)
    V = np.stack([x, y, z], 1); F = grid_faces(5, len(ys)); C = np.tile([1, 0, .5], (len(x), 1)); b.add(V, F, np.stack([x, y], 1), C); b.add(V - [0, 0, .004], F[:, ::-1], np.stack([x, y], 1), C); emit(name, b, 'M_Tin', place=place_)
tin('SM_TinRoof', 2.4, .75, ((JX - .12, JY + .2, 6.35), 0, 1))

# ============================================================ far end
def arch_keep(c, r, zs): return lambda u, z: ~((np.abs(u - c) < r) & (z < zs) | (np.hypot(u - c, z - zs) < r))
wall('SM_Arch_Cross', (-1.05, 25.5, 0), (1, 0), (0, -1), 2.7, 0, 4.3, 'M_Plaster_Ochre', res=.04, seed=51, back=False, keepf=arch_keep(1.35, 1.15, 2.55))
wall('SM_Arch_CrossBack', (-1.05, 25.95, 0), (1, 0), (0, 1), 2.7, 0, 4.3, 'M_Plaster_Ochre', res=.06, seed=52, back=False, keepf=arch_keep(1.35, 1.15, 2.55))
b = Buf(); a = np.concatenate([[[1.15, 0]], [[1.15 * math.cos(t), 2.55 + 1.15 * math.sin(t)] for t in np.linspace(0, math.pi, 25)], [[-1.15, 0]]]); n = len(a)
v = np.concatenate([np.stack([.3 + a[:, 0], np.full(n, yy), a[:, 1]], 1) for yy in (25.5, 25.95)]); b.add(v, grid_faces(n, 2), np.stack([np.tile(np.arange(n) * .2, 2), np.repeat([0, .45], n)], 1), np.tile([1, 0, .3], (2 * n, 1)))
box_into(b, (-1.05, 25.5, 4.28), (1.65, 25.95, 4.4)); emit('SM_Arch_Soffit', b, 'M_Plaster_Ochre')
wall('SM_Wall_End', (-1.5, 33, 0), (1, 0), (0, -1), 4, 0, 7.6, 'M_Plaster_Lime', res=.06, seed=55, holes=[(1.5, 2.9, 0, 2.5, .35), (.8, 1.4, 4.4, 5.6, .2)], dado=1.2)
wall('SM_Wall_EndHouse', (-3, 36, 0), (1, 0), (0, -1), 7, 5, 9.2, 'M_Plaster_Ochre', res=.1, seed=56)
b = Buf(); box_into(b, (0, 33.33, 0), (1.45, 33.4, 2.5)); box_into(b, (1.0, 20.42, 6.1), (1.7, 20.46, 7.7)); box_into(b, (-.8, 33.2, 4.3), (0, 33.3, 5.7)); emit('SM_DarkDoor_End', b, 'M_WoodDark', smooth=False)

# ------------------------------------------------------------ painted joinery, shutters, boxes
b = Buf()
def frame(y0, y1, z0, z1, x, t=.07, d=.08, bars=True):
    for lo, hi in (((x, y0, z0), (x + d, y0 + t, z1)), ((x, y1 - t, z0), (x + d, y1, z1)), ((x, y0, z1 - t), (x + d, y1, z1))): box_into(b, lo, hi, (1, 1, rng.uniform(.2, .6)))
    n = max(2, round((y1 - y0 - 2 * t) / .16)); w = (y1 - y0 - 2 * t) / n
    for i in range(n): box_into(b, (x + .035, y0 + t + i * w + .004, z0), (x + .06, y0 + t + (i + 1) * w - .004, z1 - t), (1, 1, rng.uniform(.2, .7)))
frame(8.55, 10.15, .28, 3.15, 2.86); frame(11.8, 12.8, 5.1, 6.7, 2.72); frame(7.5, 8.4, 5.3, 6.6, 2.72); frame(16.0, 16.9, 4.8, 6.2, 2.75)
for y0, y1, z1 in ((9.9, 10.9, 2.6), (18.3, 19.3, 2.4), (23.3, 24.3, 2.4)): frame(y0, y1, .1, z1, -1.33)
for s, y0 in ((0, 9.75), (0, 11.0)): box_into(b, (-1.0, y0 - .04, 0), (-.90, y0 + .10, 2.8), (1, 1, .4))
def shutter(x, y, z, w, h, ax):   # louvred leaf; ax 0: spans X, 1: spans Y
    n = int(h / .055)
    def bx(a0, a1, t0, t1, z0, z1): box_into(b, (x + a0, y + t0, z0), (x + a1, y + t1, z1), (1, 1, .5)) if ax == 0 else box_into(b, (x + t0, y + a0, z0), (x + t1, y + a1, z1), (1, 1, .5))
    bx(0, .05, 0, .035, z, z + h); bx(w - .05, w, 0, .035, z, z + h); bx(0, w, 0, .035, z, z + .06); bx(0, w, 0, .035, z + h - .06, z + h)
    for i in range(n): bx(.04, w - .04, .008, .024, z + .06 + i * (h - .12) / n, z + .06 + (i + .62) * (h - .12) / n)
shutter(.55, 20.1, 6.2, .5, 1.4, 0); shutter(1.62, 20.1, 6.2, .5, 1.4, 0); shutter(2.44, 15.5, 4.8, .45, 1.4, 1); shutter(2.44, 17.0, 4.8, .45, 1.4, 1); shutter(-.7, 32.85, 4.4, .6, 1.2, 0)
emit('SM_Joinery_Blue', b, 'M_BlueWood', smooth=False)
b = Buf()
for (x0, x1, y0, y1, z0, z1) in ((2.44, 2.56, 10.55, 10.95, 1.75, 2.45), (2.45, 2.56, 10.75, 11.15, .75, 1.22), (-1.02, -.92, 4.10, 4.36, .62, 1.12), (-1.02, -.93, 4.05, 4.22, 1.65, 2.35), (-1.05, -.94, 7.75, 8.05, .7, 1.05), (-1.05, -.93, 8.2, 8.5, 1.8, 2.45), (2.40, 2.56, 7.75, 8.0, 3.85, 4.15)):
    put_rock(b, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), res=.05, r=.006, amp=.001)
    fx = x0 if x0 > 0 else x1; box_into(b, (fx - .006, y0 + .03, z0 + .03), (fx + .006, y1 - .03, z1 - .03), (1, 0, .7))
emit('SM_MeterBoxes', b, 'M_MetalPaint')

# stone surround of the farther doorway (right)
b = Buf()
for ya, yb in ((14.85, 15.22), (16.48, 16.85)): course(ya, yb, 2.40, 2.75, 0, 3.0)
put_rock(b, (.4, 2.1, .3), (2.55, 15.85, 3.12), res=.04)
for k in range(3): put_rock(b, (.46 + k * .1, 2.2 + k * .1, .1), (2.5 - k * .05, 15.85, 3.32 + k * .1), res=.05)
emit('SM_Doorway_Stone', b, 'M_Stone'); b = Buf(); box_into(b, (2.92, 15.1, 0), (2.98, 16.6, 2.8)); emit('SM_Doorway_Leaf', b, 'M_WoodDark', smooth=False)

# ------------------------------------------------------------ tiled awnings
def awning(name, L, W, drop, tmat='M_Terracotta'):
    """Hangs from a wall at x=0 and projects to -X; origin at wall, top edge."""
    b = Buf(); t = Buf(); sl = -drop / W
    v0 = lambda lo, hi: None
    def slab(x0, x1, y0, y1, zoff, th):
        vb = Buf(); box_into(vb, (x0, y0, -th), (x1, y1, 0), (1, 0, .4)); v = np.concatenate(vb.v); v[:, 2] += zoff + (-v[:, 0]) * sl; b.add(v, np.concatenate([f for f in vb.f]), np.concatenate(vb.uv), np.concatenate(vb.c))
    n = int(L / .17)
    for i in range(n): slab(-W, 0, i * L / n + .004, (i + 1) * L / n - .004, 0, .022)
    for i in range(int(L / .55) + 1): yy = min(i * .55, L - .07); slab(-W + .03, 0, yy, yy + .07, -.022, .08)
    slab(-W, -W + .06, 0, L, -.02, .10)
    m = int(L / .125); rows = int(W / .24) + 1
    for r in range(rows):
        for j in range(m + 1):
            x0 = -W - .05 + r * .24; l = .30; a = np.linspace(0, np.pi, 9); xx = np.array([x0, x0 + l]); A, X = np.meshgrid(a, xx); A = A.ravel(); X = X.ravel() + rng.uniform(-.012, .012); rr = np.where(X < x0 + l / 2, .068, .055)
            up = (j % 2 == 0); jz = rng.uniform(0, .008)
            v = np.stack([X, (j + .5) * L / (m + 1) + np.cos(A) * rr, (np.sin(A) * rr if up else -np.sin(A) * rr + .055) + .012 + jz + r * .010 - X * sl + np.where(X < x0 + l / 2, .012, 0)], 1)
            f = grid_faces(9, 2, None, up); c = np.tile([1, 0, rng.uniform(.1, .9)], (len(v), 1)); t.add(v, f, np.stack([A * .06 + j * .13, X + j], 1), c); t.add(v - [0, 0, .008], f[:, ::-1], np.stack([A * .06, X], 1), c)
    emit(name, b, 'M_WoodDark', smooth=False, place=None); emit(name + '_Tiles', t, tmat, place=None)
awning('SM_Awning', 2.3, .85, .42); awning('SM_AwningSmall', 1.3, .4, .22); awning('SM_AwningBlue', 1.5, .45, .3)
for n in ('SM_Awning', 'SM_Awning_Tiles'): place(n, (2.55, 8.35, 4.25))
for n in ('SM_AwningBlue', 'SM_AwningBlue_Tiles'): place(n, (-1.0, 11.15, 3.02), 180)
for n in ('SM_AwningSmall', 'SM_AwningSmall_Tiles'): place(n, (2.55, 11.7, 7.0)); place(n, (2.55, 15.8, 6.5)); place(n, (2.55, 7.3, 7.0))

# ------------------------------------------------------------ iron: scroll brackets, lanterns, balconies, cables
b = Buf(); L_ = 1.0   # bracket projecting to +X from the wall at origin
tube(b, [(0, 0, 0), (L_, 0, 0)], .012); tube(b, [(0.01, 0, -.42), (0.01, 0, .10)], .014)
tube(b, [(.02, 0, -.40)] + [(.02 + .62 * t, 0, -.40 + .37 * t ** .55) for t in np.linspace(.05, 1, 16)], .010)
for c, r0, a0, tr in (((.17, 0, -.12), .10, 0, 1.6), ((.42, 0, -.085), .075, 1, 1.5), ((.72, 0, -.06), .05, 2, 1.4), ((.97, 0, .07), .07, -1.57, 1.3), ((.12, 0, .07), .06, -1.57, 1.3)): tube(b, spiral(c, r0, .012, a0, tr), .007, 6)
emit('SM_Bracket', b, 'M_Iron', place=None)
b = Buf(); g = Buf()   # lantern, hangs from origin
def frust(buf, w0, z0, w1, z1, col=(1, 0, .5)):
    for k in range(4):
        a = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; p, q = a[k], a[(k + 1) % 4]
        buf.add(np.array([[p[0] * w0, p[1] * w0, z0], [q[0] * w0, q[1] * w0, z0], [q[0] * w1, q[1] * w1, z1], [p[0] * w1, p[1] * w1, z1]]), np.array([[0, 1, 2, 3]]), np.array([[0, 0], [w0 * 2, 0], [w0 * 2, .3], [0, .3]]), np.tile(col, (4, 1)))
tube(b, [(0, 0, 0), (0, 0, -.14)], .006); tube(b, spiral((0, 0, -.03), .028, .028, 0, 1), .005, 6); sphere(b, (0, 0, -.15), .022); frust(b, .035, -.19, .035, -.16); frust(b, .175, -.31, .045, -.19); frust(b, .175, -.335, .175, -.31); frust(b, .01, -.335, .175, -.335)
W0, W1, Z0, Z1 = .10, .15, -.68, -.335
for sx in (-1, 1):
    for sy in (-1, 1): tube(b, [(sx * W0, sy * W0, Z0), (sx * W1, sy * W1, Z1)], .009, 6)
frust(g, W0 * .97, Z0, W1 * .97, Z1); frust(b, .11, Z0 - .03, .11, Z0); frust(b, .11, Z0, .02, Z0 + .002); frust(b, .02, Z0 - .10, .11, Z0 - .03); sphere(b, (0, 0, Z0 - .12), .022)
tube(b, [(0, 0, Z0), (0, 0, Z0 + .09)], .014)
emit('SM_Lantern', b, 'M_Iron', smooth=False, place=None); emit('SM_Lantern_Glass', g, 'M_Glass', smooth=False, place=None)
b = Buf(); sphere(b, (0, 0, Z0 + .14), .035, (1, 1, 1.5), 8); emit('SM_Bulb', b, 'M_Bulb', place=None)
def lantern(x, y, z, side, s=1.0, br=True):   # side 1: bracket grows to +X
    if br: place('SM_Bracket', (x, y, z), 0 if side > 0 else 180, s)
    for n in ('SM_Lantern', 'SM_Lantern_Glass', 'SM_Bulb'): place(n, (x + side * .93 * s, y, z), 12, s)
lantern(-1.0, 10.35, 5.05, 1, 1.0); lantern(1.6, 20.0, 4.75, -1, 1.0); lantern(-.95, 23.8, 4.1, 1, .9)
place('SM_Bracket', (2.52, 8.2, 3.62), 180, .7); place('SM_Bracket', (2.52, 11.2, 4.25), 180, .8)
b = Buf(); W, D, HH = 1.25, .48, .85   # balcony cage, wall at x=0, projects to -X
for zz in (.02, .45, HH): tube(b, [(0, 0, zz), (-D, 0, zz), (-D, W, zz), (0, W, zz)], .009, 6)
for yy in np.arange(0, W + .01, .105): tube(b, [(-D, yy, 0), (-D - .05 * 0, yy, HH)], .006, 6)
for xx in np.arange(0, D, .11): tube(b, [(-xx, 0, 0), (-xx, 0, HH)], .006, 6); tube(b, [(-xx, W, 0), (-xx, W, HH)], .006, 6); tube(b, [(-xx, 0, .02), (-xx, W, .02)], .007, 6)
for yy in np.arange(.2, W, .28): tube(b, spiral((-D, yy, .65), .085, .01, 0, 1.4, (1, 2)), .005, 6)
emit('SM_Balcony', b, 'M_Iron', place=None)
place('SM_Balcony', (2.55, 11.7, 5.05)); place('SM_Balcony', (2.55, 15.85, 4.75), 0, .95); place('SM_Balcony', (2.55, 7.35, 5.25), 0, .9)
b = Buf()
def sag(p, q, s, r=.009, n=26, j=.0):
    p, q = np.array(p, float), np.array(q, float); t = np.linspace(0, 1, n)[:, None]; c = p + (q - p) * t; c[:, 2] -= (4 * s * t * (1 - t))[:, 0]; c += (vnoise(np.concatenate([t * 9, t * 0 + rng.uniform(0, 99), t * 0], 1)) - .5)[:, None] * j; tube(b, c, r, 6, (1, 0, .3))
for k in range(4): sag((-.95, 7.2 + k * .05, 4.45 + k * .05), (2.5, 8.25 + k * .04, 4.72 - k * .05), .30 + k * .09, .010)
sag((-.95, 6.2, 4.35), (2.5, 9.5, 5.9), .25); sag((-.97, 10.3, 3.62), (2.5, 9.8, 3.9), .35, .012); sag((-.2, 11.5, 3.6), (2.5, 13.8, 3.4), .5); sag((-.18, 12.5, 3.3), (2.5, 14.5, 3.1), .5); sag((-.95, 14.6, 3.9), (1.6, 20.5, 3.6), .4); sag((-.95, 18, 4.4), (.9, 20.4, 4.6), .3); sag((-.95, 21, 3.7), (1.6, 23, 3.7), .3); sag((-.18, 12, 6), (2.5, 13, 5.2), .4)
for k in range(6):   # bundle that runs down the left wall, and one along the right
    o = k * .028; sag((-.94, 4.2, 5.1 + o), (-.95, 7.2, 4.5 + o), .04, .010, j=.045); sag((-.95, 7.2, 4.5 + o), (-.97, 10.45, 3.55 + o * .6), .08, .010, j=.045)
    if k < 4: sag((2.49, 8.0, 4.7 + o), (2.5, 11, 4.0 + o), .05, .010, j=.06); sag((2.5, 11, 4.0 + o), (2.5, 20, 3.0 + o), .15, .010, j=.06); sag((2.49, 7.85, 4.7 + o), (2.49, 7.85, 4.1), 0, .008, j=.02)
for k in range(2): sag((-.95, 7.6 + k * .08, 4.4), (-.96, 7.7 + k * .12, 2.9), 0, .010, j=.08); sag((2.5, 7.8 + k * .05, 3.85), (2.49, 7.75 + k * .07, 3.35), 0, .009, j=.05)
emit('SM_Cables', b, 'M_Cable')
b = Buf()
for y in np.arange(4.4, 10.4, .55): t = (y - 4.2) / 6.2; put_rock(b, (.07, .03, .2), (-.955, y, 5.05 - 1.5 * t + .05), res=.05, r=.006, amp=.001)
emit('SM_CableClips', b, 'M_Iron')

# ------------------------------------------------------------ plants
def pot(name, r, h):
    b = Buf(); lathe(b, [(0, 0), (r * .68, 0), (r * .72, .01), (r * .92, h * .78), (r * 1.04, h * .79), (r * 1.06, h * .98), (r * 1.0, h), (r * .93, h * .98), (r * .88, h * .86), (0, h * .84)], (0, 0, 0)); emit(name, b, 'M_Terracotta', place=None)
pot('SM_Pot', .16, .26)
def blades(name, n, L, w, droop, seed, mat='M_Leaf', up=1.0, kids=0):
    r = np.random.default_rng(seed); b = Buf()
    def blade(o, az, el, l, w):
        t = np.linspace(0, 1, 9); a = el - droop * t ** 1.4; ds = l / 8; x = np.concatenate([[0], np.cumsum(np.cos(a[:-1]) * ds)]); z = np.concatenate([[0], np.cumsum(np.sin(a[:-1]) * ds)])
        d = np.array([math.cos(az), math.sin(az), 0]); s = np.array([-d[1], d[0], 0]); ww = w * np.sin(np.pi * (.12 + .86 * t)) ** .8
        c = np.array(o) + d * x[:, None]; c[:, 2] += z; tw = r.uniform(-.4, .4); s2 = s * math.cos(tw) + np.array([0, 0, math.sin(tw)])
        v = np.concatenate([c - s2 * ww[:, None] + [0, 0, .004], c - [0, 0, .003], c + s2 * ww[:, None] + [0, 0, .004]]); b.add(v, grid_faces(9, 3, None, True), np.stack([np.tile(t, 3), np.repeat([0, .5, 1], 9)], 1), np.tile([1, r.uniform(0, 1), r.uniform(.1, .9)], (27, 1))); return c[-1]
    for i in range(n): blade((r.uniform(-.05, .05), r.uniform(-.05, .05), .22), r.uniform(0, 6.283), r.uniform(.5, 1.45) * up, L * r.uniform(.6, 1.1), w * r.uniform(.7, 1.2))
    for i in range(kids):   # runners with plantlets
        az = r.uniform(0, 6.283); l = r.uniform(.3, .6); p = [(math.cos(az) * (.05 + .22 * math.sin(min(t, .5) * math.pi)), math.sin(az) * (.05 + .22 * math.sin(min(t, .5) * math.pi)), .26 + .08 * math.sin(t * 3) - l * t ** 2) for t in np.linspace(0, 1, 12)]; tube(b, p, .002, 5)
        for k in range(9): blade(p[-1], r.uniform(0, 6.283), r.uniform(-.2, 1), .11, .006)
    emit(name, b, mat, place=None)
blades('SM_Plant_Spider', 95, .42, .0085, 2.3, 1, kids=7); blades('SM_Plant_Bushy', 260, .30, .016, 1.7, 2); blades('SM_Plant_Trailing', 200, .55, .013, 3.4, 3, up=.7); blades('SM_Flowers', 60, .16, .02, 1.2, 4, 'M_Flower'); blades('SM_Weed', 40, .20, .004, 1.3, 6, 'M_DryGrass')
def plant(kind, x, y, z, s=1, rz=0): place('SM_Pot', (x, y, z), rz, s); place(kind, (x, y, z), rz, s)
plant('SM_Plant_Spider', 2.08, 11.2, 3.38, 1.15); plant('SM_Plant_Bushy', 2.27, 12.0, 5.08, 1.25); plant('SM_Plant_Spider', 2.27, 12.55, 5.08, 1.2, 90); plant('SM_Plant_Bushy', 2.27, 16.1, 4.78, 1.1); plant('SM_Plant_Trailing', 2.27, 16.6, 4.78, 1.1, 40); plant('SM_Plant_Trailing', 2.25, 7.7, 5.28, 1, 10)
plant('SM_Plant_Trailing', 1.9, 19.8, 5.6, 1.3); place('SM_Flowers', (1.9, 19.8, 5.75), 0, 1.6); plant('SM_Plant_Bushy', -.62, 10.1, 2.62, 1.0); place('SM_Plant_Trailing', (-.62, 10.1, 2.62), 50, .9)
for i in range(16):
    y = rng.uniform(3, 12); x = rng.choice([-.76, 2.2]) if y > 6.8 else -.76; z = -.215; place('SM_Weed', (x + rng.uniform(-.03, .03), y, z + rng.uniform(-.03, 0)), rng.uniform(0, 360), rng.uniform(.8, 1.25))
b = Buf()
for y, x in ((11.2, 2.08), (10.1, -.62)):
    zt = 4.25 if x > 0 else 3.05; zb = 3.66 if x > 0 else 2.86
    for a in (0, 2.1, 4.2): tube(b, [(x, y, zt), (x + math.cos(a) * .17, y + math.sin(a) * .17, zb)], .003, 5)
emit('SM_PotWires', b, 'M_Iron')
b = Buf()   # fallen leaves and grit
for i in range(170):
    e = rng.random() < .7; x = (rng.choice([-.72, 2.0]) + rng.normal(0, .12)) if e else rng.uniform(-.6, 2.0); y = rng.uniform(3.2, 12); s = rng.uniform(.018, .042); a = rng.uniform(0, 6.283); t = np.linspace(-1, 1, 5); w = np.sqrt(np.clip(1 - t * t, .02, 1)) * .45
    p = np.concatenate([np.stack([t, w * k, .25 * t * t + .35 * abs(k) * w], 1) for k in (-1, 0, 1)]) * s; c, sn = math.cos(a), math.sin(a); p = np.stack([p[:, 0] * c - p[:, 1] * sn + x, p[:, 0] * sn + p[:, 1] * c + y, p[:, 2] + .012 + .012 * ((x - .8) / 1.8) ** 2], 1)
    b.add(p, grid_faces(5, 3), np.stack([np.tile(t, 3), np.repeat([0, .5, 1], 5)], 1), np.tile([1, 0, rng.uniform(0, 1)], (15, 1)))
emit('SM_FallenLeaves', b, 'M_DryLeaf')

# ------------------------------------------------------------ people: the game's own djellaba passer-by, frozen mid-stride
def person(frame_t, name):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, '..', 'src', 'models', 'ped3', 'model.glb')); new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == 'ARMATURE'); act = next((a for a in bpy.data.actions if 'walk' in a.name.lower()), None); print('ACTIONS', [a.name for a in bpy.data.actions])
    for t in (arm.animation_data.nla_tracks if arm.animation_data else []): t.mute = True
    arm.animation_data.action = act
    if getattr(act, 'slots', None): arm.animation_data.action_slot = act.slots[0]
    f0, f1 = act.frame_range; f = f0 + (f1 - f0) * frame_t; bpy.context.scene.frame_set(int(f), subframe=f % 1); dg = bpy.context.evaluated_depsgraph_get()
    m = max((o for o in new if o.type == 'MESH'), key=lambda o: len(o.data.polygons)); me = bpy.data.meshes.new_from_object(m.evaluated_get(dg)); me.transform(m.matrix_world)
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); k = 1.74 / (co[:, 2].max() - co[:, 2].min()); co *= k; co -= [(co[:, 0].max() + co[:, 0].min()) / 2, (co[:, 1].max() + co[:, 1].min()) / 2, co[:, 2].min()]; me.vertices.foreach_set('co', co.ravel()); me.update()
    img = [n.image for n in me.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE' and n.image]; print('PERSON', name, [i.name for i in img], co.min(0), co.max(0))
    if not os.path.exists(os.path.join(ROOT, 'textures', 'ped3_diff.png')):
        bsdf = next(n for n in me.materials[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); im = bsdf.inputs['Base Color'].links[0].from_node; im = im.image if im.type == 'TEX_IMAGE' else img[0]; im.filepath_raw = os.path.join(ROOT, 'textures', 'ped3_diff.png'); im.file_format = 'PNG'; im.save()
    me.materials.clear(); me.materials.append(bpy.data.materials.get('M_Person') or bpy.data.materials.new('M_Person')); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); objs[name] = (o, 'M_Person')
    for x in new: bpy.data.objects.remove(x)
person(.12, 'SM_Man_StrideA'); person(.62, 'SM_Man_StrideB')

# ============================================================ export
tot = 0
for name, (o, mat) in objs.items():
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; tot += len(o.data.polygons)
    bpy.ops.export_scene.fbx(filepath=os.path.join(KIT, name + '.fbx'), use_selection=True, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Y', axis_up='Z', mesh_smooth_type='OFF', use_mesh_modifiers=False, colors_type='LINEAR', bake_anim=False)
json.dump(dict(meshes={n: m for n, (o, m) in objs.items()}, layout=layout), open(os.path.join(KIT, 'layout.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'blender', 'r2_kit.blend'), compress=True)
print('KIT DONE', len(objs), 'meshes', tot, 'faces', len(layout), 'placements')

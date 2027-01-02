"""Hassan II Mosque on its esplanade over the sea.
/Applications/Blender.app/Contents/MacOS/Blender -b -P blender/mosque.py
Real: outlines of hall, minaret, galleries, pavilions and annex, tier heights, coast, roads and houses (OpenStreetMap, maps/hassan2.json); proportions of the faces measured on free photos (references/mosque). Simplified: the carved ornament. The minaret stands at 45 degrees to the hall, as it does in reality.
Local frame: x = along the hall (east), y = towards the sea, z up, 0 = foot of the minaret's axis on the esplanade. Written to kit/places/hassan2."""
import json, os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); PLACE = 'hassan2'; P = json.load(open(ROOT + '/scripts/places.json'))[PLACE]; OUT = f'{ROOT}/kit/places/{PLACE}'; os.makedirs(OUT, exist_ok=True)
exec(open(f'{ROOT}/blender/place_lib.py').read()); exec(open(f'{ROOT}/blender/place_kit.py').read()); TOP = 300.
g = np.random.default_rng(4); MAPS = json.load(open(ROOT + '/maps/hassan2.json'))['ways']; way = {w['id']: np.array([loc(p) for p in w['pts']]) for w in MAPS}
def ccw(p): p = np.asarray(p, float); p = p[:-1] if np.hypot(*(p[0] - p[-1])) < .01 else p; return p if area(p) > 0 else p[::-1]
def part(f, a, b): s = open(f'{ROOT}/blender/{f}').read(); i = s.index(a); return s[i:s.index(b, i)]
PEEL, W = Buf(), Buf(); exec(part('market.py', '# ------------------------------------------------ drawing on a wall plane', 'CB = [('))
# ------------------------------------------------ sets of buffers, one for each material
MATS = dict(St=('M_MosTravertine', 0), Cv=('M_MosCarved', 0), Te=('M_MosTeal', 0), Ro=('M_MosRosette', 0), Ze=('M_MosZellige', 0), Da=('M_MosDado', 0), Sc=('M_MosScreen', 0), Br=('M_MosBronze', 0), Ce=('M_MosCeiling', 0), Rf=('M_MosRoof', 0), Ma=('M_MosColumn', .8), Wh=('M_MosWhite', .8), Dk=('M_DarkInside', 0), Wd=('M_Cedar', 0), Go=('M_MosGold', .9))
class Set:
    def __init__(s): s.b = {}
    def __getattr__(s, k): return s.b.setdefault(k, Buf()) if k in MATS else object.__getattribute__(s, k)
MODS, NEAR = {}, ('Arc', 'Pier', 'Cross', 'PavFace', 'Portal', 'Blind')      # parts one can walk up to: their edges are rounded and a little crooked
def mod(name, s):      # a building part that is used many times
    for k, b in s.b.items():
        if b.f: emit(f'P_{name}_{k}', b, MATS[k][0], MATS[k][1], world=True); MODS.setdefault(name, []).append(f'P_{name}_{k}'); k == 'St' and name in NEAR and worn(meshes[f'P_{name}_{k}'][0].data, .018, 2, 16.)
def place(name, x, y, z=0., rz=0., s=1.): [put(n, x, y, z, rz, s) for n in MODS[name]]
T_ = lambda: (1, 0, float(g.uniform(.3, .9))); ST_ = (1, 0, .6)
# ------------------------------------------------ flat shapes, cut reliefs, arches on a wall plane
def cutp(q, gx, gz):      # cut in small cells: clean triangles however many holes there are
    x0, y0, x1, y1 = q.bounds
    for i in range(int((x1 - x0) / gx) + 1):
        for j in range(int((y1 - y0) / gz) + 1):
            for p in rings(q.intersection(sbox(x0 + i * gx, y0 + j * gz, x0 + (i + 1) * gx, y0 + (j + 1) * gz))):
                if p.geom_type == 'Polygon' and p.area > 1e-4: yield p
def rim(S, B, q, d0, d1, c=ST_):      # the sides of a flat shape between two depths
    for p in rings(q):
        if p.geom_type != 'Polygon': continue
        p = shapely.geometry.polygon.orient(p)
        for h in (p.exterior, *p.interiors):
            r = list(h.coords); u = 0
            for a, b in zip(r, r[1:]): l = math.hypot(b[0] - a[0], b[1] - a[1]); B.poly([S.p(*a, d0), S.p(*b, d0), S.p(*b, d1), S.p(*a, d1)], [(u, 0), (u + l, 0), (u + l, d1 - d0), (u, d1 - d0)], c) if l > 1e-4 else 0; u += l
def relief(S, B, q, d0, d1, c=ST_, cut=(6., 6.)): [pane(S, B, p, d1, c) for p in cutp(q, *cut)]; rim(S, B, q, d0, d1, c)
def wallp(S, B, q, holes, d=0., dep=1., fill=None, c=ST_, cut=(8., 8.)):      # a wall with openings; fill = buffer that closes them at the back
    H = unary_union(holes) if holes else None; [pane(S, B, p, d, c) for p in cutp(q.difference(H) if H else q, *cut)]
    for h in rings(H) if H else ():
        h = shapely.geometry.polygon.orient(h); r = list(h.exterior.coords)[::-1]
        for a, b in zip(r, r[1:]): l = math.hypot(b[0] - a[0], b[1] - a[1]); B.poly([S.p(*a, d - dep), S.p(*b, d - dep), S.p(*b, d), S.p(*a, d)], [(0, 0), (l, 0), (l, dep), (0, dep)], c)
        if fill is not None: [pane(S, fill, p, d - dep, c) for p in cutp(h, 8., 8.)]
def key(x, z, w, h):      # keyhole window: x middle, z sill
    r = w * .60; return Polygon([(x - w / 2, z), (x + w / 2, z), (x + w / 2, z + h - r), (x - w / 2, z + h - r)]).union(Point(x, z + h - r).buffer(r, 10))
def arch(x, R_, zc, j=None, foot=24, z0=0., pt=.10, n=34): return Polygon([(a, b + z0) for a, b in horseshoe(x, j or R_ * .96, R_, zc - z0, foot, pt * R_, n)]).buffer(0)
def ringq(x, z, r0, r1, a0, a1, n=8): A_ = np.radians(np.linspace(a0, a1, n)); return Polygon([(x + r1 * math.cos(a), z + r1 * math.sin(a)) for a in A_] + [(x + r0 * math.cos(a), z + r0 * math.sin(a)) for a in A_[::-1]])
def lobes(pts, r, n):      # round lobes along a line
    l = LineString(pts); return unary_union([Point(*l.interpolate(t, True).coords[0]).buffer(r, 6) for t in np.linspace(0, 1, n)])
def sebka(S, s, x0, x1, z0, z1, d, lw=1.8, lh=2.25, dep=.30, rib=.15, teal=lambda i, j: (j // 3 + abs(i)) % 3 == 0, x_=None):      # the net of carved lozenges: ribs stand free in front of glazed tile or carved stone
    x_ = (x0 + x1) / 2 if x_ is None else x_; L_ = []; nx, nz = int((x1 - x0) / lw) + 3, int((z1 - z0) / lh) + 2
    for i in range(-nx, nx + 1):
        for sg in (1, -1):
            pt = []
            for j in range(nz * 12): t = j / 12; f = t % 1; pt.append((x_ + lw * 2 * (i * .5 + sg * (.25 * abs(2 * f - 1) ** .85 + .034 * math.sin(4 * math.pi * f)) + .25), z0 + t * lh))
            L_.append(LineString(pt).buffer(rib, 2, cap_style=2))
    fr = sbox(x0, z0, x1, z1); q = unary_union(L_).intersection(fr)
    for i in range(-nx, nx + 1):      # small leaves that hang in every lozenge
        for j in range(nz * 2): c = (x_ + lw * ((i + .5 * (j % 2))) + lw * .5, z0 + j * lh / 2 + lh * .02); q = q.union(Point(*c).buffer(rib * 1.55, 4)) if fr.buffer(-.2).contains(Point(*c)) else q
    relief(S, s.St, q, d - dep, d, (1, 0, .75), (lw, lh / 2))
    for i in range(-nx, nx + 1):
        for j in range(nz): a, b = max(x0, x_ + (i - .5) * lw), min(x1, x_ + (i + .5) * lw); e, f = z0 + j * lh, min(z1, z0 + (j + 1) * lh); a < b - .01 and e < f - .01 and S.quad(s.Te if teal(i, j) else s.Cv, a, b, e, f, d - dep, (1, 0, .35))
def merlon(S, B, x, z, w, h, t, n=4):      # stepped battlement
    for k in range(n): e = w / 2 * (1 - k / n); S.box(B, x - e, x + e, z + h * k / n, z + h * (k + 1) / n, -t, 0, (1, 0, .8))
def column(s, x, y, z0, z1, r, mat='Ma', k=14): h = z1 - z0; lathe(s.Wh, (x, y), [(r * 1.5, z0), (r * 1.5, z0 + r * .5), (r * 1.15, z0 + r * .9), (r, z0 + r * 1.1)], k); lathe(getattr(s, mat), (x, y), [(r, z0 + r), (r * .94, z1 - r * 2.4)], k); lathe(s.Wh, (x, y), [(r * .94, z1 - r * 2.4), (r * 1.12, z1 - r * 2.3), (r * 1.1, z1 - r * 1.9), (r * 1.55, z1 - r * .7), (r * 1.6, z1)], k)
# ------------------------------------------------ one face of the minaret, used four times
def minaret():
    s = Set(); H, w = 12.7, 25.4; S = Side((-H, -H), (H, -H)); m = H; ZB, ZT = 143., 160.
    doors = [arch(m, 3.3, 7.2, 3.0)]; low = [key(m, 36.2, 2.1, 5.2), key(m - 7.3, 36.2, 1.5, 3.9), key(m + 7.3, 36.2, 1.5, 3.9)]
    REC = [sbox(m - 4.6, 49, m + 4.6, 109), sbox(m - 8.7, 43, m - 5.9, 116), sbox(m + 5.9, 43, m + 8.7, 116), sbox(m - 8.9, 119.5, m + 8.9, 138.6)]
    full = sbox(0, 0, w, ZB - 4); wallp(S, s.St, full.difference(unary_union(REC)), doors + low, 0, 1.3, None)
    for h, B in ((doors[0], s.Br), *[(q, s.Dk) for q in low]): pane(S, B, h, -1.3, ST_)
    for q in REC: [s.St.poly([S.p(*a, -.34), S.p(*b, -.34), S.p(*b, 0), S.p(*a, 0)], [(0, 0), (1, 0), (1, .34), (0, .34)], ST_) for a, b in zip(list(shapely.geometry.polygon.orient(q).exterior.coords)[::-1], list(shapely.geometry.polygon.orient(q).exterior.coords)[::-1][1:])]
    sebka(S, s, m - 4.6, m + 4.6, 49, 92.5, -.04, 1.84, 2.25, teal=lambda i, j: (j % 9 < 3 and abs(i) < 3 - abs(j % 9 - 1)) or (j % 9 in (4, 5, 6) and (i + j) % 2 == 0)); sebka(S, s, m - 4.6, m + 4.6, 101.5, 109, -.04, 1.84, 2.25, teal=lambda i, j: j < 2)
    for sg in (-1, 1): a, b = sorted((m + sg * 5.9, m + sg * 8.7)); sebka(S, s, a, b, 43, 116, -.04, 1.4, 1.95, .30, .12, teal=lambda i, j: j % 7 in (1, 2, 5))
    for sg in (-1, 1): [S.box(s.St, m + sg * x - .12, m + sg * x + .12, z0, z1, 0, .14, (1, 0, .9)) for x, z0, z1 in ((4.75, 34.6, 119.4), (5.75, 42.9, 116), (8.85, 34.6, 139), (9.35, 34.6, 139))]
    for z in (34.6, 119.4): S.box(s.St, m - 9.45, m + 9.45, z - .2, z + .2, 0, .2, (1, 0, .9))
    fr = sbox(m - 4.5, 34.9, m + 4.5, 48.6).difference(sbox(m - 3.2, 34.9, m + 3.2, 45.8).difference(lobes([(m - 3.2, 42.2), (m, 46.4), (m + 3.2, 42.2)], .8, 9)).difference(sbox(0, 46, w, 99))); relief(S, s.Cv, fr, 0, .16, (1, 0, .8)); relief(S, s.St, lobes([(m - 3.1, 42), (m - 1.7, 44.4), (m, 46), (m + 1.7, 44.4), (m + 3.1, 42)], .42, 15), .0, .24, (1, 0, .9))
    relief(S, s.Cv, ringq(m, 40.3, 1.45, 2.5, -20, 200, 20), 0, .2); [column(s, sg * 1.55, -H - .22, 36.2, 39.6, .17) for sg in (-1, 1)]
    for sg in (-1, 1): relief(S, s.St, lobes([(m + sg * 7.3 - 1.15, 39.6), (m + sg * 7.3, 41.6), (m + sg * 7.3 + 1.15, 39.6)], .3, 7), 0, .16)
    # balcony with its window
    win = key(m, 93.6, 1.9, 4.2); wallp(S, s.St, sbox(m - 4.6, 92.5, m + 4.6, 101.5), [win], -.06, 1.2, s.Dk); relief(S, s.Cv, lobes([(m - 3.2, 96.4), (m, 100.4), (m + 3.2, 96.4)], .62, 11), -.06, .22); relief(S, s.St, ringq(m, 96.4, 1.3, 2.2, -10, 190, 18), -.06, .30)
    for k in range(5): e = 1.2 + .42 * k; S.box(s.St, m - e - .5, m + e + .5, 90.2 + .46 * k, 90.66 + .46 * k, -.3, .35 + .36 * k, (1, 0, .9))
    S.box(s.St, m - 3.4, m + 3.4, 92.5, 93.5, 1.55, 1.8, (1, 0, .8)); [S.box(s.St, m + sg * 3.3 - .1, m + sg * 3.3 + .1, 92.5, 93.5, 0, 1.6) for sg in (-1, 1)]
    # windows with their columns
    tri = [key(m + x, 115.6, 1.25, 3.2) for x in (-2.7, 0, 2.7)]; wallp(S, s.St, sbox(m - 4.6, 109, m + 4.6, 119.4), tri, -.06, 1.2, s.Dk); S.box(s.St, m - 4.6, m + 4.6, 108.9, 109.3, -.06, .16)
    for x in (-4.1, -1.35, 1.35, 4.1): column(s, x, -H - .14, 109.3, 116.9, .20)
    for sg in (-1, 1): q = key(m + sg * 7.3, 116.4, 1.2, 2.7); pane(S, s.Dk, q, .015); relief(S, s.Te, lobes([(m + sg * 7.3 - 1.05, 118.2), (m + sg * 7.3, 119.9), (m + sg * 7.3 + 1.05, 118.2)], .34, 6).difference(q), 0, .1)
    # the great lobed arch over green tile
    F = sbox(m - 8.9, 119.5, m + 8.9, 138.6); [pane(S, s.Te, p, -.34, (1, 0, .5)) for p in cutp(F, 4, 4)]; big = Polygon([(m - 8.9, 119.5), (m + 8.9, 119.5), (m + 8.9, 127.2), (m + 5, 131.4), (m, 136.9), (m - 5, 131.4), (m - 8.9, 127.2)]).union(lobes([(m - 8.6, 127.4), (m, 137.0), (m + 8.6, 127.4)], .72, 17)).intersection(F); nic = Polygon([(m - 4.1, 119.5), (m + 4.1, 119.5), (m + 4.1, 125.4), (m, 131.0), (m - 4.1, 125.4)]).union(lobes([(m - 3.9, 121), (m - 3.9, 125.4), (m, 131.2), (m + 3.9, 125.4), (m + 3.9, 121)], .62, 15)).intersection(F); relief(S, s.St, big.difference(nic), -.34, 0, (1, 0, .8)); ln = lobes([(m - 8.6, 126.2), (m, 135.6), (m + 8.6, 126.2)], .30, 27).intersection(F); relief(S, s.St, ln.difference(nic), 0, .18, (1, 0, .95))
    sun = Point(m, 121.6).buffer(3.5, 16).intersection(F); relief(S, s.St, sun, -.34, -.05); relief(S, s.Cv, ringq(m, 121.6, 2.0, 3.3, 0, 180, 26), -.05, .10); relief(S, s.St, lobes([(m + 3.5 * math.cos(a), 121.6 + 3.5 * math.sin(a)) for a in np.linspace(0, math.pi, 20)], .34, 15).intersection(F), -.34, .16); [relief(S, s.St, lobes([(m + x - 1.2, 120.1), (m + x, 121.6), (m + x + 1.2, 120.1)], .26, 7).intersection(F), -.05, .16) for x in (-2.0, 0, 2.0)]
    # row of little arches, the blue and green band, battlements
    S.box(s.St, -.25, w + .25, 138.7, 139.3, 0, .25, (1, 0, .9)); n = 16; q = sbox(0, 139, w, 143); slit = [key((k + .5) * w / n, 139.8, .55, 2.0) for k in range(n) if k % 3 == 1]; wallp(S, s.St, q, slit, 0, .9, s.Dk)
    for k in range(n): x = (k + .5) * w / n; relief(S, s.St, lobes([(x - .72, 141.2), (x, 142.4), (x + .72, 141.2)], .21, 7), 0, .2); S.box(s.St, x - .82, x - .70, 139.6, 141.2, 0, .16)
    S.box(s.St, -.3, w + .3, ZB - .25, ZB + .25, 0, .32, (1, 0, .9)); e = .10; s.Ro.poly([S.p(-e, ZB, e), S.p(w + e, ZB, e), S.p(w + e, ZT, e), S.p(-e, ZT, e)], [(-H + 6.35, ZB - 145.15), (H + 6.35, ZB - 145.15), (H + 6.35, ZT - 145.15), (-H + 6.35, ZT - 145.15)], (1, 0, .6)); S.box(s.St, -.42, w + .42, ZT - .3, ZT + .35, 0, .42, (1, 0, .9))
    for k in range(9): merlon(S, s.St, (k + .5) * w / 9, ZT + .35, 2.25, 4.3, .9)
    s.St.poly([(-H, -H, ZT + .3), (H, -H, ZT + .3), (0, 0, ZT + .3)], [(0, 0), (w, 0), (H, H)], ST_)
    # lantern
    h = 7.0; S = Side((-h, -h), (h, -h)); m = h; z0 = ZT; wn = [key(m - 1.5, 162.2, 1.15, 3.3), key(m + 1.5, 162.2, 1.15, 3.3)]; wallp(S, s.St, sbox(0, z0, 2 * h, 184).difference(sbox(m - 3.6, 166.4, m + 3.6, 178.6)), wn, 0, 1.1, s.Dk); sebka(S, s, m - 3.6, m + 3.6, 166.4, 178.6, -.04, 1.44, 1.75, .30, .12, teal=lambda i, j: j < 1 or (i + j) % 4 == 0); relief(S, s.Te, sbox(m - 3.6, 164.2, m + 3.6, 166.4).difference(unary_union(wn)), 0, .05)
    for a, b, c_, d_ in ((m - 3.9, m - 3.6, 161.6, 179), (m + 3.6, m + 3.9, 161.6, 179), (m - 3.9, m + 3.9, 178.6, 179)): S.box(s.St, a, b, c_, d_, 0, .18, (1, 0, .9))
    s.Ro.poly([S.p(0, 180, .06), S.p(2 * h, 180, .06), S.p(2 * h, 182.9, .06), S.p(0, 182.9, .06)], [(0, 1.5), (4 * h, 1.5), (4 * h, 7.3), (0, 7.3)], (1, 0, .6)); [S.box(s.St, -.25, 2 * h + .25, z - .2, z + .2, 0, .28, (1, 0, .9)) for z in (179.9, 183.0)]; [merlon(S, s.St, (k + .5) * 2 * h / 7, 183.2, 1.6, 2.6, .6) for k in range(7)]
    s.St.poly([(-h, -h, 183.2), (h, -h, 183.2), (0, 0, 183.2)], [(0, 0), (14, 0), (7, 7)], ST_)
    return s
mod('MinFace', minaret()); s = Set(); lathe(s.Wh, (0, 0), [(5.3, 183.2), (5.5, 184.6), (5.5, 186.0), (5.2, 187.6), (4.3, 189.2), (2.8, 190.4), (1.1, 191.0), (.8, 191.3)], 96, rib=.10, nr=24)
def ball(z, r): return [(.25, z - r * 1.25), (r * .45, z - r * .95), *[(r * math.cos(a), z + r * math.sin(a)) for a in np.linspace(-1.1, 1.1, 11)], (r * .45, z + r * .95), (.25, z + r * 1.25)]
lathe(s.Go, (0, 0), [(.9, 191.2), *ball(193.8, 2.0), *ball(197.4, 1.3), *ball(199.8, .85), (.14, 201.2), (.10, 204.2), (0, 204.3)], 28); mod('MinTop', s)
for k in range(4): place('MinFace', 0, 0, 0, 45 + 90 * k)
place('MinTop', 0, 0)
# ------------------------------------------------ bays of the hall
WB = 22.56
def baywall(s, S, h, holes, dep, fill, extra=()):
    wallp(S, s.St, sbox(0, 0, S.l, h), holes, 0, dep, fill)
    for a, b in ((0, 1.5), (S.l - 1.5, S.l)):      # half pilasters, two bays make one
        S.box(s.St, a, b, 0, h, 0, .55, (1, 0, .7)); x0, x1 = (a + .0, b - .35) if a == 0 else (a + .35, b); S.quad(s.Cv, x0, x1, 12.5, h - 3, .56, (1, 0, .6)); S.box(s.St, *((x1, x1 + .14) if a == 0 else (x0 - .14, x0)), 12.2, h - 2.7, .55, .64); S.box(s.Da, a, b, .5, 2.0, .55, .58); [column(s, S.p(x, 0, .95)[0], S.p(x, 0, .95)[1], 7.8, 11.6, .17) for x in ((.35, .95) if a == 0 else (S.l - .35, S.l - .95))]; S.box(s.St, a, b, 7.2, 7.8, .55, 1.25, (1, 0, .9)); S.box(s.St, a, b, 11.6, 12.2, .55, 1.25, (1, 0, .9)); S.box(s.St, a, b, 6.8, 7.2, .55, .9)
    S.box(s.Cv, 0, S.l, h - 2.3, h - 1.2, 0, .12, (1, 0, .7)); S.box(s.St, 0, S.l, h - 1.2, h - .9, 0, .30, (1, 0, .9)); S.box(s.St, 0, S.l, h - .45, h, -1.0, .22, (1, 0, .9)); S.box(s.St, 0, S.l, h - 2.6, h - 2.3, 0, .24, (1, 0, .9))
def voussoirs(S, s, x, z, r0, r1, n, d, a0=-24, a1=204, clip=None, e=.5):      # wedges, every second one carved
    for k in range(n):
        q = ringq(x, z, r0, r1, a0 + (a1 - a0) * (k + .04 * e) / n, a0 + (a1 - a0) * (k + 1 - .04 * e) / n, 5); q = q.intersection(clip) if clip is not None else q
        if q.area > .01: relief(S, s.Cv if k % 2 else s.St, q, d, d + (.05 if k % 2 else .14), (1, 0, .7 if k % 2 else float(g.uniform(.6, .95))))
def portal():
    s = Set(); S = Side((-WB / 2, 0), (WB / 2, 0)); m = WB / 2; A0 = arch(m, 6.9, 16.6, 6.5, 26, pt=.03); baywall(s, S, 27., [A0], .9, None); D = -.9
    scr = [arch(m, 2.65, 15.9, 2.6, 8, pt=.14), arch(m - 4.35, 1.22, 12.9, 1.2, 8, pt=.14), arch(m + 4.35, 1.22, 12.9, 1.2, 8, pt=.14)]; door = [arch(m, 2.4, 6.0, 2.3, 8, pt=.16), sbox(m - 5.5, 0, m - 3.2, 5.1), sbox(m + 3.2, 0, m + 5.5, 5.1)]; U_ = unary_union(scr + door)
    wallp(S, s.St, A0, [U_], D, .5, None); [pane(S, s.Sc, p, D - .5, (1, 0, .6)) for p in cutp(unary_union(scr).difference(unary_union(door)), 4, 4)]
    for q in door: pane(S, s.Br, q, D - .75, (1, 0, .6)); x0, _, x1, zt = q.bounds; c = (x0 + x1) / 2; S.box(s.Br, c - .05, c + .05, 0, zt - .2, D - .75, D - .68); S.box(s.St, x0 - .25, x1 + .25, 0, .22, D - .75, D + .35); [lathe(s.Go, S.p(c + e, 0, D - .62)[:2], [(0, 1.3), (.07, 1.32), (.07, 1.5), (0, 1.52)], 8) for e in (-.25, .25)]
    for q, w_ in [(q, .24) for q in scr] + [(door[0], .30)]: relief(S, s.Te if q is scr[0] else s.St, q.buffer(w_).difference(U_).intersection(A0.buffer(-.02)).intersection(sbox(0, .3, 99, 99)), D, D + .12, (1, 0, .8)); 
    relief(S, s.St, lobes([(m + 3.05 * math.cos(a), 15.9 + 3.05 * math.sin(a) * 1.06) for a in np.radians(np.linspace(-4, 184, 25))], .20, 27), D, D + .22, (1, 0, .9)); voussoirs(S, s, m, 15.9, 3.35, 9.5, 19, D, -26, 206, A0.buffer(-.05).intersection(sbox(0, 14.4, 99, 99)))
    for sg in (-1, 1): a, b = sorted((m + sg * 2.95, m + sg * 5.9)); q = sbox(a, 5.3, b, 14.5).intersection(A0).difference(U_.buffer(.25)); relief(S, s.Cv, q, D, D + .05, (1, 0, .6)); [column(s, *S.p(m + sg * x, 0, .42)[:2], 1.6, 12.2, .30) for x in (6.95, 7.85)]; a, b = sorted((m + sg * 6.5, m + sg * 8.3)); S.box(s.Da, a, b, 0, 1.6, 0, .85); S.box(s.St, a, b, 12.2, 13.2, 0, .9, (1, 0, .9)); a, b = sorted((m + sg * 8.5, m + sg * 9.65)); S.quad(s.Cv, a, b, 2.4, 13.2, .03, (1, 0, .6)); S.quad(s.Da, a - .1, b + .1, .5, 2.0, .03)
    C_ = np.radians(np.linspace(-24, 204, 60)); relief(S, s.Te, ringq(m, 16.6, 6.95, 7.55, -22, 202, 60), 0, .05, (1, 0, .6)); relief(S, s.St, lobes([(m + 7.45 * math.cos(a), 16.6 + 7.45 * math.sin(a)) for a in C_], .33, 47).difference(A0), 0, .30, (1, 0, .9)); relief(S, s.St, lobes([(m + 7.95 * math.cos(a), 16.6 + 7.95 * math.sin(a)) for a in C_], .20, 62), 0, .16, (1, 0, .8))
    fr = sbox(m - 8.6, 13.6, m + 8.6, 24.9).difference(sbox(m - 8.35, 13.6, m + 8.35, 24.65)); relief(S, s.St, fr, 0, .18, (1, 0, .9)); [relief(S, s.Te, Point(m + sg * 7.1, 23.5).buffer(.62, 12), 0, .08) for sg in (-1, 1)]; [relief(S, s.Ze, Point(m + sg * 7.1, 23.5).buffer(.5, 12), .08, .10) for sg in (-1, 1)]
    return s
def blind():
    s = Set(); S = Side((-WB / 2, 0), (WB / 2, 0)); m = WB / 2; A0 = arch(m, 7.2, 13.6, 6.8, 20, pt=.02); dr = arch(m, 2.0, 5.4, 1.9, 14, pt=.14); wn = key(m, 15.0, 1.9, 4.2); D = -.55; baywall(s, S, 27., [A0], .55, None); wallp(S, s.St, A0, [dr], D, .9, s.Br); wallp(S, s.Dk, wn, [], D + .02, 1)
    voussoirs(S, s, m, 13.6, 5.1, 7.15, 25, D, -12, 192, A0.buffer(-.04)); relief(S, s.Cv, ringq(m, 16.9, 1.7, 3.3, -30, 210, 26).difference(wn), D, D + .2); relief(S, s.St, lobes([(m + 3.5 * math.cos(a), 16.9 + 3.5 * math.sin(a)) for a in np.radians(np.linspace(-30, 210, 30))], .27, 23), D, D + .26, (1, 0, .9)); relief(S, s.Cv, ringq(m, 5.4, 2.35, 3.5, -8, 188, 22), D, D + .16); relief(S, s.St, lobes([(m + 3.65 * math.cos(a), 5.4 + 3.65 * math.sin(a)) for a in np.radians(np.linspace(-8, 188, 30))], .2, 23), D, D + .2, (1, 0, .9))
    for sg in (-1, 1): a, b = sorted((m + sg * 2.5, m + sg * 6.5)); S.quad(s.Da, a, b, .4, 1.9, D + .03); a, b = sorted((m + sg * 7.1, m + sg * 9.6)); S.quad(s.Da, a, b, .4, 1.9, .03); [relief(S, s.Ze, Point(m + sg * 4.7, 4.2).buffer(.95, 16), D, D + .06), relief(S, s.St, ringq(m + sg * 4.7, 4.2, .95, 1.2, 0, 360, 40).buffer(0), D, D + .16)]
    relief(S, s.St, lobes([(m + 7.5 * math.cos(a), 13.6 + 7.5 * math.sin(a)) for a in np.radians(np.linspace(-20, 200, 60))], .33, 47).difference(A0), 0, .30, (1, 0, .9)); return s
def upper():      # second tier: fans of carving round a keyhole window
    s = Set(); w = 14.05; S = Side((-w / 2, 0), (w / 2, 0)); m = w / 2; wn = key(m, 4.0, 1.7, 3.6); wallp(S, s.St, sbox(0, 0, w, 13), [wn], 0, 1., s.Dk); relief(S, s.St, lobes([(m + 4.0 * math.cos(a), 5.3 + 4.0 * math.sin(a)) for a in np.radians(np.linspace(-26, 206, 40))], .28, 27), 0, .24, (1, 0, .9)); voussoirs(S, s, m, 5.3, 2.4, 3.8, 21, 0, -26, 206)
    relief(S, s.Te, ringq(m, 6.3, 1.25, 1.75, -36, 216, 24).difference(wn), 0, .1); relief(S, s.St, ringq(m, 6.3, 1.75, 2.1, -36, 216, 24), 0, .2)
    for x in (.0, w): a, b = (0, .62) if x == 0 else (w - .62, w); q = key(x, 4.2, 1.15, 4.6).intersection(sbox(0, 0, w, 13)); relief(S, s.Cv, q, 0, .03, (1, 0, .5)); relief(S, s.St, key(x, 4.0, 1.5, 5.0).intersection(sbox(0, 0, w, 13)).difference(q), 0, .16, (1, 0, .9))
    S.box(s.Cv, 0, w, 10.6, 11.5, 0, .10, (1, 0, .7)); S.box(s.St, 0, w, 11.5, 11.8, 0, .28, (1, 0, .9)); S.box(s.St, 0, w, 12.5, 13, -.9, .22, (1, 0, .9)); [lathe(s.Wh, (-w / 2 + x, .1), [(1.05, 13), (1.05, 13.3), (.95, 13.9), (.6, 14.4), (.1, 14.65), (0, 14.8)], 14) for x in (w * .25, w * .75)]; return s
mod('Portal', portal()); mod('Blind', blind()); mod('Upper', upper())
HX0, HX1, HY0, HY1 = -98.9, 104.1, 7.85, 110.9; UX0, UX1, UY0, UY1 = -90.1, 92.5, 21.4, 103.7
def run(name, a, b, n, z, w):      # n bays between two points, outside on the right-hand side
    a, b = np.array(a, float), np.array(b, float); t = (b - a) / n; an = math.degrees(math.atan2(t[1], t[0])); [place(name if isinstance(name, str) else name[k], *(a + t * (k + .5)), z, an, [float(np.hypot(*t)) / w, 1, 1]) for k in range(n)]
run(['Portal', 'Portal', 'Blind', 'Blind', 'Blind', 'Blind', 'Blind', 'Portal', 'Portal'], (HX0, HY0), (HX1, HY0), 9, 0, WB); run(['Blind'] * 9, (HX1, HY1), (HX0, HY1), 9, 0, WB); run(['Blind', 'Portal', 'Portal', 'Portal', 'Blind'], (HX1, HY0), (HX1, HY1), 5, 0, WB); run(['Blind', 'Portal', 'Portal', 'Portal', 'Blind'], (HX0, HY1), (HX0, HY0), 5, 0, WB)
run('Upper', (UX0, UY0), (UX1, UY0), 13, 27, 14.05); run('Upper', (UX1, UY1), (UX0, UY1), 13, 27, 14.05); run('Upper', (UX1, UY0), (UX1, UY1), 6, 27, 14.05); run('Upper', (UX0, UY1), (UX0, UY0), 6, 27, 14.05)
M = Set(); hall, up_ = sbox(HX0 - .5, HY0 - .5, HX1 + .5, HY1 + .5), sbox(UX0, UY0, UX1, UY1); big_ = lambda B, q, z: [B.flat([np.array(p.exterior.coords)[:-1]], z, ST_) for p in map(shapely.geometry.polygon.orient, cutp(q, 20, 20))]
big_(M.St, hall.difference(up_), 26.6); big_(M.St, up_, 39.7)
def hip(x0, y0, x1, y1, z0, z1, ins, drum):      # green roof with its wide eave on cedar brackets
    o = np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float); i_ = np.array([(x0 + ins, y0 + ins), (x1 - ins, y0 + ins), (x1 - ins, y1 - ins), (x0 + ins, y1 - ins)]); sl = math.hypot(ins, z1 - z0)
    for a, b, c, d in zip(o, np.roll(o, -1, 0), np.roll(i_, -1, 0), i_):
        L_ = np.hypot(*(b - a)); n = int(L_ / 12) + 1; M.Rf.poly([(*a, z0), (*b, z0), (*c, z1), (*d, z1)], [(0, 0), (L_, 0), (L_ - ins, sl), (ins, sl)], ST_); t, nn = (b - a) / L_, None; inw = np.array([-t[1], t[0]]); tube(M.Rf, [(*a, z0 + .25), (*d, z1 + .25)], .38, 8, ST_); tube(M.Rf, [(*a, z0 + .05), (*b, z0 + .05)], .22, 8, ST_); w0, w1 = a + inw * 2.6 + t * 2.6, b + inw * 2.6 - t * 2.6
        M.Wd.poly([(*w0, z0 - drum), (*w1, z0 - drum), (*w1, z0 - .9), (*w0, z0 - .9)], [(0, 0), (L_, 0), (L_, drum), (0, drum)], ST_); M.Wd.poly([(*w0, z0 - .9), (*w1, z0 - .9), (*b, z0 - .12), (*a, z0 - .12)], [(0, 0), (L_, 0), (L_, 2.8), (0, 2.8)], ST_); K = int(L_ / 1.5); S = Side(w0, w1)
        for k in range(1, K): x = S.l * k / K; S.box(M.Wd, x - .16, x + .16, z0 - 1.6, z0 - .8, 0, .9); S.box(M.Wd, x - .16, x + .16, z0 - .95, z0 - .3, .6, 2.3)
    tube(M.Rf, [(*p, z1 + .2) for p in np.r_[i_, i_[:1]]], .38, 8, ST_); M.Rf.flat([i_], z1, ST_)
hip(-84, 29.2, 86, 99.2, 43., 50.5, 15., 3.4); hip(-34.4, 39.9, 42.8, 90.3, 53.6, 60.5, 22., 3.3)
exec(open(f'{ROOT}/blender/mosque_galleries.py').read()); exec(open(f'{ROOT}/blender/mosque_ground.py').read())
for k, b in M.b.items(): emit('Mos' + k, b, MATS[k][0], MATS[k][1])
pieces('Mosque', ['Mos' + k for k in M.b], 48., False); pieces('Ext', EXT, 80., False)
if TOWN: pieces('Town', TOWN, 60., False)
finish()

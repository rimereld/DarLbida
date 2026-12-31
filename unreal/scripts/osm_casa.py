"""Real Casablanca for the game, from OpenStreetMap: downtown, the old medina, the port front,
Bourgogne/Gauthier and the Hassan II Mosque on the sea.

Reads an Overpass JSON export and writes one compact JSON the game loads (source/osm/casablanca.json):
  - a drivable road graph (junctions, streets, widths from the lane counts, one-way streets, signals)
  - kerb lines: the exact outline of every pavement island, with rounded corners
  - the coastline, parks, squares and the port
  - every mapped building (real footprint + floors) and infill rows where OpenStreetMap has none
  - sites for the game's own places (hospital, mall, shops, home) on real streets

python3 -I scripts/osm_casa.py source/osm/extract.json source/osm/casablanca.json [--preview out.png]

Coordinates are metres: x = east, z = south (north is -z, towards the sea). In the file they are
integers in decimetres. Needs numpy, scipy and contourpy.

Map data © OpenStreetMap contributors, available under the Open Database License (ODbL).
"""
import json, math, random, sys, collections
import numpy as np
from scipy import ndimage as ndi
import contourpy

LAT0, LON0 = 33.5945, -7.6150
OX, OZ = 650.0, 500.0                    # game x = east + OX, game z = OZ - north
X0, Z0, X1, Z1 = -1650, -1400, 1650, 1450  # data extent in game metres
PLAY = [-1400, -1350, 1400, 1200]        # where the player can go; the rest is scenery in the haze
RES = 0.5
W, H = int((X1 - X0) / RES), int((Z1 - Z0) / RES)
SHOP_H, FLOOR = 4.2, 3.2
DRIVE = {'trunk', 'primary', 'primary_link', 'trunk_link', 'secondary', 'secondary_link', 'tertiary', 'tertiary_link',
         'residential', 'unclassified', 'living_street', 'service'}
RANK = {'trunk': 5, 'primary': 5, 'primary_link': 4, 'trunk_link': 4, 'secondary': 4, 'secondary_link': 3, 'tertiary': 3,
        'tertiary_link': 2, 'unclassified': 2, 'residential': 2, 'living_street': 1, 'service': 0}
# the walled old medina (outline traced from its ring roads), in real east/north metres
MEDINA = [(-190, 250), (-560, 235), (-760, 420), (-770, 1000), (-480, 1185), (-330, 900), (-215, 690), (-20, 640), (90, 520), (-60, 330)]


def num(v, d=None):
    try: return float(str(v).split()[0].replace(',', '.'))
    except (ValueError, IndexError): return d


# ------------------------------------------------------------------ geometry helpers
def poly_mask(poly):
    """Even-odd fill of a polygon → (row0, col0, mask) on the raster grid."""
    p = np.asarray(poly, float)
    c0, c1 = max(0, int((p[:, 0].min() - X0) / RES) - 1), min(W, int((p[:, 0].max() - X0) / RES) + 2)
    r0, r1 = max(0, int((p[:, 1].min() - Z0) / RES) - 1), min(H, int((p[:, 1].max() - Z0) / RES) + 2)
    if c1 <= c0 or r1 <= r0: return 0, 0, np.zeros((0, 0), bool)
    xs = X0 + (np.arange(c0, c1) + 0.5) * RES; zs = Z0 + (np.arange(r0, r1) + 0.5) * RES
    m = np.zeros((r1 - r0, c1 - c0), bool)
    q = np.roll(p, -1, axis=0)
    for (ax, az), (bx, bz) in zip(p, q):
        if az == bz: continue
        row = (az <= zs) != (bz <= zs)
        if not row.any(): continue
        cut = ax + (zs[row] - az) / (bz - az) * (bx - ax)
        m[row] ^= xs[None, :] < cut[:, None]
    return r0, c0, m


def paint(arr, poly, v=True):
    r, c, m = poly_mask(poly)
    if m.size: arr[r:r + m.shape[0], c:c + m.shape[1]][m] = v


def hits(arr, poly):
    r, c, m = poly_mask(poly)
    return int(arr[r:r + m.shape[0], c:c + m.shape[1]][m].sum()) if m.size else 10 ** 9


def seg_field(f, a, b, hw, reach=9.0):
    """f = min(f, distance to segment a-b minus hw), in a window around it."""
    m = hw + reach
    c0, c1 = max(0, int((min(a[0], b[0]) - m - X0) / RES)), min(W, int((max(a[0], b[0]) + m - X0) / RES) + 1)
    r0, r1 = max(0, int((min(a[1], b[1]) - m - Z0) / RES)), min(H, int((max(a[1], b[1]) + m - Z0) / RES) + 1)
    if c1 <= c0 or r1 <= r0: return
    x = (X0 + (np.arange(c0, c1) + 0.5) * RES)[None, :]; z = (Z0 + (np.arange(r0, r1) + 0.5) * RES)[:, None]
    dx, dz = b[0] - a[0], b[1] - a[1]; L2 = dx * dx + dz * dz or 1e-9
    t = np.clip(((x - a[0]) * dx + (z - a[1]) * dz) / L2, 0, 1)
    d = np.hypot(x - a[0] - t * dx, z - a[1] - t * dz) - hw
    w = f[r0:r1, c0:c1]; np.minimum(w, d, out=w)


def at(arr, x, z):
    c, r = int((x - X0) / RES), int((z - Z0) / RES)
    return arr[r, c] if 0 <= c < W and 0 <= r < H else None


def area(p): return 0.5 * sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p)))


def simplify(p, tol):
    """Douglas–Peucker on an open polyline (numpy array)."""
    keep = np.zeros(len(p), bool); keep[0] = keep[-1] = True; st = [(0, len(p) - 1)]
    while st:
        i, j = st.pop()
        if j <= i + 1: continue
        a, b = p[i], p[j]; d = b - a; L = math.hypot(*d); q = p[i + 1:j] - a
        dist = np.abs(q[:, 0] * d[1] - q[:, 1] * d[0]) / L if L > 1e-9 else np.hypot(q[:, 0], q[:, 1])
        k = int(dist.argmax())
        if dist[k] > tol: keep[i + 1 + k] = True; st += [(i, i + 1 + k), (i + 1 + k, j)]
    return p[keep]


def simplify_ring(p, tol):
    p = np.asarray(p, float)
    if np.allclose(p[0], p[-1]): p = p[:-1]
    if len(p) < 4: return p
    k = int(np.hypot(*(p - p[0]).T).argmax())
    if k == 0: return p[:0]
    a, b = simplify(p[:k + 1], tol), simplify(np.vstack([p[k:], p[:1]]), tol)
    return np.vstack([a[:-1], b[:-1]])


def regions(field, lo, tol, min_area):
    """Polygons with holes where field > lo: [[outer, hole, …], …]."""
    f = np.pad(field.astype(np.float32), 1, constant_values=lo - 1.0)
    xs = X0 + (np.arange(W + 2) - 0.5) * RES; zs = Z0 + (np.arange(H + 2) - 0.5) * RES
    gen = contourpy.contour_generator(xs, zs, f, name='serial', fill_type='OuterOffset')
    pts, offs = gen.filled(lo, 1e9); out = []
    for P, O in zip(pts, offs):
        rings = []
        for i, (s, e) in enumerate(zip(O[:-1], O[1:])):
            r = simplify_ring(P[s:e], tol)
            big = len(r) >= 3 and abs(area(r)) >= (min_area if i == 0 else 3.0)
            if i == 0 and not big: break
            if big: rings.append(r)
        if rings: out.append(rings)
    return out


def dm(p): return [int(round(v * 10)) for q in p for v in q]


# ------------------------------------------------------------------ main
def main():
    argv = sys.argv[1:]; src, dst = argv[0], argv[1]
    prev = argv[argv.index('--preview') + 1] if '--preview' in argv else None
    rng = random.Random(36)
    data = json.load(open(src))['elements']
    k = 111320 * math.cos(math.radians(LAT0))
    N = {e['id']: ((e['lon'] - LON0) * k + OX, OZ - (e['lat'] - LAT0) * 110540) for e in data if e['type'] == 'node'}
    ways = {e['id']: e for e in data if e['type'] == 'way'}
    box = lambda p, m=0: X0 - m <= p[0] <= X1 + m and Z0 - m <= p[1] <= Z1 + m
    medina = [(x + OX, OZ - y) for x, y in MEDINA]
    med_mask = np.zeros((H, W), bool); paint(med_mask, medina)
    in_med = lambda p: bool(at(med_mask, *p))

    # ---- buildings
    raw_b = []
    def add_building(ids, t):
        p = [N[n] for n in ids if n in N]
        if len(p) > 1 and p[0] == p[-1]: p = p[:-1]
        if len(p) < 3 or t.get('building') in ('roof', 'construction') or not all(box(q) for q in p): return
        if abs(area(p)) < 12: return
        lv = num(t.get('building:levels')); h = num(t.get('height'))
        raw_b.append({'poly': p, 'lv': int(lv) if lv else (max(1, round((h - SHOP_H) / FLOOR) + 1) if h else 0), 't': t})
    mosque_parts = []
    for e in data:
        t = e.get('tags', {})
        if 'Hassan II Mosque' in t.get('name:en', ''):
            ids = [w for m in e.get('members', []) if m.get('role') != 'inner' for w in [m['ref']]]
            mosque_parts += [[N[n] for n in ways[w]['nodes'] if n in N] for w in ids if w in ways]; continue
        if 'building' not in t: continue
        if e['type'] == 'way' and e['nodes'][0] == e['nodes'][-1]: add_building(e['nodes'], t)
        elif e['type'] == 'relation':
            for m in e.get('members', []):
                w = ways.get(m['ref'])
                if m.get('role') == 'outer' and w and w['nodes'][0] == w['nodes'][-1] and 'building' not in w.get('tags', {}): add_building(w['nodes'], t)

    # ---- drivable streets → graph
    drive, foot = [], []
    for w in ways.values():
        t = w.get('tags', {}); hw = t.get('highway')
        if not hw or t.get('tunnel') == 'yes' or t.get('area') == 'yes': continue
        if hw in DRIVE:
            if hw == 'service' and (t.get('service') in ('parking_aisle', 'driveway') or t.get('access') in ('private', 'no')): continue
            drive.append(w)
        elif hw in ('pedestrian', 'footway', 'path', 'steps'): foot.append(w)

    def width(t, p):
        hw, lanes, one = t['highway'], num(t.get('lanes')), t.get('oneway') in ('yes', '1', 'true', '-1') or t.get('junction') == 'roundabout'
        if hw == 'service': return 5.0
        if in_med(p) and hw in ('residential', 'living_street', 'unclassified'): return 5.0
        big = RANK[hw] >= 3
        if not lanes: lanes = {5: 3 if one else 4, 4: 2, 3: 2, 2: 2, 1: 1}[RANK[hw]]
        return {True: lanes * 3.3 + 0.8, False: max(6.5, lanes * 3.0 + (2.2 if lanes <= 2 else 0.6))}[big]

    use = collections.Counter(n for w in drive for n in w['nodes'])
    ends = set(n for w in drive for n in (w['nodes'][0], w['nodes'][-1]))
    edges = []  # {a,b,pts,w,cls,name,one}
    for w in drive:
        t = w['tags']; ids = [n for n in w['nodes'] if n in N]
        if t.get('oneway') == '-1': ids = ids[::-1]
        one = t.get('oneway') in ('yes', '1', 'true', '-1') or t.get('junction') == 'roundabout'
        cur = []
        for i, n in enumerate(ids):
            if not box(N[n]):
                if len(cur) > 1: edges.append((cur, t, one))
                cur = []; continue
            cur.append(n)
            if len(cur) > 1 and (use[n] > 1 or n in ends):
                edges.append((cur, t, one)); cur = [n]
        if len(cur) > 1: edges.append((cur, t, one))
    E = [{'a': c[0], 'b': c[-1], 'ids': c, 'w': width(t, N[c[len(c) // 2]]), 'cls': t['highway'], 'name': t.get('name:fr') or t.get('name', ''), 'one': one,
          'rb': t.get('junction') == 'roundabout'} for c, t, one in edges if c[0] != c[-1] or len(c) > 3]

    # join streets split only by a change of tags (two streets meeting, nothing else)
    while True:
        inc = collections.defaultdict(list)
        for i, e in enumerate(E): inc[e['a']].append(i); inc[e['b']].append(i)
        dead = set(); merged = []
        for n, l in inc.items():
            if len(l) != 2 or l[0] == l[1] or l[0] in dead or l[1] in dead: continue
            e, f = E[l[0]], E[l[1]]
            if e['a'] == e['b'] or f['a'] == f['b'] or e['one'] != f['one'] or abs(e['w'] - f['w']) > 1.2 or e['rb'] != f['rb']: continue
            if e['one']:
                if e['b'] == n and f['a'] == n: ids = e['ids'] + f['ids'][1:]
                elif f['b'] == n and e['a'] == n: ids = f['ids'] + e['ids'][1:]
                else: continue
            else:
                p = e['ids'] if e['b'] == n else e['ids'][::-1]; q = f['ids'] if f['a'] == n else f['ids'][::-1]
                ids = p + q[1:]
            if ids[0] == ids[-1]: continue
            g = e if len(e['ids']) >= len(f['ids']) else f
            dead |= {l[0], l[1]}; merged.append({**g, 'a': ids[0], 'b': ids[-1], 'ids': ids})
        if not merged: break
        E = [e for i, e in enumerate(E) if i not in dead] + merged
    for e in E:
        e['pts'] = simplify(np.array([N[n] for n in e['ids']]), 0.12)
        e['len'] = float(np.hypot(*np.diff(e['pts'], axis=0).T).sum())
    E = [e for e in E if e['len'] > 1.0]
    # connected network only: the GPS must be able to reach everything it knows about
    par = {}
    def find(v):
        par.setdefault(v, v)
        while par[v] != v: par[v] = par[par[v]]; v = par[v]
        return v
    for e in E: par[find(e['a'])] = find(e['b'])
    main_c = collections.Counter(find(e['a']) for e in E).most_common(1)[0][0]
    print('streets', len(E), 'connected', sum(find(e['a']) == main_c for e in E))
    E = [e for e in E if find(e['a']) == main_c]

    # ---- distance field of the road surface
    core = np.full((H, W), 50, np.float32); road = np.full((H, W), 50, np.float32)
    for e in E:
        for a, b in zip(e['pts'], e['pts'][1:]): seg_field(road, a, b, e['w'] / 2); seg_field(core, a, b, 0)
    # buildings that sit on a street centreline are mapping noise (passages, canopies)
    built = np.zeros((H, W), bool); kept = []
    for b in raw_b:
        r, c, m = poly_mask(b['poly'])
        if not m.size or (core[r:r + m.shape[0], c:c + m.shape[1]][m] < 1.8).sum() * RES * RES > 4: continue
        built[r:r + m.shape[0], c:c + m.shape[1]] |= m; kept.append(b)
    print('mapped buildings', len(raw_b), 'kept', len(kept))
    R0 = 3.0
    grown = road <= R0
    closed = R0 - ndi.distance_transform_edt(grown).astype(np.float32) * RES + RES * 0.5  # morphological closing: rounded corners, no slivers
    road = np.minimum(road, closed)
    bd = ndi.distance_transform_edt(~built).astype(np.float32) * RES
    road = np.maximum(road, 1.3 - bd)                 # a pavement in front of every real building
    road = np.minimum(road, core - 2.3)               # …but never close a street
    road = ndi.gaussian_filter(road, 1.1)
    del grown, closed

    # ---- sea: flood from the water side of the coastline (OSM: water on the right-hand side)
    bar = np.zeros((H, W), bool); seeds = []
    for w in ways.values():
        if w.get('tags', {}).get('natural') != 'coastline': continue
        p = [N[n] for n in w['nodes'] if n in N]
        for a, b in zip(p, p[1:]):
            L = math.dist(a, b); n = int(L / (RES * 0.5)) + 1
            for s in range(n + 1):
                x, z = a[0] + (b[0] - a[0]) * s / n, a[1] + (b[1] - a[1]) * s / n
                c, r = int((x - X0) / RES), int((z - Z0) / RES)
                if 0 <= c < W and 0 <= r < H: bar[r, c] = True
            if L > 6: seeds.append(((a[0] + b[0]) / 2 - (b[1] - a[1]) / L * 3, (a[1] + b[1]) / 2 + (b[0] - a[0]) / L * 3))
    lab, _ = ndi.label(~ndi.binary_dilation(bar, iterations=1))
    votes = collections.Counter(int(at(lab, *s)) for s in seeds if at(lab, *s))
    water = np.isin(lab, [l for l, v in votes.items() if v >= 3]); water = ndi.binary_dilation(water, iterations=2)
    water &= core > 6
    print('sea', round(water.mean() * 100, 1), '% of the map'); del lab, bar
    land_f = ndi.gaussian_filter(np.where(water, -1.0, 1.0).astype(np.float32), 1.5)

    # ---- green and special areas
    green = np.zeros((H, W), bool); keepout = np.zeros((H, W), bool); squares = np.zeros((H, W), bool)
    for w in ways.values():
        t = w.get('tags', {})
        if w['nodes'][0] != w['nodes'][-1]: continue
        p = [N[n] for n in w['nodes'] if n in N]
        if len(p) < 4: continue
        if t.get('leisure') in ('park', 'garden') or t.get('landuse') in ('grass', 'village_green'): paint(green, p)
        elif t.get('landuse') in ('cemetery',): paint(green, p)
        elif t.get('landuse') in ('industrial', 'military', 'port') or t.get('amenity') in ('school', 'marketplace'): paint(keepout, p)
        elif t.get('place') == 'square' or (t.get('highway') in ('pedestrian', 'footway') and t.get('area') == 'yes'): paint(squares, p)
    # the port: everything seaward of the coast road, east of the marina
    port = [(x + OX, OZ - y) for x, y in [(-420, 1500), (-560, 1330), (-420, 1080), (-230, 700), (60, 600), (260, 350), (500, 300), (1010, 220), (1010, 1950), (-100, 1950), (-160, 1430)]]
    paint(keepout, port)
    mosque_area = [(x + OX, OZ - y) for x, y in [(-1800, 1260), (-1260, 1420), (-1330, 1640), (-1820, 1640)]]
    paint(keepout, mosque_area)

    # ---- occupancy for new buildings: road + pavement, sea, parks, what is already built
    occ = (road < 2.6) | water | green | keepout | squares
    occ |= ndi.distance_transform_edt(water == 0) * RES < 25
    alleys = []
    for w in foot:
        p = [N[n] for n in w['nodes'] if n in N]
        med = p and in_med(p[len(p) // 2]); hw = w['tags']['highway']
        half = 1.4 if med and hw != 'pedestrian' else 1.8 if hw != 'pedestrian' else 3.5
        f = np.full((1, 1), 0)
        for a, b in zip(p, p[1:]):
            if not box(a, -8) or not box(b, -8): continue
            L = math.dist(a, b)
            if L < 0.2: continue
            nx, nz = -(b[1] - a[1]) / L * half, (b[0] - a[0]) / L * half; ex, ez = (b[0] - a[0]) / L * half * .7, (b[1] - a[1]) / L * half * .7
            paint(occ, [(a[0] + nx - ex, a[1] + nz - ez), (b[0] + nx + ex, b[1] + nz + ez), (b[0] - nx + ex, b[1] - nz + ez), (a[0] - nx - ex, a[1] - nz - ez)])
        if med and hw != 'steps' and len(p) > 1: alleys.append(p)
    occ_b = built.copy()

    # ---- the game's own places: axis-aligned lots on the north side of real east–west streets, facing south (+z)
    fronts = []
    for i, e in enumerate(E):
        if RANK[e['cls']] < 2: continue
        for a, b in zip(e['pts'], e['pts'][1:]):
            if b[0] < a[0]: a, b = b, a
            L = math.dist(a, b)
            if L > 14 and abs(math.atan2(b[1] - a[1], b[0] - a[0])) < math.radians(9): fronts.append((i, a, b, L))
    def site(w, d, near, max_w=99, kerb=0.5, min_rank=2, ok_built=0):
        best = None
        for i, a, b, L in fronts:
            e = E[i]
            if RANK[e['cls']] < min_rank or e['w'] > max_w: continue
            for s in np.arange(0.0, L + .1, 4):
                x = a[0] + (b[0] - a[0]) * s / L; zc = a[1] + (b[1] - a[1]) * s / L
                if not (PLAY[0] + 60 < x < PLAY[2] - 60 and PLAY[1] + 80 < zc < PLAY[3] - 60): continue
                z1 = zc - e['w'] / 2 - kerb - abs(b[1] - a[1]) / L * w / 2
                rect = [(x - w / 2, z1 - d), (x + w / 2, z1 - d), (x + w / 2, z1), (x - w / 2, z1)]
                sc = math.hypot(x - near[0], z1 - near[1])
                if best and sc >= best[0]: continue
                if (at(water, x, z1 - d / 2) or at(green, x, z1 - d / 2) or at(squares, x, z1 - d / 2)): continue
                r, c, m = poly_mask(rect)
                if not m.size: continue
                win = (slice(r, r + m.shape[0]), slice(c, c + m.shape[1]))
                if (road[win] < 0.1).sum() > 2 or water[win].any() or green[win].sum() > 40 or occ_b[win].sum() * RES * RES > ok_built: continue
                # the kerb must run along the whole front
                if any(min(float(at(road, x + o, z1 + q)) for q in (1.5, 3, 5, 7)) > 0 for o in (-w / 2 + 3, 0, w / 2 - 3)): continue
                best = (sc, x, z1, i, float(zc))
        return best
    real = lambda x, y: (x + OX, OZ - y)
    sites = {}
    def claim(name, w, d, near, **kw):
        s = site(w, d, near, **kw)
        if not s: raise SystemExit('no site for ' + name)
        sc, x, z1, i, zc = s
        rect = [x - w / 2, z1 - d, x + w / 2, z1]
        occ_b[poly_slice(rect)] = True; occ[poly_slice([rect[0] - 2, rect[1] - 2, rect[2] + 2, rect[3] + 2])] = True
        sites[name] = {'rect': [round(v, 2) for v in rect], 'edge': i, 'roadZ': round(zc, 2)}
        print(f'{name:9s} {E[i]["name"][:34]:34s} {E[i]["cls"]:12s} x {x:7.1f} z {z1:7.1f}  ({sc:.0f} m from the wish)')
    def poly_slice(r): return (slice(int((r[1] - Z0) / RES), int((r[3] - Z0) / RES)), slice(int((r[0] - X0) / RES), int((r[2] - X0) / RES)))
    claim('hospital', 64, 60, real(-900, 560))
    claim('mall', 60, 62, real(150, -250), min_rank=2)
    hx = sites['hospital']['rect']; claim('home', 14, 15, (hx[0] + 480, hx[3] + 430), max_w=12)
    claim('cafe', 14, 14, real(0, 60))
    claim('market', 16, 14, real(-560, -250))
    claim('salon', 12, 13, real(-1250, 100))

    # ---- infill rows along every street front and medina alley with nothing mapped
    occ |= ndi.distance_transform_edt(~built) * RES < 0.4
    blds = []
    style = {}
    for b in kept:
        p = [tuple(map(float, q)) for q in simplify_ring(b['poly'], 0.25)]
        if len(p) < 3: continue
        A = abs(area(p)); c = (sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p)); t = b['t'].get('building')
        med = in_med(c)
        lv = b['lv']
        if not lv:
            if t in ('industrial', 'hangar', 'garage', 'service') or bool(at(keepout, *c)): lv = rng.choice([2, 2, 3])
            elif med: lv = rng.choice([2, 3, 3, 4])
            elif t == 'house' or A < 70: lv = rng.choice([2, 3, 3])
            elif t in ('school', 'mosque'): lv = 3
            else: lv = rng.choice([4, 5, 5, 6, 6, 7]) if A < 900 else rng.choice([5, 6, 7, 8])
        blds.append({'poly': p, 'lv': min(lv, 30), 'kind': 3 if bool(at(keepout, *c)) else 1 if med else 0, 'real': 1})
    def row(pts, off, fronts_, depths, levels, kind, pave):
        cum = [0.0]
        for a, b in zip(pts, pts[1:]): cum.append(cum[-1] + math.dist(a, b))
        L = cum[-1]; n = 0
        def pos(d):
            for q in range(1, len(pts)):
                if cum[q] >= d:
                    f = (d - cum[q - 1]) / ((cum[q] - cum[q - 1]) or 1)
                    return (pts[q - 1][0] + f * (pts[q][0] - pts[q - 1][0]), pts[q - 1][1] + f * (pts[q][1] - pts[q - 1][1]))
            return tuple(pts[-1])
        for side in (1, -1):
            t = 0.5
            while t < L - fronts_[0]:
                fr = min(L - t, rng.uniform(*fronts_)); p0, p1 = pos(t), pos(t + fr)
                d = math.dist(p0, p1)
                if d < 0.985 * fr or fr < fronts_[0]: t += 2; continue
                ux, uz = (p1[0] - p0[0]) / d, (p1[1] - p0[1]) / d; nx, nz = -uz * side, ux * side; ok = False
                for dep in depths:
                    g = 0.5  # test a slightly smaller lot so neighbours share a wall
                    q = lambda s, o: (p0[0] + ux * s + nx * o, p0[1] + uz * s + nz * o)
                    if hits(occ, [q(g, off + g), q(d - g, off + g), q(d - g, off + dep), q(g, off + dep)]): continue
                    poly = [q(0, off), q(d, off), q(d, off + dep), q(0, off + dep)]
                    blds.append({'poly': poly, 'lv': rng.choice(levels), 'kind': kind, 'real': 0,
                                 'lot': [*q(d / 2, off + dep / 2), d, dep, math.atan2(-nx, -nz)]})  # yaw: direction the front faces
                    paint(occ, poly); n += 1; ok = True; break
                t += fr if ok else 2.0
        return n
    n = 0
    for e in sorted(E, key=lambda e: -RANK[e['cls']]):
        if e['cls'] == 'service' or e['rb']: continue
        med = in_med(e['pts'][len(e['pts']) // 2]); pts = [tuple(p) for p in e['pts']]
        if med: n += row(pts, e['w'] / 2 + 2.7, (7, 12), (12, 9, 7), [2, 3, 3, 4], 1, 2)
        else: n += row(pts, e['w'] / 2 + (3.6 if RANK[e['cls']] >= 3 else 2.8), (12, 21), (18, 14, 10), {5: [6, 7, 8, 9, 10], 4: [5, 6, 7, 8], 3: [5, 6, 6, 7]}.get(RANK[e['cls']], [4, 5, 5, 6]), 0, 3)
    for p in alleys: n += row(p, 1.5, (6, 10), (10, 8, 6), [2, 2, 3, 3, 4], 1, 0)
    # the medina is solid: fill what is left behind the rows with small houses
    for ang in (0.5, 0.15):
        for z in np.arange(-700, 260, 3.0):
            for x in np.arange(-160, 760, 3.0):
                if not in_med((x, z)) or at(occ, x, z): continue
                s_ = 4.2 if ang == 0.5 else 3.0; ca, sa = math.cos(ang) * s_, math.sin(ang) * s_
                poly = [(x + ca - sa, z + sa + ca), (x - ca - sa, z - sa + ca), (x - ca + sa, z - sa - ca), (x + ca + sa, z + sa - ca)]
                if hits(occ, poly): continue
                blds.append({'poly': poly, 'lv': rng.choice([2, 2, 3, 3]), 'kind': 2, 'real': 0}); paint(occ, poly); n += 1
    print('buildings', len(blds), 'real', sum(b['real'] for b in blds), 'infill', n)

    # ---- nodes, signals, junction geometry
    ids = sorted({e['a'] for e in E} | {e['b'] for e in E}); idx = {n: i for i, n in enumerate(ids)}
    deg = collections.Counter(); inc = collections.defaultdict(list)
    for i, e in enumerate(E): deg[e['a']] += 1; deg[e['b']] += 1; inc[e['a']].append((i, 0)); inc[e['b']].append((i, 1))
    sig = set()
    jn = [n for n in ids if deg[n] >= 3]
    for e in data:
        if e['type'] == 'node' and e.get('tags', {}).get('highway') == 'traffic_signals':
            p = N[e['id']]; near = [n for n in jn if math.dist(N[n], p) < 30]
            if near: sig.add(min(near, key=lambda n: math.dist(N[n], p)))
    # busy crossings without a mapped signal get one too (the survey of signals is incomplete)
    for n in jn:
        big = [E[i] for i, _ in inc[n] if RANK[E[i]['cls']] >= 3 and not E[i]['rb']]
        if len(big) >= 3 and len(inc[n]) >= 4 and not any(E[i]['rb'] for i, _ in inc[n]): sig.add(n)
    grp = {n: n for n in sig}
    def gf(n):
        while grp[n] != n: n = grp[n]
        return n
    for a in sig:
        for b in jn:
            if b != a and math.dist(N[a], N[b]) < 26 and any(RANK[E[i]['cls']] >= 3 for i, _ in inc[b]):
                grp.setdefault(b, b)
    for a in list(grp):
        for b in list(grp):
            if a < b and math.dist(N[a], N[b]) < 26: grp[gf(a)] = gf(b)
    gid = {g: i for i, g in enumerate(sorted({gf(n) for n in grp}))}

    def direction(e, end):  # unit vector leaving the junction along the street
        p = e['pts'] if end == 0 else e['pts'][::-1]; o = p[0]
        for q in p[1:]:
            d = math.dist(o, q)
            if d > 4: break
        return ((q[0] - o[0]) / d, (q[1] - o[1]) / d)
    for i, e in enumerate(E): e['trim'] = [1.0, 1.0]
    for n, l in inc.items():
        for i, end in l:
            u = direction(E[i], end); t = 0.5
            for j, en2 in l:
                if (j, en2) == (i, end): continue
                v = direction(E[j], en2); cos = u[0] * v[0] + u[1] * v[1]; sn = abs(u[0] * v[1] - u[1] * v[0])
                if cos < -0.94: continue
                t = max(t, min(20, (E[j]['w'] / 2 + E[i]['w'] / 2 * abs(cos)) / max(sn, 0.35)))
            E[i]['trim'][end] = min(t + (0.8 if len(l) > 2 else 0), E[i]['len'] * 0.45)

    def walk(e, side):  # is there a pavement all along this side?
        ok = tot = 0; pts = e['pts']
        for a, b in zip(pts, pts[1:]):
            L = math.dist(a, b)
            if L < 0.5: continue
            nx, nz = -(b[1] - a[1]) / L * side, (b[0] - a[0]) / L * side
            for s in np.arange(1, L, 2.0):
                x, z = a[0] + (b[0] - a[0]) * s / L + nx * (e['w'] / 2 + 1.5), a[1] + (b[1] - a[1]) * s / L + nz * (e['w'] / 2 + 1.5)
                tot += 1; v = at(road, x, z); ok += v is not None and v > 0.3 and not at(built, x, z) and not at(water, x, z)
        return int(tot > 4 and ok / tot > 0.75)

    out_edges = []
    for e in E:
        out_edges.append([idx[e['a']], idx[e['b']], round(e['w'], 1), RANK[e['cls']], int(e['one']), int(e['rb']), walk(e, 1), walk(e, -1), round(e['trim'][0], 1), round(e['trim'][1], 1), e['name'], dm(e['pts'])])

    islands = regions(np.minimum(road, land_f * 4), 0.0, 0.07, 3.0)
    land = regions(land_f, 0.0, 0.25, 200)
    gf_ = ndi.gaussian_filter(np.where(green & (road > 2.4) & ~water, 1.0, -1.0).astype(np.float32), 1.2); parks = regions(gf_, 0.0, 0.2, 25)
    print('pavement islands', len(islands), 'kerb points', sum(len(r) for i in islands for r in i), '· land', len(land), '· parks', len(parks))
    # trees in the parks and gardens
    trees = []
    gr = green & (core > 9) & ~water & ~ndi.binary_dilation(built, iterations=5)
    for z in range(Z0 + 4, Z1 - 4, 9):
        for x in range(X0 + 4, X1 - 4, 9):
            px, pz = x + rng.uniform(-3.5, 3.5), z + rng.uniform(-3.5, 3.5)
            if at(gr, px, pz) and rng.random() < 0.62: trees.append((px, pz))
    tram = []
    for w in ways.values():
        if w.get('tags', {}).get('railway') == 'tram':
            p = [N[n] for n in w['nodes'] if n in N and box(N[n])]
            if len(p) > 1: tram.append(dm(simplify(np.array(p), 0.1)))
    out = {
        'attribution': 'Map data © OpenStreetMap contributors (ODbL)', 'bounds': [X0, Z0, X1, Z1], 'play': PLAY,
        'nodes': dm([N[n] for n in ids]), 'signals': [[idx[n], gid[gf(n)]] for n in grp], 'edges': out_edges,
        'islands': [[dm(r) for r in i] for i in islands], 'land': [[dm(r) for r in i] for i in land], 'parks': [[dm(r) for r in i] for i in parks],
        'buildings': [[b['lv'], b['kind'], b['real'], dm(b['poly']), *([[*[int(round(v * 10)) for v in b['lot'][:4]], round(b['lot'][4], 4)]] if 'lot' in b else [])] for b in blds],
        'trees': dm(trees), 'tram': tram, 'sites': sites, 'medina': dm(medina), 'mosque': [dm(p) for p in mosque_parts],
    }
    json.dump(out, open(dst, 'w'), separators=(',', ':'), ensure_ascii=False)
    print('signals', len(gid), 'junctions ·', len(trees), 'park trees ·', round(sum(e['len'] for e in E) / 1000, 1), 'km of streets ·', round(len(open(dst).read()) / 1e6, 2), 'MB')

    if prev:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        from matplotlib.path import Path; from matplotlib.patches import PathPatch
        fig, ax = plt.subplots(figsize=(17, 15)); ax.set_facecolor('#4d95b5')
        def fill(polys, **kw):
            for rs in polys:
                v, c = [], []
                for r in rs: v += [*map(tuple, r), tuple(r[0])]; c += [Path.MOVETO] + [Path.LINETO] * (len(r) - 1) + [Path.CLOSEPOLY]
                ax.add_patch(PathPatch(Path(v, c), **kw))
        fill(land, fc='#54565b', lw=0); fill(islands, fc='#e2d8c6', lw=0); fill(parks, fc='#94c987', lw=0)
        for b in blds: ax.fill(*zip(*b['poly']), color=('#c79a62' if b['real'] else '#f3ead8'), ec='#7a6a52', lw=0.2)
        for p in mosque_parts: ax.fill(*zip(*p), color='#2f9d8c')
        for n in grp: ax.plot(*N[n], 'r.', ms=4)
        for nme, s in sites.items(): r = s['rect']; ax.add_patch(plt.Rectangle((r[0], r[1]), r[2] - r[0], r[3] - r[1], fc='#e0302f')); ax.text(r[0], r[1], nme, color='#b00', fontsize=13, weight='bold')
        ax.add_patch(plt.Rectangle((PLAY[0], PLAY[1]), PLAY[2] - PLAY[0], PLAY[3] - PLAY[1], fill=False, ec='k', ls='--'))
        ax.set_xlim(X0, X1); ax.set_ylim(Z1, Z0); ax.set_aspect('equal'); plt.savefig(prev, dpi=95, bbox_inches='tight')


main()

"""Clean outlines for the car windows: the glass found on the scan is flattened (sides seen from the side, windscreen and rear window from the front), the left and right halves are averaged, rounded off,
and a smooth curved sheet is fitted through each pane -> kit/cars/windows.json      python3 scripts/car_windows.py [preview.png]      (after car_surfaces.py and car_panel.py)"""
import json, os, sys, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as gf, label, distance_transform_edt as edt
from scipy.spatial import ConvexHull
# outlines drawn by hand on flat pictures of each car (600 dots a metre, left side seen from outside; front and back: half widths), just outside the old rubber so that nothing ragged is left
PX = lambda L: [((a - 840) / 600 - .15, 1.15 - (b - 240) / 600) for a, b in L]; HALF = lambda L: L + [(-a, z) for a, z in L[::-1] if a > 0]
DRAWN = dict(
    taxi_a=dict(side=[PX(q) for q in ([(703, 148), (860, 146), (935, 151), (988, 165), (1044, 200), (1180, 312), (1192, 405), (774, 405)], [(369, 151), (650, 146), (702, 401), (369, 396)], [(189, 386), (205, 322), (245, 246), (298, 178), (340, 155), (353, 153), (353, 396), (200, 396)])], back=[HALF([(0, 1.335), (.43, 1.335), (.472, 1.31), (.545, 1.02), (.545, .925), (0, .925)])]),
    taxi_b=dict(side=[PX(q) for q in ([(766, 78), (800, 76), (880, 84), (960, 104), (1040, 138), (1130, 188), (1205, 230), (1226, 260), (1230, 350), (920, 344), (806, 331)], [(321, 94), (400, 80), (500, 71), (600, 66), (652, 66), (702, 327), (600, 324), (450, 316), (346, 305)], [(186, 113), (200, 102), (250, 96), (301, 93), (329, 300), (266, 300), (240, 272), (208, 205)])],
        front=[HALF([(0, 1.435), (.583, 1.418), (.668, 1.233), (.712, 1.014), (0, 1.026)])], back=[HALF([(0, 1.440), (.50, 1.430), (.555, 1.415), (.610, 1.30), (.615, 1.215), (.57, 1.108), (0, 1.088)])]),
    sedan=dict(side=[PX(q) for q in ([(808, 58), (940, 63), (1030, 84), (1130, 133), (1220, 186), (1292, 234), (1302, 262), (1292, 340), (1000, 337), (855, 328)], [(316, 176), (380, 118), (430, 73), (460, 60), (560, 52), (700, 48), (729, 58), (744, 120), (766, 322), (600, 324), (450, 316), (328, 306), (318, 270)])],
        front=[HALF([(0, 1.458), (.595, 1.447), (.678, 1.233), (.712, 1.018), (0, 1.026)])], back=[HALF([(0, 1.482), (.55, 1.477), (.603, 1.45), (.645, 1.317), (.667, 1.172), (0, 1.163)])]),
    van=dict(side=[PX([(810, 38), (830, 30), (950, 36), (1060, 53), (1130, 93), (1220, 153), (1292, 207), (1290, 235), (1268, 255), (1264, 340), (900, 334), (864, 320), (848, 290), (823, 170)])], front=[HALF([(0, 1.496), (.605, 1.477), (.67, 1.267), (.696, 1.05), (.69, 1.030), (0, 1.027)])]))
OPEN = [('taxi_a', 'side'), ('taxi_a', 'back')]      # this scan has open holes there: the sheet follows the frame round them
SPLIT = dict(taxi_b=((-.30, .10, .042), (-1.00, .05, .020)))      # pillars the scan took for glass: y at z = 1.2, lean, half width
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit/cars'); S = .004; A0, Z0 = -2.2, .6; NA, NZ = 1100, 330; OUT = {}; prev = []
def outline(m):      # marching round a smooth field: ordered points of the .5 level
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; cs = plt.contour(m, [.5]); L = max((s for s in cs.allsegs[0]), key=len); plt.close('all'); return L
def rounded(m, r):      # hull of the pane with its corners rounded to r pixels
    p = np.argwhere(m); h = p[ConvexHull(p).vertices]; im = Image.new('L', (m.shape[1], m.shape[0])); ImageDraw.Draw(im).polygon([(int(b), int(a)) for a, b in h], fill=1); k = np.array(im) > 0; i = edt(k) > r; return (edt(~i) <= r) if i.any() else k
def fit(U, d):
    w = np.ones(len(d), bool); c0, s = U.mean(0), np.ptp(U, axis=0) / 2; f = lambda P: (lambda p: np.stack([np.ones(len(p)), p[:, 0], p[:, 1], p[:, 0] ** 2, p[:, 1] ** 2, p[:, 0] * p[:, 1]], 1))((P - c0) / s)
    for _ in range(8): c = np.linalg.lstsq(f(U[w]), d[w], rcond=None)[0]; e = np.abs(f(U) @ c - d); w = e < max(.006, 2 * np.median(e[w]))
    return dict(c=c.tolist(), c0=c0.tolist(), s=s.tolist(), err=round(float(np.median(e)), 4))
for n in ('sedan', 'taxi_a', 'taxi_b', 'van'):
    z = np.load(f'{K}/X_{n}_points.npz'); M, Q = z['M'].reshape(-1, 3), z['Q'].reshape(-1, 3); G = np.load(f'{K}/X_{n}_field.npy').ravel(); M = M - [.042 if n == 'taxi_a' else 0, 0, 0]; ok = ~np.isnan(M[:, 0]) & (M[:, 2] > .7); M, Q, G = M[ok], Q[ok], G[ok]; OUT[n] = []
    for kind in ('side', 'front', 'back'):
        if kind == 'side': k = np.abs(Q[:, 0]) > .55; k &= np.abs(M[:, 0]) > .45; U, d = M[k][:, 1:], np.abs(M[k][:, 0])
        else: s = 1 if kind == 'front' else -1; k = (M[:, 1] * s > (.1 if s > 0 else .6)) & (Q[:, 1] * s > .2) & (np.abs(Q[:, 0]) < .72); U, d = np.stack([np.abs(M[k][:, 0]), M[k][:, 2]], 1), M[k][:, 1]
        g = G[k]; ij = np.stack([(U[:, 1] - Z0) / S, (U[:, 0] - A0) / S], 1).astype(int); ij = ij.clip(0, (NZ - 1, NA - 1)); gl, al = np.zeros((NZ, NA)), np.zeros((NZ, NA)); np.add.at(gl, tuple(ij.T), g > .5); np.add.at(al, tuple(ij.T), 1); f = gf(gl, 2.5) / (gf(al, 2.5) + .02)
        if kind != 'side': c = int(-A0 / S); f[:, c - 1 - np.arange(c - 1)] = f[:, c + np.arange(c - 1)]
        zz, aa = np.mgrid[0:NZ, 0:NA] * S; zz += Z0; aa += A0; drawn = DRAWN.get(n, {}).get(kind); m = f > .5
        if kind == 'side': m &= ~np.any([np.abs(aa - y0 - (1.2 - zz) * le) < w for y0, le, w in SPLIT.get(n, ())], 0) if n in SPLIT else True
        if drawn: im = Image.new('L', (NA, NZ)); [ImageDraw.Draw(im).polygon([((a - A0) / S, (b - Z0) / S) for a, b in q], fill=1) for q in drawn]; m = np.array(im) > 0
        i = edt(m) > 6; m = edt(~i) <= 6; l, nl = label(m)
        for q in range(1, nl + 1):
            r = l == q
            if r.sum() * S * S < (.025 if kind == 'side' else .12): continue
            if kind != 'side' and not r[:, int(-A0 / S)].any(): continue
            rr = rounded(r, 6 if kind == 'side' else 9); sf = gf(rr.astype(float), 1.5); L = outline(sf); P = np.stack([A0 + (L[:, 0] + .5) * S, Z0 + (L[:, 1] + .5) * S], 1); u = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; t = np.linspace(0, u[-1], int(u[-1] / .012))[:-1]; P = np.stack([np.interp(t, u, P[:, a]) for a in (0, 1)], 1)
            ins = (rr & ~(edt(rr) > 6) | ((edt(~rr) < 8) & ~rr))[tuple(ij.T)] if (n, kind) in OPEN else rr[tuple(ij.T)] & (g > .5); 
            if (n, kind) in OPEN: b = (U / .03).astype(int); b = b[:, 0] * 10000 + b[:, 1]; _, b = np.unique(b, return_inverse=True); sg_ = -1 if kind == 'back' else 1; top = np.full(b.max() + 1, -9.); np.maximum.at(top, b, d * sg_); ins &= d * sg_ > top[b] - .010
            F = fit(U[ins], d[ins]); OUT[n].append(dict(kind=kind, poly=np.round(P, 4).tolist(), fit=F, fill=round(float(r.sum() / rr.sum()), 2))); print(n, kind, 'y/x', P[:, 0].min().round(2), P[:, 0].max().round(2), 'z', P[:, 1].min().round(2), P[:, 1].max().round(2), 'fill', OUT[n][-1]['fill'], 'err', F['err'])
        im = Image.fromarray((np.dstack([al > 0, f.clip(0, 1), 0 * f]) * np.array([90, 255, 0])).astype('uint8')[::-1]); dr = ImageDraw.Draw(im); [dr.line([((a - A0) / S, NZ - (b - Z0) / S) for a, b in w['poly'] + w['poly'][:1]], fill=(255, 255, 255), width=2) for w in OUT[n] if w['kind'] == kind]; prev.append(im)
json.dump(OUT, open(K + '/windows.json', 'w'))
if len(sys.argv) > 1: im = Image.new('RGB', (NA * 3, NZ * 4)); [im.paste(p, ((i % 3) * NA, i // 3 * NZ)) for i, p in enumerate(prev)]; im.resize((NA * 2, NZ * 8 // 3)).save(sys.argv[1])

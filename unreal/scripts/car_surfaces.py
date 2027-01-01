"""What each point of a car is made of, worked out from its place on the car and its old colour: paint, glass, lamps, plastic, metal wheel -> kit/cars/X_<name>_seg.png (R paint, G glass, B lamp) and a cleaned X_<name>_base.png without the painted-in shine.
Blender -b -P blender/cars_points.py      then      python3 scripts/car_surfaces.py [check folder]"""
import numpy as np, os, sys
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, binary_opening, binary_closing, distance_transform_edt, median_filter
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit/cars'); N = 2048
# outlines of the lamps as seen in the two check views of carview (pixels of a 900 x 640 picture); both sides of the car use the same outline
def px(row, col, pts): return [((a - 562.67 * col) * 1.5995, (b - 400 * row) * 1.5995) for a, b in pts]
LAMPS = dict(sedan=(px(0, 0, [(180, 165), (215, 159), (270, 170), (294, 206), (245, 214), (179, 209)]), px(0, 1, [(866, 109), (889, 107), (903, 150), (906, 219), (844, 222), (847, 165), (853, 125)])),
    taxi_b=(px(1, 0, [(154, 555), (170, 539), (215, 539), (262, 559), (296, 590), (311, 621), (270, 619), (215, 606), (170, 581)]), px(1, 1, [(893, 484), (911, 489), (931, 545), (936, 599), (849, 589), (847, 560), (864, 520), (879, 495)])),
    taxi_a=(px(2, 0, [(199, 994), (303, 997), (308, 1031), (235, 1044), (204, 1042)]), px(2, 1, [(843, 1017), (892, 1011), (891, 1071), (843, 1077)])),
    van=(px(3, 0, [(180, 1352), (189, 1334), (215, 1329), (246, 1339), (276, 1364), (300, 1406), (240, 1402), (200, 1387), (182, 1367)]), px(3, 1, [(850, 1249), (880, 1242), (901, 1264), (909, 1330), (907, 1432), (848, 1426)])),
    truck=(px(4, 0, [(99, 1696), (150, 1698), (292, 1733), (307, 1776), (160, 1790), (99, 1777)]), None))
WAIST = dict(sedan=.985, taxi_b=.97, taxi_a=.86, van=1.02, truck=1.35); HALF = dict(sedan=2.13, taxi_b=2.02, taxi_a=1.86, van=2.025, truck=2.95)
def seen(X, Y, Z, e, t):      # where a point falls in the check view
    e, t = np.array(e), np.array(t); f = t - e; f /= np.linalg.norm(f); rt = np.cross(f, (0, 0, 1)); rt /= np.linalg.norm(rt); up = np.cross(rt, f); q = np.stack([X, Y, Z], -1) - e; k = np.maximum(q @ f, .05); return 450 + 950 * (q @ rt) / k, 320 - 950 * (q @ up) / k
def within(u, v, poly):
    c = np.zeros(u.shape, bool)
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]): hit = ((y0 > v) != (y1 > v)) & (u < x0 + (v - y0) / ((y1 - y0) or 1e-9) * (x1 - x0)); c ^= hit
    return c
step = lambda a, lo, hi: np.clip((a - lo) / (hi - lo), 0, 1)
for n, L in LAMPS.items():
    z = np.load(R + f'/X_{n}_points.npz'); M, Q = z['M'], z['Q']; ok = ~np.isnan(M[..., 0]); x, y, h = [np.nan_to_num(M[..., i]) for i in range(3)]; d = np.array(Image.open(f'{R}/X_{n}_diff.png').convert('RGB')) / 255.; m = np.array(Image.open(f'{R}/X_{n}_mr.png').convert('RGB')) / 255.; r, g, b = d[..., 0], d[..., 1], d[..., 2]; lum = d @ (.3, .6, .1); sat = (d.max(2) - d.min(2)) / (d.max(2) + .02)
    H = HALF[n]; a = np.abs(x); red = (r > 1.15 * g) & (r > .22) & (g < 1.25 * b); front = ok & (y > H - .85) & (Q[..., 1] > -.2) & within(*seen(a, y, h, (1.6, H + 1.4, 1.15), (.25, H - .5, .6)), L[0]); rear = ok & (y < -H + .75) & (Q[..., 1] < .2) & within(*seen(a, y, h, (1.9, -H - 1.2, 1.2), (.25, -H + .5, .7)), L[1]) if L[1] else np.zeros_like(ok)
    lamp = front | rear; wheel = (h < .66) & (np.abs(Q[..., 0]) > .5) & (a > .55) & (np.min([np.hypot(y - w, h - .31) for w in z['W']], 0) < .31) if 'W' in z else np.zeros_like(ok)
    paint = (red if 'taxi' in n else ((m[..., 2] > .40) & (lum > .2)) | ((lum > .34) & (sat < .10) & (m[..., 1] < .40) & (h < 1.0) & ~((y < -1.45) & (h < .68))) if n == "sedan" else (lum > .52) & (sat < .12) & (m[..., 1] < .30)) & ok & ~lamp & ~wheel
    if n == 'sedan': paint |= ok & (y < -1.55) & (Q[..., 1] < -.25) & (h > .66) & (h < 1.06) & (a < .74) & ~lamp & (lum > .08)      # boot lid
    shield = ok & (Q[..., 1] > .35) & (Q[..., 2] > .2) & (h > 1.14) & (h < 1.74) & (y < 1.3) & (y > .2) & (a < .72) if n == 'van' else np.zeros_like(ok); paint &= ~shield
    glass = ok & ~paint & ~lamp & (h > WAIST[n]) & (m[..., 1] < .24) & (lum > .10) & (sat < .25) & (np.abs(y) < 2.0)
    if n in ('van', 'truck', 'sedan'): glass &= (g >= r - .004)
    glass |= shield & (lum > .12)
    i = distance_transform_edt(~ok, return_distances=False, return_indices=True); wide = lambda k: k[i[0], i[1]]      # masks run on past the edge of every patch of the picture, so no seam shows
    clean = lambda k: gf(binary_closing(binary_opening(wide(k), iterations=2), iterations=4).astype('f'), 1.2)
    S = np.dstack([gf(binary_closing(binary_opening(wide(paint), iterations=1), iterations=7).astype('f') * ~wide(lamp | wheel | shield), 1.2), clean(glass), clean(lamp)]); Image.fromarray((S * 255).astype('uint8')).save(f'{R}/X_{n}_seg.png')
    lin = (d ** 2.2)[i[0], i[1]]; ll = lin @ (.3, .6, .1); k = S[..., 0] > .5; w = gf(k.astype('f'), 14) + 1e-4; near = gf(np.where(k, ll, 0), 14) / w; rel = np.clip(ll / (near + 1e-4), .25, 1.06); med = np.median(lin[k & ok], 0); LA = S[..., 2:]; seams = np.where(rel > .90, 1., rel / .90) ** 1.4; flat = med * seams[..., None]; B = lin * (1 - S[..., :1]) + flat * S[..., :1]
    rs = np.random.default_rng(3); q3 = lambda f: np.sin(x * f + 1.3 * np.sin(y * f * .7)) * np.sin(y * f * 1.1 + h * f * .6) * np.sin(h * f * 1.3 + 2); cloud = .5 + .25 * q3(5) + .20 * q3(13) + .15 * q3(31); W_ = z['W']; arch = np.exp(-np.min([np.hypot(y - w, h - .35) for w in W_], 0) ** 2 / .12) * (h < .9)
    dirt = np.clip((np.clip((.85 - h) / .65, 0, 1) ** 1.6 * .75 + .45 * arch + .05 * np.clip(Q[..., 2], 0, 1)) * (.35 + 1.0 * cloud), 0, 1); dirt = np.where(ok, dirt, 0)[i[0], i[1]]; sp = gf((rs.random((N, N)) > .9992).astype('f'), 1.0) * 6 * dirt; Image.fromarray((np.dstack([np.clip(dirt * .8 + sp, 0, 1), np.where(wide(wheel), m[..., 1], np.clip(m[..., 1] * .5 + .33, .42, .9)), m[..., 2] * wide(wheel)]) * 255).astype('uint8')).save(f'{R}/X_{n}_surf.png')      # bumpers and trims are plastic, only wheels are metal
    if n != 'truck': B = B * np.where(wide(wheel), 1, 1 - .5 * (1 - S[..., :3].max(2)))[..., None]      # black plastic is darker than the picture had it
    B = B * (1 - LA) + np.clip(B ** 1.7 * 1.25, 0, 1) * LA      # deeper lamps: the bright parts stay, the milky ones go
    Image.fromarray((np.clip(B, 0, 1) ** (1 / 2.2) * 255).astype('uint8')).save(f'{R}/X_{n}_base.png'); print(n, 'paint', round(float(k.mean()), 3), 'glass', round(float((S[..., 1] > .5).mean()), 3), 'lamp', round(float((S[..., 2] > .5).mean()), 4), 'colour', np.round(med, 2))

# tyre: rings and ticks on the side, zigzag cuts in the tread, dust in the low parts; u = a sixth of the way round, v = 0.33 m from the rim over the tread
K = 1024; v, u = np.mgrid[0:K, 0:K] / K; rs = np.random.default_rng(2); T = 2 * np.pi; nz = lambda q: (lambda a: a / a.std())(gf(rs.standard_normal((K, K)), q, mode='wrap')); tread = step(v, .30, .32) * step(-v, -.97, -.95); shoulder = np.exp(-((v - .285) / .03) ** 2)
ring = sum(np.exp(-((v - c) / w) ** 2) for c, w in ((.045, .006), (.06, .004), (.13, .005), (.21, .005))); ticks = (np.sin(T * u * 60) > .2) * shoulder; cut = ((u * 12 + .18 * np.sin(T * v * 6)) % 1 < .10) * tread; block = ((u * 10) % 1 > .06) * ((v > .09) & (v < .12)) * .0; h_ = ring * .6 + ticks * .7 - cut * 1.6 + .05 * nz(1.2); h_ = gf(h_, .8, mode='wrap'); dust = np.clip(.30 + .22 * nz(40) + .12 * nz(8) + .35 * cut + .25 * tread, 0, 1)
g_ = lambda a: (np.roll(h_, -1, a) - np.roll(h_, 1, a)) * 1.6; nn = np.dstack((-g_(1), -g_(0), np.ones_like(h_))); nn /= np.linalg.norm(nn, axis=2)[..., None]; col = np.array((.020, .020, .021)) * (1 - dust[..., None] * .55) + np.array((.115, .098, .075)) * dust[..., None] * .55
Image.fromarray((np.clip(col, 0, 1) ** (1 / 2.2) * 255).astype('uint8')).save(R + '/car_tyre_diff.png'); Image.fromarray(((nn * .5 + .5) * 255).astype('uint8')).save(R + '/car_tyre_nor.png'); Image.fromarray((np.dstack((1 - .6 * cut, .72 + .18 * dust - .1 * ring.clip(0, 1), np.zeros((K, K)))).clip(0, 1) * 255).astype('uint8')).save(R + '/car_tyre_mr.png')

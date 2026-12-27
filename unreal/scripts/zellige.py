# Paints the R2 zellige dado (1.97 m x 1.86 m): lozenge field, blue bands, palmette frieze.
# Writes colour, DirectX normal and roughness maps to unreal/textures.   python3 unreal/scripts/zellige.py
import numpy as np, os
from PIL import Image
OUT = os.path.join(os.path.dirname(__file__), '..', 'textures'); W, H = 1.97, 1.86; NX = 4096; NY = 4096
y, x = np.mgrid[0:NY, 0:NX].astype(np.float32); x = (x + .5) / NX * W; y = (y + .5) / NY * H   # metres, y down from the top
def h(a, b, s): return np.modf(np.abs(np.sin(a * 12.9898 + b * 78.233 + s * 37.7) * 43758.547))[0]
GREEN, COB, OCH, INK, WHITE, SKY = [np.array(c, np.float32) / 255 for c in ((38, 98, 66), (38, 58, 128), (196, 134, 34), (34, 34, 44), (214, 205, 184), (92, 120, 165))]
GROUT = np.array((186, 176, 154), np.float32) / 255
col = np.tile(GROUT, (NY, NX, 1)); d = np.zeros((NY, NX), np.float32); tid = np.zeros((NY, NX), np.float32)
def put(mask_d, c, ident, soft=.0016):
    """mask_d: signed distance in metres, positive inside the tile."""
    m = mask_d > 0; col[m] = (c[m] if c.ndim == 3 else c); d[m] = np.clip(mask_d[m] / soft, 0, 1); tid[m] = (ident[m] if np.ndim(ident) else ident)
# lozenge field
LW, LH = .082, .116; fx0, fy0 = .13, .30; u = (x - fx0) / LW; v = (y - fy0) / LH; a, b = u + v, u - v; ca, cb = np.floor(a), np.floor(b); fa, fb = a - ca, b - cb
e = np.minimum(np.minimum(fa, 1 - fa), np.minimum(fb, 1 - fb)) * LW * LH / np.hypot(LW, LH)
r = h(ca, cb, 1); pick = ((ca + 2 * cb) % 4).astype(int); pal = np.stack([GREEN, OCH, GREEN * 1.15, COB]); c = pal[pick]; c = np.where((r > .93)[..., None], INK, c); c = np.where((r < .05)[..., None], WHITE, c); c = np.where(((r > .05) & (r < .12))[..., None], COB, c)
field = (x > fx0) & (y > fy0); put(np.where(field, e - .0066, -1), c, ca * 7 + cb * 13)
# white strapwork between lozenges, small eight-point stars at the crossings
put(np.where(field, np.minimum(e, .0066 - e) - .0007, -1), WHITE, np.floor(a * 1.0) + np.floor(b) * 3 + (fa < .5) * 5)
du = (np.abs(a - np.round(a))), (np.abs(b - np.round(b))); sx = (a - np.round(a) + b - np.round(b)) / 2 * LW; sy = (a - np.round(a) - (b - np.round(b))) / 2 * LH
star = np.maximum(.0095 - np.maximum(np.abs(sx), np.abs(sy)), .0095 - (np.abs(sx) + np.abs(sy)) / 1.4142); put(np.where(field, star, -1), np.where((h(np.round(a), np.round(b), 4) > .5)[..., None], COB, INK), np.round(a) * 3 + np.round(b))
# bands: tiles along the run, with joints
def band(horizontal, p0, p1, colour, tile=.075, lim=(0, 9)):
    s, t = (x, y) if horizontal else (y, x); k = np.floor(s / tile); f = s - k * tile; m = (t > p0) & (t < p1) & (s > lim[0]) & (s < lim[1])
    put(np.where(m, np.minimum(np.minimum(f, tile - f) - .0010, np.minimum(t - p0, p1 - t) - .0010), -1), colour, k + p0 * 991)
band(True, .0, .034, COB); band(True, .034, .205, WHITE, .092); band(True, .205, .240, COB); band(True, .240, .272, WHITE, .10, (.05, 9)); band(True, .272, .296, COB, .075, (.10, 9))
band(False, .0, .024, COB, .075, (.24, 9)); band(False, .100, .124, COB, .075, (.272, 9)); band(False, .024, .100, WHITE, .092, (.24, 9))
# palmettes in the frieze, small lozenges down the side strip
P = .092; k = np.floor(x / P); px = x - (k + .5) * P; py = y - .118
def leaf(px, py, s=1.0):
    X, Y = px / s, py / s; body = .024 - np.hypot(X * (1 + .9 * np.clip(-(Y + .012) / .04, 0, 1)), (Y + .004) * .72); lobes = .0125 - np.hypot(np.abs(X) - .020, Y - .006); tip = .010 - (np.abs(X) * 1.9 + np.abs(Y + .044) * .55); foot = np.minimum(.0055 - np.abs(X), .017 - np.abs(Y - .036)); base = np.minimum(.017 - np.abs(X), .005 - np.abs(Y - .052))
    return np.maximum.reduce([body, lobes, tip, foot, base]) * s
cc = np.stack([COB, OCH, GREEN, INK, OCH, COB])[(k % 6).astype(int)]; m = (y > .036) & (y < .203); put(np.where(m, leaf(px, py), -1), cc, k + 500)
k2 = np.floor((y - .27) / .115); qy = y - .27 - (k2 + .5) * .115; qx = x - .062; put(np.where(y > .30, .024 - (np.abs(qx) * .95 + np.abs(qy) * .62), -1), np.stack([GREEN, OCH, COB])[(k2 % 3).astype(int)], k2 + 900)
# glaze: hand-cut variation, chips, dirt in the joints
rng = np.random.default_rng(3)
def noise(n, seed):
    g = np.random.default_rng(seed).random((n + 1, n + 1)).astype(np.float32); return np.asarray(Image.fromarray(g).resize((NX, NY), Image.BICUBIC))
f = sum(noise(8 * 2 ** i, i) / 2 ** i for i in range(7)) / 1.98
val = .92 + .42 * h(tid, tid * .37, 2); hue = (h(tid, tid * .7, 5) - .5) * .10
tile = d > .02; col = np.where(tile[..., None], np.clip(col * val[..., None] + hue[..., None] * np.array([1, .2, -1], np.float32) * .5, 0, 1), col)
chip = ((f > .66) & (h(tid, tid * .9, 21) > .9)) & tile; col[chip] = GROUT * .82; d[chip] *= .25
col *= (.80 + .34 * f)[..., None]; col *= (1 - .30 * np.clip((y / H - .72) / .28, 0, 1) * (f * 1.4))[..., None]
rough = np.where(tile & ~chip, .16 + .22 * h(tid, tid * .2, 8) + .25 * np.clip(f - .45, 0, 1), .85)
hgt = d * .0014 + (f - .5) * .001; pxm = W / NX; gy, gx = np.gradient(hgt, H / NY, pxm)
gx = gx * .55 + np.where(tile, (h(tid, tid * .1, 11) - .5) * .09, 0); gy = gy * .55 + np.where(tile, (h(tid, tid * .3, 12) - .5) * .09, 0)
n = np.stack([-gx, -gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)   # y down = DirectX green
sv = lambda a, nm: Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, nm))
sv(col, 'zellige_diff.png'); sv(n * .5 + .5, 'zellige_nor_dx.png'); sv(np.stack([np.where(tile, 1, .7), rough, 0 * rough], -1), 'zellige_arm.png')

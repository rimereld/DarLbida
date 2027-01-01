# The ground of the streets -> textures/street_*     python3 scripts/street_textures.py
# street_pave2: pressed cement tiles of 33 cm with the octagon pattern of Casablanca's pavements (references/C4.jpg), 2.64 m; street_wear: what years do to a road, 16 m (R tar over cracks and joints, G smooth repairs, B stains)
import numpy as np, os
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc
N = 2048; r = np.random.default_rng(11); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures'); y, x = np.mgrid[0:N, 0:N] / N
def nz(s): g = gf(r.standard_normal((N, N)), s, mode='wrap'); return g / g.std()
def png(n, a): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('uint8')).save(f'{OUT}/street_{n}.png')
srgb = lambda s: np.where(s < .0031308, s * 12.92, 1.055 * np.clip(s, 1e-6, 1) ** (1 / 2.4) - .055); smooth = lambda a, lo, hi: np.clip((a - lo) / (hi - lo), 0, 1)
def nor(h, k): gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; n = np.dstack((-gx, -gy, np.ones_like(h))); return n / np.linalg.norm(n, axis=2)[..., None] * .5 + .5
# ---------------- pavement
K = 8; wob = .00035; X, Y = x + wob * nz(30), y + wob * nz(30); i, j = np.floor(X * K).astype(int) % K, np.floor(Y * K).astype(int) % K; u, v = X * K % 1 - .5, Y * K % 1 - .5; px_ = K / N      # one pixel in tile units
oct_ = lambda a, b: np.maximum(np.maximum(np.abs(a), np.abs(b)), (np.abs(a) + np.abs(b)) / 2 ** .5); line = lambda d, w: 1 - smooth(np.abs(d), w * .5, w * .5 + 1.5 * px_)
ua, va = np.abs(u), np.abs(v); o = oct_(u, v); W = .020; g = line(o - .285, W)      # octagon, and the star arms that join it to the next tiles
c = oct_(ua - .5, va - .5); g = np.maximum(g, line(c - .175, W))
for a, b in ((ua, va), (va, ua)): g = np.maximum(g, line(a - .118, W) * (b > .285) * (b < .5)); 
joint = np.maximum(smooth(ua, .5 - .011, .5 - .006), smooth(va, .5 - .011, .5 - .006)); edge = np.maximum(ua, va); tone = r.normal(1, .08, (K, K))[j, i]; warm = r.normal(0, .030, (K, K))[j, i]; lev = r.normal(0, .5, (K, K)); tx, ty = r.normal(0, 1.5, (K, K))[j, i], r.normal(0, 1.5, (K, K))[j, i]
worn = smooth(nz(60) + .5 * nz(14), .3, 1.8); g = g * (1 - .75 * worn)      # pattern walked smooth here and there
chip = smooth(nz(5) + 1.5 * smooth(edge, .44, .5), 2.1, 2.5) * smooth(edge, .36, .44); crack = np.zeros((N, N))
for _ in range(17):      # broken tiles
    a, b = r.integers(K, size=2); p = np.array([a + r.uniform(.1, .9), b + 0.]); q = np.array([a + r.uniform(.1, .9), b + 1.]); p, q = (p, q) if r.random() < .5 else (p[::-1] * 0 + (a, b + r.uniform(.1, .9)), q * 0 + (a + 1, b + r.uniform(.1, .9))); t = np.linspace(0, 1, 900); w = np.cumsum(r.standard_normal(900)); w = (w - t * w[-1]) * .0025; l = p + (q - p) * t[:, None] + np.c_[w, w[::-1]]; ij = (l / K * N).astype(int) % N; crack[ij[:, 1], ij[:, 0]] = 1
crack = np.clip(gf(crack, 1.1, mode='wrap') * 3.2, 0, 1); sand = nz(.8) * .5 + nz(1.8) * .5; grit = (gf((r.random((N, N)) > .985).astype(float), .8, mode='wrap') * 3).clip(0, 1); gro = np.clip(np.maximum.reduce([g, joint, crack, chip * .8]), 0, 1); dirt = np.clip(gf(gro, 5, mode='wrap') * .9 + .25 * nz(50) + .12 * nz(12), 0, 1)
gum = np.zeros((N, N))
for _ in range(34): cx, cy, R = r.integers(N), r.integers(N), r.uniform(6, 15); d = np.hypot((np.arange(N) - cx + N // 2) % N - N // 2, 0)[None, :] ** 2 + ((np.arange(N) - cy + N // 2) % N - N // 2)[:, None] ** 2; gum = np.maximum(gum, 1 - smooth(np.sqrt(d) + 1.5 * nz(6)[0:1, :] * 0, R - 2, R))
col = np.array((.300, .272, .232)) * (tone * (1 + .085 * sand + .03 * nz(25)))[..., None] * np.dstack([1 + warm, np.ones((N, N)), 1 - warm]); col *= (1 - .10 * grit)[..., None]; col = col * (1 - .42 * dirt[..., None]); col = col * (1 - gro[..., None] * .72) + np.array((.060, .050, .038)) * gro[..., None] * .72; col = col * (1 - .55 * gum[..., None]) + .035 * gum[..., None] * .55; LOST = np.zeros((K, K)); LOST[5, 6] = 1; lost = gf(LOST[j, i], .8, mode='wrap') * (1 - joint); fill = np.array((.215, .205, .190)) * (1 + .16 * sand + .09 * nz(18))[..., None]; fill[..., 2] *= .97; col = col * (1 - lost[..., None]) + fill * lost[..., None]      # lost tiles, filled with cement by hand
png('pave2_diff', srgb(col))
h = -1.6 * np.clip(g, 0, 1) - 2.6 * joint - 2. * crack - 2.2 * chip + .16 * sand + gf(lev[j, i] * 1.6, .8, mode='wrap') + (u * tx + v * ty) * 7 * (1 - joint) + .25 * gum; h = h * (1 - lost) + (-1.6 + .5 * nz(22) + .35 * sand) * lost; png('pave2_nor_dx', nor(gf(h, .7, mode='wrap'), 1.05)); png('pave2_arm', np.dstack((1 - .55 * gf(gro, 2, mode='wrap'), .80 + .08 * dirt - .20 * worn * (1 - gro) + .03 * sand - .15 * gum, np.zeros((N, N)))))
# ---------------- road wear, 16 m
def walk(p, a, n, turn, step=1.):      # wandering line
    L = [p]
    for _ in range(n): a += r.normal(0, turn); p = (p[0] + step * np.cos(a), p[1] + step * np.sin(a)); L.append(p)
    return np.array(L), a
def draw(M, L, v=1.): q = np.round(L).astype(int) % N; M[q[:, 1], q[:, 0]] = v
fine, seal = np.zeros((N, N)), np.zeros((N, N))
for _ in range(26):
    L, a = walk(tuple(r.random(2) * N), r.choice([0, np.pi / 2]) + r.normal(0, .35), int(r.uniform(200, 1100)), .045); draw(fine, L)
    for _ in range(r.integers(1, 5)): k = r.integers(len(L)); draw(fine, walk(tuple(L[k]), a + r.choice([-1, 1]) * r.uniform(.6, 1.5), int(r.uniform(40, 300)), .07)[0])
for _ in range(7): draw(seal, walk(tuple(r.random(2) * N), r.choice([0, np.pi / 2]) + r.normal(0, .12), int(r.uniform(500, 1800)), .016)[0])
tar = np.maximum(smooth(gf(seal, 3.2, mode='wrap') * 8 + .05 * nz(4), .45, .75), np.clip(gf(fine, .7, mode='wrap') * 1.9, 0, 1) * .85)
blob = nz(85) + .35 * nz(18) + .10 * nz(5); rep = smooth(blob, 1.25, 1.33)
for _ in range(4): cx, cy, w, l = *r.random(2), r.uniform(.05, .11), r.uniform(.08, .22); d = np.maximum(np.abs((x - cx + .5) % 1 - .5) - w / 2, np.abs((y - cy + .5) % 1 - .5) - l / 2) + .0016 * nz(7); rep = np.maximum(rep, 1 - smooth(d, 0, .0014)); tar = np.maximum(tar, (1 - smooth(np.abs(d), .0012, .0030)) * .8)
st = np.zeros((N, N))
for _ in range(90): cx, cy, R = *r.random(2), r.uniform(.002, .016) ; d = np.hypot((x - cx + .5) % 1 - .5, (y - cy + .5) % 1 - .5) + .0018 * nz(9 if R > .006 else 4) if _ < 24 else np.hypot((x - cx + .5) % 1 - .5, (y - cy + .5) % 1 - .5); st = np.maximum(st, (1 - smooth(d, R * .4, R)) * r.uniform(.35, 1))
st = np.clip(st + .28 * smooth(nz(40) + .5 * nz(10), .6, 2.2), 0, 1); png('wear_disp', np.dstack((tar, rep, st)))

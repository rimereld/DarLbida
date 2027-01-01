# What years do to walls and painted metal -> textures/street_age_disp.png (R where paint or plaster comes off first, G hairline cracks, B grime and finger marks; 2.6 m), street_agewall_nor_dx.png (trowel, lumps, cracks, edges of old repairs), street_agemetal_nor_dx.png (dents, runs in the paint, rust pits)     python3 scripts/worn_textures.py
import numpy as np, os
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
N = 2048; r = np.random.default_rng(29); T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures/street_'); y, x = np.mgrid[0:N, 0:N]
def nz(s): g = gf(r.standard_normal((N, N)).astype('f4'), s, mode='wrap'); return g / g.std()
def warp(a, k, s): dx, dy = (nz(s) * k).astype(int), (nz(s) * k).astype(int); return a[(y + dy) % N, (x + dx) % N]
sat = lambda a: np.clip(a, 0, 1); save = lambda n, a: Image.fromarray((sat(a) * 255 + .5).astype('uint8')).save(T + n)
def nor(h, k): gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; n = np.dstack((-gx, -gy, np.ones_like(h))); return n / np.linalg.norm(n, axis=2)[..., None] * .5 + .5
rank = lambda a: (np.argsort(np.argsort(a[::4, ::4].ravel())).reshape(N // 4, N // 4) / (N // 4) ** 2)
def even(a): q = np.quantile(a[::8, ::8], np.linspace(0, 1, 65)); return np.interp(a, q, np.linspace(0, 1, 65))      # every value equally common, so that a threshold is a share of the surface
chip = even(nz(95) + .8 * nz(34) + .55 * nz(12) + .33 * nz(4.5) + .16 * nz(1.8))
# cracks: borders of warped cells, only where the wall moves
pts = r.random((46, 2)) * N; d1, d2 = np.full((N, N), 1e9, 'f4'), np.full((N, N), 1e9, 'f4'); wx, wy = x + 26 * nz(60) + 7 * nz(14) + 2 * nz(4), y + 26 * nz(60) + 7 * nz(14) + 2 * nz(4)
for px, py in pts: d = np.hypot((wx - px + N / 2) % N - N / 2, (wy - py + N / 2) % N - N / 2).astype('f4'); m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); d1 = np.where(m, d, d1)
crack = sat(1.5 - (d2 - d1) * .75) * sat(nz(120) * 1.6 + .15) * sat(.75 + .5 * nz(20))
grime = even(nz(140) + .9 * nz(45) + .5 * nz(16)) ** 1.6 * .75
for _ in range(150):      # scuffs and drips
    cx, cy, l, a = r.integers(N), r.integers(N), int(r.uniform(20, 160)), r.choice([0, 1], p=[.6, .4]) * np.pi / 2 + r.normal(0, .25); t = np.arange(l); w = np.sin(t / l * np.pi) * r.uniform(.2, .6); q = (cx + t * np.cos(a)).astype(int) % N, (cy + t * np.sin(a) + 3 * np.sin(t / 30)).astype(int) % N
    for o in range(-1, 2): grime[(q[1] + o) % N, q[0]] = np.maximum(grime[(q[1] + o) % N, q[0]], w * (1 - .35 * abs(o)))
grime = gf(grime, .8, mode='wrap'); save('age_disp.png', np.dstack((chip, crack, grime)))
patch = sat((chip - .90) * 60); trow = warp(gf(r.standard_normal((N, N)).astype('f4'), (2.5, 30), mode='wrap'), 60, 120); trow /= trow.std()
h = 5.5 * nz(70) + 2.2 * nz(24) + .14 * trow + .30 * nz(3) + .16 * nz(1) - 2.2 * gf(crack, .8, mode='wrap') - 2.6 * gf(patch, 1.2, mode='wrap') * (1 + .15 * nz(3)); save('agewall_nor_dx.png', nor(h, .42))
dent = sum(-r.uniform(2, 7) * np.exp(-(((x - cx + N / 2) % N - N / 2) ** 2 + ((y - cy + N / 2) % N - N / 2) ** 2) / (2 * R * R)) for cx, cy, R in zip(r.integers(N, size=26), r.integers(N, size=26), r.uniform(10, 46, 26)))
h = 3.5 * nz(110) + .55 * nz(7) + .07 * nz(1.2) + dent - 1.5 * gf(patch, 1., mode='wrap') + patch * (.55 * nz(2.2) + .5 * nz(1)); save('agemetal_nor_dx.png', nor(h, .34))
Image.fromarray(np.hstack([np.array(Image.open(T + n).convert('RGB').resize((760, 760))) for n in ('age_disp.png', 'agewall_nor_dx.png', 'agemetal_nor_dx.png')])).save('/private/tmp/mallwork/age.jpg')

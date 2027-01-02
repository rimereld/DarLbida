"""Veined marble slabs like the fronts of shops in Maarif: python3 scripts/veined_marble.py -> textures/goods_marbledark_diff.jpg, goods_marblewhite_diff.jpg (tile every 2.4 m)"""
import numpy as np, os; from PIL import Image
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures', ''); N = 2048
def noise(rng, f, ax=1., ay=1.):      # periodic noise, one octave
    gx, gy = max(1, round(f * ax)), max(1, round(f * ay)); g = rng.uniform(-1, 1, (gy, gx)); y, x = np.mgrid[0:N, 0:N] / N; x, y = x * gx, y * gy; i, j = x.astype(int), y.astype(int); u, v = x - i, y - j; u, v = u * u * u * (u * (u * 6 - 15) + 10), v * v * v * (v * (v * 6 - 15) + 10); i1, j1 = (i + 1) % gx, (j + 1) % gy; i, j = i % gx, j % gy
    return (g[j, i] * (1 - u) + g[j, i1] * u) * (1 - v) + (g[j1, i] * (1 - u) + g[j1, i1] * u) * v
def fbm(rng, f, n, ax=1., ay=1.): return sum(noise(rng, f * 2 ** k, ax, ay) * .5 ** k for k in range(n))
def warp(a, dx, dy): y, x = np.mgrid[0:N, 0:N]; return a[(y + dy).astype(int) % N, (x + dx).astype(int) % N]
for name, seed, base, mid, vein, k in (('goods_marbledark', 5, (.045, .047, .050), (.17, .17, .175), (.74, .73, .70), 1.), ('goods_marblewhite', 9, (.80, .79, .765), (.66, .66, .65), (.33, .33, .335), .55)):
    r = np.random.default_rng(seed); wx, wy = fbm(r, 2, 5) * 260, fbm(r, 2, 5) * 260; y, x = np.mgrid[0:N, 0:N] / N
    flow = np.sin(2 * np.pi * (3 * x + 5 * y) + warp(fbm(r, 3, 5), wx, wy) * 7.); flow2 = np.sin(2 * np.pi * (7 * x + 4 * y) + warp(fbm(r, 4, 6), wy, wx) * 9.)
    amp = np.clip(warp(fbm(r, 2, 4), wx, wy) * 1.3 + .55, 0, 1); v1 = (1 - np.abs(flow)) ** 7 * amp; v2 = (1 - np.abs(flow2)) ** 16 * .75 * np.clip(amp + .2, 0, 1); cloud = np.clip(warp(fbm(r, 3, 6), wx * 1.5, wy) * .7 + .45, 0, 1) ** 1.6; fine = (1 - np.abs(warp(fbm(r, 6, 5), wx, wy))) ** 30 * .35
    c = np.array(base) * (1 - cloud[..., None]) + np.array(mid) * cloud[..., None]; a = np.clip((v1 + v2 + fine) * k, 0, 1)[..., None]; c = c * (1 - a) + np.array(vein) * a; c *= (1 + .05 * fbm(r, 128, 3))[..., None]
    if 'dark' in name:      # flowing bands, grey in grey, like ink in water
        px, py = (sum(noise(r, 2 * 2 ** k) * .42 ** k for k in range(4)) for _ in range(2)); q = warp(sum(noise(r, 2 * 2 ** k) * .45 ** k for k in range(5)), px * 420, py * 420); ph = 2 * np.pi * (x + 2 * y) + q * 9.; rough = fbm(r, 24, 4) * .55
        b1 = (.5 + .5 * np.sin(ph * 2 + rough)) ** 2.2; b2 = (.5 + .5 * np.sin(ph * 7 + rough * 2.2)) ** 3; b3 = (.5 + .5 * np.sin(ph * 19 + rough * 4)) ** 4; w = np.clip(.5 + warp(fbm(r, 2, 3), px * 300, py * 300), 0, 1); t = np.clip(b1 * .45 + b2 * .42 * w + b3 * .22 * (1 - w * .5), 0, 1); t = t * (.85 + .3 * fbm(r, 40, 4)); t = np.clip(t, 0, 1) ** 1.25
        c = np.array((.018, .019, .021)) * (1 - t[..., None]) + np.array((.60, .59, .57)) * t[..., None]
    s = np.clip(np.where(c < .0031308, c * 12.92, 1.055 * np.clip(c, 0, 1) ** (1 / 2.4) - .055), 0, 1); Image.fromarray((s * 255).astype('u1')).save(T + name + '_diff.jpg', quality=93)

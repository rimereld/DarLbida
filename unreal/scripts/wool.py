"""Hand-woven wool, 12 cm tile, made from scratch (no source image). python3 unreal/scripts/wool.py"""
import numpy as np, os
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures'); N, Y = 1024, 72; rng = np.random.default_rng(7)
def noise(sig):     # tiling gaussian noise, unit variance
    f = np.fft.fft2(rng.standard_normal((N, N))); k = np.fft.fftfreq(N) * N; sx, sy = sig if isinstance(sig, tuple) else (sig, sig)
    n = np.fft.ifft2(f * np.exp(-2 * (np.pi / N) ** 2 * ((k[None] * sx) ** 2 + (k[:, None] * sy) ** 2))).real; return (n - n.mean()) / n.std()
y, x = np.mgrid[0:N, 0:N] / N * Y; x = x + .16 * noise((6, 40)); y = y + .16 * noise((40, 6)); ix, iy = np.floor(x).astype(int) % Y, np.floor(y).astype(int) % Y
warp = np.abs(np.sin(np.pi * x)) ** .7; weft = np.abs(np.sin(np.pi * y)) ** .7; over = ((ix + iy) % 2 == 0)
h = np.where(over, warp * (.55 + .45 * np.abs(np.sin(np.pi * y))), weft * (.55 + .45 * np.abs(np.sin(np.pi * x))))
fz = noise((1.2, 5)) * .5 + noise((5, 1.2)) * .5; h = h + .10 * fz + .10 * noise(20); yw, yf = rng.normal(0, 1, Y), rng.normal(0, 1, Y); tone = np.where(over, yw[ix], yf[iy])
d = np.clip(.62 + .20 * (h - .6) + .045 * tone + .04 * fz + .03 * noise(60), 0, 1); Image.fromarray((np.dstack([d] * 3) * 255).astype('uint8')).save(OUT + '/wool_diff.png')
k = 3.2; gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; n = np.dstack([-gx, -gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); Image.fromarray(((n * .5 + .5) * 255).astype('uint8')).save(OUT + '/wool_nor_dx.png')
Image.fromarray((np.dstack([np.clip(.55 + .5 * h, 0, 1), np.clip(.93 - .06 * h, 0, 1), np.zeros_like(h)]) * 255).astype('uint8')).save(OUT + '/wool_arm.png')

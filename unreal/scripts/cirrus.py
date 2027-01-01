# Thin combed-out high cloud for a clear Casablanca day, made from stretched noise -> textures/cirrus2.png     python3 scripts/cirrus.py
import numpy as np, os
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates, zoom
N = 2048; r = np.random.default_rng(8)
def noise(fx, fy): g = r.random((fy, fx)); g = np.pad(g, ((0, 3), (0, 3)), 'wrap'); return zoom(g, (N / fy, N / fx), order=3)[:N, :N]
fb = lambda fx, fy, o: sum(noise(fx * 2 ** i, fy * 2 ** i) * .55 ** i for i in range(o)) / sum(.55 ** i for i in range(o))
y, x = np.mgrid[0:N, 0:N].astype(float); wx, wy = (fb(3, 3, 4) - .5) * 150, (fb(3, 3, 4) - .5) * 150; streak = fb(4, 40, 6); a = np.radians(28); u, v = (x * np.cos(a) - y * np.sin(a) + wx), (x * np.sin(a) + y * np.cos(a) + wy); s = map_coordinates(streak, [v, u], order=1, mode='mirror')
m = np.clip((fb(4, 4, 4) - .36) * 4.5, 0, 1); puff = np.clip((fb(9, 9, 6) - .60) * 5, 0, 1) * .55; c = np.clip((s - .36) * 2.6, 0, 1) ** 1.3 * (.12 + .88 * m) + puff
d = lambda t: np.clip((np.minimum(t, N - t) / N - .06) * 6, 0, 1); 
for t, ax in ((x, 1), (y, 0)): c = c * d(t) + np.roll(c, N // 2, ax) * (1 - d(t))      # no seams when it repeats
Image.fromarray((gaussian_filter(np.clip(c, 0, 1), 1.5, mode='wrap') * 255).astype('uint8')).convert('RGB').save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures', 'cirrus2.png'))

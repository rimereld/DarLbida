# Paints the textures only Lkora Mall needs: veined white marble slabs, dark marble edge, wavy escalator cladding, dotted glass.   python3 unreal/scripts/mall_textures.py
import os, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures'); g = np.random.default_rng(5)
def noise(n, cells, seed, octaves=5):      # tiling fractal noise 0..1
    r = np.random.default_rng(seed); out = np.zeros((n, n)); a = 1.
    for o in range(octaves):
        c = cells * 2 ** o
        if c > n // 2: break
        k = r.random((c, c)); y, x = np.mgrid[0:n, 0:n] * c / n; out += a * map_coordinates(k, [y, x], order=3, mode='grid-wrap'); a *= .5
    return (out - out.min()) / np.ptp(out)
def save(n, a): Image.fromarray(np.clip(a * 255, 0, 255).astype('uint8')).save(f'{OUT}/{n}', quality=93); print(n)
def normal(h, k): dx, dy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; l = np.sqrt(dx * dx + dy * dy + 1); return np.stack([-dx / l * .5 + .5, -dy / l * .5 + .5, 1 / l * .5 + .5], -1)
N = 4096; M = 4.8      # metres covered; slabs 1.2 x 0.6 m, half-bond
warp1, warp2 = noise(N, 3, 1), noise(N, 3, 2); fine, cloud = noise(N, 24, 3, 6), noise(N, 5, 4)
ppm = N / M; col = np.zeros((N, N, 3)); H = np.ones((N, N)); yy, xx = np.mgrid[0:N, 0:N]; W_, H_ = 1.2, .6
base_v = []
for s in range(3):      # three sheets of veins, cut into slabs
    y, x = np.mgrid[0:N, 0:N] / N; a = (noise(N, 2, 10 + s) - .5) * 1.1; b = (noise(N, 4, 20 + s) - .5) * .5; f = np.sin(2 * np.pi * (1 * x + 2 * y + a + b * .6) ) ; v1 = np.exp(-np.abs(f) * 26); f2 = np.sin(2 * np.pi * (3 * x - 2 * y + a * 1.6 + b)); v2 = np.exp(-np.abs(f2) * 34) * noise(N, 6, 30 + s); f3 = np.sin(2 * np.pi * (5 * x + 6 * y + b * 3 + a * 2)); v3 = np.exp(-np.abs(f3) * 22) * noise(N, 9, 40 + s) ** 2
    base_v.append((v1 * noise(N, 5, 50 + s), v2, v3, np.exp(-np.abs(f) * 5)))
rows = round(M / H_); cols = round(M / W_)
for r in range(rows):
    y0, y1 = round(r * H_ * ppm), round((r + 1) * H_ * ppm)
    for c in range(cols):
        x0 = round((c * W_ + (r % 2) * W_ / 2) * ppm); w = round(W_ * ppm); xs = np.arange(x0, x0 + w) % N; ys = np.arange(y0, min(y1, N)); s = base_v[g.integers(3)]; ox, oy = g.integers(0, N, 2); fx, fy = g.choice((-1, 1), 2)
        ix = np.ix_((oy + fy * np.arange(len(ys))) % N, (ox + fx * np.arange(w)) % N); v1, v2, v3, hal = [q[ix] for q in s]; t = g.uniform(.965, 1.02)
        tone = .80 * t + .05 * (cloud[ix] - .5) - .035 * hal; k = np.clip(.62 * v1 + .42 * v2 + .28 * v3, 0, .8)[..., None]; A = tone[..., None] * np.array([1., .992, .975]); col[np.ix_(ys, xs)] = A * (1 - k) + k * np.array([.42, .40, .385])
        e = np.ones((len(ys), w)); j = 2; e[:j] = e[-j:] = 0; e[:, :j] = e[:, -j:] = 0; H[np.ix_(ys, xs)] = e
j = gaussian_filter(H, .7, mode='wrap'); col = col * (.55 + .45 * j)[..., None]; save('mall_marble_diff.jpg', col); save('mall_marble_nor_dx.jpg', normal(gaussian_filter(H, 1.2, mode='wrap') + fine * .02, 1.2)); arm = np.stack([.75 + .25 * j, np.clip(.13 + .10 * noise(N, 7, 60) + .05 * fine + .4 * (1 - j), 0, 1), 0 * j], -1); save('mall_marble_arm.jpg', arm)
n = 2048      # dark green-black marble edge
y, x = np.mgrid[0:n, 0:n] / n; a = (noise(n, 3, 71) - .5) * 1.3; v = np.exp(-np.abs(np.sin(2 * np.pi * (2 * x + 3 * y + a))) * 24) * noise(n, 6, 72) + .6 * np.exp(-np.abs(np.sin(2 * np.pi * (6 * x - 5 * y + a * 2))) * 30) * noise(n, 9, 73); c = noise(n, 6, 74); save('mall_dark_diff.jpg', (np.array([.17, .18, .17]) * (.7 + .6 * c)[..., None]) * (1 - v[..., None]) + v[..., None] * np.array([.55, .55, .52]))
# escalator cladding: silver sheet with raised wavy stems and leaves over a blue-green ground
a = (noise(n, 4, 81, 2) - .5) * .07; b = (noise(n, 4, 82, 2) - .5) * .05; X, Y = x + a, y + b
s1 = np.exp(-((np.abs(((X * 7) % 1) - .5) - .5) / .13) ** 2); wav = np.sin(2 * np.pi * (Y * 12 + .35 * np.sin(2 * np.pi * X * 7))); leaf = np.clip(1 - np.hypot(((X * 14) % 1 - .5) * 1.5, ((Y * 26 + .5 * np.floor(X * 14)) % 1 - .5) * 1.1) * 2.4, 0, 1) ** .6
h = np.clip(np.maximum(s1, leaf) + .12 * wav, 0, 1); h = gaussian_filter(h, 1.3, mode='wrap'); m_ = np.clip((h - .25) * 3, 0, 1)[..., None]; sp = noise(n, 90, 83, 3)[..., None]
save('mall_scales_diff.jpg', np.array([.16, .27, .30]) * (.6 + .8 * sp) * (1 - m_) + np.array([.62, .68, .68]) * (.8 + .3 * sp) * m_); save('mall_scales_nor_dx.jpg', normal(h, 6)); save('mall_scales_arm.jpg', np.concatenate([.6 + .4 * m_, .42 - .16 * m_, .35 + .45 * m_], -1))
n = 1024      # white dots that shrink upwards on green glass, one panel per tile
y, x = np.mgrid[0:n, 0:n] / n; K = 26; cx, cy = (x * K + .5 * (np.floor(y * K * 2) % 2)) % 1 - .5, (y * K * 2) % 1 - .5; rad = .46 * np.clip(1.15 - np.abs(np.floor(y * K * 2) / (K * 2) - .5) * 2.2, .0, 1); d = np.clip((rad - np.hypot(cx, cy * .5)) * 14, 0, 1)[..., None]; save('mall_dots_diff.jpg', np.array([.34, .52, .50]) * (1 - d) + np.array([.93, .97, .95]) * d)

# the big screens outside: a dusk gradient with an eight-pointed star pattern and the mall's name in Latin and Darija
import sys; sys.path.append(os.path.join(OUT, '..', '.pydeps')); import arabic_reshaper; from bidi.algorithm import get_display; from PIL import ImageDraw, ImageFont
w, h = 3072, 1024; y, x = np.mgrid[0:h, 0:w] / h; c0, c1, c2 = np.array([.20, .05, .30]), np.array([.72, .12, .42]), np.array([.98, .55, .25]); t = np.clip(x / 3 * .8 + (1 - y) * .15, 0, 1)[..., None]; img = np.where(t < .5, c0 + (c1 - c0) * t * 2, c1 + (c2 - c1) * (t * 2 - 1)); K = 5; u, v = (x * K) % 1 - .5, (y * K) % 1 - .5; st = np.minimum(np.maximum(np.abs(u), np.abs(v)), (np.abs(u) + np.abs(v)) / 1.414); img = img + (np.abs(st - .32) < .012)[..., None] * .10 + (np.abs(st - .42) < .008)[..., None] * .06
im = Image.fromarray(np.clip(img * 255, 0, 255).astype('uint8')); d = ImageDraw.Draw(im); F = '/System/Library/Fonts/'; d.text((w * .5, h * .40), 'LKORA MALL', font=ImageFont.truetype(F + 'Supplemental/Futura.ttc', 330), fill=(255, 250, 240), anchor='mm'); d.text((w * .5, h * .74), get_display(arabic_reshaper.reshape('مرحبا بيكم فلكورة')), font=ImageFont.truetype(F + 'Supplemental/Arial Unicode.ttf', 190), fill=(255, 226, 170), anchor='mm'); im.save(f'{OUT}/mall_screen_diff.jpg', quality=93); print('mall_screen_diff.jpg')

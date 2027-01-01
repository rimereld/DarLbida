"""Zellige mosaic and carved cedar for the home street, drawn from scratch: python3 scripts/home_textures.py"""
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures/home_'); g = np.random.default_rng(5); N, SS = 1024, 2; M = N * SS
def save(n, col, h, rough, k):      # colour, height 0..1, roughness, bump strength
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; l = np.sqrt(dx * dx + dy * dy + 1); nr = np.stack([-dx / l, -dy / l, 1 / l], -1) * .5 + .5; b = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8'))
    b(col).save(T + n + '_diff.jpg', quality=95); b(nr).save(T + n + '_nor_dx.jpg', quality=95); b(np.stack([.55 + .45 * h, rough, 0 * h], -1)).save(T + n + '_arm.jpg', quality=95)
BLUE, TEAL, OCH, WHI, GRN, BLK, BRK = (.035, .10, .30), (.07, .30, .33), (.62, .38, .10), (.80, .76, .66), (.08, .25, .13), (.03, .03, .035), (.36, .13, .07)
im = Image.new('RGB', (M, M), (150, 142, 124)); mk = Image.new('L', (M, M), 0); D, DK = ImageDraw.Draw(im), ImageDraw.Draw(mk); G = .0035
def piece(p, c):      # one cut tile, shrunk for the grout and wrapped round the edges; every piece a little different
    p = np.array(p); m = p.mean(0); v = p - m; r = np.hypot(*v.T).max(); p = m + v * (1 - G * 1.6 / r); c = np.clip(np.array(c) * g.uniform(.78, 1.18) + g.normal(0, .008, 3), 0, 1) ** .4545
    for ox in (-1, 0, 1):
        for oy in (-1, 0, 1): q = [((x + ox) * M, (y + oy) * M) for x, y in p]; D.polygon(q, fill=tuple(int(k * 255) for k in c)); DK.polygon(q, fill=int(g.uniform(205, 255)))
P = lambda c, r, a: (c[0] + r * math.cos(a), c[1] + r * math.sin(a)); pi = math.pi
def rosette(c, R, pal):
    n = 16; s = 2 * pi / n; star = [P(c, R * (.20 if k % 2 == 0 else .135), k * pi / 8) for k in range(16)]; piece(star, pal[0])
    for k in range(8): a = k * pi / 4; piece([P(c, R * .135, a + pi / 8), P(c, R * .20, a), P(c, R * .32, a + pi / 8), P(c, R * .20, a + pi / 4)], pal[1])
    for k in range(8): a = k * pi / 4; piece([P(c, R * .20, a), P(c, R * .32, a + pi / 8), P(c, R * .43, a), P(c, R * .32, a - pi / 8)], pal[2])
    for k in range(8): a = k * pi / 4; piece([P(c, R * .32, a + pi / 8), P(c, R * .43, a), P(c, R * .50, a + pi / 16), P(c, R * .56, a + pi / 8), P(c, R * .50, a + 3 * pi / 16), P(c, R * .43, a + pi / 4)], pal[3])
    for k in range(n): a = k * s; lo = R * (.43 if k % 2 == 0 else .56); piece([P(c, lo, a), P(c, R * .50, a + s / 2), P(c, R * .70, a + s / 2), P(c, R * .78, a), P(c, R * .70, a - s / 2), P(c, R * .50, a - s / 2)], pal[4 + k % 2])
    for k in range(n): a = (k + .5) * s; piece([P(c, R * .70, a), P(c, R * .78, a + s / 2), P(c, R * .90, a), P(c, R * .78, a - s / 2)], pal[6])
    for k in range(n): a = k * s; piece([P(c, R * .78, a), P(c, R * .90, a + s / 2), P(c, R, a + s / 2), P(c, R, a - s / 2), P(c, R * .90, a - s / 2)], pal[7 + k % 2])
# the gap between four rosettes: eight wedges round a small star, drawn first; the rosette then covers their outer ends
for k in range(8): a = k * pi / 4; piece([P((0, 0), .05, a + pi / 8), P((0, 0), .42, a), P((0, 0), .42, a + pi / 4)] if 0 else [(0, 0), P((0, 0), .36, a), P((0, 0), .36, a + pi / 4)], BRK if k % 2 else TEAL)
def disc(c, pts):
    for ox in (-1, 0, 1):
        for oy in (-1, 0, 1): q = [((x + ox + c[0]) * M, (y + oy + c[1]) * M) for x, y in pts]; D.polygon(q, fill=(150, 142, 124)); DK.polygon(q, fill=0)
disc((0, 0), [P((0, 0), (.142 if k % 2 == 0 else .094), k * pi / 8) for k in range(16)]); piece([P((0, 0), (.135 if k % 2 == 0 else .088), k * pi / 8) for k in range(16)], OCH); disc((.5, .5), [P((0, 0), .504, (k + .5) * pi / 8) for k in range(16)])
rosette((.5, .5), .5, (OCH, BLUE, WHI, TEAL, BLUE, GRN, WHI, OCH, BLUE))
im = im.resize((N, N), Image.LANCZOS); a = np.array(im, float) / 255; h = np.array(mk.resize((N, N), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.6)), float) / 255; rough = np.where(h > .5, .16 + .10 * (1 - h), .85); save('zellige', a, h, rough, 2.2); im.save('/private/tmp/mallwork/zel.png')
# cedar: long grain with a slow wave, warm orange brown as in the photo; one repeat is 1 m
y, x = np.mgrid[0:N, 0:N] / N; w = .012 * np.sin(2 * pi * y) + .006 * np.sin(4 * pi * y + 1); f = lambda k, s: np.interp(((x + w * s) % 1) * k, np.arange(k + 1), np.r_[(q := g.uniform(0, 1, k)), q[0]]); gr = .5 * f(23, 1) + .3 * f(90, .8) + .2 * f(330, .6); pores = np.array(Image.fromarray((g.random((N, N)) * 255).astype('uint8')).resize((N, N // 24)).resize((N, N)), float) / 255; gr = np.clip(gr * .8 + .2 * pores, 0, 1); A, B = np.array((.13, .045, .014)), np.array((.42, .175, .060)); col = (A + (B - A) * gr[..., None]) ** .4545; save('cedar', col, gr, .48 - .12 * gr, .9)

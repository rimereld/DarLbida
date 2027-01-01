# Surfaces of the tram, made from noise and weave patterns, all repeating -> textures/tram_*     python3 scripts/tram_textures.py
# Colour pictures are neutral (middle grey = 1x); the material multiplies them with the colour of each part.
import numpy as np, os
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
N = 1024; r = np.random.default_rng(5); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures'); y, x = np.mgrid[0:N, 0:N] / N; T = 2 * np.pi
def nz(sx, sy=None): g = gf(r.standard_normal((N, N)), (sy or sx, sx), mode='wrap'); return g / g.std()      # soft noise, mean 0, spread 1
def save(_, mul, h, k, rough, ao=None):      # mul: brightness factor; h: height, k: strength of the relief
    s = np.clip(np.asarray(mul) * .5, 0, 1) if np.ndim(mul) == 2 else np.clip(mul * .5, 0, 1); s = np.where(s < .0031308, s * 12.92, 1.055 * s ** (1 / 2.4) - .055); s = s if s.ndim == 3 else np.repeat(s[..., None], 3, 2)
    gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; n = np.dstack((-gx, -gy, np.ones_like(h))); n /= np.linalg.norm(n, axis=2)[..., None]
    a = np.dstack((np.ones((N, N)) if ao is None else np.clip(ao, 0, 1), np.clip(rough, .03, 1), np.zeros((N, N))))
    for e, im in (('diff', s), ('nor_dx', n * .5 + .5), ('arm', a)): Image.fromarray((im * 255 + .5).astype('uint8')).save(f'{OUT}/tram_{NAME}_{e}.png')
# seat cloth, 0.30 m: short velvet woven in ribs, small stars and dots worked into the weave, lint and wear
NAME = 'cloth3'; K = 84; u, v = x * K, y * K; rib = np.abs(np.sin(np.pi * u + np.pi * (np.floor(v) % 2) / 2)) ** .7 * (.55 + .45 * np.abs(np.sin(np.pi * v)) ** .6); fz = nz(.8) * .10
def star8(cx, cy, R): dx, dy = (x - cx + .5) % 1 - .5, (y - cy + .5) % 1 - .5; p = np.maximum(np.abs(dx), np.abs(dy)); q = (np.abs(dx) + np.abs(dy)) / 2 ** .5; return np.minimum(p, q) < R
st = np.zeros((N, N), bool); ring = np.zeros((N, N), bool)
for a, b in ((.25, .25), (.75, .75)): st |= star8(a, b, .040); ring |= star8(a, b, .066) & ~star8(a, b, .054)
dot = np.zeros((N, N), bool)
for i in range(4):
    for j in range(4): a, b = (i + .5) / 4 + .125, (j + .5) / 4; dx, dy = (x - a + .5) % 1 - .5, (y - b + .5) % 1 - .5; dot |= dx ** 2 + dy ** 2 < .010 ** 2
m = gf((st | ring).astype(float), 1.0, mode='wrap'); d = gf(dot.astype(float), .8, mode='wrap'); lum = (.30 + 1.15 * rib + fz) * (1 + .07 * nz(45)); mul = np.dstack([lum * (1 + c * m + e * d) for c, e in ((2.6, 3.2), (2.6, 2.8), (1.3, .8))])
lint = gf((r.random((N, N)) > .9993).astype(float), (2.2, .6), mode='wrap') * 5; mul += lint[..., None] * np.array((1.2, 1.1, .5)); save('c', mul, rib + fz, 2.6, .86 - .08 * rib, .6 + .4 * rib)
# floor, 1.2 m: rubber sheet with light and dark chips, fine pimples, scuffs and footprints worn smooth
NAME = 'floor2'; chips = np.zeros((N, N)); 
for q, s_, a in ((.9978, 2.0, 1.), (.998, 2.2, -.9), (.9993, 3.2, .9)): c = gf((r.random((N, N)) > q).astype(float), s_, mode='wrap'); chips += a * (c > c.max() * .22)
wear = np.clip(.5 + .28 * nz(70) + .12 * nz(20), 0, 1); sc = np.zeros((N, N))
for _ in range(70): a, l, w = r.uniform(0, 3.14), r.uniform(30, 190), r.uniform(.4, 1.3); cx, cy = r.random(2) * N; t = np.linspace(-l, l, int(l * 3)); px, py = (cx + t * np.cos(a) + 8 * np.sin(t / 60)).astype(int) % N, (cy + t * np.sin(a)).astype(int) % N; sc[py, px] += r.uniform(.3, 1)
sc = gf(sc, .7, mode='wrap'); pim = np.sin(T * x * 128) * np.sin(T * y * 128); mul = (.92 + .13 * (wear - .5) + .035 * nz(1.2)) * (1 + np.where(chips > 0, 2.6, .8) * np.clip(chips, -.9, 1)) + .38 * np.clip(sc, 0, .8); save('f', mul, .25 * pim + .10 * nz(1.5), .9, .62 - .20 * wear + .05 * nz(6) - .15 * np.clip(sc, 0, 1))
# moulded plastic of walls and ceiling, 0.6 m: orange-peel grain, hand marks, a few scratches
NAME = 'plastic'; gr = nz(3.2) + .6 * nz(1.6); sm_ = np.clip(nz(38) * .5 + nz(12) * .25, -1, 1.4); sc = np.zeros((N, N))
for _ in range(26): a, l = r.uniform(-.5, .5) + 1.57 * r.integers(2), r.uniform(20, 150); cx, cy = r.random(2) * N; t = np.linspace(-l, l, int(l * 3)); sc[(cy + t * np.sin(a)).astype(int) % N, (cx + t * np.cos(a)).astype(int) % N] += r.uniform(.3, .9)
sc = gf(sc, .6, mode='wrap'); save('p', 1. - .045 * np.clip(sm_, 0, 1) - .022 * np.clip(nz(90), 0, 2) - .16 * np.clip(sc, 0, .7) + .008 * gr, gr, .055, .40 + .07 * sm_ + .15 * np.clip(sc, 0, .6))
# rubber of the joints and grab rings, 0.4 m: fine grain, pale dust
NAME = 'rubber'; gr = nz(1.4); dust = np.clip(.3 + .35 * nz(40) + .2 * nz(9), 0, 1); mul = (.9 + .10 * gr)[..., None] + dust[..., None] * np.array((1.05, .95, .80)) * .75; save('r', mul, gr + .6 * nz(4), .10, .58 + .22 * dust + .03 * gr)
# painted and brushed metal of the body, 1.5 m: long fine brush lines, washing marks, faint dust
NAME = 'metal2'; br = nz(60, .7) * .6 + nz(170, 1.1) * .5 + nz(18, .6) * .3; wash = nz(7, 120) * .5 + nz(60) * .5; fl = nz(.7); chip = gf((r.random((N, N)) > .99996).astype(float), 1.5, mode='wrap'); chip = chip > .02; save('m', (1 + .030 * br + .05 * fl - .05 * np.clip(wash, -1, 2)) , .5 * br + .25 * fl, .035, .29 + .035 * br + .05 * np.clip(wash, -1, 2))
# moulded glass of the headlights: fine ribs standing upright in the middle, rings at the edge, dried drops; R = ribs, G = dirt
NAME = 'lens'; dx, dy = x - .5, y - .5; rr = np.hypot(dx, dy) * 2; rib = .5 + .5 * np.cos(T * dx * 26); ed = .5 + .5 * np.cos(T * rr * 24); k = np.clip((rr - .70) * 30, 0, 1); h = rib * (1 - k) + ed * k; drops = gf((r.random((N, N)) > .99985).astype(float), 5, mode='wrap'); drops = np.clip(drops / drops.max() * 1.5, 0, 1); dirt = np.clip(.15 * nz(50) + .1 + .6 * drops, 0, 1)
gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 5, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 5; n = np.dstack((-gx, -gy, np.ones_like(h))); n /= np.linalg.norm(n, axis=2)[..., None]
for e, im in (('nor_dx', n * .5 + .5), ('disp', np.dstack((h ** 3 * .6 + .4 * drops, dirt, h)))): Image.fromarray((im * 255 + .5).astype('uint8')).save(f'{OUT}/tram_lens_{e}.png')

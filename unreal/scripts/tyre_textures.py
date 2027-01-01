"""The rubber of the car tyres: raised lettering, ribs and fine cracks on the sides, blocks, sipes and grooves on the tread, road dust, kerb scuffs and worn edges -> kit/cars/tyre_diff|nor|mr.png (4096 x 1024)
u = once round, v from the top = rim .. outer side .. shoulder (.36) .. tread (.375-.85) .. inner side; blender/car_wheels.py uses the same layout      python3 scripts/tyre_textures.py"""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as gf, sobel
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit/cars'); W, H = 4096, 1024; rs = np.random.default_rng(11); v, u = np.mgrid[0:H, 0:W].astype('f4'); v, u = (v + .5) / H, (u + .5) / W; T = 2 * np.pi
nz = lambda sy, sx: (lambda a: a / a.std())(gf(rs.standard_normal((H, W)).astype('f4'), (sy, sx), mode='wrap')); step = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); bump = lambda c, w: np.exp(-((v - c) / w) ** 2)
# --- outer side, height in millimetres
im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); F = lambda s, i=1: ImageFont.truetype('/System/Library/Fonts/HelveticaNeue.ttc', s, index=i)
def put(x, v0, t, s, i=1, sp=0):      # letters stand with their feet towards the rim
    w = sum(d.textlength(c, font=F(s, i)) + sp for c in t); L = Image.new('L', (int(w) + 20, int(s * 1.4)), 0); q = ImageDraw.Draw(L); a = 8
    for c in t: q.text((a, 4), c, font=F(s, i), fill=255); a += q.textlength(c, font=F(s, i)) + sp
    L = L.transpose(Image.FLIP_TOP_BOTTOM); im.paste(L, (int(x * W) % W, int(v0 * H - L.size[1] / 2)), L)
for o in (0, .5): put(o + .02, .222, 'DARLBIDA', 120, 1, 26); put(o + .245, .222, 'MEDINA', 86, 1, 14); put(o + .375, .232, '175/70 R 14  84 T', 54, 1, 5); put(o + .375, .182, 'RADIAL  TUBELESS', 30, 0, 5); put(o + .03, .128, 'TREAD 2 POLYESTER + 2 STEEL   SIDEWALL 1 POLYESTER', 21, 0, 2); put(o + .255, .128, 'MAX LOAD 500 KG AT 300 KPA', 21, 0, 2); put(o + .385, .135, 'DOT  DRB 3126', 26, 0, 4)
for k in range(6): put(k / 6 + .012, .318, 'TWI', 20, 0, 1)
txt = gf(np.array(im).astype('f4') / 255, .9); outline = np.clip(gf((np.array(im) > 128).astype('f4'), 5) * 1.6, 0, 1)
side = 1 - step(v, .352, .364); ribs = 1.1 * bump(.095, .008) + .5 * bump(.158, .0022) + .5 * bump(.164, .0022) + .5 * bump(.292, .0025) + .45 * bump(.300, .0025) + .4 * bump(.052, .003) + .35 * bump(.062, .002)
ser = ((u * 900) % 1 < .5) * step(v, .302, .306) * (1 - step(v, .332, .338)) * .55 + ((u * 1400) % 1 < .5) * step(v, .245, .248) * (1 - step(v, .284, .288)) * .22 * (1 - outline)
crk = np.abs(nz(1.2, 9)) ; crk = np.clip(1 - np.abs(nz(1.0, 14)) / .05, 0, 1) * (nz(12, 60) > .2) * (bump(.10, .03) + bump(.29, .03) + .25)
hs = (.9 * txt + ribs + ser - .22 * gf(crk, .5)) * side + .03 * nz(1, 1)
# --- tread: y = -1 .. 1 across
y = 1 - (v - .375) / .475 * 2; tr = step(v, .364, .376) * (1 - step(v, .85, .862)); N_ = 60; ph = (u * N_) % 1; g = np.zeros_like(u)
for c in (-.6, -.2, .2, .6): g = np.maximum(g, 1 - step(np.abs(y - c), .034, .050))
sh = (np.abs(y) > .64); lat = ((ph > .0) & (ph < .135)) * sh; diag = ((u * N_ + .9 * np.abs(y)) % 1 < .11) * (np.abs(np.abs(y) - .4) < .17); sipe = (np.abs(((u * N_ * 2 + .22 * np.sin(y * 26) + .5) % 1) - .5) < .030) * (np.abs(y) < .98) * (1 - g); twi = ((u * 6) % 1 < .006) * g
wear = np.clip(.5 + .22 * nz(40, 300) + .15 * nz(6, 20), 0, 1); stone = (gf((rs.random((H, W)) > .99965).astype('f4'), 2.2) > .018) * g * tr
ht = (-6. * g + 4.5 * twi * g + 3.5 * stone - 3.0 * diag * (1 - g) - 1.5 * gf(sipe.astype('f4'), .6) - 5. * lat + .10 * nz(1.2, 1.2) + .12 * nz(2, 14) * wear) * tr
h = hs + ht * .55; h = gf(h, .6, mode='wrap'); gx = sobel(h, 1, mode='wrap') / 8 / .49; gy = sobel(h, 0) / 8 / .33; n = np.dstack((-gx, -gy, np.ones_like(h))); n /= np.linalg.norm(n, axis=2)[..., None]
# --- colour and shine
low = np.clip(gf(h, 6) - h, 0, 1.2) / 1.2; cloud = np.clip(.5 + .28 * nz(24, 130) + .16 * nz(5, 18), 0, 1); splash = np.clip(nz(7, 9) - 1.5, 0, 1) * np.clip(nz(40, 220), 0, 1); dust = np.clip((.16 + .45 * cloud * bump(.30, .09) + .30 * cloud * bump(.07, .05) + 1.0 * low + .8 * splash) * side + tr * (.14 + .28 * cloud + .9 * g * .55 + .3 * low), 0, 1)
scuff = np.clip(nz(.9, 46) - 1.0, 0, 1) * np.clip(nz(10, 170) - .1, 0, 1) * (bump(.235, .035) + bump(.335, .02)) * side; edge = np.clip(h - gf(h, 3), 0, .5) * 2 * side
rub = np.array((.0190, .0188, .0190), 'f4')[None, None] * (1 + .25 * nz(60, 200)[..., None].clip(-1, 1)); aged = np.array((.046, .040, .033), 'f4'); rub = rub * (1 - .30 * side[..., None] * cloud[..., None]) + aged * .30 * side[..., None] * cloud[..., None]; top = np.array((.046, .045, .044), 'f4'); k = (tr * (1 - g) * (1 - lat) * (.45 + .4 * wear))[..., None]; rub = rub * (1 - k) + top * k
col = rub * (1 - .62 * dust[..., None]) + np.array((.150, .128, .100), 'f4') * .62 * dust[..., None]; col = col * (1 + .5 * edge[..., None]) ; s_ = np.clip(scuff * 1.4, 0, 1)[..., None] * .55; col = col * (1 - s_) + np.array((.17, .165, .155), 'f4') * s_; col *= (1 - .6 * gf(crk, .6) * side)[..., None]
rough = np.clip(.60 + .26 * dust + .12 * s_[..., 0] + .03 * nz(1, 1) - .10 * txt * side + .10 * tr, .35, .97); ao = np.clip(1 - .75 * g * tr - .5 * lat * tr - .6 * gf(sipe.astype('f4'), .7) * tr - .5 * low, 0, 1)
S = lambda a, f: Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).save(f'{K}/{f}'); S(np.clip(col, 0, 1) ** (1 / 2.2), 'tyre_diff.png'); S(n * .5 + .5, 'tyre_nor.png'); S(np.dstack((ao, rough, np.zeros_like(ao))), 'tyre_mr.png')

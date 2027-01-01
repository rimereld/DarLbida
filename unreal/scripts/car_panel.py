"""The printed and lit parts of the cars' inside: dials, radio, heater, vent, taxi meter, windscreen stickers -> kit/cars/car_panel.png (2048 x 1024; cells listed in blender/cars_inside.py)      python3 scripts/car_panel.py"""
import math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit/cars/car_panel.png'); im = Image.new('RGB', (2048, 2048), (10, 10, 11)); d = ImageDraw.Draw(im); F = lambda s, i=1: ImageFont.truetype('/System/Library/Fonts/HelveticaNeue.ttc', s, index=i); W = (225, 228, 222)
def dial(cx, cy, r, n, lab, val, red=99, sub=5, txt=''):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(13, 14, 16), outline=(90, 92, 95), width=8); A = lambda f: math.radians(135 + 270 * f)
    for i in range((n - 1) * sub + 1): f = i / ((n - 1) * sub); a = A(f); L = .16 if i % sub == 0 else .08; c = (215, 50, 30) if f >= red else W; d.line([(cx + math.cos(a) * r * .93, cy + math.sin(a) * r * .93), (cx + math.cos(a) * r * (.93 - L), cy + math.sin(a) * r * (.93 - L))], fill=c, width=9 if i % sub == 0 else 4)
    for i, t in enumerate(lab): a = A(i / (n - 1)); d.text((cx + math.cos(a) * r * .63, cy + math.sin(a) * r * .63), t, font=F(int(r * .15)), fill=W, anchor='mm')
    a = A(val); d.polygon([(cx + math.cos(a) * r * .84, cy + math.sin(a) * r * .84), (cx + math.cos(a + 1.57) * 11, cy + math.sin(a + 1.57) * 11), (cx - math.cos(a) * 50, cy - math.sin(a) * 50), (cx + math.cos(a - 1.57) * 11, cy + math.sin(a - 1.57) * 11)], fill=(235, 90, 25)); d.ellipse((cx - 38, cy - 38, cx + 38, cy + 38), fill=(25, 25, 27), outline=(60, 60, 62), width=4); d.text((cx, cy + r * .38), txt, font=F(int(r * .10), 0), fill=(170, 172, 168), anchor='mm')
dial(560, 520, 430, 10, [str(i * 20) for i in range(10)], .0, txt='km/h'); dial(1490, 520, 430, 8, [str(i) for i in range(8)], .0, .86, txt='x1000 tr/min')
for x, a, b, v in ((1025, 'F', 'C', .45), ):
    d.rounded_rectangle((905, 620, 1145, 760), 16, fill=(70, 88, 66)); d.text((1025, 660), '214 608', font=F(50), fill=(12, 18, 10), anchor='mm'); d.text((1025, 720), '12:40', font=F(40), fill=(12, 18, 10), anchor='mm')
    for i, c in enumerate(((190, 40, 25), (200, 140, 20), (40, 150, 60), (60, 110, 200))): d.ellipse((915 + i * 62, 830, 955 + i * 62, 870), fill=tuple(int(q * .45) for q in c))
def knob(x, y, r, a=-1.2): d.ellipse((x - r, y - r, x + r, y + r), fill=(34, 34, 36), outline=(74, 74, 76), width=6); d.ellipse((x - r * .72, y - r * .72, x + r * .72, y + r * .72), fill=(24, 24, 26)); d.line([(x, y), (x + r * .66 * math.cos(a), y + r * .66 * math.sin(a))], fill=W, width=9)
d.rounded_rectangle((16, 1040, 1008, 1520), 20, fill=(20, 20, 22), outline=(52, 52, 54), width=6); d.rectangle((250, 1090, 780, 1240), fill=(8, 20, 30)); d.text((515, 1165), 'FM  98.2  LBLAD', font=F(62), fill=(70, 190, 235), anchor='mm'); knob(130, 1180, 84); knob(894, 1180, 84, .4); d.rectangle((250, 1275, 780, 1300), fill=(4, 4, 5))
for i in range(6): d.rounded_rectangle((180 + i * 112, 1350, 280 + i * 112, 1440), 12, fill=(38, 38, 41), outline=(66, 66, 68), width=4); d.text((230 + i * 112, 1395), str(i + 1), font=F(42), fill=W, anchor='mm')
d.rounded_rectangle((16, 1552, 1008, 2032), 20, fill=(23, 23, 25), outline=(50, 50, 52), width=6)
for i, x in enumerate((180, 512, 844)):
    for k in range(11): a = math.radians(150 + 24 * k); q = k / 10; c = (int(60 + 170 * q), 60, int(230 - 170 * q)) if i == 0 else W; d.line([(x + 150 * math.cos(a), 1800 + 150 * math.sin(a)), (x + 172 * math.cos(a), 1800 + 172 * math.sin(a))], fill=c, width=10)
    knob(x, 1800, 122, -1.9 + i * .9)
d.rectangle((1024, 1024, 1536, 1536), fill=(16, 16, 17)); d.rectangle((1050, 1080, 1510, 1330), fill=(16, 3, 2)); seg = lambda x, t: d.text((x, 1205), t, font=ImageFont.truetype('/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf', 240), fill=(255, 40, 16), anchor='mm'); seg(1280, '7.50'); d.text((1280, 1400), 'DH   COMPTEUR', font=F(44), fill=W, anchor='mm'); [d.rounded_rectangle((1070 + i * 112, 1445, 1160 + i * 112, 1505), 10, fill=c) for i, c in enumerate(((150, 30, 25), (40, 42, 46), (40, 42, 46), (30, 100, 50)))]
for (x, y), c, t, s in (((1536, 1024), (30, 110, 60), 'VIGNETTE', '2027'), ((1792, 1024), (40, 70, 160), 'ASSURANS', '06 / 27'), ((1536, 1280), (200, 150, 30), 'VISITE', 'OK 27')): d.rectangle((x, y, x + 256, y + 256), fill=(226, 224, 214)); d.ellipse((x + 12, y + 12, x + 244, y + 244), fill=c); d.text((x + 128, y + 92), t, font=F(29), fill=(240, 240, 232), anchor='mm'); d.text((x + 128, y + 150), s, font=F(52), fill=(240, 240, 232), anchor='mm')
d.rounded_rectangle((1040, 1552, 1520, 2032), 30, fill=(28, 28, 30)); [d.rectangle((1064, 1590 + i * 62, 1496, 1624 + i * 62), fill=(5, 5, 6)) for i in range(7)]; [d.line((1064, 1626 + i * 62, 1496, 1626 + i * 62), fill=(60, 60, 62), width=5) for i in range(7)]; d.rectangle((1268, 1580, 1292, 2010), fill=(36, 36, 38)); d.rectangle((1536, 1536, 2048, 2048), fill=(14, 14, 15))
im.filter(ImageFilter.GaussianBlur(.8)).resize((2048, 1024), Image.LANCZOS).save(OUT)
# where the windows are, as a smooth field (.5 = edge of the glass), for blender/cars_inside.py
import numpy as np
from scipy.ndimage import gaussian_filter as gf, label
for n in ('sedan', 'taxi_a', 'taxi_b', 'van'):
    K = os.path.dirname(OUT); S = np.array(Image.open(f'{K}/X_{n}_seg.png'))[..., 1] / 255.; l, _ = label(S > .5); big = np.bincount(l.ravel()) > 700; big[0] = False; np.save(f'{K}/X_{n}_field.npy', gf(np.where(big[l] | (gf(big[l].astype('f'), 3) > .05), S, 0), 2.2).astype('f4'))
# leather grain of the hard plastic and of the wheel rim: small pillows with creases between them
from scipy.spatial import cKDTree
rs = np.random.default_rng(4); N = 1024; q = rs.random((5200, 2)) * N; t = cKDTree(q, boxsize=N); y, x = np.mgrid[0:N, 0:N] + .5; d, _ = t.query(np.stack([x.ravel(), y.ravel()], 1) % N, k=2); h = np.clip((d[:, 1] - d[:, 0]).reshape(N, N) / 5.5, 0, 1) ** .6; h = gf(h, 1.0, mode='wrap') + .10 * gf(rs.standard_normal((N, N)), 1.5, mode='wrap') * 3; gx, gy = [(np.roll(h, -1, a) - np.roll(h, 1, a)) * 1.5 for a in (1, 0)]
nn = np.dstack((-gx, -gy, np.ones_like(h))); nn /= np.linalg.norm(nn, axis=2)[..., None]; Image.fromarray(((nn * .5 + .5) * 255).astype('uint8')).save(os.path.dirname(OUT) + '/car_grain_nor.png')

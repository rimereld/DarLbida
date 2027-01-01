# Invented groceries for the shelves of every shop: 8 x 8 labels in Darija and French -> textures/mkt_packs_diff.png     python3 scripts/pack_textures.py
# rows 0-3 boxes and packets, 4-5 labels round tins and jars, 6 bottle labels, 7 plain colours for sides and tops. No real brand.
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures'); S = 512; r = random.Random(12); im = Image.new('RGB', (S * 8, S * 8)); F = lambda s, i=0, n='HelveticaNeue.ttc': ImageFont.truetype('/System/Library/Fonts/' + n, s, index=i)
COL = [(176, 28, 30), (22, 82, 46), (24, 58, 120), (226, 168, 32), (236, 226, 204), (110, 46, 22), (20, 20, 24), (214, 96, 28), (34, 122, 130), (150, 40, 84), (240, 240, 236), (92, 112, 40)]
BOX = ['ATAY', 'QAHWA', 'SOKKAR', 'KESKSU', 'BISKWI', 'CHOKLA', 'ROZ', 'FARINA', 'CHAARIYA', 'HARIRA', 'KHMIRA', 'SABOUN', 'TMER', 'LOUZ', 'CHIPS', 'MELHA', 'KAMOUN', 'SEKSU DARI', 'HLIB', 'GAUFRETTE', 'TISANE', 'LESSIVE', 'PATES', 'CORN', 'NAANAA', 'SMIDA', 'FANID', 'HALWA', 'CAFE BLED', 'CUBES', 'SABLES', 'LEVURE']
TIN = ['MATICHA', 'SARDIN', 'ZITOUN', 'HRISSA', 'THON', 'ADS', 'LOUBYA', 'CONFITURE', 'ASSEL', 'ZEBDA', 'HMISS', 'CHAMPIGNON', 'MAIS', 'AMLOU', 'PATE OLIVE', 'KHOUKH']; BOT = ['ZIT LBLED', 'JAVEL', 'LIMOUN', 'MA ZHER', 'SIROP', 'KHELL', 'GRENADINE', 'SHAMPOO']
def fit(d, t, w, h, i=1):
    s = h
    while s > 12 and d.textlength(t, font=F(s, i)) > w: s -= 4
    return F(s, i)
def pic(d, k, x, y, q, c, e):      # small drawing in the middle of the label
    if k == 0: d.ellipse((x - q, y - q, x + q, y + q), fill=c); [d.line((x + math.cos(a) * q * 1.15, y + math.sin(a) * q * 1.15, x + math.cos(a) * q * 1.5, y + math.sin(a) * q * 1.5), fill=c, width=max(4, q // 8)) for a in np.arange(0, 6.28, .524)]
    if k == 1: d.polygon([(x + q * (1.15 if i % 2 == 0 else .8) * math.cos(i * math.pi / 8), y + q * (1.15 if i % 2 == 0 else .8) * math.sin(i * math.pi / 8)) for i in range(16)], fill=c); d.ellipse((x - q * .45, y - q * .45, x + q * .45, y + q * .45), fill=e)
    if k == 2: d.pieslice((x - q, y - q * .9, x + q, y + q * 1.1), 0, 180, fill=c); d.arc((x + q * .7, y, x + q * 1.35, y + q * .6), 270, 90, fill=c, width=max(4, q // 7)); [d.arc((x - q * .5 + i * q * .45, y - q * 1.1, x - q * .2 + i * q * .45, y - q * .3), 90, 300, fill=c, width=5) for i in range(3)]
    if k == 3: [(d.ellipse((x + math.cos(a) * q * .6 - q * .33, y + math.sin(a) * q * .5 - q * .42, x + math.cos(a) * q * .6 + q * .33, y + math.sin(a) * q * .5 + q * .42), fill=c), d.ellipse((x + math.cos(a) * q * .6 - q * .1, y + math.sin(a) * q * .5 - q * .2, x + math.cos(a) * q * .6 + q * .02, y + math.sin(a) * q * .5 - q * .04), fill=e)) for a in (.3, 1.6, 2.7, 4.2, 5.3)]
    if k == 4: d.line((x, y - q, x, y + q * 1.1), fill=c, width=max(5, q // 9)); [d.ellipse((x + s * q * .28 - q * .2, y - q + i * q * .32, x + s * q * .28 + q * .2, y - q + i * q * .32 + q * .42), fill=c) for i in range(5) for s in (-1, 1)]
def cell(i, j): return S * j, S * i
def base(c): a = np.array(c, float)[None, None] * np.linspace(1.10, .86, S)[:, None, None]; return Image.fromarray(np.clip(np.repeat(a, S, 1), 0, 255).astype('uint8'))
lum = lambda c: c[0] * .3 + c[1] * .6 + c[2] * .1
for i in range(7):
    for j in range(8):
        k = i * 8 + j; c = COL[r.randrange(12)]; e = r.choice([q for q in COL if abs(lum(q) - lum(c)) > 90]); b = base(c); d = ImageDraw.Draw(b); t = BOX[k] if i < 4 else TIN[k - 32] if i < 6 else BOT[j]; st = r.randrange(4)
        if i < 4:
            if st == 0: d.rectangle((0, 60, S, 190), fill=e); d.text((S / 2, 125), t, font=fit(d, t, 440, 120), fill=c, anchor='mm'); pic(d, k % 5, S // 2, 335, 84, e, c)
            if st == 1: d.ellipse((60, 150, 452, 470), fill=e); pic(d, k % 5, S // 2, 320, 80, c, e); d.text((S / 2, 86), t, font=fit(d, t, 460, 130), fill=e, anchor='mm')
            if st == 2: d.polygon([(0, 300), (S, 170), (S, S), (0, S)], fill=e); d.text((40, 70), t, font=fit(d, t, 430, 130), fill=e, anchor='lm'); pic(d, k % 5, 330, 370, 86, c, e)
            if st == 3: d.rectangle((34, 34, S - 34, S - 34), outline=e, width=12); d.text((S / 2, 400), t, font=fit(d, t, 400, 110), fill=e, anchor='mm'); pic(d, k % 5, S // 2, 205, 92, e, c)
            if st == 3: im.paste(b, cell(i, j)); continue
            w = r.choice(['250 g', '500 g', '1 kg', '20 sachets', '12 pcs']); d.text((S - 30, S - 30), w, font=F(30, 1), fill=c if st == 2 else e, anchor='rs'); d.text((30, S - 30), r.choice(['bnin bzaf', 'dyal dar', 'qualite', 'beldi']), font=F(28, 2), fill=c if st == 2 else e, anchor='ls')
        elif i < 6:
            d.rectangle((0, 0, S, 46), fill=(150, 148, 142)); d.rectangle((0, S - 46, S, S), fill=(150, 148, 142)); [d.line((0, y, S, y), fill=(110, 108, 104), width=3) for y in (16, 32, S - 32, S - 16)]; d.rectangle((0, 190, S, 318), fill=e); [(d.text((x, 254), t, font=fit(d, t, 225, 90), fill=c, anchor='mm'), pic(d, k % 5, x, 395, 40, e, c)) for x in (128, 384)]; [d.text((x, 120), 'DARBIDA', font=F(34, 1), fill=e, anchor='mm') for x in (128, 384)]
        else:
            b.paste(base(COL[(j * 5 + 1) % 12]), (0, 0)); d = ImageDraw.Draw(b); d.rectangle((0, 120, S, 400), fill=(238, 232, 216)); d.rectangle((0, 120, S, 138), fill=e); d.rectangle((0, 382, S, 400), fill=e); [(d.text((x, 205), t, font=fit(d, t, 230, 80), fill=(40, 26, 20), anchor='mm'), pic(d, j % 5, x, 305, 38, (70, 90, 30), (238, 232, 216))) for x in (128, 384)]
        im.paste(b, cell(i, j))
for j in range(8): im.paste(base(COL[j]), cell(7, j))
a = np.asarray(im.resize((2048, 2048), Image.LANCZOS), float); n = np.random.default_rng(1).normal(0, 2.2, a.shape[:2])[..., None]; Image.fromarray(np.clip(a * .93 + n, 0, 255).astype('uint8')).save(R + '/mkt_packs_diff.png')

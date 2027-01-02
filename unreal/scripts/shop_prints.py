"""Printed things for the shops, drawn here so that no real brand or book appears: goods_spines_diff.png (96 book backs, 16 x 6, plus a strip of page edges at the bottom), goods_posters_diff.png (4 x 2 sheets: two eye charts, sales, promo, chalk menu, opening hours, two cards). Words: Darija with French.   python3 scripts/shop_prints.py"""
import os, random; from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures') + '/'; R = random.Random(4); F = lambda n, s: ImageFont.truetype('/System/Library/Fonts/' + n, s); SUP = 'Supplemental/'
FN = [SUP + 'Georgia Bold.ttf', SUP + 'Futura.ttc', SUP + 'Arial Bold.ttf', SUP + 'Times New Roman Bold.ttf', SUP + 'Verdana Bold.ttf', SUP + 'Didot.ttc', SUP + 'Trebuchet MS Bold.ttf', SUP + 'GillSans.ttc']
def grain(im, a): x = np.asarray(im).astype('f'); n = np.random.default_rng(1).normal(0, 1, x.shape[:2]); return Image.fromarray(np.clip(x + n[..., None] * a, 0, 255).astype('uint8'))
def spines():
    W, H = 2048, 2048; cw, ch = W // 16, (H - 128) // 6; S = Image.new('RGB', (W, H), (226, 216, 194)); d = ImageDraw.Draw(S)
    for x in range(0, W): v = R.randint(-22, 10); d.line([(x, H - 128), (x, H)], fill=(222 + v, 211 + v, 188 + v))
    A = ['LAYLA F CASA', 'LBHAR', 'DAR JEDDI', 'TRIQ LMDINA', 'HKAYAT LLIL', 'LE PORT', 'BNT LHOUMA', 'NHAR W LIL', 'LA MAISON BLANCHE', 'CHTA', 'WLAD DERB', 'SEKSOU', 'KOUZINTNA', 'MATHS 3', 'FRANÇAIS 6', 'PHYSIQUE', 'LQMAR', 'LBAB LKBIR', 'MÉMOIRES', 'GHDDA', 'SIR W JI', 'LE TRAM', 'ATAY', 'LKTAB LZREQ', 'HISTOIRE', 'GÉO', 'TBIKH', 'DRARI', 'SIRA', 'LMOUJA', 'POÈMES', 'DESSIN']; N = ['R. AMRANI', 'S. TAZI', 'L. IDRISSI', 'K. BERRADA', 'N. FASSI', 'H. ALAMI', 'M. SLAOUI', 'Y. NACIRI']
    C = [(150, 28, 32), (24, 52, 104), (238, 232, 216), (236, 188, 48), (32, 92, 66), (24, 24, 28), (210, 96, 40), (118, 160, 190), (244, 244, 240), (96, 44, 88), (64, 128, 132), (196, 60, 86), (222, 206, 172), (84, 60, 42), (246, 246, 246), (180, 190, 60)]
    for i in range(96):
        c = R.choice(C); dark = sum(c) < 380; k = (244, 236, 214) if dark else (28, 28, 32); g = Image.new('RGB', (ch, cw), c); q = ImageDraw.Draw(g); s = i % 6
        if s in (0, 3): q.rectangle([ch * .04, 0, ch * .06, cw], fill=k); q.rectangle([ch * .94, 0, ch * .96, cw], fill=k)
        if s == 1: q.rectangle([ch * .72, 0, ch, cw], fill=R.choice(C))
        if s == 4: q.rectangle([0, 0, ch * .16, cw], fill=R.choice(C)); q.ellipse([ch * .17, cw * .35, ch * .17 + cw * .3, cw * .65], fill=k)
        t = R.choice(A); f = F(FN[R.randrange(8)], R.randint(44, 66)); 
        while q.textlength(t, f) > ch * .46: f = f.font_variant(size=f.size - 4)
        q.text((ch * .42, cw / 2), t, k, f, anchor='mm'); q.text((ch * .82, cw / 2), R.choice(N), k if s != 1 else (250, 250, 250), F(FN[2], 20), anchor='mm'); S.paste(g.rotate(90, expand=True), (i % 16 * cw, i // 16 * ch))
    x = np.asarray(S).astype('f'); v = .80 + .2 * np.sin(np.pi * ((np.arange(W) % cw + .5) / cw)) ** .5; x[:H - 128] *= v[None, :, None]; grain(Image.fromarray(np.clip(x, 0, 255).astype('uint8')), 4).save(T + 'goods_spines_diff.png')
def posters():
    W, H = 2048, 2048; w, h = 512, 1024; S = Image.new('RGB', (W, H), 'white'); cell = lambda i, im: S.paste(im, (i % 4 * w, i // 4 * h)); mm = lambda d, x, y, t, f, c: d.text((x, y), t, c, f, anchor='mm')
    for i, (rows, bg, fg) in enumerate([(['E', 'F P', 'T O Z', 'L P E D', 'P E C F D', 'E D F C Z P', 'F E L O P Z D', 'D E F P O T E C'], (236, 236, 232), (26, 26, 28)), (['5', '2 7', '9 4', '7 3 4', '6 2 5 8', '4 7 2 9 3', '8 3 6 5 2 9'], (70, 72, 74), (240, 240, 238))]):
        im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im); y = 150; s = 210
        for r in rows: mm(d, w / 2, y, r, F(SUP + 'DIN Condensed Bold.ttf', int(s * 1.15)), fg); y += s * .62 + 42; s *= .72
        mm(d, w / 2, h - 60, 'CHOUF MZYAN', F(SUP + 'DIN Condensed Bold.ttf', 34), fg); cell(i, im)
    im = Image.new('RGB', (w, h), (196, 24, 28)); d = ImageDraw.Draw(im); mm(d, w / 2, 210, 'SOLDES', F(SUP + 'Futura.ttc', 118), 'white'); mm(d, w / 2, 480, '-50%', F(SUP + 'Impact.ttf', 210), (255, 226, 60)); mm(d, w / 2, 700, 'GHIR HAD', F(SUP + 'Futura.ttc', 70), 'white'); mm(d, w / 2, 785, 'SIMANA', F(SUP + 'Futura.ttc', 70), 'white'); cell(2, im)
    im = Image.new('RGB', (w, h), (244, 240, 230)); d = ImageDraw.Draw(im); d.rectangle([26, 26, w - 26, h - 26], outline=(30, 60, 50), width=5); mm(d, w / 2, 200, 'JDID', F(SUP + 'Didot.ttc', 150), (30, 60, 50)); mm(d, w / 2, 330, 'COLLECTION', F(SUP + 'Futura.ttc', 52), (30, 60, 50)); mm(d, w / 2, 400, 'CHTWA 2027', F(SUP + 'Futura.ttc', 52), (30, 60, 50)); d.ellipse([136, 540, 376, 780], fill=(190, 92, 48)); mm(d, w / 2, 660, '-20%', F(SUP + 'Futura.ttc', 78), 'white'); mm(d, w / 2, 870, 'DKHOL CHOUF', F(SUP + 'Futura.ttc', 46), (30, 60, 50)); cell(3, im)
    im = Image.new('RGB', (w, h), (30, 32, 31)); d = ImageDraw.Draw(im); c = (226, 224, 214); f = F(SUP + 'Chalkduster.ttf', 32); mm(d, w / 2, 90, 'LMENU', F(SUP + 'Chalkduster.ttf', 76), (246, 214, 130)); d.line([(70, 150), (440, 158)], fill=c, width=4)
    for k, (a, b) in enumerate([('Croissant', 4), ('Pain choco', 5), ('Msemen', 4), ('Baghrir', 4), ('Harcha', 5), ('Briwat', 6), ('Kaab ghzal', 7), ('Mille-feuille', 12), ('Tarte citron', 15), ('Atay', 8), ('Qahwa', 10), ('Nss nss', 12), ('3assir limoun', 14)]): d.text((48, 190 + k * 58), a, c, f); d.text((w - 48, 190 + k * 58), f'{b} dh', c, f, anchor='ra')
    b = im.filter(ImageFilter.GaussianBlur(26)); im = Image.blend(im, b, .12); cell(4, im)
    im = Image.new('RGB', (w, h), (250, 250, 248)); d = ImageDraw.Draw(im); k = (24, 26, 30); mm(d, w / 2, 130, 'HORAIRES', F(SUP + 'Futura.ttc', 74), k); d.line([(60, 190), (452, 190)], fill=k, width=5)
    for j, (a, b) in enumerate([('Tnin', '9h30 - 20h'), ('Tlat', '9h30 - 20h'), ('Larb3', '9h30 - 20h'), ('Khmis', '9h30 - 20h'), ('Jm3a', '15h - 20h30'), ('Sebt', '9h30 - 21h'), ('L7ed', 'Fermé')]): d.text((60, 240 + j * 78), a, k, F(SUP + 'Futura.ttc', 44)); d.text((452, 240 + j * 78), b, k, F(SUP + 'Futura.ttc', 44), anchor='ra')
    mm(d, w / 2, 880, 'MER7BA BIKOUM', F(SUP + 'Futura.ttc', 44), (176, 40, 36)); cell(5, im)
    for i, (bg, a, b, fg) in ((6, ((214, 180, 160), 'NDADER', 'DYAL CHEMS', (60, 30, 22))), (7, ((40, 66, 92), 'CARTE', 'BANCAIRE OK', (240, 240, 236)))): im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im); mm(d, w / 2, 800, a, F(SUP + 'Futura.ttc', 84), fg); mm(d, w / 2, 890, b, F(SUP + 'Futura.ttc', 52), fg); cell(i, im)
    grain(S, 2).save(T + 'goods_posters_diff.png')
def pastry():      # 2 x 2: crust, pale dough, side of a layer cake, strawberries; cut out of the photo textures of the scanned croissant and cakes (Poly Haven, CC0), edges mirrored
    G = os.path.join(T, '..', 'source', 'goods') + '/'; op = lambda n, k: Image.open(f'{G}ph_{n}/textures/{n}_{k}_1k.jpg').convert('RGB')
    def crop(im, a, b, c, d, s=512): w, h = im.size; q = im.crop((int(a * w), int(b * h), int(c * w), int(d * h))).resize((s // 2, s // 2), Image.LANCZOS); o = Image.new('RGB', (s, s)); o.paste(q, (0, 0)); o.paste(q.transpose(0), (s // 2, 0)); o.paste(q.transpose(1), (0, s // 2)); o.paste(q.transpose(0).transpose(1), (s // 2, s // 2)); return o
    for k in ('diff', 'nor_gl'):
        S = Image.new('RGB', (1024, 1024), (128, 128, 255)); c = op('croissant', k); cr = crop(c, .20, .34, .80, .72); S.paste(cr, (0, 0)); q = np.asarray(crop(c, .22, .36, .5, .66)).astype('f')
        if k == 'diff': m = q.mean(2, keepdims=True); q = np.clip((m - m.mean()) / 128 * .5 + 1, .6, 1.2) * np.array([226, 200, 158.])
        S.paste(Image.fromarray(np.clip(q, 0, 255).astype('uint8')), (512, 0)); ca = op('carrot_cake', k); sp, cm = crop(ca, .26, .5, .39, .9), crop(ca, .30, .28, .5, .36); L = Image.new('RGB', (512, 512)); y = 0
        for h, t in ((40, cm), (110, sp), (44, cm), (120, sp), (44, cm), (154, sp)): L.paste(t.crop((0, 0, 512, h)), (0, y)); y += h
        S.paste(L, (0, 512)); S.paste(op('strawberry_chocolate_cake', k).crop((330, 345, 635, 650)).resize((512, 512)), (512, 512)); S.save(T + f'goods_pastry_{k}.jpg', quality=93)
def dials():
    S = Image.new('RGB', (2048, 1024), (20, 20, 22)); mm = lambda d, x, y, t, f, c: d.text((x, y), t, c, f, anchor='mm')
    for i, (bg, fg, ac, num) in enumerate([((246, 245, 240), (28, 28, 30), (170, 30, 30), 1), ((16, 17, 20), (236, 236, 232), (220, 120, 30), 0), ((18, 42, 84), (226, 226, 222), (226, 226, 222), 0), ((224, 208, 170), (70, 44, 20), (30, 50, 110), 2), ((22, 70, 52), (226, 200, 130), (226, 200, 130), 0), ((250, 250, 250), (150, 110, 50), (150, 110, 50), 2), ((60, 60, 64), (240, 240, 240), (240, 200, 60), 1), ((240, 226, 222), (150, 90, 70), (150, 90, 70), 0)]):
        im = Image.new('RGB', (512, 512), bg); y, x = np.mgrid[0:512, 0:512] - 256.; a = np.arctan2(y, x); r = np.hypot(x, y); v = 1 + .10 * np.cos(a * 2 + .7) * (sum(bg) < 400) - .12 * (r / 256) ** 4; im = Image.fromarray(np.clip(np.asarray(im) * v[..., None], 0, 255).astype('uint8')); d = ImageDraw.Draw(im); P = lambda t, r_: (256 + r_ * np.sin(t), 256 - r_ * np.cos(t))
        for k in range(60): t = k * np.pi / 30; d.line([P(t, 244), P(t, 232 if k % 5 else 222)], fill=fg, width=3 if k % 5 else 6)
        for k in range(12):
            t = k * np.pi / 6
            if num: mm(d, *P(t, 186), (['12', *map(str, range(1, 12))] if num == 1 else ['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'])[k], F(SUP + ('Arial Bold.ttf' if num == 1 else 'Times New Roman Bold.ttf'), 46 if num == 1 else 38), fg)
            else: d.line([P(t, 212), P(t, 168)], fill=fg, width=15 if k % 3 == 0 else 9)
        if i % 3 == 1: [d.ellipse([256 + a_ - 46, 256 + b_ - 46, 256 + a_ + 46, 256 + b_ + 46], outline=fg, width=4) for a_, b_ in ((-88, 0), (88, 0), (0, 92))]
        mm(d, 256, 158, ('LWEQT', 'CASA', 'DARNA')[i % 3], F(SUP + 'Futura.ttc', 26), fg); h = (10 + i * .1) * np.pi / 6; m_ = (9 + i) * np.pi / 30
        for t, l, w_ in ((h, 120, 17), (m_, 190, 12)): d.line([P(t + np.pi, 26), P(t, l)], fill=fg, width=w_)
        t = (34 + i * 3) * np.pi / 30; d.line([P(t + np.pi, 50), P(t, 205)], fill=ac, width=4); d.ellipse([244, 244, 268, 268], fill=ac); S.paste(im, (i % 4 * 512, i // 4 * 512))
    S.save(T + 'goods_dials_diff.png')
def lacquer():      # painted wood: almost even, with faint roller marks, small scuffs and finger marks (from the plaster photo)
    a = np.asarray(Image.open(T + 'white_plaster_02_diff.jpg').convert('L').resize((1024, 1024))).astype('f'); lo = np.asarray(Image.fromarray(a.astype('uint8')).filter(ImageFilter.GaussianBlur(24))).astype('f'); b = 226 + (a - lo) * .10 + (lo - lo.mean()) * .22; im = Image.fromarray(np.clip(b, 0, 255).astype('uint8')); m = Image.new('L', (1024, 1024)); d = ImageDraw.Draw(m)
    for _ in range(70): x, y, t, l = R.random() * 1024, R.random() * 1024, R.uniform(-.5, .5), R.uniform(8, 70); d.line([(x, y), (x + l * np.cos(t), y + l * np.sin(t))], fill=R.randint(20, 90), width=R.choice([1, 1, 2]))
    x = np.asarray(im).astype('f') - np.asarray(m.filter(ImageFilter.GaussianBlur(.8))).astype('f') * .45; x = np.stack([x, x * .992, x * .972], 2); Image.fromarray(np.clip(x, 0, 255).astype('uint8')).save(T + 'goods_lacquer_diff.jpg', quality=93)
    a = np.asarray(Image.open(T + 'white_plaster_02_diff.jpg').convert('RGB')).astype('f'); q = a.mean(2, keepdims=True); m_ = q.mean(); Image.fromarray(np.clip(m_ + (q - m_) * .30 + (a - q) * .3, 0, 255).astype('uint8')).save(T + 'goods_softplaster_diff.jpg', quality=93)      # the same plaster, freshly painted
spines(); posters(); lacquer(); pastry(); dials(); print('PRINTS')

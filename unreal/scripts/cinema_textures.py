# Paints the eight invented film posters of CINEGRAMA as one sheet, 4 x 2.   python3 scripts/cinema_textures.py
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures'); W, H = 768, 1068; g = np.random.default_rng(7); F = '/System/Library/Fonts/Supplemental/'
def font(n, s, i=0): return ImageFont.truetype(F + n, s, index=i)
def sky(*cs):
    t = np.linspace(0, 1, H)[:, None]; k = np.linspace(0, 1, len(cs)); a = np.stack([np.interp(t[:, 0], k, [c[j] for c in cs]) for j in range(3)], 1)[:, None].repeat(W, 1); a += g.normal(0, 5, (H, W, 1)); return Image.fromarray(np.clip(a, 0, 255).astype('uint8'))
def glow(im, x, y, r, c, k=1.): b = Image.new('RGB', (W, H)); ImageDraw.Draw(b).ellipse((x - r, y - r, x + r, y + r), fill=tuple(int(v * k) for v in c)); return ImageChops.screen(im, b.filter(ImageFilter.GaussianBlur(r * .5)))
def text(im, s, y, f, size, c, wmax=W - 90, shadow=True):
    ft = font(f, size); d = ImageDraw.Draw(im); w = d.textlength(s, font=ft)
    if w > wmax: ft = font(f, int(size * wmax / w)); w = d.textlength(s, font=ft)
    if shadow: d.text(((W - w) / 2 + 4, y + 5), s, font=ft, fill=(0, 0, 0))
    d.text(((W - w) / 2, y), s, font=ft, fill=c)
def foot(im, c): text(im, 'FILM DYAL DAR LBIDA   ·   F SINIMA DABA', H - 62, 'Arial Narrow Bold.ttf', 26, c, shadow=False); text(im, 'IKHRAJ  ·  MOUSIQA  ·  TASWIR  ·  MONTAGE', H - 98, 'Arial Narrow.ttf', 24, c, shadow=False)
def city(d, y, c, seed, hmax=200, lit=None):
    r = np.random.default_rng(seed); x = 0
    while x < W:
        w, h = int(r.integers(34, 96)), int(r.integers(50, hmax)); d.rectangle((x, y - h, x + w, H), fill=c)
        if lit:
            for i in range(x + 7, x + w - 8, 13):
                for j in range(y - h + 9, y, 17):
                    if r.random() < .4: d.rectangle((i, j, i + 6, j + 8), fill=lit)
        x += w
def minaret(d, x, y, h, c): w = h * .13; d.rectangle((x - w, y - h, x + w, H), fill=c); d.rectangle((x - w * 1.15, y - h - 6, x + w * 1.15, y - h + 6), fill=c); d.rectangle((x - w * .5, y - h * 1.2, x + w * .5, y - h), fill=c); d.polygon([(x - w * .5, y - h * 1.2), (x + w * .5, y - h * 1.2), (x, y - h * 1.32)], fill=c)
def person(d, x, y, h, c, robe=False, hat=False):      # standing figure, feet at y
    r = h * .068; d.ellipse((x - r, y - h, x + r, y - h + 2.3 * r), fill=c); s = h * .13
    d.polygon([(x - r * .5, y - h + 2 * r), (x + r * .5, y - h + 2 * r), (x + s, y - h * .80), (x + s * 1.15, y - h * .46), (x + s * .8, y - h * .46), (x + s * .62, y - h * .70), (x + s * (.75 if not robe else 1.1), y - h * (.45 if not robe else .02)), (x + s * .62, y), (x + s * .12, y), (x, y - h * (.44 if not robe else .02)), (x - s * .12, y), (x - s * .62, y), (x - s * (.75 if not robe else 1.1), y - h * (.45 if not robe else .02)), (x - s * .62, y - h * .70), (x - s * .8, y - h * .46), (x - s * 1.15, y - h * .46), (x - s, y - h * .80)], fill=c)
    if hat: d.rectangle((x - r * 1.9, y - h + r * .45, x + r * 1.9, y - h + r * .75), fill=c); d.rectangle((x - r * 1.05, y - h - r * .7, x + r * 1.05, y - h + r * .7), fill=c)
def car(d, x, y, l, c, lamp=None, roof=False):
    p = [(0, -.10), (.02, -.22), (.20, -.26), (.33, -.40), (.68, -.40), (.82, -.26), (.98, -.22), (1, -.08), (.97, -.05), (.03, -.05)]; d.polygon([(x + a * l, y + b * l) for a, b in p], fill=c)
    for a in (.2, .8): d.ellipse((x + (a - .08) * l, y - .14 * l, x + (a + .08) * l, y + .02 * l), fill=(8, 8, 9))
    d.polygon([(x + a * l, y + b * l) for a, b in ((.25, -.265), (.35, -.375), (.49, -.375), (.49, -.265))], fill=(30, 40, 52)); d.polygon([(x + a * l, y + b * l) for a, b in ((.52, -.265), (.52, -.375), (.66, -.375), (.77, -.265))], fill=(30, 40, 52))
    if roof: d.rectangle((x + .43 * l, y - .46 * l, x + .57 * l, y - .40 * l), fill=(240, 200, 60))
def palm(d, x, y, h, c):
    d.line([(x, y), (x + h * .03, y - h * .5), (x + h * .01, y - h)], fill=c, width=max(4, int(h * .035)))
    for a in np.linspace(-.35, math.pi + .35, 13): q = [(x + h * .01 + math.cos(a) * h * .34 * t, y - h - math.sin(a) * h * .26 * t + h * .20 * t * t) for t in np.linspace(0, 1, 8)]; d.line(q, fill=c, width=max(5, int(h * .03)))
def p1():      # night drive
    im = sky((10, 10, 34), (38, 20, 72), (150, 45, 80), (30, 14, 30)); im = glow(im, 560, 300, 95, (255, 220, 170), .9); d = ImageDraw.Draw(im); d.ellipse((490, 230, 630, 370), fill=(250, 226, 180)); city(d, 700, (18, 12, 32), 3, 260, (250, 190, 90)); minaret(d, 170, 700, 330, (12, 9, 24)); d.rectangle((0, 780, W, H), fill=(12, 10, 18)); im = glow(im, 90, 850, 120, (255, 200, 120), .8); d = ImageDraw.Draw(im); car(d, 90, 880, 590, (176, 26, 22), roof=True); text(im, 'LILA F CASA', 70, 'Futura.ttc', 118, (255, 214, 92)); text(im, "TAXI WA7ED, MDINA KAMLA", 930, 'Arial Narrow Bold.ttf', 34, (240, 225, 210)); foot(im, (170, 150, 160)); return im
def p2():      # the sea
    im = sky((250, 196, 120), (246, 150, 96), (214, 96, 84), (30, 78, 110), (10, 40, 70)); im = glow(im, 384, 520, 130, (255, 240, 190)); d = ImageDraw.Draw(im); d.ellipse((264, 400, 504, 640), fill=(255, 236, 176)); d.rectangle((0, 590, W, H), fill=(18, 70, 98))
    for i in range(70): y = 596 + i * i * .1; x = g.uniform(0, W); d.line([(x, y), (x + g.uniform(30, 170), y)], fill=(250, 190, 130) if abs(x - 340) < 170 else (60, 120, 140), width=3)
    person(d, 300, 930, 330, (14, 22, 34)); person(d, 420, 940, 300, (14, 22, 34), robe=True); text(im, "L'B7AR", 90, 'Didot.ttc', 190, (255, 250, 235)); text(im, 'une histoire de Aïn Diab', 300, 'Baskerville.ttc', 46, (80, 28, 24), shadow=False); foot(im, (190, 215, 220)); return im
def p3():      # comedy, flat colour
    im = Image.new('RGB', (W, H), (246, 196, 40)); d = ImageDraw.Draw(im)
    for i in range(24): a, b = i * math.pi / 12, (i + .5) * math.pi / 12; d.polygon([(384, 640), (384 + 1500 * math.cos(a), 640 + 1500 * math.sin(a)), (384 + 1500 * math.cos(b), 640 + 1500 * math.sin(b))], fill=(250, 212, 84))
    for x, h, c, r in ((170, 470, (196, 42, 38), 0), (384, 560, (24, 86, 116), 1), (600, 500, (40, 120, 84), 0)): person(d, x, 950, h, c, robe=bool(r), hat=x == 600)
    text(im, 'CHKOUN KLA', 60, 'Impact.ttf', 150, (196, 42, 38), shadow=False); text(im, 'LCOUSCOUS ?', 210, 'Impact.ttf', 150, (24, 60, 90), shadow=False); foot(im, (90, 60, 10)); return im
def p4():      # fog, lighthouse
    im = sky((14, 30, 38), (38, 74, 84), (120, 150, 148), (24, 44, 50)); b = Image.new('RGB', (W, H)); ImageDraw.Draw(b).polygon([(500, 330), (-200, 60), (-200, 420)], fill=(210, 215, 160)); im = ImageChops.screen(im, b.filter(ImageFilter.GaussianBlur(26))); d = ImageDraw.Draw(im); d.polygon([(462, 820), (482, 350), (524, 350), (548, 820)], fill=(222, 222, 212)); [d.polygon([(480 - (y - 350) * .043, y), (526 + (y - 350) * .051, y), (529 + (y - 350) * .051, y + 60), (477 - (y - 350) * .043, y + 60)], fill=(150, 32, 28)) for y in (430, 570, 710)]; d.rectangle((474, 300, 532, 352), fill=(250, 240, 180)); d.polygon([(468, 302), (538, 302), (503, 262)], fill=(60, 20, 20)); d.polygon([(0, 850), (260, 800), (460, 812), (W, 790), (W, H), (0, H)], fill=(10, 20, 24)); person(d, 210, 850, 250, (6, 12, 15), hat=True); text(im, 'EL HANK', 90, 'Copperplate.ttc', 150, (232, 236, 226)); text(im, 'li dkhel ma khrej', 880, 'Georgia Italic.ttf', 48, (200, 214, 205)); foot(im, (120, 140, 140)); return im
def p5():      # race
    im = sky((250, 90, 30), (255, 150, 40), (70, 20, 60), (20, 8, 30)); d = ImageDraw.Draw(im)
    for i in range(80): y = g.uniform(330, 980); x = g.uniform(-200, W); l = g.uniform(100, 420); d.line([(x, y), (x + l, y - l * .1)], fill=(255, 200, 110) if g.random() < .5 else (120, 40, 80), width=int(g.integers(1, 6)))
    car(d, 60, 640, 420, (30, 90, 160)); car(d, 190, 900, 540, (225, 225, 228)); text(im, 'CORNICHE', 60, 'Impact.ttf', 180, (255, 255, 255)); text(im, '200 F SSA3A', 250, 'Impact.ttf', 90, (30, 10, 30), shadow=False); foot(im, (210, 150, 160)); return im
def p6():      # love story, palms
    im = sky((255, 206, 196), (250, 150, 160), (150, 70, 130), (50, 26, 80)); im = glow(im, 384, 470, 170, (255, 245, 220), .9); d = ImageDraw.Draw(im); city(d, 780, (92, 40, 104), 9, 150); minaret(d, 384, 780, 390, (82, 34, 96)); [palm(d, x, 980, h, (34, 14, 50)) for x, h in ((90, 480), (680, 540), (20, 330))]; d.rectangle((0, 900, W, H), fill=(34, 14, 50)); person(d, 340, 930, 210, (18, 6, 28)); person(d, 420, 930, 196, (18, 6, 28), robe=True); text(im, '7OBB F TRAMWAY', 80, 'Futura.ttc', 110, (120, 24, 70), shadow=False); text(im, 'Ligne 1, siège 14', 210, 'Baskerville.ttc', 50, (96, 30, 80), shadow=False); foot(im, (190, 150, 200)); return im
def p7():      # space
    im = sky((4, 6, 16), (10, 16, 44), (60, 26, 20), (120, 48, 24)); d = ImageDraw.Draw(im); [d.point((float(g.uniform(0, W)), float(g.uniform(0, 650))), fill=(255, 255, 255)) for _ in range(700)]; im = glow(im, 560, 330, 150, (230, 110, 60), .5); d = ImageDraw.Draw(im); d.ellipse((410, 180, 710, 480), fill=(196, 92, 52)); d.ellipse((380, 170, 660, 440), fill=(6, 10, 26)); d.polygon([(0, 860), (180, 790), (400, 850), (600, 780), (W, 840), (W, H), (0, H)], fill=(110, 42, 20)); d.ellipse((130, 680, 330, 880), fill=(210, 206, 196)); d.rectangle((130, 790, 330, 880), fill=(110, 42, 20)); person(d, 500, 890, 260, (226, 222, 214)); d.ellipse((474, 628, 526, 684), fill=(226, 222, 214)); d.ellipse((482, 638, 520, 670), fill=(20, 30, 50)); text(im, 'DERB', 60, 'Futura.ttc', 150, (240, 236, 226)); text(im, 'LMERRIKH', 200, 'Futura.ttc', 150, (240, 130, 70)); foot(im, (230, 180, 150)); return im
def p8():      # family drama, a door
    im = sky((22, 70, 90), (28, 96, 116), (16, 50, 66)); d = ImageDraw.Draw(im)
    for i in range(-1, 9):
        for j in range(-1, 13): x, y = i * 96 + (j % 2) * 48, j * 90; d.polygon([(x, y - 34), (x + 34, y), (x, y + 34), (x - 34, y)], outline=(60, 140, 156), width=3); d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(200, 170, 90))
    d.rectangle((214, 470, 554, 960), fill=(222, 190, 120)); d.pieslice((180, 290, 588, 700), 180, 360, fill=(222, 190, 120)); d.rectangle((244, 500, 524, 960), fill=(70, 30, 16)); d.pieslice((214, 330, 554, 670), 180, 360, fill=(70, 30, 16)); d.rectangle((380, 500, 524, 960), fill=(252, 220, 140)); person(d, 446, 955, 300, (30, 14, 10), robe=True); text(im, 'DAR JEDDI', 80, 'Didot.ttc', 150, (248, 232, 196)); foot(im, (150, 200, 206)); return im
S = Image.new('RGB', (4 * W, 2 * H)); [S.paste(p(), (i % 4 * W, i // 4 * H)) for i, p in enumerate((p1, p2, p3, p4, p5, p6, p7, p8))]
S.resize((2048, 2048), Image.LANCZOS).save(OUT + '/cine_posters_diff.jpg', quality=92); S.resize((W * 2, H)).save('/private/tmp/mallwork/posters.jpg'); print('posters')

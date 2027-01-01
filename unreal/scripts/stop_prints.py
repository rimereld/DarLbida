"""Everything printed or lit at the tram stop: screen and notices of the ticket machines, gate screen, departure sign, red sign over the gates -> textures/tram_prints_diff.png (2048 x 2048; cells in blender/tram_gates.py)
Texts: Darija mixed with French, no operator's name      python3 scripts/stop_prints.py"""
import math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures/tram_prints_diff.png'); im = Image.new('RGB', (2048, 2048), (20, 20, 21)); d = ImageDraw.Draw(im); F = lambda s, i=1: ImageFont.truetype('/System/Library/Fonts/HelveticaNeue.ttc', s, index=i); T = lambda x, y, t, s, c, i=1, a='mm': d.text((x, y), t, font=F(s, i), fill=c, anchor=a)
def star(x, y, r, c): d.polygon([(x + r * (1 if k % 2 == 0 else .74) * math.cos(k * math.pi / 8), y + r * (1 if k % 2 == 0 else .74) * math.sin(k * math.pi / 8)) for k in range(16)], fill=c)
def chair(x, y, s, c):      # wheelchair sign
    w = max(3, int(s * .09)); d.ellipse((x - .10 * s, y - .50 * s, x + .08 * s, y - .32 * s), fill=c); d.line([(x - .02 * s, y - .30 * s), (x, y + .02 * s), (x + .22 * s, y + .02 * s), (x + .32 * s, y + .34 * s), (x + .42 * s, y + .30 * s)], fill=c, width=w, joint='curve'); d.line([(x - .01 * s, y - .14 * s), (x + .18 * s, y - .14 * s)], fill=c, width=w); d.arc((x - .30 * s, y - .08 * s, x + .20 * s, y + .42 * s), 20, 260, fill=c, width=w)
# touch screen 0,0 - 900,1000
d.rectangle((0, 0, 900, 1000), fill=(196, 222, 232)); d.rectangle((0, 0, 900, 130), fill=(38, 92, 128)); star(80, 65, 40, (240, 245, 246)); T(150, 65, 'MERHBA BIK', 62, (240, 245, 246), 1, 'lm'); T(840, 65, '12:40', 44, (240, 245, 246), 0, 'rm')
T(450, 190, 'ACHNOU BGHITI ?', 48, (24, 50, 66))
for i, (a, b, c) in enumerate((('TICKET 1 SFAR', '7 DH', (206, 66, 46)), ('TICKET 2 SFAR', '13 DH', (206, 66, 46)), ('3AMMER LCARTE', '+ DH', (52, 128, 96)), ('LABONNEMENT', 'CHHER', (196, 138, 32)))): y = 250 + i * 155; d.rounded_rectangle((60, y, 840, y + 128), 26, fill=(246, 249, 250), outline=(120, 160, 178), width=4); d.rounded_rectangle((60, y, 160, y + 128), 26, fill=c); star(110, y + 64, 30, (246, 249, 250)); T(190, y + 64, a, 50, (24, 50, 66), 1, 'lm'); T(810, y + 64, b, 44, c, 1, 'rm')
for i, t in enumerate(('DARIJA', 'FRANCAIS', 'ENGLISH')): d.rounded_rectangle((60 + i * 268, 890, 305 + i * 268, 960), 18, fill=(38, 92, 128)); T(182 + i * 268, 925, t, 32, (240, 245, 246))
# notice: card sold here 900,0 - 2048,300
d.rectangle((900, 0, 2048, 300), fill=(232, 229, 220)); T(940, 60, 'HNA KAYNA LCARTE', 64, (26, 26, 28), 1, 'lm'); T(940, 122, 'carte rechargeable en vente ici', 42, (60, 60, 62), 0, 'lm'); star(1000, 220, 52, (196, 44, 38)); T(1000, 220, 'DT', 40, (240, 238, 230)); c = Image.new('RGBA', (330, 210), (0, 0, 0, 0)); q = ImageDraw.Draw(c); q.rounded_rectangle((0, 0, 329, 209), 22, fill=(196, 60, 36)); q.polygon([(0, 150), (330, 60), (330, 209), (0, 209)], fill=(222, 140, 40)); q.rounded_rectangle((30, 50, 90, 95), 8, fill=(222, 196, 120)); c = c.rotate(9, expand=True, resample=Image.BICUBIC); im.paste(c, (1620, 30), c); T(1275, 225, '15 DH  ·  5 SNIN', 48, (196, 44, 38))
# notice: pay the subscription here 900,300 - 1500,800
d.rectangle((900, 300, 1500, 800), fill=(234, 232, 225)); [T(1200, 370 + i * 62, t, 50, (30, 30, 32)) for i, t in enumerate(('KHELLES', 'LABONNEMENT', 'DYALEK HNA'))]; [T(1200, 575 + i * 44, t, 36, (78, 78, 80), 0) for i, t in enumerate(('Payez votre', 'abonnement ici'))]; d.polygon([(900, 690), (1500, 630), (1500, 800), (900, 800)], fill=(226, 190, 150)); star(1110, 735, 38, (196, 44, 38)); d.rounded_rectangle((1210, 700, 1310, 765), 10, fill=(196, 60, 36)); d.line([(930, 420), (980, 405)], fill=(214, 212, 204), width=5)
# gate screen 1500,300 - 2048,700
d.rectangle((1500, 300, 2048, 700), fill=(70, 104, 190)); d.rectangle((1500, 300, 2048, 372), fill=(36, 58, 128)); T(1774, 336, 'T1', 46, (232, 238, 250)); T(1774, 460, 'QERREB LCARTE', 54, (240, 244, 252)); T(1774, 530, 'Validez votre titre', 38, (206, 216, 240), 0); d.rounded_rectangle((1690, 580, 1858, 660), 12, outline=(240, 244, 252), width=6); [d.arc((1720 - i * 16 + 54, 590 - i * 8, 1828 + i * 16 - 54, 650 + i * 8), -50, 50, fill=(240, 244, 252), width=6) for i in range(0, 3)]
# departure sign 0,1000 - 2048,1160, lamp dots
L = Image.new('L', (256, 20), 0); q = ImageDraw.Draw(L); q.fontmode = '1'; q.text((6, 9), 'T1', font=F(15), fill=255, anchor='lm'); q.text((132, 9), 'LCORNICHE', font=F(15), fill=255, anchor='mm'); q.text((250, 9), '03', font=F(15), fill=255, anchor='rm'); d.rectangle((0, 1000, 2048, 1160), fill=(7, 6, 6))
for x in range(256):
    for y in range(20): X, Y = x * 8 + 4, 1004 + y * 8; d.ellipse((X - 3, Y - 3, X + 3, Y + 3), fill=(255, 138, 30) if L.getpixel((x, y)) > 110 else (26, 18, 12))
# red sign over the gates 0,1180 - 2048,1340
R = (186, 30, 42); W = (238, 234, 226); d.rectangle((0, 1180, 2048, 1340), fill=R); T(34, 1260, 'DKHOUL MEMNOU3', 56, W, 1, 'lm')
def noway(x): d.ellipse((x - 46, 1214, x + 46, 1306), fill=W); d.rectangle((x - 30, 1250, x + 30, 1270), fill=R)
def only(x, t): w = d.textlength(t, font=F(50)); d.rounded_rectangle((x, 1208, x + w + 150, 1312), 12, outline=W, width=6); T(x + 24, 1260, t, 50, W, 1, 'lm'); chair(x + w + 92, 1258, 84, W); return x + w + 150
noway(680); x = only(760, 'GHIR'); noway(x + 90); T(x + 170, 1260, 'Accès interdit', 58, W, 1, 'lm'); only(x + 590, 'Sauf')
# door stickers, keypad legend, yellow number, green arrow, red cross
d.rectangle((0, 1360, 560, 1660), fill=(226, 224, 216)); T(280, 1420, 'LMONNAIE', 60, (30, 30, 32)); T(280, 1490, '1 · 2 · 5 · 10 DH', 48, (30, 30, 32)); T(280, 1560, '20 · 50 · 100 DH', 48, (30, 30, 32)); T(280, 1620, 'makayrjje3ch kter men 50 DH', 30, (90, 90, 92), 0)
for k, t in enumerate('123456789*0#'): x, y = 580 + (k % 3) * 110, 1360 + (k // 3) * 80; d.rounded_rectangle((x + 4, y + 4, x + 104, y + 74), 10, fill=(178, 180, 180)); T(x + 54, y + 39, t, 48, (20, 20, 22))
d.rounded_rectangle((940, 1360, 1240, 1660), 50, fill=(226, 160, 22), outline=(240, 238, 230), width=14); T(1090, 1510, '10', 190, (24, 24, 24))
d.rectangle((1260, 1360, 1560, 1660), fill=(6, 8, 7)); [d.ellipse((1260 + 20 + i * 20 - 6, 1380 + j * 20 - 6, 1260 + 20 + i * 20 + 6, 1380 + j * 20 + 6), fill=(50, 255, 110) if (j in (6, 7) and 2 <= i <= 11) or (abs(j - 6.5) <= (11.5 - i) and i >= 7 and abs(abs(j - 6.5) - (11.5 - i)) < 1.6) else (12, 20, 15)) for i in range(14) for j in range(14)]
d.rectangle((1580, 1360, 1880, 1660), fill=(8, 6, 6)); [d.ellipse((1580 + 20 + i * 20 - 6, 1380 + j * 20 - 6, 1580 + 20 + i * 20 + 6, 1380 + j * 20 + 6), fill=(255, 44, 30) if abs(abs(i - 6.5) - abs(j - 6.5)) < 1.1 and abs(i - 6.5) < 5.2 else (22, 12, 11)) for i in range(14) for j in range(14)]
im.save(OUT)

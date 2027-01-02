"""Draws 24 invented book covers (6 x 4): photo or cloth textures with Darija and French titles, rubbed corners. python3 scripts/book_covers.py <textures dir>"""
import sys, random, glob, os; from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
r = random.Random(9); T = sys.argv[1] + '/'; W, H = 340, 500; o = Image.new('RGB', (6 * W, 4 * H)); F = '/System/Library/Fonts/Supplemental/'; fonts = ['Didot.ttc', 'Futura.ttc', 'GillSans.ttc', 'Georgia.ttf', 'Baskerville.ttc', 'AmericanTypewriter.ttc']
tt = ['Lwalida', 'Tramway 7', 'Casa b lil', 'Qahwa w sukkar', 'Derb Lkbir', 'Lbhar d 3ari', 'La maison bleue', 'Hkayat jeddati', 'Atay', 'Le dernier taxi', 'Souk', 'Chta f Casa', 'Zellige', 'Bent lhouma', 'Une nuit au port', 'Tbissla', 'Lghorba', 'Le jardin de Zineb', 'Rass derb', 'Nhar lkhmis', 'Carnet de Casa', 'Khobz w zitoun', 'Mosaique', 'Ana w khouya']; au = ['N. Bennis', 'S. Lahlou', 'Y. Tazi', 'H. Amrani', 'K. Ziani', 'L. Sefrioui']
bg = [f for n in ('mosq_dado', 'home_zellige', 'mkt_carved', 'floral_jacquard', 'quatrefoil_jacquard_fabric', 'rough_linen', 'peeling_painted_wall', 'cobblestone_05', 'mosq_ceiling', 'sandstone_cracks', 'dense_sand', 'mosq_teal') for f in glob.glob(T + n + '_diff.jpg')]
for i in range(24):
    im = Image.open(bg[i % len(bg)]).convert('RGB'); s = r.randint(500, min(im.size)); x, y = r.randint(0, im.width - s), r.randint(0, im.height - s); im = im.crop((x, y, x + int(s * .68), y + s)).resize((W, H), 3); tint = r.choice([(190, 60, 40), (20, 60, 95), (225, 200, 150), (30, 85, 70), (235, 235, 228), (110, 40, 70), (215, 150, 50)]); im = Image.blend(im, Image.new('RGB', (W, H), tint), r.uniform(.25, .6)); D = ImageDraw.Draw(im); y0 = r.choice([60, 300]); light = sum(tint) < 380; c = (245, 240, 228) if light else (24, 22, 24)
    if r.random() < .5: D.rectangle((26, y0 - 22, W - 26, y0 + 120), fill=tint)
    f = F + r.choice(fonts); z = 60
    while D.textlength(tt[i], font=ImageFont.truetype(f, z)) > W - 76: z -= 2
    D.text((W / 2, y0 + 30), tt[i], font=ImageFont.truetype(f, z), fill=c, anchor='mm'); D.text((W / 2, y0 + 88), au[i % 6], font=ImageFont.truetype(f, 24), fill=c, anchor='mm')
    for _ in range(40): a, b = r.choice([0, W]), r.choice([0, H]); D.line((a, b, a + r.randint(-9, 9), b + r.randint(-9, 9)), fill=(226, 220, 208))
    o.paste(im, (i % 6 * W, i // 6 * H))
o.save(T + 'goods_covers_diff.png')

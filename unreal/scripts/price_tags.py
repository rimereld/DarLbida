"""Draws 32 price tags (8 x 4) as they lie in Casablanca shop windows: handwritten felt pen on white or yellow card, or printed, in dirhams. python3 scripts/price_tags.py <out.png> [small = prices of a pastry shop]"""
import sys, random; from PIL import Image, ImageDraw, ImageFont, ImageFilter
r = random.Random(4); W, H = 256, 160; o = Image.new('RGB', (8 * W, 4 * H)); F = '/System/Library/Fonts/Supplemental/'
for i in range(32):
    bg = r.choice([(246, 243, 234), (250, 249, 245), (252, 226, 96), (244, 240, 228), (255, 236, 150)]); im = Image.new('RGB', (W, H), bg); D = ImageDraw.Draw(im); hand = r.random() < .65; p = r.choice([4, 5, 6, 7, 8, 9, 10, 12, 14, 15, 18, 20, 25, 35, 45, 60]) if len(sys.argv) > 2 else r.choice([79, 99, 120, 149, 180, 199, 220, 249, 280, 299, 350, 399, 450, 590, 650, 790]); ink = r.choice([(20, 24, 90), (15, 15, 18), (170, 20, 24)]); f = lambda s: ImageFont.truetype(F + ('Bradley Hand Bold.ttf' if hand else 'Futura.ttc'), s)
    t = Image.new('L', (W, H)); T = ImageDraw.Draw(t); T.text((W / 2, 66), str(p), font=f(92), fill=255, anchor='mm', stroke_width=3 if hand else 0, stroke_fill=255); T.text((W / 2, 130), 'DH', font=f(38), fill=255, anchor='mm', stroke_width=1 if hand else 0, stroke_fill=255)
    if r.random() < .3: T.line((36, 84, 214, 44), fill=255, width=6)
    im.paste(ink, (0, 0), t.rotate(r.uniform(-4, 4), resample=3)); px = im.load()
    for _ in range(2600): x, y = r.randrange(W), r.randrange(H); k = r.uniform(.94, 1.0); px[x, y] = tuple(int(c * k) for c in px[x, y])
    D.rectangle((0, 0, W - 1, H - 1), outline=tuple(int(c * .82) for c in bg), width=2); o.paste(im, (i % 8 * W, i // 8 * H))
o.filter(ImageFilter.GaussianBlur(.6)).save(sys.argv[1])

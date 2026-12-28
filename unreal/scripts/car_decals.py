"""Draws the lettering for the vehicles (taxi roof box, roof sign, door mark, number plates) into kit/cars/decals.png. Plain macOS python3 with AppKit, which shapes Arabic correctly.
Atlas 2048 x 1024, cells listed in kit/cars/decals.json as [x0, y0, x1, y1] from the top left."""
import AppKit as A, json, os, random
W, H = 2048, 1024; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit', 'cars'); os.makedirs(OUT, exist_ok=True); CELL = {}
rep = A.NSBitmapImageRep.alloc().initWithBitmapDataPlanes_pixelsWide_pixelsHigh_bitsPerSample_samplesPerPixel_hasAlpha_isPlanar_colorSpaceName_bytesPerRow_bitsPerPixel_(None, W, H, 8, 4, True, False, A.NSCalibratedRGBColorSpace, 0, 0)
A.NSGraphicsContext.setCurrentContext_(A.NSGraphicsContext.graphicsContextWithBitmapImageRep_(rep)); C = lambda r, g, b, a=1: A.NSColor.colorWithCalibratedRed_green_blue_alpha_(r, g, b, a)
YEL, DARK, INK = C(.93, .72, .07), C(.075, .07, .065), C(.03, .03, .03)
def rect(x, y, w, h, c, r=0): c.set(); A.NSBezierPath.bezierPathWithRoundedRect_xRadius_yRadius_(((x, H - y - h), (w, h)), r, r).fill()
def text(t, cx, cy, h, c, font='Arial-BoldMT', wmax=9e9):      # centred on cx, cy; h = letter height in pixels
    for k in (1, 0):
        s = A.NSAttributedString.alloc().initWithString_attributes_(t, {A.NSFontAttributeName: A.NSFont.fontWithName_size_(font, h * 1.35), A.NSForegroundColorAttributeName: c}); z = s.size()
        if k and z.width > wmax: h *= wmax / z.width
    s.drawAtPoint_((cx - z.width / 2, H - cy - z.height / 2))
def cell(n, x, y, w, h, bg, r=0): CELL[n] = [x, y, x + w, y + h]; rect(x, y, w, h, bg, r)
AR = 'GeezaPro-Bold'
cell('box_side', 0, 0, 1400, 190, DARK); text('طاكسي صغير', 1100, 92, 96, YEL, AR, 520); text('PETIT TAXI', 330, 98, 82, YEL, wmax=520); rect(640, 34, 170, 122, YEL, 40); text('2718', 725, 97, 66, INK, wmax=135)
cell('box_front', 0, 200, 1240, 190, DARK); text('PETIT TAXI', 310, 298, 88, YEL, wmax=520); text('طاكسي صغير', 930, 292, 96, YEL, AR, 520)
cell('sign', 0, 400, 760, 240, YEL); text('طاكسي صغير', 380, 460, 84, INK, AR); text('PETIT TAXI', 380, 570, 84, INK)
cell('door', 800, 400, 400, 400, YEL); C(.03, .03, .03).set()
for q in (188, 178): p = A.NSBezierPath.bezierPathWithOvalInRect_(((1000 - q, H - 600 - q), (2 * q, 2 * q))); p.setLineWidth_(5); p.stroke()
text('طاكسي صغير', 1000, 505, 46, INK, AR, 260); text('4093', 1000, 600, 88, INK); text('CASABLANCA', 1000, 690, 34, INK, wmax=250)
random.seed(36)
def plate(n, x, y, num):      # Moroccan plate: number | letter | region (6 = Casablanca)
    cell(n, x, y, 520, 112, C(.93, .93, .90)); INK.set(); p = A.NSBezierPath.bezierPathWithRoundedRect_xRadius_yRadius_(((x + 5, H - y - 107), (510, 102)), 10, 10); p.setLineWidth_(5); p.stroke(); text(num[0], x + 165, y + 60, 70, INK, 'DINAlternate-Bold'); text(num[1], x + 350, y + 52, 66, INK, AR); text(num[2], x + 450, y + 60, 70, INK, 'DINAlternate-Bold')
    for q in (298, 400): rect(x + q, y + 16, 5, 80, INK)
for i, (n, q) in enumerate(dict(taxi_a=('27184', 'أ', '6'), taxi_b=('40938', 'ب', '6'), sedan=('61527', 'د', '6'), van=('18350', 'هـ', '6'), truck=('73641', 'أ', '6')).items()): plate('plate_' + n, 1440 + 0 * i, 10 + i * 130, q)
cell('blank', 0, 700, 100, 100, DARK)
A.NSGraphicsContext.currentContext().flushGraphics(); rep.representationUsingType_properties_(A.NSBitmapImageFileTypePNG, None).writeToFile_atomically_(OUT + '/decals.png', True)
from PIL import Image, ImageChops, ImageFilter      # a few years of sun and dust
im = Image.open(OUT + '/decals.png').convert('RGB'); n = Image.effect_noise((W // 8, H // 8), 60).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3)).point(lambda v: min(255, 205 + v // 4)); im = ImageChops.multiply(im, Image.merge('RGB', [n] * 3)); im.save(OUT + '/decals.png'); json.dump(dict(size=[W, H], cells=CELL), open(OUT + '/decals.json', 'w'))

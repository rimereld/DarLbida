"""32 Moroccan number plates, all different, for the cars -> kit/cars/plates.png (4 across, 8 down; each 512 x 110)      python3 scripts/car_plates.py"""
import AppKit as A, os, random
import numpy as np
from PIL import Image
W, H, CW, CH = 2048, 1024, 512, 128; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit', 'cars'); r = random.Random(20); C = lambda *c: A.NSColor.colorWithCalibratedRed_green_blue_alpha_(*c, 1)
rep = A.NSBitmapImageRep.alloc().initWithBitmapDataPlanes_pixelsWide_pixelsHigh_bitsPerSample_samplesPerPixel_hasAlpha_isPlanar_colorSpaceName_bytesPerRow_bitsPerPixel_(None, W, H, 8, 4, True, False, A.NSCalibratedRGBColorSpace, 0, 0); A.NSGraphicsContext.setCurrentContext_(A.NSGraphicsContext.graphicsContextWithBitmapImageRep_(rep)); C(.90, .90, .87).set(); A.NSBezierPath.fillRect_(((0, 0), (W, H))); INK = C(.03, .03, .03)
def text(t, cx, cy, h, font, wmax=9e9):
    for k in (1, 0):
        s = A.NSAttributedString.alloc().initWithString_attributes_(t, {A.NSFontAttributeName: A.NSFont.fontWithName_size_(font, h * 1.35), A.NSForegroundColorAttributeName: INK}); z = s.size()
        if k and z.width > wmax: h *= wmax / z.width
    s.drawAtPoint_((cx - z.width / 2, H - cy - z.height / 2))
for i in range(32):
    x, y = (i % 4) * CW, (i // 4) * CH; INK.set(); p = A.NSBezierPath.bezierPathWithRoundedRect_xRadius_yRadius_(((x + 7, H - y - CH + 7), (CW - 14, CH - 14)), 11, 11); p.setLineWidth_(5); p.stroke(); text(str(r.randrange(1200, 98000)), x + 160, y + 67, 78, 'DINAlternate-Bold', 250); text(r.choice('\u0623\u0628\u062f\u0647\u0648\u0637'), x + 345, y + 60, 72, 'GeezaPro-Bold'); text(r.choice(['6'] * 5 + ['1', '8', '26', '72']), x + 447, y + 67, 78, 'DINAlternate-Bold', 80)
    for q in (294, 394): INK.set(); A.NSBezierPath.fillRect_(((x + q, H - y - CH + 20), (5, CH - 40)))
A.NSGraphicsContext.currentContext().flushGraphics(); rep.representationUsingType_properties_(A.NSBitmapImageFileTypePNG, None).writeToFile_atomically_(OUT + '/plates.png', True)
from scipy.ndimage import gaussian_filter as gf      # road dust, more on some than on others
a = np.asarray(Image.open(OUT + '/plates.png').convert('RGB'), float) / 255; n = np.random.default_rng(4); q = lambda s: (lambda v: v / v.std())(gf(n.standard_normal((H, W)), s)); d = np.kron(n.uniform(.05, .38, (8, 4)), np.ones((CH, CW))) * np.clip(.8 + .35 * q(18) + .2 * q(3), 0, 2) * (.6 + .8 * (np.arange(H) % CH / CH)[:, None]); d = np.clip(d, 0, .8)[..., None]
Image.fromarray(((a * (1 - d) + np.array((.50, .44, .36)) * d) * 255).astype('uint8')).save(OUT + '/plates.png')

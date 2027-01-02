"""Stone, zellige, roof tiles, paving and bronze for the Hassan II Mosque, drawn here: python3 scripts/mosque_textures.py [names]  ->  textures/mosq_*
Patterns follow free photos on Wikimedia Commons (references/mosque); nothing is copied from them."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); src = open(HERE + '/market_textures.py').read().split('# sebka:')[0].replace("__file__", "'%s/x.py'" % HERE).replace('mkt_', 'mosq_'); exec(src.replace('N = 1024', 'N = 2048'))
from PIL import ImageDraw
WANT = sys.argv[1:]; want = lambda n: not WANT or n in WANT; n3, n4 = noise(5, 6), noise(64, 3); C = lambda *c: np.array(c, float)
def canvas(K=2): im = Image.new('RGB', (N * K, N * K)); return im, ImageDraw.Draw(im), N * K
def down(im): return np.asarray(im.resize((N, N), Image.LANCZOS), float) / 255
def wrap(f):      # the same drawing nine times, so that the picture repeats
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1): f(dx, dy)
hexc = lambda c: tuple(int(round(255 * x)) for x in c)
WH, TEAL, GRN, BLU, OCH, BLK = (.86, .85, .78), (.05, .42, .38), (.06, .33, .22), (.13, .22, .47), (.74, .55, .20), (.08, .09, .10)
# ------------------------------------------------ travertine slabs, 1.33 x .67 m, one repeat 4 m
if want('stone'):
    col = np.zeros((N, N, 3)); h = np.zeros((N, N)); R6 = 6; row = np.floor(v * R6).astype(int); o = (row % 2) * .5 + np.array([.0, .02, -.01, .01, 0, .015])[row]; s = (u * 3 + o) % 3; cl = np.floor(s).astype(int) % 3
    t1, t2, t3 = [r.random((R6, 3))[row, cl] for _ in range(3)]; e = np.minimum(np.minimum(s % 1, 1 - s % 1) / 3, np.minimum(v * R6 % 1, 1 - v * R6 % 1) / R6)
    band = np.zeros((N, N)); q = noise(3, 4); 
    for k, a in ((9, .5), (23, .3), (57, .2)): band += a * (.5 + .5 * np.sin(2 * np.pi * (k * (v + .035 * (q - .5) * (1 + t1)) + 5 * t2) + 3 * t1))      # layers of the stone, each slab cut elsewhere
    lay = ss(.35, .75, band * .7 + n2 * .3); fine = Image.fromarray((r.random((N, N // 8)) * 255).astype('uint8')).resize((N, N), Image.BICUBIC); fine = np.asarray(fine, float) / 255; pits = ss(.80, .93, fine * .72 + lay * .30) * ss(.45, .7, n3)
    base = mix(C(.800, .745, .655), C(.890, .850, .775), np.clip(.25 + .5 * t1 + .25 * lay, 0, 1)); warm = mix(C(1, 1, 1), C(1.02, .965, .905), t3); col = base * warm * (.93 + .14 * n3)[..., None]; col = mix(col, col * C(.72, .62, .50), pits * .7); j = ss(.0012, .0026, e); col = mix(col * C(.80, .76, .70), col, j)
    h = .55 * j + .10 * n4 + .16 * t2 * j - .35 * pits; save('stone', col, h, .52 + .12 * n2 + .25 * pits - .06 * t1, 4.5)
# ------------------------------------------------ zellige drawn with straps
def strap(d, W, pts, w, c=WH, edge=(.20, .24, .22)):
    for ww, cc in ((w * 1.5, edge), (w, c)): d.line(pts + [pts[1]] if pts[0] == pts[-1] else pts, fill=hexc(cc), width=max(1, int(ww * W)), joint='curve')
def rosette(d, W, cx, cy, n, R0, cols, w, rot=0.):      # a star in the middle, a ring of kites and a ring of petals
    P = lambda rr, k: ((cx + rr * math.cos(rot + k * math.pi / n)) * W, (1 - (cy + rr * math.sin(rot + k * math.pi / n))) * W)
    d.polygon([P(R0, k) for k in range(2 * n)], fill=hexc(cols[0]))
    for k in range(n):
        K = 2 * k; pet = [P(R0 * .56, K), P(R0 * .66, K - .62), P(R0 * .90, K - .58), P(R0 * 1.06, K), P(R0 * .90, K + .58), P(R0 * .66, K + .62)]; d.polygon(pet, fill=hexc(cols[1 + k % 2])); strap(d, W, pet + [pet[0]], w)
        inn = [P(R0 * .74, K), P(R0 * .80, K - .22), P(R0 * .92, K), P(R0 * .80, K + .22)]; d.polygon(inn, fill=hexc(cols[3]))
        kit = [P(R0 * .30, K + 1), P(R0 * .46, K + .35), P(R0 * .60, K + 1), P(R0 * .46, K + 1.65)]; d.polygon(kit, fill=hexc(cols[4])); strap(d, W, kit + [kit[0]], w * .8)
        out = [P(R0 * .78, K + 1), P(R0 * .95, K + .66), P(R0 * 1.12, K + 1), P(R0 * .95, K + 1.34)]; d.polygon(out, fill=hexc(cols[5])); strap(d, W, out + [out[0]], w * .8)
    star = [P(R0 * (.30 if k % 2 else .17), k + 1) for k in range(2 * n)]; d.polygon(star, fill=hexc(cols[3])); strap(d, W, star + [star[0]], w * .8); q = R0 * .09; d.ellipse([(cx - q) * W, (1 - cy - q) * W, (cx + q) * W, (1 - cy + q) * W], fill=hexc(OCH), outline=hexc(WH), width=int(w * W))
def star8(d, W, cx, cy, q, c, w): p = [((cx + q * (1 if k % 2 == 0 else .765) * math.cos(k * math.pi / 8)) * W, (1 - cy - q * (1 if k % 2 == 0 else .765) * math.sin(k * math.pi / 8)) * W) for k in range(16)]; d.polygon(p, fill=hexc(c)); strap(d, W, p + [p[0]], w)
def glaze(n_, im, rough=.16, cut=300, k=3.):      # hand-cut pieces: each one a little lighter, darker and tilted; some lost their glaze
    a = down(im); g_ = a.mean(-1); cell = lambda c: np.asarray(Image.fromarray((r.random((c, c)) * 255).astype('uint8')).resize((N, N), Image.NEAREST), float) / 255; t = cell(cut); lo = n2 * .5 + n3 * .5
    a = a * (.80 + .30 * t + .16 * (lo - .5))[..., None]; lost = ss(.965, .985, t) * ss(.5, .62, n3); a = mix(a, C(.60, .54, .44), lost); white = ss(.55, .75, g_); h = .35 + .25 * white + .10 * t + .06 * n4 - .25 * lost; save(n_, a, h, rough + .22 * t * .6 + .35 * lost + .12 * lo, k)
if want('rosette'):      # the wide band of the minaret; one repeat is 12.7 m, half the width of a face
    im, d, W = canvas(); d.rectangle([0, 0, W, W], fill=hexc(TEAL)); G_ = 12
    for i in range(G_):
        for j in range(G_):
            x, y = (i + .5) / G_, (j + .5) / G_; wrap(lambda a, b: star8(d, W, x + a, y + b, .030, (GRN, BLU, TEAL)[(i + 2 * j) % 3], .0022)); q = .5 / G_; wrap(lambda a, b: star8(d, W, x + q + a, y + q + b, .020, (OCH, BLK, BLU)[(i * 2 + j) % 3], .0020))
    for (x, y), n, R0 in (((.5, .5), 16, .37), ((0, 0), 16, .20), ((.5, 0), 12, .11), ((0, .5), 12, .22)): wrap(lambda a, b: rosette(d, W, x + a, y + b, n, R0, (TEAL, GRN, BLU, WH, TEAL, OCH), .0032 if R0 > .2 else .0024))
    glaze('rosette', im, .15, 420)
if want('dado'):      # green zellige round the feet of the piers; one repeat is 1 m
    im, d, W = canvas(); d.rectangle([0, 0, W, W], fill=hexc(GRN)); G_ = 4
    for i in range(G_):
        for j in range(G_):
            x, y = (i + .5) / G_, (j + .5) / G_; wrap(lambda a, b: rosette(d, W, x + a, y + b, 8, .098, ((.04, .27, .18), GRN, (.10, .44, .30), (.70, .60, .36), BLK, (.05, .24, .17)), .0032)); q = .5 / G_; wrap(lambda a, b: star8(d, W, x + q + a, y + q + b, .030, OCH if (i + j) % 2 else BLK, .0036))
    glaze('dado', im, .14, 110)
if want('screen'):      # the mosaic screens over the doors: yellow flowers, black and green points on white; one repeat is 2 m
    im, d, W = canvas(); d.rectangle([0, 0, W, W], fill=hexc((.82, .80, .70))); G_ = 4
    for i in range(G_):
        for j in range(G_):
            for o, (c1, c2) in enumerate((((.74, .50, .13), BLK), ((.10, .30, .24), (.74, .50, .13)))):
                x, y = (i + .5 + o * .5) / G_, (j + .5 + o * .5) / G_; wrap(lambda a, b: rosette(d, W, x + a, y + b, 6, .124, ((.80, .76, .62), c1, c1, (.90, .86, .74), c2, BLK), .0042, math.pi / 6 * o))
    glaze('screen2', im, .2, 160, 5.)
if want('teal'):      # plain glazed squares behind the carved arches; .5 m
    K = 6; a, b = (u * K) % 1, (v * K) % 1; tn = r.random((K, K))[(v * K).astype(int), (u * K).astype(int)]; e = np.minimum(np.minimum(a, 1 - a), np.minimum(b, 1 - b)) / K; j = ss(.002, .006, e); col = mix(C(.035, .33, .27), C(.09, .52, .43), np.clip(.2 + .5 * tn + .5 * (n2 - .3), 0, 1)) * (.85 + .3 * n1)[..., None]; col = mix(C(.50, .50, .42), col, j); save('teal', col, .5 * j + .12 * n2 + .1 * tn, .16 + .55 * (1 - j) + .14 * n3, 3.)
if want('roof'):      # half-round green tiles in rows; one repeat 2 m: 8 channels, 5 courses
    K, M = 8, 5; x = (u * K) % 1 - .5; ci = (u * K).astype(int); y = (v * M + .06 * r.random(K)[ci]) % M; rj = y.astype(int) % M; f = y % 1; cov = np.sqrt(np.clip(1 - (x / .34) ** 2, 0, 1)); pan = .28 * (np.abs(x) * 2) ** 2; up = np.abs(x) < .34; hh = np.where(up, .35 + .55 * cov, pan) + .16 * (1 - f); tn = r.random((M, K, 2))[rj, ci]; tn = np.where(up, tn[..., 0], tn[..., 1]); lip = ss(.0, .035, f)
    col = mix(C(.030, .205, .125), C(.085, .400, .255), np.clip(.15 + .6 * tn + .35 * (n2 - .4), 0, 1)) * (.80 + .34 * n1)[..., None] * (.55 + .45 * lip)[..., None] * np.where(up, 1., .62)[..., None]; old = ss(.60, .74, n3) * ss(.5, .8, tn); col = mix(col, C(.46, .42, .33), old * .45); save('roof', col, np.clip(hh, 0, 1.2), .24 + .2 * tn + .3 * old, 22.)
if want('pave'):      # the esplanade: pale and rosy marble inside a net of grey granite straps; one repeat is 14 m
    K = 2; im = Image.new('L', (N * K, N * K), 0); d = ImageDraw.Draw(im); idm = Image.new('I', (N, N), 0); W = N * K; sw = .44 / 14
    def line(a, b, w=sw): wrap(lambda i, j: d.line([((a[0] + i) * W, (1 - a[1] - j) * W), ((b[0] + i) * W, (1 - b[1] - j) * W)], fill=255, width=int(w * W)))
    for (cx, cy), rot in (((0, 0), 0), ((.5, .5), 0)):
        V = [(cx + .150 * math.cos(rot + (k + .5) * math.pi / 4), cy + .150 * math.sin(rot + (k + .5) * math.pi / 4)) for k in range(8)]; O = [(cx + .285 * math.cos(rot + k * math.pi / 4), cy + .285 * math.sin(rot + k * math.pi / 4)) for k in range(8)]
        for k in range(8): line(V[k], V[(k + 1) % 8]); line(V[k], O[k]); line(V[k], O[(k + 1) % 8])
        for k in range(8): a = k * math.pi / 4; e = (cx + .5 * math.cos(a) * (1 if k % 2 == 0 else .7072), cy + .5 * math.sin(a) * (1 if k % 2 == 0 else .7072)); line(O[k], e)
    st = np.asarray(im.resize((N, N), Image.LANCZOS), float) / 255; g1 = 9; a, b = u * g1, v * 12; o = (np.floor(b) % 2) * .5; a = (a + o) % g1; i, j = np.floor(a).astype(int) % g1, np.floor(b).astype(int) % 12; e = np.minimum(np.minimum(a % 1, 1 - a % 1) / g1, np.minimum(b % 1, 1 - b % 1) / 12); tn, tp = r.random((12, g1))[j, i], r.random((12, g1))[j, i]
    vein = ss(.0, .05, np.abs(n3 - .5)); slab_ = mix(C(.735, .680, .605), C(.820, .775, .700), tn); slab_ = mix(slab_, C(.79, .69, .61), ss(.62, .9, tp) * .6) * (.9 + .2 * n2)[..., None]; slab_ = mix(slab_ * .88, slab_, vein); gran = mix(C(.385, .375, .370), C(.52, .51, .50), n4) * (.9 + .2 * n1)[..., None]
    s_ = ss(.35, .65, st); edge = np.exp(-((st - .5) / .22) ** 2); jn = ss(.0004, .0012, e); col = mix(slab_ * (.62 + .38 * jn)[..., None], gran, s_) * (1 - .30 * edge)[..., None]; worn_ = ss(.55, .72, n1 * .5 + n3 * .5); col = col * (1 - .10 * worn_)[..., None]
    save('pave', col, .4 * np.maximum(jn, s_) - .25 * edge + .06 * n4, .34 + .22 * s_ + .18 * worn_ + .1 * n4, 2.5)
if want('bronze'):      # the doors: dark bronze with cut rosettes; one repeat is 1.2 m
    im, d, W = canvas(); d.rectangle([0, 0, W, W], fill=(70, 70, 70))
    for (x, y), n, R0 in (((.5, .5), 12, .33), ((0, 0), 12, .33), ((.5, 0), 8, .15), ((0, .5), 8, .15)): wrap(lambda a, b: rosette(d, W, x + a, y + b, n, R0, ((.28, .28, .28), (.45,) * 3, (.40,) * 3, (.2,) * 3, (.5,) * 3, (.3,) * 3), .0060))
    h = down(im).mean(-1); wear = ss(.5, .9, h) * (.5 + .7 * n2); col = mix(C(.145, .125, .105), C(.46, .38, .27), np.clip(wear, 0, 1)) * (.8 + .4 * n1)[..., None]; verd = ss(.62, .78, n3) * (1 - h); col = mix(col, C(.20, .30, .26), verd * .5); save('bronze', col, h, .42 + .2 * n2 - .12 * wear, 6.)
if want('ceiling'):      # carved and gilded plaster over the galleries; one repeat is 3 m
    im, d, W = canvas(); d.rectangle([0, 0, W, W], fill=(90, 90, 90)); G_ = 2
    for i in range(G_):
        for j in range(G_):
            x, y = (i + .5) / G_, (j + .5) / G_; wrap(lambda a, b: rosette(d, W, x + a, y + b, 20, .215, ((.5,) * 3, (.75,) * 3, (.7,) * 3, (.3,) * 3, (.8,) * 3, (.4,) * 3), .0030)); q = .5 / G_; wrap(lambda a, b: rosette(d, W, x + q + a, y + q + b, 8, .10, ((.4,) * 3, (.7,) * 3, (.6,) * 3, (.3,) * 3, (.7,) * 3, (.5,) * 3), .0030))
    h = down(im).mean(-1); col = mix(C(.40, .23, .085), C(.86, .70, .42), np.clip(h * 1.05 + .15 * (n2 - .5), 0, 1)); save('ceiling', col, h, .62 + .1 * n2, 7.)
if want('carved'):      # carved stone in the colour of the walls: leaves and scrolls, one repeat is .95 m; the cut comes from the market's stucco
    from PIL import ImageFilter
    K_ = 2; W = N * K_; im = Image.new('L', (W, W), 38); d = ImageDraw.Draw(im); G_ = 2; c_ = lambda x, y: (x * W, (1 - y) * W)
    def petal(x, y, a, r0, r1, w, v):      # a leaf from r0 to r1 along the angle a, with a cut along its middle
        P = lambda t, s_: c_(x + math.cos(a) * (r0 + (r1 - r0) * t) - math.sin(a) * s_, y + math.sin(a) * (r0 + (r1 - r0) * t) + math.cos(a) * s_); ts = np.linspace(0, 1, 15); wd = [w * math.sin(math.pi * t ** .75) for t in ts]; d.polygon([P(t, q) for t, q in zip(ts, wd)] + [P(t, -q) for t, q in list(zip(ts, wd))[::-1]], fill=v); d.line([P(.12, 0), P(.85, 0)], fill=int(v * .45), width=int(.0035 * W))
    def flower(x, y, n, R0, v):
        for k in range(n): a = 2 * math.pi * k / n; petal(x, y, a, R0 * .24, R0 * .96, R0 * .155 * 8 / n, v); petal(x, y, a + math.pi / n, R0 * .46, R0 * .99, R0 * .085 * 8 / n, int(v * .8))
        q = R0 * .2; d.ellipse([*c_(x - q, y + q), *c_(x + q, y - q)], fill=v); q *= .5; d.ellipse([*c_(x - q, y + q), *c_(x + q, y - q)], fill=70)
    def ring(x, y, r_, w, v): d.ellipse([*c_(x - r_ - w, y + r_ + w), *c_(x + r_ + w, y - r_ - w)], outline=v, width=int(2 * w * W))
    for i in range(G_):
        for j in range(G_):
            x, y = (i + .5) / G_, (j + .5) / G_; wrap(lambda a, b: flower(x + a, y + b, 12, .175, 205)); wrap(lambda a, b: flower(x + .25 + a, y + .25 + b, 8, .105, 185)); [wrap(lambda a, b: flower(x + p + a, y + q_ + b, 6, .045, 170)) for p, q_ in ((.25, 0), (0, .25))]
    for i in range(G_):
        for j in range(G_): x, y = (i + .5) / G_, (j + .5) / G_; wrap(lambda a, b: (ring(x + a, y + b, .200, .0085, 245), ring(x + .25 + a, y + .25 + b, .128, .0075, 235)))
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(5)).resize((N, N), Image.LANCZOS), float) / 255; a = np.clip(a * (.94 + .12 * n2) - .10 * ss(.68, .8, n3), 0, 1); col = mix(C(.60, .505, .390), C(.895, .835, .730), np.clip(a * 1.12 - .05, 0, 1) ** .75) * (.90 + .16 * n1)[..., None]; save('carved', col, a, .80 + .08 * n2, 9.)
print('mosque textures ok')

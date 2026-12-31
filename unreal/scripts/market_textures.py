"""Tile and stucco textures for Marché Central's gate, drawn here: python3 scripts/market_textures.py  ->  textures/mkt_*"""
import os, numpy as np
from PIL import Image
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures'); N = 1024; r = np.random.default_rng(5)
v, u = np.meshgrid((np.arange(N) + .5) / N, (np.arange(N) + .5) / N, indexing='ij'); v = 1 - v
def noise(cells, oct_=4):      # tiling value noise
    o = np.zeros((N, N)); a = 1
    for k in range(oct_):
        c = cells * 2 ** k; q = r.random((c, c)); x, y = u * c, v * c; i, j = x.astype(int) % c, y.astype(int) % c; f, g = x % 1, y % 1; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g); o += a * ((q[j, i] * (1 - f) + q[j, (i + 1) % c] * f) * (1 - g) + (q[(j + 1) % c, i] * (1 - f) + q[(j + 1) % c, (i + 1) % c] * f) * g); a *= .5
    return o / 1.875
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def save(n, col, h, rough, k):      # colour, normal (DirectX) and masks from a height map
    gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; l = np.sqrt(gx ** 2 + gy ** 2 + 1); nor = np.stack([-gx / l, -gy / l, 1 / l], -1); ao = np.clip(.55 + .45 * ss(0, .5, h), 0, 1)
    for s, a in (('diff', col), ('nor_dx', nor * .5 + .5), ('arm', np.stack([ao, rough, 0 * h], -1))): Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).save(f'{T}/mkt_{n}_{s}.jpg', quality=93)
mix = lambda a, b, t: np.asarray(a) * (1 - t[..., None]) + np.asarray(b) * t[..., None]
n1, n2 = noise(6), noise(24)
# sebka: a net of pointed lozenges, green glaze between raised gold ribs; one repeat is .62 m wide and .9 m high, with 2 x 2 lozenges
def net(uu, vv, w):      # distance to the ribs x = +-(1/4 + swing(y))
    d = np.full(uu.shape, 9.)
    for s in (0, .5):
        for sg in (1, -1):
            c = s + sg * (.25 * np.abs(((vv * 1.) % 1) * 2 - 1) ** .85 + .035 * np.sin(vv * 4 * np.pi)); q = np.abs((uu - c + .5) % 1 - .5); d = np.minimum(d, q)
    return d
U, V = (u * 2) % 1, (v * 2) % 1; d = net(U, V, 0); rib = 1 - ss(.035, .055, d); inner = (1 - ss(.012, .024, np.abs(d - .115))); cx, cy = (U * 2) % 1 - .5, V; mot = np.maximum(1 - ss(.05, .08, np.hypot(cx * .5, (V % .5) - .25)), 1 - ss(.05, .08, np.hypot(((cx + 1) % 1 - .5) * .5, ((V + .25) % .5) - .25)))
glaze = mix((.10, .24, .10), (.25, .40, .18), n1 * .7 + n2 * .3); gold = mix((.55, .43, .20), (.72, .60, .33), n2); col = glaze * (1 - rib[..., None]) + gold * rib[..., None]; col = mix(col * 1., np.array((.60, .52, .30)) * np.ones_like(col), inner * .75) if 0 else col * (1 - .7 * inner[..., None]) + np.array((.62, .54, .30)) * .7 * inner[..., None]; col = col * (1 - .6 * mot[..., None]) + np.array((.10, .16, .07)) * .6 * mot[..., None]
save('sebka', col * (.8 + .35 * n1[..., None]), .5 * rib + .22 * inner + .08 * n2, .38 + .25 * rib + .1 * n2, 9.)
# little relief tiles on the pilasters: 6 x 6 squares in .6 m, each with a star
K = 6; a, b = (u * K) % 1 - .5, (v * K) % 1 - .5; i, j = (u * K).astype(int), (v * K).astype(int); tn = r.random((K, K))[j, i]; e = np.maximum(abs(a), abs(b)); gr = ss(.455, .485, e); th = np.arctan2(b, a); star = 1 - ss(.0, .05, np.hypot(a, b) - .30 * (1 + .28 * np.cos(8 * th))); hole = 1 - ss(0, .04, np.hypot(a, b) - .12)
col = mix((.13, .27, .12), (.27, .43, .20), tn * .7 + n2 * .3) * (.75 + .4 * (star - hole * .8))[..., None]; col = col * (1 - gr[..., None]) + np.array((.20, .22, .14)) * gr[..., None]
save('green', col * (.85 + .3 * n1[..., None]), .5 * star - .3 * hole - .4 * gr + .05 * n2, .30 + .4 * gr + .15 * n2, 6.)
# carved stucco: scrolls that wind out of staggered centres, with leaves between them, cut deep; one repeat is 1.1 m
h = np.zeros((N, N)); best = np.full((N, N), 9.)
for k, (px, py, sg) in enumerate([(.0, .0, 1), (.5, .0, -1), (.25, .25, -1), (.75, .25, 1), (0, .5, 1), (.5, .5, -1), (.25, .75, -1), (.75, .75, 1)]):
    dx, dy = (u - px + .5) % 1 - .5, (v - py + .5) % 1 - .5; q = np.hypot(dx, dy); t = np.arctan2(dy, dx) * sg; arm = np.cos(t - q * 62) ; leaf = np.cos(5 * t + q * 40) * ss(.08, .17, q); hh = ss(-.15, .55, arm * (1 - .55 * ss(.09, .17, q)) + .75 * leaf) ; m = q < best; h = np.where(m, hh, h); best = np.minimum(best, q)
bud = 1 - ss(.012, .03, best); h = np.maximum(h, bud); h = h * (.85 + .3 * n2); col = mix((.20, .12, .055), (.62, .44, .25), h) * (.75 + .5 * n1[..., None]); save('carved', col, h, .85 + 0 * h, 11.)
print('ok')

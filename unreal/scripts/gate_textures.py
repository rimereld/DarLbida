"""Dressed stone and carved bands for Bab Marrakech, drawn here: python3 scripts/gate_textures.py  ->  textures/mkt_bab*"""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); src = open(HERE + '/market_textures.py').read().split('# sebka:')[0].replace("__file__", "'%s/x.py'" % HERE); exec(src.replace('N = 1024', 'N = 2048'))
sand = lambda t: mix((.40, .235, .105), (.66, .44, .23), np.clip(t, 0, 1))
# ashlar: rows of uneven height, stones of uneven length; one repeat is 3.2 m
n3, n4 = noise(5, 6), noise(60, 3); rows = np.r_[0, np.cumsum(q := r.uniform(.75, 1.3, 11))] / q.sum(); d = np.full((N, N), 9.); tone = np.zeros((N, N)); tilt = np.zeros((N, N)); wob = (n2 - .5) * .006
for a, b in zip(rows, rows[1:]):
    w = r.uniform(.5, 1.5, r.integers(6, 9)); w = np.cumsum(w / w.sum()); o = r.random(); m = (v + wob >= a) & (v + wob < b)
    e = (u + wob + o) % 1; k = np.minimum(np.searchsorted(w, e), len(w) - 1); lo, hi = np.r_[0, w[:-1]][k], w[k]; dd = np.minimum(np.minimum(e - lo, hi - e), np.minimum(v + wob - a, b - v - wob)); d = np.where(m, dd, d); T_ = r.random(len(w)); G_ = r.normal(0, 1, len(w)); tone = np.where(m, T_[k], tone); tilt = np.where(m, G_[k] * (e - lo), tilt)
face = ss(.0008, .0045, d + (n4 - .5) * .003); pit = 1 - ss(.20, .33, n4 * .6 + n2 * .4); h = .55 * face + .18 * n3 + .10 * n4 - .30 * pit + .8 * tilt
col = sand(.22 + .42 * tone + .16 * (n3 - .5) + .30 * (n4 - .5)); col = mix(col, np.array((.52, .36, .20)), (1 - face) * .55); col = col * (1 - .35 * pit)[..., None]; stain = ss(.56, .72, noise(3, 5)); col = mix(col, col * np.array((.72, .66, .60)), stain * .12)
save('babashlar', col, h, .86 + .08 * n4, 7.)
rub = lambda h: h * (.88 + .24 * n4) - .10 * (1 - ss(.3, .42, n2)); tint = lambda h: sand(.10 + .75 * h) * (.72 + .45 * n1)[..., None] * (.35 + .65 * ss(.0, .55, h))[..., None]
# net of pointed lozenges cut in stone; one repeat is .50 x .56 m
U, V = u, v
def net(uu, vv):
    q = np.full(uu.shape, 9.)
    for s in (0, .5):
        for sg in (1, -1): c = s + sg * (.25 * np.abs((vv % 1) * 2 - 1) ** .85 + .03 * np.sin(vv * 4 * np.pi)); q = np.minimum(q, np.abs((uu - c + .5) % 1 - .5))
    return q
a, b = (u * 2) % 1, (v * 2) % 1; q = net(a, b); h = rub(np.maximum(1 - ss(.045, .085, q), .75 * (1 - ss(.02, .045, np.abs(q - .165))))); save('bablozenge', tint(h), h, .88 + 0 * h, 9.)
# frieze: a row of lobed niches under a net of small arches; one repeat is .62 m wide, the full band (1.0 m) high
x = (u * 2) % 1 - .5; ax = np.abs(x); top = .60 - 1.15 * ax ** 1.7 + .018 * np.cos(ax * 60); niche = ss(-.012, .012, top - v) * ss(.36, .33, ax) * ss(.05, .08, v); rim = np.exp(-((top - v) / .02) ** 2) * (ax < .42) + np.exp(-((ax - .37) / .018) ** 2) * (v < .42); bud = 1 - ss(.0, .05, np.hypot(ax * 1.0 - .0, (v - .30) * .8) - .13 * (1 + .35 * np.cos(6 * np.arctan2(v - .3, x)))); xs = (u * 4) % 1 - .5; vs = (v - .62) / .36; lob = np.minimum(np.abs(np.abs(xs) - .5 * np.sqrt(np.clip(1 - np.clip(vs * 1.6, 0, 1) ** 2, 0, 1))), np.abs(np.abs((xs + .5) % 1 - .5) - .5 * np.sqrt(np.clip(1 - np.clip((vs - .38) * 1.6, 0, 1) ** 2, 0, 1)))); up = (1 - ss(.05, .11, lob)) * ss(.60, .64, v)
h = np.clip(.55 * (1 - niche) * (v < .62) + .8 * rim + .75 * bud * niche + up, 0, 1); edge = np.maximum(ss(.955, .965, v), ss(.045, .035, v)); h = rub(np.maximum(h, edge)); save('babfrieze', tint(h), h, .88 + 0 * h, 9.)
# interlaced stars; one repeat is .9 m
h = np.zeros((N, N))
for px, py in ((0, 0), (.5, .5)):
    dx, dy = (u - px + .5) % 1 - .5, (v - py + .5) % 1 - .5; q, t = np.hypot(dx, dy), np.arctan2(dy, dx)
    for R0, k_, p_ in ((.10, .30, 0), (.20, .16, np.pi / 8), (.30, .10, 0)): h = np.maximum(h, 1 - ss(.010, .024, np.abs(q - R0 * (1 + k_ * np.cos(8 * t + p_ * 8)))))
    h = np.maximum(h, .8 * (1 - ss(.02, .035, q)))
for s in (1, -1): c = np.abs(((u + s * v) * 2 + .5) % 1 - .5); h = np.maximum(h, .85 * (1 - ss(.03, .06, c)) * ss(.30, .34, np.minimum(np.hypot((u + .5) % 1 - .5, (v + .5) % 1 - .5), np.hypot(u - .5, v - .5))))
h = rub(h); save('babstar', tint(h), h, .88 + 0 * h, 9.); print('gate textures ok')

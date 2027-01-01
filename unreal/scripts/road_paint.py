"""White road paint that has lived: textures/street_paint_disp.png (4096, 3.1 m, tiles). The stones are those of asphalt_04, so paint goes first where a stone sticks out.
R = how long the paint holds at each spot (low = gone first), G = open cracks in the paint film, B = grime caught in the hollows      python3 scripts/road_paint.py"""
import os, numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures/'); N = 4096; M = 3.1; g = np.random.default_rng(36); px = N / M
blur = lambda a, mm: nd.gaussian_filter(a, mm / 1000 * px, mode='wrap'); rank = lambda a: np.interp(a, np.quantile(a[::9, ::9], np.linspace(0, 1, 401)), np.linspace(0, 1, 401)).astype('f4')
def noise(mm):      # smooth, tiling, even spread 0..1
    k = max(8, int(M * 1000 / mm)); a = np.tile(g.random((k, k)), (3, 3)).astype('f4'); z = nd.zoom(a, N / k, order=3, mode='wrap', grid_mode=True)[:3 * N]; s = z.shape[0] // 3; return rank(np.asarray(Image.fromarray(z[s:2 * s, s:2 * s]).resize((N, N), Image.BICUBIC)))
def cells(mm, warp):      # cracked film: distance to the nearest crack in mm and a number for every flake
    k = int((M * 1000 / mm) ** 2); p = g.random((k, 2)) * N; q = np.concatenate([p + (i * N, j * N) for i in (-1, 0, 1) for j in (-1, 0, 1)]); keep = ((q > -N * .1) & (q < N * 1.1)).all(1); q = q[keep]; idx = np.tile(np.arange(k), 9)[keep]
    Y, X = np.mgrid[0:N, 0:N].astype('f4'); wx, wy = [sum((noise(s) - .5) * a for s, a in warp) * px / 1000 for _ in (0, 1)]; d, i = cKDTree(q).query(np.stack([Y + wy, X + wx], -1).reshape(-1, 2), k=2, workers=6); a, b = q[i[:, 0]], q[i[:, 1]]; e = (d[:, 1] ** 2 - d[:, 0] ** 2) / (2 * np.hypot(*(a - b).T)); return (e / px * 1000).reshape(N, N).astype('f4'), g.random(k)[idx[i[:, 0]]].reshape(N, N).astype('f4')
h = np.asarray(Image.open(D + 'asphalt_04_disp.jpg').convert('L').resize((N, N), Image.LANCZOS)).astype('f4'); st = rank(h - blur(h, 14)); low = 1 - rank(blur(h, 1.0) - blur(h, 9))
W = ((120, 26), (34, 9), (9, 3)); e1, f1 = cells(95, W); e2, f2 = cells(27, W); big = noise(420); mid = noise(110); fine = noise(5); cr = noise(260)
c1 = np.clip(1 - e1 / (.5 + 1.3 * noise(60)), 0, 1); c2 = np.clip(1 - e2 / (.3 + .8 * noise(40)), 0, 1) * np.clip((cr - .45) * 4, 0, 1); crack = np.maximum(c1 * np.clip((noise(200) - .25) * 3, 0, 1), c2)
near = np.maximum(np.exp(-e1 / 5.), .7 * np.exp(-e2 / 2.5) * np.clip((cr - .35) * 3, 0, 1))      # flakes lift from the cracks inwards
hold = .30 * big + .16 * mid + .22 * (1 - st) + .17 * f2 + .09 * f1 + .06 * fine - .16 * near; hold = rank(blur(hold, .5)); hold = np.where(crack > .5, hold * .55, hold)
im = np.stack([hold, blur(crack, .4), np.clip(.55 * low + .45 * noise(70), 0, 1)], -1); Image.fromarray((im * 255).clip(0, 255).astype('u1')).save(D + 'street_paint_disp.png')
if __name__ == '__main__':      # a look at three ages of paint
    a = np.asarray(Image.open(D + 'asphalt_04_diff.jpg').convert('RGB').resize((N, N))).astype('f4') * .55; o = []
    for w in (.12, .35, .6): k = np.clip((hold - w) * 14, 0, 1)[..., None]; t = np.clip((hold - w) * 2.6, 0, 1)[..., None]; p = (150 + 62 * t) * np.array((1, .985, .94)) * (1 - .6 * im[..., 1:2]) * (1 - .30 * im[..., 2:3]); o.append((a * (1 - k) + p * k)[:900, :1800])
    Image.fromarray(np.concatenate(o).clip(0, 255).astype('u1')).save('/private/tmp/mallwork/paint.jpg')

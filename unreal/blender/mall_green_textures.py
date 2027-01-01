"""Green marble of the mall escalators (dark serpentine with broken, uneven veins) -> textures/mall_green2_diff.png, 3 m      python3 blender/mall_green_textures.py"""
import os, numpy as np
from PIL import Image
from scipy import ndimage as nd
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures/'); N = 2048; g = np.random.default_rng(31); fy, fx = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N, indexing='ij'); yy, xx = np.mgrid[0:N, 0:N].astype('f4')
def fr(p, lo=1, hi=900, an=1.):      # noise with a 1/f^p spectrum: detail at every size, repeats without a seam
    r = np.hypot(fx * an, fy); a = np.where((r >= lo) & (r <= hi), np.maximum(r, 1) ** -p, 0); z = np.fft.ifft2(np.fft.fft2(g.standard_normal((N, N))) * a).real; return ((z - z.mean()) / z.std()).astype('f4')
warp = lambda a, u, v: nd.map_coordinates(a, [(yy + u) % N, (xx + v) % N], order=1, mode='wrap'); ss = lambda a, lo, hi: (lambda t: t * t * (3 - 2 * t))(np.clip((a - lo) / (hi - lo), 0, 1))
U, V = fr(2.1, 1) * 60, fr(2.1, 1) * 60; u2, v2 = fr(1.7, 6) * 7, fr(1.7, 6) * 7
def veins(p, lo, hi, w, an=1.):      # crossings of zero of a rough field; width and strength change along the vein, many fade out
    f = warp(fr(p, lo, hi, an), U + u2, V + v2); gy, gx = np.gradient(f); d = np.abs(f) / (np.hypot(gx, gy) + 1e-3); wd = w * np.exp(.75 * fr(1.5, 2, 40)); return np.clip(1.25 - d / wd, 0, 1) ** 1.3 * ss(fr(1.6, 2, 60), -.15, 1.1)
cl = warp(fr(1.9, 2), U, V); lump = ss(warp(fr(1.5, 5), U + u2, V + v2), -.9, 1.3); deep, mid, pale = [np.array(c, 'f4')[None, None] for c in ((14, 36, 30), (38, 80, 64), (92, 136, 112))]
b = deep + (mid - deep) * ss(cl, -1.4, 1.2)[..., None]; b += (pale - b) * (.55 * lump * ss(cl, -.2, 1.9))[..., None]; b *= np.exp(.10 * fr(1.0, 20, 1000) + .07 * fr(.4, 120, 1000))[..., None]
milk = nd.gaussian_filter(veins(1.9, 2, 30, 7), 7, mode='wrap'); big, fine, hair = veins(1.9, 2, 30, 3.2), veins(1.5, 5, 90, 1.5), veins(1.2, 12, 200, .9); dk = veins(1.5, 4, 90, 2.2)
b *= (1 - .55 * dk)[..., None]; k = np.clip(.38 * milk + .62 * big + .42 * fine + .25 * hair, 0, .82)[..., None]; b = b * (1 - k) + np.array((186, 206, 190), 'f4') * k
Image.fromarray(b.clip(0, 255).astype('u1')).save(T + 'mall_green2_diff.png'); Image.fromarray(b.clip(0, 255).astype('u1')).resize((1000, 1000), Image.LANCZOS).save('/private/tmp/mallwork/green2.jpg')

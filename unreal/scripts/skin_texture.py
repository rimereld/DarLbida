# Skin of fruit and vegetables: R small pores and freckles, G soft blotches of ripeness, B fine fibres -> textures/mkt_skin_disp.png      python3 scripts/skin_texture.py
import numpy as np, os
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
N = 1024; r = np.random.default_rng(5); q = lambda s: (lambda a: a / a.std())(gf(r.standard_normal((N, N)), s, mode='wrap')); dots = lambda n, s: (lambda a: a / a.max())(gf(np.bincount(r.integers(0, N * N, n), minlength=N * N).reshape(N, N).astype(float), s, mode='wrap'))
R = np.clip(dots(9000, 1.6) * 1.3 + dots(900, 3.2) * .9, 0, 1); G = np.clip(.5 + .22 * q(70) + .12 * q(24) + .05 * q(7), 0, 1); B = np.clip(.5 + .2 * (lambda a: a / a.std())(gf(r.standard_normal((N, N)), (26, 1.2), mode='wrap')) + .08 * q(1.5), 0, 1)
Image.fromarray((np.dstack((R, G, B)) * 255).astype('uint8')).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures', 'mkt_skin_disp.png'))

"""White version of the carved stucco for Boulevard Mohammed V: python3 scripts/avenue_textures.py (after market_textures.py)"""
import os, shutil, numpy as np
from PIL import Image
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures/mkt_carved'); a = np.array(Image.open(T + '_diff.jpg').convert('L'), float) / 255; a = (a - a.min()) / np.ptp(a); Image.fromarray(((.42 + .42 * a[..., None] * np.array((1, .985, .95))) * 255).astype('uint8')).save(T + 'white_diff.jpg', quality=93); [shutil.copy(T + e, T + 'white' + e) for e in ('_nor_dx.jpg', '_arm.jpg')]

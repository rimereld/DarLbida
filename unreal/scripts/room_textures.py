"""Pictures of the flat and the garage taken out of the old game's models, normal maps turned for Unreal, garage signs without formal Arabic: python3 scripts/room_textures.py"""
import json, struct, os, io, numpy as np
from PIL import Image, ImageDraw, ImageFont
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); F = lambda s, b=1: ImageFont.truetype('/System/Library/Fonts/HelveticaNeue.ttc', s, index=b)
for f, pre in (('home/flat/flat.glb', 'f'), ('garage/room.glb', 'g')):
    b = open(f'{R}/../src/{f}', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); b = b[28 + n:]; nor = {j['textures'][m['normalTexture']['index']]['source'] for m in j['materials'] if 'normalTexture' in m}
    for i, im in enumerate(j['images']):
        v = j['bufferViews'][im['bufferView']]; o = v.get('byteOffset', 0); p = Image.open(io.BytesIO(b[o:o + v['byteLength']])).convert('RGB'); nm = im['name']
        if i in nor: a = np.array(p); a[..., 1] = 255 - a[..., 1]; Image.fromarray(a).save(f'{R}/textures/home_{pre}_{nm[:-2]}_nor_dx.jpg', quality=95); continue
        if nm == 'gsigns':
            d = ImageDraw.Draw(p); W, BL, RD, GR, CR, IN = (255, 255, 255), (23, 73, 140), (192, 31, 38), (11, 122, 67), (241, 239, 233), (21, 24, 28)
            def t(box, bg, txt, size, col, x=None, y=None): d.rectangle(box, fill=bg); fo = F(size); w = d.textlength(txt, font=fo); d.text(((box[0] + box[2] - w) / 2 if x is None else x, (box[1] + box[3]) / 2), txt, font=fo, fill=col, anchor='lm')
            t((595, 50, 860, 205), GR, 'KHROJ', 72, W); t((1290, 158, 2040, 222), BL, 'GARAGE DYAL SSOKKAN', 42, W); t((1545, 400, 2040, 475), BL, 'TEHT LARD', 50, W); t((1560, 645, 2030, 735), BL, 'SSANSOUR', 52, W)
            [t((1055, 572 + 43 * k, 1505, 612 + 43 * k), CR, s, 28, IN) for k, s in enumerate(('Sir b chwiya, 10 km/h', 'Tfi lmotor mli tweqqef', 'Mamnou3 tkmi hna'))]
            t((262, 940, 505, 992), RD, 'TIYOU D L3AFYA', 22, W); t((1340, 820, 1525, 960), RD, 'RMEL', 60, W); t((1840, 820, 2025, 940), (233, 230, 223), '', 20, IN); t((1050, 1925, 1510, 1990), (233, 230, 223), 'MAMNOU3 DDKHOUL', 40, RD); t((1540, 1975, 1788, 2030), (246, 243, 234), 'Lhed f ssbah', 24, IN)
        p.save(f'{R}/textures/home_{pre}_{nm}_diff.jpg', quality=94)

# Simo's flat (4th floor) with its landing, and the garage under the building with the ramp to the street; run by home.py after the fronts.
# The rooms are our own models from the first version of the game (src/home/flat/flat.glb, src/garage/room.glb: made by scripts/home_blender.py and garage_blender.py); here they get their place in the real street and new light.
import struct
FX, FY, FZ = 10.9, -5.72, fz(4) + .06; GX, GY, GZ = 26.85, -52.85, -3.25; ROOM_M = {}      # flat: x, -z, y; garage turned half round so that its ramp comes up in the front
def glb(f):
    b = open(f'{ROOT}/../src/{f}', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); b = b[28 + n:]
    def acc(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[a['type']]; t = {5126: 'f4', 5125: 'u4', 5123: 'u2', 5121: 'u1'}[a['componentType']]; return np.frombuffer(b, t, a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
    for nd in j['nodes']:
        for p in j['meshes'][nd['mesh']]['primitives']: uv = acc(p['attributes']['TEXCOORD_0']).astype(float); uv = np.c_[uv[:, 0], 1 - uv[:, 1]]; yield nd['name'], j['materials'][p['material']], acc(p['attributes']['POSITION']).astype(float) + nd.get('translation', [0, 0, 0]), uv, acc(p['indices']).reshape(-1, 3).astype(int)
def room(tag, pre, file, move, keep):
    for part, m, v, uv, ix in glb(file):
        ix = ix[keep(part, m['name'], v[ix].mean(1), v[ix])]
        if not len(ix): continue
        used, ix = np.unique(ix, return_inverse=True); ix = ix.reshape(-1, 3); q = move(part, v[used]); B = Buf(); q = np.c_[O_ + q[:, :1] * DX + q[:, 1:2] * DY, q[:, 2]]; B.v = q.tolist(); B.f = [tuple(t) for t in ix.tolist()]; B.uv = uv[used][ix.ravel()].tolist(); B.c = [(1, 1, 1, 1)] * (3 * len(ix)); nm = f'{tag}_{part}_{m["name"]}'; raw(nm, B, f'M_Rm_{pre}_{m["name"]}'); me = meshes[nm][0].data
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.set_sharp_from_angle(angle=.7)
        p = m['pbrMetallicRoughness']; ROOM_M[f'{pre}_{m["name"]}'] = dict(tint=p.get('baseColorFactor', [1, 1, 1])[:3], metal=p.get('metallicFactor', 1), rough=p.get('roughnessFactor', 1), tex=TEXN.get(pre + m['name']), nrm='normalTexture' in m, glow=m.get('emissiveFactor'))
        if m.get('emissiveFactor'): yield m['name'], q, ix
TEXN = {}
for f, pre in (('home/flat/flat.glb', 'f'), ('garage/room.glb', 'g')):
    b = open(f'{ROOT}/../src/{f}', 'rb').read(); j = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]])
    for m in j['materials']: t = m['pbrMetallicRoughness'].get('baseColorTexture'); t and TEXN.__setitem__(pre + m['name'], f"home_{pre}_{j['images'][j['textures'][t['index']]['source']]['name']}")
def spots(it, names, cell):      # one light for each lamp: the glowing faces, gathered by place
    S_ = {}
    for n, q, ix in it:
        if n in names:
            for p in q[ix].mean(1): S_.setdefault(tuple(np.round(p / cell).astype(int)), []).append(p)
    out = []
    for c in (np.mean(v, 0) for v in S_.values()):
        if all(np.hypot(*(c - o)[:2]) > cell * .8 for o in out): out.append(c)
    return out
LO = lambda p: ((p[:2] - O_) @ DX, (p[:2] - O_) @ DY, p[2])
# the flat; its old balcony goes, the building has its own
for p in spots(room('Flat', 'f', 'home/flat/flat.glb', lambda part, v: np.c_[FX + v[:, 0], FY - v[:, 2], FZ + v[:, 1]], lambda part, m, c, t: c[:, 2] > -4.262), ('opal', 'warm'), .9): x, y, z = LO(p); lamp(x, y, z - .15, 260., 9, (1, .78, .52)); print('FLAT LAMP', round(x, 1), round(y, 1), round(z, 1))
# the garage; the ramp is made longer and narrower, so that the garage lies wholly under the ground and the ramp passes between two shops
Z1_ = 28.0
def under(part, v):
    v = v.copy()
    if part == 'ramp':
        t = v[:, 2] - Z1_; t2 = np.where(t > 2.5, 2.5 + (np.minimum(t, 18) - 2.5) * 1.344 + np.maximum(t - 18, 0), t); up = .15 * (np.minimum(t2, 23.33) - np.minimum(t, 18)); v[:, 1] += np.maximum(up, 0); v[:, 0] *= np.interp(t, [2.5, 6.0], [1, .84]); v[:, 2] = Z1_ + t2
    return np.c_[GX - v[:, 0], GY + v[:, 2], GZ + v[:, 1]]
it = list(room('Gar', 'g', 'garage/room.glb', under, lambda part, m, c, t: (part != 'ramp') | ((c[:, 2] < Z1_ + 20.) & ~((c[:, 1] > 3.44) & (c[:, 2] > Z1_ + 6.25)))))
for i, p in enumerate(spots(it, ('tube',), 1.7)): x, y, z = LO(p); lamp(x, y, z - .25, 330., 9.5, (.93, 1, .95))
PASS = sbox(GX - 2.55, -24.8, GX + 2.55, -.02); HOLES = sbox(GX - 2.55, -18.6, GX + 2.55, -.02)      # no pavement over the open part of the ramp
RW = Buf(); xa, xb = GX - 2.56, GX + 2.56; U4 = lambda l, h: [(0, 0), (l, 0), (l, h), (0, h)]
RW.poly([(xa, 0, -.6), (xa, -17.9, -.6), (xa, -17.9, 4.7), (xa, 0, 4.7)][::1], U4(17.9, 5.3), (1, 0, .9)); RW.poly([(xb, -17.9, -.6), (xb, 0, -.6), (xb, 0, 4.7), (xb, -17.9, 4.7)], U4(17.9, 5.3), (1, 0, .9)); RW.poly([(xb, -17.85, .2), (xa, -17.85, .2), (xa, -17.85, 4.7), (xb, -17.85, 4.7)], U4(5.1, 4.5), (1, 0, .9)); RW.poly([(xa, -17.9, 4.7), (xb, -17.9, 4.7), (xb, 0, 4.7), (xa, 0, 4.7)][::-1], U4(5.1, 17.9), (1, 0, .9)); emit('GarPassage', RW, 'M_HomeGround')
PD = Buf(); PD.poly([(xa, -.75, .148), (xb, -.75, .148), (xb, .02, .148), (xa, .02, .148)], U4(5.1, .8)); emit('GarSill', PD, 'M_CineConcrete'); [lamp(GX + e, y, 4.2, 200., 9, (.95, 1, .93)) for e, y in ((0, -5.), (0, -12.))]
# paint on the garage floor: bays, middle line, arrows
MK = Buf(); PZ_ = [-20.3 + 8.7 * k for k in range(6)]; W_ = lambda x, z: (GX - x, GY + z, GZ + .004); qd = lambda x0, x1, z0, z1, c=(.34, .34, .32): MK.poly([W_(x0, z0), W_(x1, z0), W_(x1, z1), W_(x0, z1)], [(0, 0)] * 4, c)
for s_ in (-1, 1):
    for gi in range(5):
        for i in range(4): z = PZ_[gi] + .25 + 8.2 / 3 * i; qd(*sorted((s_ * 4.25, s_ * 9.0)), z - .05, z + .05)
for z in np.arange(-19, 26, 3.): qd(-.05, .05, z, z + 1.3)
for z, s_, d in ((-12, -1.9, 1), (-12, 1.9, -1), (6, -1.9, 1), (6, 1.9, -1)): qd(s_ - .07, s_ + .07, min(z, z + d * 1.3), max(z, z + d * 1.3)); MK.poly([W_(*p) for p in (((s_ - .28, z + d * 1.25), (s_ + .28, z + d * 1.25), (s_, z + d * 2.1)) if d > 0 else ((s_ + .28, z + d * 1.25), (s_ - .28, z + d * 1.25), (s_, z + d * 2.1)))], [(0, 0)] * 3, (.34, .34, .32))
emit('GarPaint', MK, 'M_VCMatte')
for c in json.load(open(ROOT + '/../src/garage/parked.json')): put({'hatch': 'X_sedan', 'sedan': 'X_sedan', 'van': 'X_van'}[c['kind']], GX - c['x'] * (1.0 if c['kind'] != 'van' else .98), GY + c['z'], GZ, -90 if c['h'] < 0 else 90)
# the lift at the far end of the garage and on the landing: steel doors in a frame, call button
LF = Buf()
def liftdoor(S, z0, w=1.1, h=2.1): S.box(LF, -w / 2 - .14, w / 2 + .14, z0 - .0, z0 + h + .14, -.12, .03, (.20, .205, .21)); [S.box(LF, a, b, z0 + .01, z0 + h, .03, .036, (.34, .345, .35)) for a, b in ((-w / 2, -.004), (.004, w / 2))]; S.box(LF, w / 2 + .26, w / 2 + .36, z0 + 1.0, z0 + 1.24, 0, .02, (.30, .30, .31)); S.box(LF, w / 2 + .29, w / 2 + .33, z0 + 1.10, z0 + 1.14, .02, .028, (.6, .25, .04)); S.box(LF, -.16, .16, z0 + h + .17, z0 + h + .29, .0, .03, (.01, .01, .01)); S.box(LF, -.03, .03, z0 + h + .19, z0 + h + .27, .03, .033, (.7, .10, .03))
xl, yl = GX + 6.2, GY - 24.73; S = Side((xl + 1.42, yl), (xl - 1.42, yl)); SH_ = Buf(); S.box(SH_, 0, 2.84, GZ, GZ + 3.3, -1.77, 0, (1, 0, .8)); emit('GarShaft', SH_, 'M_CineConcrete'); liftdoor(Side((xl, yl), (xl - 1, yl)), GZ); liftdoor(Side((FX + 11.0, FY - 7.0), (FX + 12., FY - 7.0)) if 0 else Side((FX + 11.0, FY - 7.15), (FX + 10., FY - 7.15)), FZ); BK = Buf(); Side((FX + 12.4, FY - 7.17), (FX + 9.6, FY - 7.17)).quad(BK, 0, 2.8, FZ, FZ + 2.9, 0, (1, 0, .8)); emit('FlatLiftWall', BK, 'M_HomeWhite'); emit('GarLift', LF, 'M_VCSatin')
json.dump(ROOM_M, open(OUT + '/rooms.json', 'w'), indent=1)

# What every hand-built place shares (first used for CINEGRAMA, taken from mall.py): local frame, props, people, slabs, sweeps, letters, planting, lamps, cutting into pieces, export and clay previews.
# The caller sets ROOT, PLACE, P (its entry in places.json) and OUT, runs place_lib.py, then this file, and calls finish() at the end.
sys.path.append(ROOT + '/.pydeps'); import bmesh, shapely, arabic_reshaper; from shapely.geometry import Polygon, Point, LineString, MultiPolygon, box as sbox; from shapely.ops import unary_union; from bidi.algorithm import get_display
O_, DX = np.array(P['axis']['origin'], float), np.array(P['axis']['dir'], float); DX /= np.hypot(*DX); DY = np.array([-DX[1], DX[0]]); TURN = math.degrees(math.atan2(DX[1], DX[0]))
def W2(p): return O_ + DX * p[0] + DY * p[1]
def loc(p): q = np.asarray(p, float) - O_; return np.array([q @ DX, q @ DY])
raw = emit
def emit(name, b, mat, smooth=0, world=False):      # local -> scene metres; smooth = angle below which edges are shaded round
    if not b.f: return
    if not world: v = np.array(b.v, float); b.v = np.c_[O_ + v[:, :1] * DX + v[:, 1:2] * DY, v[:, 2]].tolist()
    raw(name, b, mat); me = meshes[name][0].data
    if mat in WORN and not smooth and not name.startswith('P_'): worn(me, *WORN[mat])
    if smooth: bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.002); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.set_sharp_from_angle(angle=smooth)
WORN = dict(M_VCMatte=(.009, 2), M_VCSatin=(.005, 2), M_ShopFrame=(.003, 2), M_FencePaint=(.004, 1), M_AvStone=(.016, 2), M_AvWhite=(.014, 2), M_AvDark=(.014, 2), M_HomeWhite=(.014, 2), M_HomeGround=(.014, 2), M_HomeWall=(.016, 2), M_CineConcrete=(.014, 2), M_CinePlaster=(.014, 2), M_MktWall=(.016, 2), M_MktStone=(.016, 2), M_MktCarved=(.006, 1), M_TramMetal=(.004, 2), M_WhitePaint=(.006, 2), M_RailSteel=(.004, 1))
def worn(me, w, n, top=7.):      # no perfect right angles: outer edges that one can see from the street are rounded and run a little crooked; the rounded faces carry 0 in the fourth colour channel, where paint and plaster come off first
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0006); col = bm.loops.layers.float_color['Col']; rr = random.Random(len(me.polygons)); span = {}
    def wide(f, e):      # how far the face reaches away from this edge
        a, d = e.verts[0].co, (e.verts[1].co - e.verts[0].co).normalized(); return max(((v.co - a) - d * (v.co - a).dot(d)).length for v in f.verts)
    def pick():
        for e in bm.edges:
            if len(e.link_faces) == 2 and min(e.verts[0].co.z, e.verts[1].co.z) < top and e.calc_length() > w * 2.6 and e.is_convex and .6 < e.calc_face_angle(0) < 2.5 and all(wide(f, e) > w * 2.6 for f in e.link_faces): yield e
    long = {}
    for e in pick(): l = e.calc_length(); l > .7 and long.setdefault(min(16, int(l / .38)), []).append(e)
    for k, E in long.items(): bmesh.ops.subdivide_edges(bm, edges=E, cuts=k, use_grid_fill=False)
    E = list(pick()); at = {}
    for e in E: [at.setdefault(v, []).append(e) for v in e.verts]
    for v, L in at.items():      # points along an edge wander a little
        if len(L) == 2 and len(v.link_edges) == 2: v.co += Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1))) * w * .16
    if E:
        r_ = bmesh.ops.bevel(bm, geom=E, offset=w, offset_type='OFFSET', segments=n, profile=.5, affect='EDGES', clamp_overlap=False, loop_slide=True, material=-1)
        for f in r_['faces']:
            for l in f.loops: c = l[col]; l[col] = (c[0], c[1], c[2], 0. if me.name.find('GateSteel') < 0 else 1.)
    bm.to_mesh(me); bm.free()
PROPS, LIGHTS = [], []
def put(n, x, y, z=0., rz=0., s=1.): q = W2((x, y)); PROPS.append([n, float(q[0]), float(q[1]), float(z), float(rz - (90 - TURN) if 0 else rz + TURN), s])      # turn 0 = model's +x along the building
def lamp(x, y, z, cd, r=12, c=(1, .93, .84)): q = W2((x, y)); LIGHTS.append([float(q[0]), float(q[1]), z, cd, r, list(c)])
R = random.Random(P.get("seed", 8)); FONT, SYS = {}, "/System/Library/Fonts/"
def rings(g):
    for q in getattr(g, 'geoms', [g]): yield q
def seg(ring, st):      # points about st apart on a closed ring, counter-clockwise
    l = LineString(ring.coords) if ring.is_ccw else LineString(list(ring.coords)[::-1]); n = max(8, round(l.length / st)); return np.array([l.interpolate(i * l.length / n).coords[0] for i in range(n)])
CELL = 14.
def tiles(g):      # cut along the 14 m grid, so that every piece stays small (Unreal's indirect light needs that)
    x0, y0, x1, y1 = g.bounds
    for i in range(math.floor(x0 / CELL), math.ceil(x1 / CELL)):
        for j in range(math.floor(y0 / CELL), math.ceil(y1 / CELL)):
            for q in rings(g.intersection(sbox(i * CELL, j * CELL, (i + 1) * CELL, (j + 1) * CELL))):
                if q.geom_type == 'Polygon' and q.area > .003: yield shapely.geometry.polygon.orient(q)
def slab(B, g, z, down=False, c=(1, 0, .5)):
    for q in tiles(g):
        n0 = len(B.f); B.flat([np.array(q.exterior.coords)[:-1]] + [np.array(h.coords)[:-1] for h in q.interiors], z, c)
        if down: B.f[n0:] = [f[::-1] for f in B.f[n0:]]
def sweep(B, ring, prof, c=(1, 0, .5), flip=False):      # profile [(towards the void, height)] along a ring, seen from the void
    Q = [(offset(ring, d) if d else ring, z) for d, z in prof]; u = np.r_[0, np.cumsum(np.hypot(*(np.roll(ring, -1, 0) - ring).T))]; n = len(ring); v = 0
    for (p, z0), (q, z1) in zip(Q, Q[1:]):
        dv = max(.02, float(np.hypot(*(p[0] - q[0]))), abs(z1 - z0))
        for i in range(n):
            j = (i + 1) % n; f = [(*p[j], z0), (*p[i], z0), (*q[i], z1), (*q[j], z1)]; t = [(u[i + 1], v), (u[i], v), (u[i], v + dv), (u[i + 1], v + dv)]; B.poly(f[::-1] if flip else f, t[::-1] if flip else t, c)
        v += dv
ringt = lambda B, ring, z, r, k=6: tube(B, [(*q, z) for q in np.r_[ring, ring[:2]]], r, k)
def letters(txt, fam=0):      # flat letter shapes one unit high, centred: [(outline triangles)], width
    if (txt, fam) in FONT: return FONT[(txt, fam)]
    ar = any('؀' <= ch <= 'ۿ' for ch in txt); cu = bpy.data.curves.new('t', 'FONT'); cu.body = get_display(arabic_reshaper.reshape(txt)) if ar else txt; cu.font = bpy.data.fonts.load(SYS + ('Supplemental/Arial Unicode.ttf' if ar else ('Supplemental/Futura.ttc', 'Avenir Next.ttc', 'Supplemental/Didot.ttc', 'Supplemental/GillSans.ttc', 'Supplemental/Copperplate.ttc')[fam % 5]), check_existing=True); cu.align_x = 'CENTER'; cu.offset = .012 if ar else .004; cu.extrude = .03
    o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V = np.array([v.co for v in me.vertices]).reshape(-1, 3); F = [tuple(p.vertices) for p in me.polygons]; bpy.data.objects.remove(o)
    V[:, 0] -= (V[:, 0].min() + V[:, 0].max()) / 2; V[:, 1] -= (V[:, 1].min() + V[:, 1].max()) / 2; FONT[(txt, fam)] = (V, F, np.ptp(V[:, 0]), np.ptp(V[:, 1])); return FONT[(txt, fam)]
def write(B, S, txt, x, z, h, d, c, fam=0, wmax=9e9):
    V, F, w, hh = letters(txt, fam); k = min(h / hh, wmax / w); Q = [S.p(x + v[0] * k, z + v[1] * k, d + .03 + v[2]) for v in V]
    for f in F: B.poly([Q[i] for i in f], [(0, 0)] * len(f), c)
PEOPLE = []; near_ = []
def person(w, x, y, a, z=0.):      # MetaHuman w at (x, y), walking towards the angle a (degrees, 0 = along the building)
    q = W2((x, y)); PEOPLE.append([w, float(q[0]), float(q[1]), float(z), float(a + TURN + 90)]); near_.append((x, y, z))
def ped(x, y, z, a):      # passer-by further away
    if all(math.hypot(x - q[0], y - q[1]) > .75 or abs(z - q[2]) > 1 for q in near_): put(f'X_ped{R.randint(1, 6)}', x, y, z, a - 90); near_.append((x, y, z))
def pieces(new, names, cell, floors=True):
    data = []
    for n in names:
        if n not in meshes: continue
        o, mat = meshes.pop(n); me = o.data; nl, np_ = len(me.loops), len(me.polygons); co = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); lv = np.empty(nl, 'i'); me.loops.foreach_get('vertex_index', lv); ls = np.empty(np_, 'i'); me.polygons.foreach_get('loop_start', ls); lt = np.empty(np_, 'i'); me.polygons.foreach_get('loop_total', lt); uv = np.empty(nl * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', uv); cl = np.empty(nl * 4, 'f'); me.color_attributes[0].data.foreach_get('color', cl); no = np.empty(nl * 3, 'f'); me.corner_normals.foreach_get('vector', no)
        pc = np.add.reduceat(co[lv], ls, axis=0) / lt[:, None]; q = pc[:, :2] - O_; lx, ly = q @ DX, q @ DY; fz = np.digitize(pc[:, 2], [5.0, 10.5, TOP + .1]) if floors else 0 * lx.astype(int); key = np.stack([np.floor(lx / cell).astype(int), np.floor(ly / cell).astype(int), fz], 1); data.append((mat, co, lv, ls, lt, uv.reshape(-1, 2), cl.reshape(-1, 4), no.reshape(-1, 3), key)); bpy.data.objects.remove(o)
    for k in sorted({tuple(map(int, u)) for d in data for u in np.unique(d[-1], axis=0)}):
        V, F, U, C, N_, MI, ms, base = [], [], [], [], [], [], [], 0
        for mat, co, lv, ls, lt, uv, cl, no, key in data:
            sel = np.where((key == k).all(1))[0]
            if not len(sel): continue
            if mat not in ms: ms.append(mat)
            li = np.concatenate([np.arange(a, a + b) for a, b in zip(ls[sel], lt[sel])]); u, inv = np.unique(lv[li], return_inverse=True); V.append(co[u]); e = np.r_[0, np.cumsum(lt[sel])]; inv = (inv + base).tolist(); F += [inv[a:b] for a, b in zip(e, e[1:])]; U.append(uv[li]); C.append(cl[li]); N_.append(no[li]); MI += [ms.index(mat)] * len(sel); base += len(u)
        me = bpy.data.meshes.new('m'); me.from_pydata(np.concatenate(V).tolist(), [], F); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.concatenate(U).ravel()); a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', np.concatenate(C).ravel()); me.color_attributes.active_color = a; me.polygons.foreach_set('material_index', MI)
        for m_ in ms: me.materials.append(bpy.data.materials.get(m_) or bpy.data.materials.new(m_))
        me.normals_split_custom_set(np.concatenate(N_)); nm = f'{new}_{k[0]}_{k[1]}_{k[2]}'.replace('-', 'n'); o = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(o); meshes[nm] = (o, '*')
import hashlib
def sig(o, m):      # changes only when the piece changes, so Unreal re-imports just what is new
    me = o.data; h = hashlib.md5((m + ','.join(x.name for x in me.materials if x)).encode())
    for seq, attr, k, t in ((me.vertices, 'co', 3, 'f'), (me.loops, 'vertex_index', 1, 'i'), (me.polygons, 'material_index', 1, 'i'), (me.uv_layers[0].data, 'uv', 2, 'f'), (me.color_attributes[0].data, 'color', 4, 'f'), (me.corner_normals, 'vector', 3, 'f')): a = np.empty(len(seq) * k, t); seq.foreach_get(attr, a); h.update((np.round(a, 4) if t == 'f' else a).tobytes())
    return h.hexdigest()
def finish():
    for f_ in os.listdir(OUT):
        if f_.endswith('.fbx') and f_[:-4] not in meshes: os.remove(f'{OUT}/{f_}')      # generated files of an earlier run
    export()
    json.dump(dict(meshes={n: m for n, (o, m) in meshes.items()}, sig={n: sig(o, m) for n, (o, m) in meshes.items()}, props=PROPS, people=PEOPLE, lights=LIGHTS, shots={k: dict(v, eye=[*map(float, W2(v['eye'])), v['eye'][2]], look=[*map(float, W2(v['look'])), v['look'][2]]) for k, v in P['shots'].items()}), open(OUT + '/layout.json', 'w'))
    print('PLACE DONE', PLACE, 'props', len(PROPS), 'people', len(PEOPLE), 'meshes', len(meshes), 'faces', sum(len(o.data.polygons) for o, m in meshes.values()))
    if os.environ.get('PREVIEW'):      # quick clay pictures: PREVIEW=out/prefix SHOTS='{"name": [[eye], [look], focal]}' in local metres
        sc = bpy.context.scene; C = dict(Glass=(.35, .55, .6), Curtain=(.2, .45, .5), Dome=(.62, .6, .54), Asphalt=(.12, .12, .13), Paving=(.6, .58, .55), RedPav=(.6, .3, .24), Lawn=(.2, .35, .12), Leaf=(.12, .3, .08), Black=(.03, .03, .03), Lagoon=(.1, .4, .6), Sea=(.05, .2, .35), White=(.9, .9, .88), Screen=(.6, .2, .6), Trunk=(.35, .25, .15), Night=(.05, .06, .3), Glow=(.8, .6, .35), RoadPaint=(.95, .95, .95))
        for o, m in list(meshes.values()):
            if not o.data.materials: o.data.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        for m in bpy.data.materials: m.diffuse_color = (*next((c for k, c in C.items() if k in m.name), (.7, .69, .66)), 1)
        for n in [n for n in meshes if n.startswith('P_')]: meshes[n][0].hide_render = True
        for n, x, y, z, rz, s_ in PROPS:
            if n in meshes: o = bpy.data.objects.new('i', meshes[n][0].data); sc.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler[2] = math.radians(rz); o.scale = s_ if isinstance(s_, (list, tuple)) else [s_] * 3
            elif n.startswith('X_') and 'ped' not in n: q = Buf(); box(q, np.array([0, 0]), 1.8, 4.2, .2, 1.4); me = bpy.data.meshes.new('c'); me.from_pydata(q.v, [], q.f); o = bpy.data.objects.new('i', me); sc.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler[2] = math.radians(rz)
        for x, y, z in [(q[1], q[2], q[3]) for q in PEOPLE] + [(q[1], q[2], q[3]) for q in PROPS if 'ped' in q[0]]: q = Buf(); box(q, np.array([0, 0]), .45, .3, 0, 1.7); me = bpy.data.meshes.new('c'); me.from_pydata(q.v, [], q.f); o = bpy.data.objects.new('i', me); sc.collection.objects.link(o); o.location = (x, y, z)
        r_ = sc.render; r_.engine = 'BLENDER_WORKBENCH'; r_.resolution_x, r_.resolution_y = 1376, 768; sh = sc.display.shading; sh.light = 'STUDIO'; sh.show_shadows = True; sh.color_type = os.environ.get('PREVIEW_COL', 'MATERIAL'); sh.show_cavity = True; sc.display.light_direction = (-.4, .3, .85); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_width = 36; cam.data.clip_end = 6000
        for n, (e, l, f) in json.loads(os.environ['SHOTS']).items(): a, b = Vector((*W2(e), e[2])), Vector((*W2(l), l[2])); cam.location = a; cam.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; r_.filepath = os.environ['PREVIEW'] + n + '.png'; bpy.ops.render.render(write_still=True)


# Builds one real Casablanca place (PLACE=nations_unies | mkhanet) as its own level from kit/places/<place>, with light, camera and render preset.
# Run: PLACE=nations_unies scripts/ue.sh place          then: PLACE=nations_unies scripts/ue.sh render
import os, json, math
os.environ['R2_ONLY'] = 'none'; HERE_ = os.path.dirname(os.path.abspath(__file__)); __file__ = HERE_ + '/ue_build_r2.py'
exec(open(__file__).read())      # helpers only: import, material and instance functions
PLACE = os.environ['PLACE']; P = json.load(open(HERE + '/places.json'))[PLACE]; KP = f'{ROOT}/kit/places/{PLACE}'; L = json.load(open(KP + '/layout.json')); STEPS = os.environ.get('PLACE_STEPS', 'tex,mat,mesh,level').split(','); DST = '/Game/Places/' + PLACE; TAG = PLACE
if 'tex' in STEPS:
    fs = [f for f in sorted(os.listdir(ROOT + '/textures')) if f.startswith(('asphalt_', 'concrete_pavement', 'painted_plaster', 'cirrus', 'yellow_plaster', 'white_plaster_02', 'square_concrete', 'denim', 'cotton_jersey', 'stretch_poplin', 'jogging', 'caban', 'crepe', 'palm_bark', 'mall_', 'leafy_grass', 'cine_', 'mkt_', 'home_')) and not f.endswith('_rough.jpg') and not EAL.does_asset_exist('/Game/Textures/T_' + f[:-4])]
    AT.import_asset_tasks([imp(f'{ROOT}/textures/{f}', '/Game/Textures', 'T_' + f[:-4]) for f in fs])
    for f in fs:
        t = ue.load_asset('/Game/Textures/T_' + f[:-4])
        if f[:-4].endswith('nor_dx'): t.set_editor_property('compression_settings', ue.TextureCompressionSettings.TC_NORMALMAP); t.set_editor_property('srgb', False)
        elif f[:-4].endswith(('_arm', '_disp')): t.set_editor_property('compression_settings', ue.TextureCompressionSettings.TC_MASKS); t.set_editor_property('srgb', False)
        EAL.save_loaded_asset(t)
if 'mat' in STEPS:
    tx = lambda n: dict(Color=n + '_diff', Normal=n + '_nor_dx', ARM=n + '_arm'); sm, pm = ue.load_asset('/Game/Materials/M_ScanMaster'), ue.load_asset('/Game/Materials/M_PlasterMaster')
    # asphalt: two scans mixed by large patches so nothing repeats down a long road
    m = Mat('M_Asphalt'); a, b = m.uv(m.c(1 / 3.1)), m.uv(m.c(1 / 4.7)); D, N, R_ = m.tex('Color', 'asphalt_04_diff', a), m.tex('Normal', 'asphalt_04_nor_dx', a), m.tex('ARM', 'asphalt_04_arm', a); D2, N2 = m.tex('Color2', 'asphalt_02_diff', b), m.tex('Normal2', 'asphalt_02_nor_dx', b)
    big, mid = m.tex('Macro', 'rough_plasterbrick_05_disp', m.uv(m.c(1 / 37.))), m.tex('Macro2', 'rough_plaster_broken_disp', m.uv(m.c(1 / 13.))); k = m.sat(m.mul(m.sub((big, 'R'), .42), m.c(6.)))
    col = m.lerp(m.mul(m.desat(D, m.c(.8)), m.vp('TintA', (.30, .26, .22))), m.mul(m.desat(D2, m.c(.7)), m.vp('TintB', (.74, .64, .54))), k); m.out(m.mul(col, m.lerp(.62, 1.3, (mid, 'R'))), 'BASE_COLOR'); m.out(m.lerp(N, N2, k), 'NORMAL'); m.out(m.lerp((R_, 'G'), .88, .5), 'ROUGHNESS'); m.done()
    inst('M_Paving', sm, dict(TileU=.42, TileV=.42, Desat=.72, MacroLo=.55, MacroHi=1.2, VarLo=1, VarHi=1), dict(Tint=(1.30, 1.27, 1.20)), tx('square_concrete_pavers')); inst('M_Earth', sm, dict(TileU=.4, TileV=.4, Desat=.1), dict(Tint=(.42, .34, .26)), tx('dense_sand'))
    inst('M_Plaster_Casa', sm, dict(TileU=.3, TileV=.3, Desat=.7, VarLo=.72, VarHi=1.08, MacroLo=.8, MacroHi=1.1, NormalAmt=.7), dict(Tint=(1.55, 1.46, 1.30)), tx('painted_plaster_wall'))
    # kerb stones 1 m long, painted red and white in turn, paint worn through to concrete
    m = Mat('M_Kerb'); t = m.e('TextureCoordinate'); u = m.e('ComponentMask', r=True, g=False); m.link(t, u, ''); f = m.e('Frac'); m.link(m.mul(u, .5), f, ''); alt = m.sat(m.mul(m.sub(f, .5), m.c(400.))); C = m.tex('Color', 'painted_plaster_wall_diff', m.mul(t, m.c(.7))); W = m.tex('Wear', 'rough_plaster_broken_disp', m.mul(t, m.c(1.9)))
    fj = m.e('Frac'); m.link(u, fj, ''); joint = m.sat(m.mul(fj, m.c(60.))); paint = m.lerp(m.e('Constant3Vector', constant=ue.LinearColor(.62, .58, .52, 1)), m.e('Constant3Vector', constant=ue.LinearColor(.27, .022, .016, 1)), alt); wear = m.sat(m.mul(m.sub((W, 'R'), m.sp('Worn', .58)), m.c(5.)))
    m.out(m.mul(m.lerp(paint, m.mul(m.desat(C, m.c(1.)), .75), wear), m.lerp(.3, 1.0, joint)), 'BASE_COLOR'); m.out(m.c(.82), 'ROUGHNESS'); m.done()
    m = Mat('M_RoadPaint'); W = m.tex('Wear', 'rough_plaster_broken_disp', m.uv(m.c(1.7))); m.out(m.lerp(.62, .10, m.sat(m.mul(m.sub((W, 'R'), .48), m.c(4.)))), 'BASE_COLOR'); m.out(m.c(.7), 'ROUGHNESS'); m.done()
    flat = Mat('M_Flat'); vc = flat.e('VertexColor'); n = flat.tex('Break', 'rough_plasterbrick_05_disp', flat.uv(flat.sp('Tile', .6))); flat.out(flat.mul(flat.mul(flat.vp('Tint', (.5, .5, .5)), flat.lerp(flat.sp('VarLo', .85), flat.sp('VarHi', 1.1), (vc, 'B'))), flat.lerp(flat.sp('MacroLo', .8), 1.15, (n, 'R'))), 'BASE_COLOR'); flat.out(flat.sp('Metal', 0), 'METALLIC'); flat.out(flat.sp('Rough', .6), 'ROUGHNESS'); flat.out(flat.sp('Spec', .4), 'SPECULAR'); fm = flat.done()
    for n, t, q in (('M_WindowGlass', (.022, .027, .032), dict(Rough=.06, Spec=.9, VarLo=.4, VarHi=2.4, MacroLo=1)), ('M_FrameWhite', (.55, .54, .5), dict(Rough=.5, VarLo=.35, VarHi=1.2)), ('M_ShutterPaint', (.52, .49, .42), dict(Rough=.6, VarLo=.45, VarHi=1.15)), ('M_DarkInside', (.02, .018, .016), dict(Rough=.9)), ('M_GreyMetal', (.17, .18, .18), dict(Rough=.45, Metal=.3)), ('M_SignalBlack', (.018, .018, .018), dict(Rough=.45)), ('M_GlobeRed', (.17, .022, .016), dict(Rough=.55)), ('M_TowerWhite', (.62, .57, .48), dict(Rough=.7)), ('M_Tyre', (.02, .02, .021), dict(Rough=.9)), ('M_Rim', (.5, .5, .51), dict(Rough=.35, Metal=.9)), ('M_WhiteBox', (.62, .61, .58), dict(Rough=.55, MacroLo=.5, Tile=.25))): inst(n, fm, q, dict(Tint=t))
    m = Mat('M_ShopFront', two=True); vc = m.e('VertexColor'); n = m.tex('Break', 'rough_plasterbrick_05_disp', m.uv(m.c(.7))); a = m.lerp(m.vp('A', (.62, .58, .50)), m.vp('B', (.30, .045, .035)), m.sat(m.mul(m.sub((vc, 'R'), .55), m.c(30)))); a = m.lerp(a, m.vp('C', (.03, .12, .20)), m.sat(m.mul(m.sub((vc, 'G'), .72), m.c(30)))); m.out(m.mul(a, m.lerp(.6, 1.15, (n, 'R'))), 'BASE_COLOR'); m.out(m.c(.6), 'ROUGHNESS'); m.done()
    m = Mat('M_Globe'); vc = m.e('VertexColor'); n = m.tex('Break', 'rusty_metal_02_diff', m.uv(m.c(1.2))); a = m.lerp(m.vp('Steel', (.135, .085, .052)), m.vp('Red', (.21, .035, .024)), (vc, 'G')); m.out(m.mul(m.mul(a, m.lerp(.55, 1.3, (vc, 'B'))), m.lerp(.7, 1.6, (n, 'R'))), 'BASE_COLOR'); m.out(m.c(.6), 'ROUGHNESS'); m.out(m.c(.2), 'METALLIC'); m.done()
    m = Mat('M_SignalLens', two=True); vc = m.e('VertexColor'); k3 = lambda *v: m.e('Constant3Vector', constant=ue.LinearColor(*v, 1)); h2 = m.mul((vc, 'G'), 2.); hue = m.lerp(m.lerp(k3(1, .02, .008), k3(1, .30, .01), m.sat(h2)), k3(.02, .85, .35), m.sat(m.sub(h2, m.c(1.)))); m.out(m.mul(hue, .10), 'BASE_COLOR'); m.out(m.mul(m.mul(hue, (vc, 'R')), m.sp('Glow', 14000)), 'EMISSIVE_COLOR'); m.out(m.c(.18), 'ROUGHNESS'); m.done()
    m = Mat('M_PalmLeaf', two=True, shading=ue.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE); vc = m.e('VertexColor'); c = m.lerp(m.vp('Green', (.038, .060, .022)), m.vp('Dry', (.15, .115, .055)), m.sat(m.mul(m.sub((vc, 'B'), .25), m.c(1.1)))); m.out(c, 'BASE_COLOR'); m.out(m.mul(c, .9), 'SUBSURFACE_COLOR'); m.out(m.c(.5), 'ROUGHNESS'); m.done()
    inst('M_PalmTrunk', sm, dict(TileU=1., TileV=.7, Desat=.4, NormalAmt=1.6), dict(Tint=(1.25, 1.15, 1.05)), tx('palm_bark')); inst('M_TowerStone', sm, dict(TileU=.5, TileV=.5, Desat=.3, VarLo=.8, VarHi=1.15), dict(Tint=(1.15, .86, .58)), tx('rough_plasterbrick_05')); inst('M_PebbleWall', sm, dict(TileU=1.4, TileV=1.4, Desat=.5, NormalAmt=1.4), dict(Tint=(.50, .455, .40)), tx('rough_plasterbrick_05')); inst('M_FanTrunk', sm, dict(TileU=1., TileV=5., Desat=.55, NormalAmt=1.5), dict(Tint=(1.5, 1.45, 1.4)), tx('palm_bark'))
    inst('M_AsphaltPatch', sm, dict(TileU=.4, TileV=.4, Desat=.8, MacroLo=.75, MacroHi=1.15), dict(Tint=(.21, .205, .20)), tx('asphalt_04'))
    # facades: painted render with rain streaks, soot under the ledges and big uneven patches; the vertex tone picks the shade of the house
    m = Mat('M_Facade'); t = m.e('TextureCoordinate'); vc = m.e('VertexColor'); D, N, R_ = m.tex('Color', 'white_plaster_02_diff', m.mul(t, m.c(.34))), m.tex('Normal', 'white_plaster_02_nor_dx', m.mul(t, m.c(.34))), m.tex('ARM', 'white_plaster_02_arm', m.mul(t, m.c(.34)))
    st = m.tex('Streak', 'rough_plaster_broken_disp', m.mul(t, m.e('Constant2Vector', r=.42, g=.035))); st2 = m.tex('Streak2', 'rough_plasterbrick_05_disp', m.mul(t, m.e('Constant2Vector', r=.21, g=.02))); mac = m.tex('Macro', 'rough_plasterbrick_05_disp', m.mul(t, m.c(.06)))
    base = m.lerp(m.vp('Old', (.40, .33, .245)), m.vp('White', (.86, .84, .79)), m.sat(m.mul((vc, 'B'), 1.1))); g = m.mul(m.sat(m.mul(m.sub((st, 'R'), m.sp('StreakAt', .50)), m.c(3.2))), m.sat(m.mul(m.sub((st2, 'R'), .35), m.c(3.)))); d = m.desat(D, m.c(.9)); d = m.mul(d, m.sp('Gain', 2.35))
    col = m.mul(m.mul(base, m.lerp(1., d, .75)), m.lerp(.80, 1.10, (mac, 'R'))); m.out(m.lerp(col, m.mul(col, m.vp('Dirt', (.46, .42, .36))), m.mul(g, m.sp('Streaks', .38))), 'BASE_COLOR'); m.out(m.nstr(N, m.c(.7)), 'NORMAL'); m.out(m.lerp((R_, 'G'), .9, .5), 'ROUGHNESS'); m.out(m.c(.3), 'SPECULAR'); m.done()
    # old medina wall and clock tower: ochre lime plaster, darker near the ground and under the coping
    m = Mat('M_Ochre'); t = m.e('TextureCoordinate'); vc = m.e('VertexColor'); D, N, R_ = m.tex('Color', 'yellow_plaster_diff', m.mul(t, m.c(.26))), m.tex('Normal', 'yellow_plaster_nor_dx', m.mul(t, m.c(.26))), m.tex('ARM', 'yellow_plaster_arm', m.mul(t, m.c(.26))); st = m.tex('Streak', 'rough_plaster_broken_disp', m.mul(t, m.e('Constant2Vector', r=.33, g=.03))); mac = m.tex('Macro', 'rough_plasterbrick_05_disp', m.mul(t, m.c(.055)))
    av = m.e('Constant3Vector', constant=ue.LinearColor(.30, .235, .165, 1)); d = m.lerp(m.desat(D, m.c(.45)), av, m.sp('Flat', .35)); col = m.mul(m.mul(d, m.vp('Tint', (1.62, 1.26, .98))), m.lerp(.72, 1.18, (mac, 'R'))); g = m.sat(m.add(m.mul(m.sat(m.mul(m.sub((st, 'R'), .50), m.c(3.))), .55), m.mul(m.sub((vc, 'B'), .5), m.sp('Low', .7)))); m.out(m.lerp(col, m.mul(col, m.vp('Dirt', (.55, .48, .40))), g), 'BASE_COLOR'); m.out(m.nstr(N, m.c(.9)), 'NORMAL'); m.out((R_, 'G'), 'ROUGHNESS'); m.out(m.c(.25), 'SPECULAR'); oc = m.done(); inst('M_Tower', oc, dict(Low=.1, Flat=.62), dict(Tint=(1.45, 1.24, 1.08))); inst('M_Rampart', oc)
    # zinc-grey masts, and the clear panel under the lamp heads
    m = Mat('M_Galvanised'); vc = m.e('VertexColor'); n = m.tex('Break', 'rough_plasterbrick_05_disp', m.uv(m.c(2.4))); n2 = m.tex('Break2', 'rough_plaster_broken_disp', m.uv(m.c(.5))); m.out(m.mul(m.vp('Tint', (.36, .37, .375)), m.mul(m.lerp(.78, 1.12, (n, 'R')), m.lerp(.8, 1.1, (n2, 'R')))), 'BASE_COLOR'); m.out(m.c(.55), 'METALLIC'); m.out(m.lerp(.38, .62, (n, 'R')), 'ROUGHNESS'); m.done()
    m = Mat('M_LampLens', two=True); m.out(m.e('Constant3Vector', constant=ue.LinearColor(.42, .43, .42, 1)), 'BASE_COLOR'); m.out(m.c(.12), 'ROUGHNESS'); m.out(m.c(.6), 'SPECULAR'); m.done()
    # clothes: a scanned weave, dyed; loose fibres catch the light at the edges
    m = Mat('M_Cloth', two=True); uv = m.mul(m.e('TextureCoordinate'), m.sp('Tile', 5.)); D, N, R_ = m.tex('Color', 'caban_diff', uv), m.tex('Normal', 'caban_nor_dx', uv), m.tex('ARM', 'caban_arm', uv); mac = m.tex('Macro', 'rough_plasterbrick_05_disp', m.mul(m.e('TextureCoordinate'), m.c(1.6))); col = m.mul(m.mul(m.vp('Tint', (.3, .3, .3)), m.mul(m.desat(D, m.c(1.)), m.sp('Gain', 2.5))), m.lerp(m.sp('Fade', .8), 1.12, (mac, 'R'))); fr = m.e('Fresnel', exponent=3.5, base_reflect_fraction=0.0); col = m.mul(col, m.add(1.0, m.mul(fr, m.sp('Fuzz', .5)))); m.out(col, 'BASE_COLOR'); m.out(m.nstr(N, m.sp('NormalAmt', 1.)), 'NORMAL'); m.out(m.lerp((R_, 'G'), .92, .4), 'ROUGHNESS'); m.out(m.c(.22), 'SPECULAR'); m.done()
    m = Mat('M_Cirrus', blend=ue.BlendMode.BLEND_TRANSLUCENT); m.m.set_editor_property('shading_model', ue.MaterialShadingModel.MSM_UNLIT); m.m.set_editor_property('two_sided', True); m.m.set_editor_property('use_translucency_vertex_fog', False)
    t = m.e('Add'); wp = m.e('WorldPosition'); wx = m.e('ComponentMask', r=True, g=True); m.link(wp, wx, ''); m.link(m.mul(wx, 1 / 14000000.), t, 'A'); m.link(m.c(.5), t, 'B'); c = m.tex('Color', 'cirrus', m.mul(t, m.sp('Tile', 5.0))); d = m.e('Distance'); m.link(t, d, 'A'); m.link(m.e('Constant2Vector', r=.5, g=.5), d, 'B'); m.out(m.vp('Light', (42000, 41000, 39500)), 'EMISSIVE_COLOR'); m.out(m.sat(m.mul(m.mul((c, 'R'), m.sp('Amount', .27)), m.sat(m.mul(m.sub(.5, d), m.c(5.))))), 'OPACITY'); m.done()
if 'shared' in STEPS:      # cars, people, fan palm and street props from kit/shared
    KS = ROOT + '/kit/shared'; I = json.load(open(KS + '/info.json')); o = ue.FbxImportUI(); [o.set_editor_property(a, b) for a, b in dict(import_mesh=True, import_as_skeletal=False, import_materials=False, import_textures=False, mesh_type_to_import=ue.FBXImportType.FBXIT_STATIC_MESH).items()]; d = o.static_mesh_import_data; d.set_editor_property('combine_meshes', True); d.set_editor_property('generate_lightmap_u_vs', False); d.set_editor_property('auto_generate_collision', False)
    CAR = [f'{k}{s}' for k in ('hatch', 'sedan', 'van') for s in ('', '_m')]; px_ = [(KS + '/' + f, f[:-4]) for ms in I.values() for t in ms for k, f in t.items() if k in ('diff', 'nor', 'mr')]; AT.import_asset_tasks([imp(f, '/Game/Shared/Tex', 'T_' + n) for f, n in px_] + [imp(f'{ROOT}/source/traffic/{n}.jpg', '/Game/Shared/Tex', 'T_car_' + n) for n in CAR]); TS_ = lambda n: ue.load_asset('/Game/Shared/Tex/T_' + n)
    for n in [n for _, n in px_] + ['car_' + n for n in CAR]:
        t = TS_(n)
        if n.endswith('_nor'): t.set_editor_property('compression_settings', ue.TextureCompressionSettings.TC_NORMALMAP); t.set_editor_property('srgb', False); t.set_editor_property('flip_green_channel', True)
        elif n.endswith(('_mr', '_m')): t.set_editor_property('compression_settings', ue.TextureCompressionSettings.TC_MASKS); t.set_editor_property('srgb', False)
        EAL.save_loaded_asset(t)
    def samp(m, name, tex, ty): n = m.e('TextureSampleParameter2D', parameter_name=name, texture=tex, sampler_type=getattr(ue.MaterialSamplerType, 'SAMPLERTYPE_' + ty)); m.link(m.e('TextureCoordinate'), n, 'UVs'); return n
    m = Mat('M_Prop', two=True); a = samp(m, 'Diff', TS_('X_FanPalm_0_diff'), 'COLOR'); b = samp(m, 'Nor', TS_('X_FanPalm_0_nor'), 'NORMAL'); c = samp(m, 'MR', TS_('X_FanPalm_0_mr'), 'MASKS'); m.out(m.mul(m.desat(a, m.sp('Desat', .15)), m.vp('Tint', (1, 1, 1))), 'BASE_COLOR'); m.out(b, 'NORMAL'); m.out(m.lerp((c, 'G'), m.sp('Rough', .85), m.sp('RoughFlat', 0)), 'ROUGHNESS'); m.out(m.mul((c, 'B'), m.sp('Metal', 1)), 'METALLIC'); pr = m.done()
    m = Mat('M_Car'); a = samp(m, 'Diff', TS_('car_hatch'), 'COLOR'); c = samp(m, 'Mask', TS_('car_hatch_m'), 'MASKS'); m.out(m.mul(a, m.lerp(m.e('Constant3Vector', constant=ue.LinearColor(1, 1, 1, 1)), m.vp('Paint', (.5, .02, .015)), (c, 'R'))), 'BASE_COLOR'); m.out((c, 'G'), 'ROUGHNESS'); m.out((c, 'B'), 'METALLIC'); cm = m.done()
    def inst2(name, parent, texs, sc={}, ve={}):
        inst(name, parent, sc, ve); i = ue.load_asset('/Game/Materials/' + name); [MEL.set_material_instance_texture_parameter_value(i, k, t) for k, t in texs.items() if t]; MEL.update_material_instance(i); EAL.save_loaded_asset(i); return i
    for k, sh, cols in (('taxi', 'hatch', [(.46, .012, .010), (.40, .014, .012)]), ('hatch', 'hatch', [(.42, .42, .42), (.10, .018, .02), (.30, .27, .21), (.03, .05, .10)]), ('sedan', 'sedan', [(.13, .02, .022), (.55, .55, .54), (.05, .05, .055), (.22, .23, .24)]), ('van', 'van', [(.68, .68, .66), (.60, .60, .60)]), ('truck', 'van', [(.68, .68, .66)])):
        for j, q in enumerate(cols): inst2(f'M_Car_{k}_{j}', cm, dict(Diff=TS_('car_' + sh), Mask=TS_('car_' + sh + '_m')), {}, dict(Paint=q))
    AT.import_asset_tasks([imp(f'{KS}/{n}.fbx', '/Game/Shared', n, o) for n in I]); SES = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
    for n, ms in I.items():
        s = ue.load_asset('/Game/Shared/' + n); 
        for k, t in enumerate(ms):
            if t.get('diff'): mt = inst2(f'M_{n}_{k}', pr, dict(Diff=TS_(t['diff'][:-4]), Nor=TS_(t['nor'][:-4]) if 'nor' in t else None, MR=TS_(t['mr'][:-4]) if 'mr' in t else None), {} if 'mr' in t else dict(RoughFlat=1, Metal=0), dict(Tint=(.30, .33, .24)) if 'Palm' in n or 'ficus' in n else {})
            else: mt = ue.load_asset('/Game/Materials/' + dict(body='M_Car_' + n[2:] + '_0', tyre='M_Tyre', rim='M_Rim', box='M_WhiteBox')[t['name'].split('.')[0]])
            idx = next((i for i, sm_ in enumerate(s.static_materials) if str(sm_.material_slot_name).split('.')[0] == t['name'].replace('.', '_').split('.')[0]), k); s.set_material(idx, mt)
        log('SHARED', n, [str(x.material_slot_name) for x in s.static_materials]); ns = s.get_editor_property('nanite_settings'); ns.set_editor_property('enabled', True); SES.set_nanite_settings(s, ns, True); SES.remove_collisions(s); SES.add_simple_collisions(s, ue.ScriptCollisionShapeType.BOX); EAL.save_loaded_asset(s)
def fbx_(col=False):
    o = ue.FbxImportUI(); [o.set_editor_property(a, b) for a, b in dict(import_mesh=True, import_as_skeletal=False, import_materials=False, import_textures=False, mesh_type_to_import=ue.FBXImportType.FBXIT_STATIC_MESH).items()]; d = o.static_mesh_import_data; [d.set_editor_property(a, b) for a, b in dict(combine_meshes=True, generate_lightmap_u_vs=False, auto_generate_collision=False, normal_import_method=ue.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items()]; return o
def slots(s, pick):      # materials by the slot names given in Blender
    for i, x in enumerate(s.static_materials): m_ = ue.load_asset('/Game/Materials/' + pick(str(x.material_slot_name).split('.')[0])); s.set_material(i, m_) if m_ else log('NO MATERIAL', s.get_name(), x.material_slot_name)
if 'cars' in STEPS:      # the five vehicles from blender/cars.py
    KC = ROOT + '/kit/cars'; I = json.load(open(KC + '/info.json')); px_ = [f for v in I.values() for f in v['tex'].values()] + ['decals.png']; AT.import_asset_tasks([imp(f'{KC}/{f}', '/Game/Shared/Tex', 'T_' + f[:-4]) for f in px_]); TS_ = lambda n: ue.load_asset('/Game/Shared/Tex/T_' + n)
    for f in px_:
        t = TS_(f[:-4])
        if f.endswith('_nor.png'): t.set_editor_property('compression_settings', ue.TextureCompressionSettings.TC_NORMALMAP); t.set_editor_property('srgb', False); t.set_editor_property('flip_green_channel', True)
        elif f.endswith('_mr.png'): t.set_editor_property('compression_settings', ue.TextureCompressionSettings.TC_MASKS); t.set_editor_property('srgb', False)
        EAL.save_loaded_asset(t)
    m = Mat('M_CarBody', two=True); uv = m.e('TextureCoordinate'); q = {k: m.e('TextureSampleParameter2D', parameter_name=k, texture=TS_('X_taxi_a_' + f), sampler_type=getattr(ue.MaterialSamplerType, 'SAMPLERTYPE_' + ty)) for k, f, ty in (('Diff', 'diff', 'COLOR'), ('Nor', 'nor', 'NORMAL'), ('MR', 'mr', 'MASKS'))}; [m.link(uv, n, 'UVs') for n in q.values()]
    pnt = m.lerp(1., m.sat(m.mul(m.sub((q['Diff'], 'R'), m.mul((q['Diff'], 'G'), 1.6)), m.c(9.))), m.sp('OnlyRed', 0)); gls = m.mul(m.mul(m.sat(m.mul(m.sub(.55, (q['Diff'], 'G')), m.c(8.))), m.sat(m.mul(m.sub(m.mul((q['Diff'], 'G'), 1.35), (q['Diff'], 'R')), m.c(20.)))), m.sp('DarkGlass', 0)); m.out(m.mul(m.lerp(q['Diff'], m.mul(q['Diff'], m.vp('Tint', (1, 1, 1))), pnt), m.lerp(1., .22, gls)), 'BASE_COLOR'); m.out(q['Nor'], 'NORMAL'); m.out(m.sat(m.add(m.mul((q['MR'], 'G'), m.sp('RoughK', 1.)), m.sp('RoughAdd', 0.))), 'ROUGHNESS'); m.out(m.mul((q['MR'], 'B'), m.sp('Metal', .6)), 'METALLIC'); cb = m.done()
    m = Mat('M_CarDecal', two=True); n = m.e('TextureSampleParameter2D', parameter_name='Diff', texture=TS_('decals'), sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_COLOR); m.link(m.e('TextureCoordinate'), n, 'UVs'); m.out(n, 'BASE_COLOR'); m.out(m.c(.42), 'ROUGHNESS'); m.done()
    inst('M_CarGlass', ue.load_asset('/Game/Materials/M_Flat'), dict(Rough=.05, Spec=.9, VarLo=1, VarHi=1, MacroLo=1), dict(Tint=(.012, .015, .016)))
    TINT = dict(taxi_a=[(.72, .34, .34), (.60, .30, .30)], taxi_b=[(.74, .36, .36)], sedan=[(1, 1, 1), (.52, .40, .37), (.28, .29, .31), (1.25, 1.22, 1.15), (.30, .36, .46)], van=[(1, .99, .96), (.78, .77, .72)], truck=[(1, 1, .98)])
    for n, v in I.items():
        k = n[2:]
        for j, t in enumerate(TINT[k]): inst(f'M_Body_{k}_{j}', cb, dict(OnlyRed=1 if 'taxi' in k else 0, DarkGlass=1 if k == 'taxi_a' else 0), dict(Tint=t)); i = ue.load_asset(f'/Game/Materials/M_Body_{k}_{j}'); [MEL.set_material_instance_texture_parameter_value(i, a, TS_(v['tex'][b][:-4])) for a, b in (('Diff', 'diff'), ('Nor', 'nor'), ('MR', 'mr'))]; MEL.update_material_instance(i); EAL.save_loaded_asset(i)
    AT.import_asset_tasks([imp(f'{KC}/{n}.fbx', '/Game/Shared', n, fbx_()) for n in I]); SES = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
    for n in I: s = ue.load_asset('/Game/Shared/' + n); slots(s, lambda x: f'M_Body_{n[2:]}_0' if x.startswith('body') else x); ns = s.get_editor_property('nanite_settings'); ns.set_editor_property('enabled', True); SES.set_nanite_settings(s, ns, True); SES.remove_collisions(s); SES.add_simple_collisions(s, ue.ScriptCollisionShapeType.BOX); EAL.save_loaded_asset(s); log('CAR', n, [str(x.material_slot_name) for x in s.static_materials], s.get_bounding_box().max)
MEN = json.load(open(HERE + '/men.json'))
if PLACE in ('lkora_mall', 'cinegrama', 'marche_central', 'bab_marrakech', 'boulevard_mohammed_v', 'rue_guedj'): exec(open(HERE + '/ue_mall.py').read())
else: CLEAR = set()
if PLACE == 'cinegrama': exec(open(HERE + '/ue_cinema.py').read())
if PLACE == 'marche_central': exec(open(HERE + '/ue_market.py').read())
if PLACE == 'bab_marrakech': exec(open(HERE + '/ue_gate.py').read())
if PLACE in ('boulevard_mohammed_v', 'rue_guedj'): exec(open(HERE + '/ue_avenue.py').read())
if PLACE == 'rue_guedj': exec(open(HERE + '/ue_home.py').read())
if 'mall' in STEPS: mall_materials()
if 'mall' in STEPS or 'mallout' in STEPS: mall_outside_materials()
if 'wear' in STEPS:      # everyday clothes from blender/streetwear.py
    cl = ue.load_asset('/Game/Materials/M_Cloth'); SES = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem); GAIN = {}
    from collections import defaultdict; TILE = dict(denim=4., caban=7., jogging_melange=5., stretch_poplin=9., crepe_georgette=8., cotton_jersey=9.)
    G_ = dict(denim=3.2, caban=3.1, jogging_melange=1.75, stretch_poplin=1.65, crepe_georgette=1.5, cotton_jersey=2.0)
    inst('M_ShoeSole', cl, dict(Tile=3, NormalAmt=.3, Fuzz=0, Gain=3.1), dict(Tint=(.55, .53, .49)), dict(Color='caban_diff', Normal='caban_nor_dx', ARM='caban_arm')); inst('M_Button', ue.load_asset('/Game/Materials/M_Flat'), dict(Rough=.3), dict(Tint=(.45, .42, .36))); inst('M_ZipDark', ue.load_asset('/Game/Materials/M_Flat'), dict(Rough=.6, Spec=.2), dict(Tint=(.05, .05, .052)))
    for w, c in MEN.items():
        if 'cloth' not in c: continue
        for part, (fab, tint) in c['cloth'].items(): inst(f'M_W{w}_{part}', cl, dict(Tile=TILE[fab], Gain=G_[fab], Fade=.55 if fab == 'denim' else .82, NormalAmt=1.2 if fab in ('caban', 'jogging_melange') else .8, Fuzz=.7 if fab in ('caban', 'jogging_melange') else .25), dict(Tint=tint), dict(Color=fab + '_diff', Normal=('stretch_poplin' if fab == 'denim' else fab) + '_nor_dx', ARM=('caban' if fab == 'denim' else fab) + '_arm'))
        fs = [f'SM_{p}_{w}' for p in ('Top', 'Legs', 'Shoes', 'Scarf') if os.path.exists(f'{ROOT}/people/SM_{p}_{w}.fbx')]; AT.import_asset_tasks([imp(f'{ROOT}/people/{f}.fbx', '/Game/People/Clothes', f, fbx_()) for f in fs])
        for f in fs: s = ue.load_asset('/Game/People/Clothes/' + f); slots(s, lambda x: dict(sole='M_ShoeSole', button='M_ZipDark' if c.get('wear') == 'jacket' else 'M_Button').get(x, f'M_W{w}_{x}')); ns = s.get_editor_property('nanite_settings'); ns.set_editor_property('enabled', True); SES.set_nanite_settings(s, ns, True); EAL.save_loaded_asset(s); log('WEAR', f, s.get_bounding_box().min.z)
        for p in EAL.list_assets(f'/Game/People/Built/MH_Man{w}/Grooms'):      # grey hair as in men.json, without glitter from afar
            i = ue.load_asset(p); k = i.get_name() if isinstance(i, ue.MaterialInstanceConstant) else ''; have = [str(n) for n in MEL.get_scalar_parameter_names(i)] if k else []
            if 'WhiteAmount' in have and any(c['white']): log('HAIR', w, k, [(n, round(MEL.get_material_instance_scalar_parameter_value(i, n), 2)) for n in have if 'ough' in n or 'White' in n or 'pec' in n or 'elanin' in n]); MEL.set_material_instance_scalar_parameter_value(i, 'WhiteAmount', c['white'][1] if 'Beard' in k or 'Mustache' in k else c['white'][0] if 'Hair' in k else c['white'][2] if 'Eyebrows' in k else 0); MEL.update_material_instance(i); EAL.save_loaded_asset(i, False)
        for p in (f'/Game/People/Built/MH_Man{w}/Face/Materials/MI_Face_Skin_Baked_LOD0_VT', f'/Game/People/Built/MH_Man{w}/Body/Materials/MI_Body_Baked_VT'):
            i = ue.load_asset(p)
            if i: MEL.set_material_instance_vector_parameter_value(i, 'Basecolor Global Multiply Post-Bake', ue.LinearColor(.90, .97, .98, 1)); MEL.update_material_instance(i); EAL.save_loaded_asset(i, False)
            else: log('NO SKIN', p)
if 'trim' in STEPS:      # cuts away the skin that lies under tops and trousers, so it can never show through; hands, neck, ankles and feet stay
    AU, QU, ED, LI = ue.GeometryScript_AssetUtils, ue.GeometryScript_MeshQueries, ue.GeometryScript_MeshEdits, ue.GeometryScript_List; V = ue.Vector
    for w, c in MEN.items():
        if 'cloth' not in c: continue
        sk = ue.load_asset(f'/Game/People/Built/MH_Man{w}/Body/SKM_MH_Man{w}_BodyMesh'); W = json.load(open(f'{ROOT}/people/walk{w}.json')); J = {n: V(*W['ref'][i][:3]) for i, n in enumerate(W['names'])}; top = J['neck_01'].z - 5.5; low = 26.0
        def hidden(p):
            if not low < p.z < top: return False
            s_ = 'l' if (p.x > 0) == (J['hand_l'].x > 0) else 'r'; a, b = J['lowerarm_' + s_], J['hand_' + s_]; d = b.subtract(a); t = p.subtract(a).dot(d) / d.dot(d); return not (t > .74 and p.subtract(b).length() < 32)
        for lod in range(4):
            l_ = ue.GeometryScriptMeshReadLOD(); l_.set_editor_property('lod_type', ue.GeometryScriptLODType.SOURCE_MODEL); l_.set_editor_property('lod_index', lod); r = AU.copy_mesh_from_skeletal_mesh(sk, ue.DynamicMesh(), ue.GeometryScriptCopyMeshFromAssetOptions(), l_); dm, ok = (r[0], r[1]) if isinstance(r, tuple) else (r, None)
            if 'SUCCESS' not in str(ok).upper(): log('TRIM', w, 'lod', lod, ok); break
            n = QU.get_num_triangle_i_ds(dm); kill = []
            for t in range(n):
                q = QU.get_triangle_positions(dm, t); q = [x for x in q if isinstance(x, ue.Vector)]
                if len(q) == 3 and all(hidden(x) for x in q): kill.append(t)
            r = ED.delete_triangles_from_mesh(dm, LI.convert_array_to_index_list(kill, ue.GeometryScriptIndexType.TRIANGLE)); wl = ue.GeometryScriptMeshWriteLOD(); wl.set_editor_property('lod_index', lod); r = AU.copy_mesh_to_skeletal_mesh(dm, sk, ue.GeometryScriptCopyMeshToAssetOptions(), wl); log('TRIM', w, 'lod', lod, 'triangles', n, 'removed', len(kill), r[1:] if isinstance(r, tuple) else r)
        EAL.save_loaded_asset(sk, False)
if 'mesh' in STEPS:
    o = ue.FbxImportUI(); o.set_editor_property('import_mesh', True); o.set_editor_property('import_as_skeletal', False); o.set_editor_property('import_materials', False); o.set_editor_property('import_textures', False); o.set_editor_property('mesh_type_to_import', ue.FBXImportType.FBXIT_STATIC_MESH)
    d = o.static_mesh_import_data; d.set_editor_property('combine_meshes', True); d.set_editor_property('vertex_color_import_option', ue.VertexColorImportOption.REPLACE); d.set_editor_property('generate_lightmap_u_vs', False); d.set_editor_property('auto_generate_collision', False); d.set_editor_property('normal_import_method', ue.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    SG, DONE = L.get('sig', {}), KP + '/imported.json'; HAVE = json.load(open(DONE)) if os.path.exists(DONE) else {}; SES = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
    NEW = [n for n in L['meshes'] if not (n in SG and HAVE.get(n) == SG[n] and EAL.does_asset_exist(f'{DST}/{n}'))]; log('TO IMPORT', len(NEW), 'of', len(L['meshes']))
    if SG: [EAL.delete_asset(a.split('.')[0]) for a in EAL.list_assets(DST) if a.split('/')[-1].split('.')[0] not in L['meshes']]
    for i in range(0, len(NEW), 40):      # in batches, each saved at once, so a stop in the middle loses little
        AT.import_asset_tasks([imp(f'{KP}/{n}.fbx', DST, n, o) for n in NEW[i:i + 40]])
        for n in NEW[i:i + 40]:
            mat = L['meshes'][n]; s = ue.load_asset(f'{DST}/{n}')
            if not s: log('MISSING MESH', n); continue
            slots(s, lambda x: x) if mat == '*' else s.set_material(0, ue.load_asset('/Game/Materials/' + mat)); see = mat in CLEAR or (mat == '*' and any(str(x.material_slot_name) in CLEAR for x in s.static_materials)); ns = s.get_editor_property('nanite_settings'); see = see or n.startswith(('ShopSigns', 'P_School', 'ExtTotemSign')); ns.set_editor_property('enabled', not see); (mat in ('M_PalmLeaf', 'M_CineFan', 'M_ProduceLeaf', 'M_FencePaint', 'M_Cable') or n.startswith(('Hanging', 'AquaReef', 'ExtShrubs'))) and ns.set_editor_property('shape_preservation', ue.NaniteShapePreservation.PRESERVE_AREA); SES.set_nanite_settings(s, ns, True); s.get_editor_property('body_setup').set_editor_property('collision_trace_flag', ue.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE); EAL.save_loaded_asset(s); HAVE[n] = SG.get(n)
        if SG: json.dump(HAVE, open(DONE, 'w'))
        log('IMPORTED', min(i + 40, len(NEW)), 'of', len(NEW)); ue.SystemLibrary.collect_garbage()
if 'level' in STEPS:
    LES = ue.get_editor_subsystem(ue.LevelEditorSubsystem); EAS = ue.get_editor_subsystem(ue.EditorActorSubsystem); MAP = '/Game/Maps/L_' + PLACE
    LES.load_level(MAP) if EAL.does_asset_exist(MAP) else LES.new_level(MAP)
    EAS.destroy_actors([a for a in EAS.get_all_level_actors() if a.actor_has_tag(TAG)]); U = lambda x, y, z: ue.Vector(x * 100, -y * 100, z * 100); G = lambda p: (p[0] - P['center'][0], P['center'][1] - p[1], p[2])
    def spawn(c, loc, rot=None, label=None, folder='Light'):
        a = (EAS.spawn_actor_from_class if isinstance(c, type) else EAS.spawn_actor_from_object)(c, loc, rot or ue.Rotator(0, 0, 0)); a.set_editor_property('tags', [TAG]); a.set_folder_path(folder); a.set_actor_label(label or 'x'); return a
    for i, (n, x, y, z, rz, sc) in enumerate(L.get('props', [])):
        for part in [n] + [n + e for e in ('_Lens', '_Pole') if n + e in L['meshes']]:
            a = spawn(ue.load_asset(('/Game/Shared/' if n.startswith('X_') else '/Game/Places/nations_unies/' if n in ('P_Lamp',) and n not in L['meshes'] else DST + '/') + part), U(x, y, z), ue.Rotator(roll=0, pitch=0, yaw=-rz), f'{part}_{i}', 'Street'); a.set_actor_scale3d(ue.Vector(*sc) if isinstance(sc, list) else ue.Vector(sc, sc, sc)); k = [j for j in range(6) if EAL.does_asset_exist(f'/Game/Materials/M_Body_{n[2:]}_{j}')]
            if k: a.static_mesh_component.set_material(next(j for j, x in enumerate(a.static_mesh_component.static_mesh.static_materials) if str(x.material_slot_name).startswith('body')), ue.load_asset(f'/Game/Materials/M_Body_{n[2:]}_{k[i % len(k)]}'))
    VIEWS = [L['shots'][k] for k in os.environ['PLACE_VIEW'].split(',')] if os.environ.get('PLACE_VIEW') else list(L.get('shots', {}).values()); SHOTS = json.loads(os.environ.get('PLACE_SHOTS', '[]')); EVS = [] if SHOTS else [v.get('ev') for v in VIEWS]; WTS = [] if SHOTS else [v.get('temp') for v in VIEWS]; SHOTS = SHOTS or [[v['eye'], v['look'], v['focal'], v.get('vshift', 0)] for v in VIEWS]; E0 = G(P['eye']) if 'eye' in P else SHOTS[0][0]; WALK = []; EYES = [s_[0] for s_ in SHOTS] or [E0]      # shots: [[eye], [look], focal] in scene metres
    for j, (w, x, y, z, rz) in enumerate(L.get('people', [])):      # MetaHumans frozen at a moment of their walk, each in the clothes draped for that moment
        w = str(w); c = MEN[w]; rot = ue.Rotator(roll=0, pitch=0, yaw=-rz)
        if 'cloth' in c: ms = [(f'SM_{p}_{w}', None) for p in ('Top', 'Legs', 'Shoes', 'Scarf') if EAL.does_asset_exist(f'/Game/People/Clothes/SM_{p}_{w}')]; z -= ue.load_asset(f'/Game/People/Clothes/SM_Shoes_{w}').get_bounding_box().min.z / 100 if w != '9' else -.022
        else: ms = [('SM_Djellaba_' + w, (c['wool'], 'M_Braid')), ('SM_Babouches_' + w, ('M_Babouche', 'M_Sole'))] + ([('SM_Taqiyah_' + w, ('M_Knit',))] if c['cap'] else [])
        a = spawn(ue.load_asset(f'/Game/People/Built/MH_Man{w}/BP_MH_Man{w}'), U(x, y, z), rot, f'Person_{j}_{w}', 'People'); WALK.append((a, c['step'])); near = any(math.hypot(x - e_[0], y - e_[1]) < (8 if SHOTS else 42) for e_ in EYES)
        for l in a.get_components_by_class(ue.LODSyncComponent): l.set_editor_property('forced_lod', (0 if SHOTS else 1) if near else 2)
        for f, mt in ms:
            q = spawn(ue.load_asset('/Game/People/Clothes/' + f), U(x, y, z), rot, f'{f}_{j}', 'People'); [q.static_mesh_component.set_material(i_, ue.load_asset('/Game/Materials/' + t)) for i_, t in enumerate(mt or ())]
    for n in [n for n in L['meshes'] if not n.startswith('P_')]: a = spawn(ue.load_asset(f'{DST}/{n}'), U(0, 0, 0), None, n, 'City'); a.static_mesh_component.set_editor_property('cast_shadow', bool(a.static_mesh_component.static_mesh.get_editor_property('nanite_settings').enabled))
    if L.get('lights'): mall_lamps(spawn, U)
    az, el = [math.radians(v) for v in P['sun']]; dv = ue.Vector(-math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), -math.sin(el))
    c = spawn(ue.DirectionalLight, ue.Vector(0, 0, 9000), ue.MathLibrary.conv_vector_to_rotator(dv), 'Sun').light_component; c.set_mobility(ue.ComponentMobility.MOVABLE); c.set_intensity(P.get('lux', 60000)); c.set_editor_property('light_source_angle', .55); c.set_editor_property('atmosphere_sun_light', True); c.set_editor_property('volumetric_scattering_intensity', 1.5); c.set_editor_property('dynamic_shadow_distance_movable_light', 40000)
    sa = spawn(ue.SkyAtmosphere, ue.Vector(0, 0, 0), None, 'Sky').sky_atmosphere_component; sa.set_editor_property('sky_luminance_factor', ue.LinearColor(*P.get('skylum', [1, 1, 1]), 1)); sa.set_editor_property('mie_scattering_scale', P.get('mie', .003996))
    if P.get('cirrus'): c = spawn(ue.load_asset('/Engine/BasicShapes/Plane'), ue.Vector(0, 0, 700000), None, 'Cirrus'); c.set_actor_scale3d(ue.Vector(140000, 140000, 1)); c.static_mesh_component.set_material(0, ue.load_asset('/Game/Materials/M_Cirrus')); c.static_mesh_component.set_editor_property('cast_shadow', False)
    else: spawn(ue.VolumetricCloud, ue.Vector(0, 0, 0), None, 'Clouds')
    k = spawn(ue.SkyLight, ue.Vector(0, 0, 3000), None, 'SkyLight').light_component; k.set_mobility(ue.ComponentMobility.MOVABLE); k.set_editor_property('real_time_capture', True); k.set_editor_property('intensity', P.get('sky', 1.6))
    fg = spawn(ue.ExponentialHeightFog, ue.Vector(0, 0, 0), None, 'Haze').component
    for a, v in dict(fog_density=P.get('fog', .03), fog_height_falloff=P.get('falloff', .08), enable_volumetric_fog=True, volumetric_fog_scattering_distribution=.55, volumetric_fog_extinction_scale=1.0, volumetric_fog_distance=20000, volumetric_fog_albedo=ue.Color(r=255, g=236, b=208, a=255), fog_max_opacity=.92).items(): fg.set_editor_property(a, v)
    if 'inscatter' in P: fg.set_editor_property('fog_inscattering_luminance', ue.LinearColor(*P['inscatter'], 1))
    pp = spawn(ue.PostProcessVolume, ue.Vector(0, 0, 0), None, 'Grade'); pp.set_editor_property('unbound', True); s = pp.get_editor_property('settings'); EV = float(os.environ.get('PLACE_EV', P.get('ev', 12.0)))
    for a, v in dict(auto_exposure_method=ue.AutoExposureMethod.AEM_HISTOGRAM, auto_exposure_min_brightness=EV if 'PLACE_EV' in os.environ else P.get('evmin', EV), auto_exposure_max_brightness=EV, auto_exposure_bias=0.0, bloom_intensity=.5, vignette_intensity=.35, film_slope=.86, film_toe=.54, white_temp=P.get('temp', 6300.0), color_saturation=ue.Vector4(.92, .92, .92, 1), lumen_scene_lighting_quality=P.get('lumenq', 2.0), lumen_final_gather_quality=P.get('lumenq', 2.0), lumen_max_trace_distance=40000.0, film_grain_intensity=.1, motion_blur_amount=0.0, color_contrast=ue.Vector4(*[P.get('contrast', 1.0)] * 3, 1), sharpen=.3).items():
        try: s.set_editor_property(a, v); s.set_editor_property('override_' + a, True)
        except Exception as ex: log('PP', a, ex)
    pp.set_editor_property('settings', s)
    E, T_ = (G(json.loads(os.environ.get('PLACE_EYE', json.dumps(P['eye'])))), G(json.loads(os.environ.get('PLACE_LOOK', json.dumps(P['look']))))) if 'eye' in P else [(L['shots'].get('hall') or next(iter(L['shots'].values())))[k_] for k_ in ('eye', 'look')]; CAMS = []
    for i_, (e_, t_, f_, v_) in enumerate([(*x, 0)[:4] for x in SHOTS] or [(E, T_, P.get('focal'), P.get('vshift', 0.0) * float(os.environ.get('VS', 1)))]):
        cam = spawn(ue.CineCameraActor, U(*e_), ue.MathLibrary.find_look_at_rotation(U(*e_), U(*t_)), f'Camera{i_}', 'Camera'); CAMS.append(cam); cc = cam.get_cine_camera_component(); fb = cc.get_editor_property('filmback'); fb.set_editor_property('sensor_width', 36.0); fb.set_editor_property('sensor_height', 36.0 * 1536 / 2752); fb.set_editor_property('sensor_vertical_offset', v_); cc.set_editor_property('filmback', fb); ls_ = cc.get_editor_property('lens_settings'); ls_.set_editor_property('max_focal_length', 400.0); cc.set_editor_property('lens_settings', ls_); cc.set_editor_property('current_focal_length', float(f_)); cc.set_editor_property('current_aperture', 11.0); fs = cc.get_editor_property('focus_settings'); fs.set_editor_property('focus_method', ue.CameraFocusMethod.DISABLE); cc.set_editor_property('focus_settings', fs)
        if i_ < len(EVS) and EVS[i_]: ps = cc.get_editor_property('post_process_settings'); [(ps.set_editor_property(a_, b_), ps.set_editor_property('override_' + a_, True)) for a_, b_ in (('auto_exposure_min_brightness', EVS[i_]), ('auto_exposure_max_brightness', EVS[i_]))]; cc.set_editor_property('post_process_settings', ps)
        if i_ < len(WTS) and WTS[i_]: ps = cc.get_editor_property('post_process_settings'); ps.set_editor_property('white_temp', float(WTS[i_])); ps.set_editor_property('override_white_temp', True); cc.set_editor_property('post_process_settings', ps)
    spawn(ue.PlayerStart, U(E[0], E[1], 1.2), ue.MathLibrary.find_look_at_rotation(U(E[0], E[1], 0), U(T_[0], T_[1], 0)), 'Start', 'Camera')
    for a in (f'/Game/Cine/LS_{PLACE}', f'/Game/Cine/MRQ_{PLACE}'):
        if EAL.does_asset_exist(a): EAL.delete_asset(a)
    ls = AT.create_asset('LS_' + PLACE, '/Game/Cine', ue.LevelSequence, ue.LevelSequenceFactoryNew()); ls.set_display_rate(ue.FrameRate(24, 1)); ls.set_playback_start(0); ls.set_playback_end(len(CAMS)); ct = ls.add_track(ue.MovieSceneCameraCutTrack)
    for i_, cam in enumerate(CAMS): bd = ls.add_possessable(cam); cut = ct.add_section(); cut.set_range(i_, i_ + 1); cut.set_camera_binding_id(ls.get_binding_id(bd) if hasattr(ls, 'get_binding_id') else ue.MovieSceneSequenceExtensions.get_binding_id(ls, bd))
    q = AT.create_asset('MRQ_' + PLACE, '/Game/Cine', ue.MoviePipelinePrimaryConfig, ue.MoviePipelinePrimaryConfigFactory()); f = lambda c: q.find_or_add_setting_by_class(c); f(ue.MoviePipelineDeferredPassBase); f(ue.MoviePipelineImageSequenceOutput_PNG); os_ = f(ue.MoviePipelineOutputSetting); W_ = int(os.environ.get('PLACE_W', 2752))
    os_.output_directory = ue.DirectoryPath(ROOT + '/renders/ue'); os_.file_name_format = os.environ.get('PLACE_OUT', PLACE) + ('.{camera_name}' if len(CAMS) > 1 else ''); os_.zero_pad_frame_numbers = 1; os_.output_resolution = ue.IntPoint(W_, W_ * 1536 // 2752); os_.override_existing_output = True
    aa = f(ue.MoviePipelineAntiAliasingSetting); aa.spatial_sample_count = 8; aa.temporal_sample_count = 1; aa.override_anti_aliasing = True; aa.anti_aliasing_method = ue.AntiAliasingMethod.AAM_NONE; aa.engine_warm_up_count = 40; aa.render_warm_up_count = 64; aa.render_warm_up_frames = True
    WL = ue.load_asset('/MetaHumanCharacter/Optional/Animation/UEFNAnimPreset/Locomotion/AS_MH_Neutral_Walk_Loop_F')
    for a, t in WALK:
        b = next(c for c in a.get_components_by_class(ue.SkeletalMeshComponent) if c.get_name() == 'Body'); tk = ls.add_possessable(b).add_track(ue.MovieSceneSkeletalAnimationTrack); r_ = ls.get_tick_resolution()
        for i_ in range(len(CAMS)): x = tk.add_section(); x.set_range(i_, i_ + (1 if i_ < len(CAMS) - 1 else 2)); pr = x.get_editor_property('params'); pr.set_editor_property('animation', WL); pr.set_editor_property('start_frame_offset', ue.FrameNumber(int(t * r_.numerator / r_.denominator))); x.set_editor_property('params', pr)
    go = f(ue.MoviePipelineGameOverrideSetting)
    try: go.set_editor_property('texture_streaming', ue.MoviePipelineTextureStreamingMethod.NONE)      # keep streaming on: with twelve MetaHumans fully loaded the 16 GB run out
    except Exception as ex: log('STREAMING', ex, [x for x in dir(ue.MoviePipelineTextureStreamingMethod) if x.isupper()])
    [f(ue.MoviePipelineConsoleVariableSetting).add_or_update_console_variable(k_, float(v_)) for k_, v_ in (('r.Streaming.PoolSize', 2500), ('r.Streaming.FullyLoadUsedTextures', 0), ('r.ScreenPercentage', 100), ('r.Lumen.ScreenProbeGather.DownsampleFactor', 16), ('r.Lumen.Reflections.DownsampleFactor', 1), ('r.Shadow.Virtual.SMRT.RayCountLocal', 7), ('r.Shadow.Virtual.SMRT.SamplesPerRayLocal', 8), ('r.Shadow.Virtual.SMRT.RayCountDirectional', 7), ('r.Shadow.Virtual.SMRT.SamplesPerRayDirectional', 8))]
    f(ue.MoviePipelineConsoleVariableSetting).add_or_update_console_variable('r.HairStrands.Simulation', 0.0)      # still picture: the hair keeps its combed shape
    LES.save_current_level(); EAL.save_directory('/Game/Cine', False, True); log('ACTORS', len(EAS.get_all_level_actors()))
log('PLACE DONE')

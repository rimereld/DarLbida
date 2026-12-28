# Builds the R2 alley inside Unreal: imports kit + textures, makes materials, lays out the level,
# lights it, adds the R2 camera, sequence and Movie Render Queue preset.
# Run: UnrealEditor-Cmd <uproject> -run=pythonscript -script=<this file>        (R2_ONLY=light: only relight/camera)
import unreal as ue, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
ONLY = os.environ.get('R2_ONLY', '').split(',') if os.environ.get('R2_ONLY') else ['tex', 'mesh', 'mat', 'level']
AT = ue.AssetToolsHelpers.get_asset_tools(); EAL = ue.EditorAssetLibrary; MEL = ue.MaterialEditingLibrary
K = json.load(open(ROOT + '/kit/layout.json'))
def log(*a): ue.log('R2: ' + ' '.join(map(str, a)))
def imp(path, dest, name, options=None):
    t = ue.AssetImportTask(); t.filename = path; t.destination_path = dest; t.destination_name = name; t.automated = True; t.replace_existing = True; t.save = False
    if options: t.options = options
    return t

# ---------------------------------------------------------------- textures
if 'tex' in ONLY:
    fs = [f for f in sorted(os.listdir(ROOT + '/textures')) if f.endswith(('.jpg', '.png')) and not f.endswith('_rough.jpg') and (not os.environ.get('R2_TEX') or os.environ['R2_TEX'] in f)]
    AT.import_asset_tasks([imp(f'{ROOT}/textures/{f}', '/Game/Textures', 'T_' + f.rsplit('.', 1)[0]) for f in fs])
    for f in fs:
        n = f.rsplit('.', 1)[0]; t = ue.load_asset('/Game/Textures/T_' + n)
        if not t: log('MISSING TEX', n); continue
        if n.endswith('nor_dx'): t.set_editor_property('compression_settings', ue.TextureCompressionSettings.TC_NORMALMAP); t.set_editor_property('srgb', False)
        elif n.endswith(('_arm', '_disp')): t.set_editor_property('compression_settings', ue.TextureCompressionSettings.TC_MASKS); t.set_editor_property('srgb', False)
        EAL.save_loaded_asset(t)
def T(n): return ue.load_asset('/Game/Textures/T_' + n)

# ---------------------------------------------------------------- materials
class Mat:
    def __init__(s, name, two=False, shading=None, blend=None):
        p = '/Game/Materials/' + name
        if EAL.does_asset_exist(p): s.m = ue.load_asset(p); MEL.delete_all_material_expressions(s.m)
        else: s.m = AT.create_asset(name, '/Game/Materials', ue.Material, ue.MaterialFactoryNew())
        s.m.set_editor_property('two_sided', two); s.y = 0
        if shading: s.m.set_editor_property('shading_model', shading)
        if blend: s.m.set_editor_property('blend_mode', blend)
        MEL.set_material_usage(s.m, ue.MaterialUsage.MATUSAGE_NANITE) if not blend else None
    def e(s, cls, **kw):
        s.y += 90; n = MEL.create_material_expression(s.m, getattr(ue, 'MaterialExpression' + cls), -1400 + (s.y // 1800) * 220, s.y % 1800)
        for k, v in kw.items(): n.set_editor_property(k, v)
        return n
    def link(s, a, b, pin):
        a, o = a if isinstance(a, tuple) else (a, '')
        if not MEL.connect_material_expressions(a, o, b, pin): log('LINK FAIL', s.m.get_name(), a.get_class().get_name(), o, '->', b.get_class().get_name(), pin)
    def c(s, v): return s.e('Constant', r=v)
    def op(s, cls, a, b):
        n = s.e(cls)
        for x, p in ((a, 'A'), (b, 'B')):
            if isinstance(x, (int, float)): n.set_editor_property('const_' + p.lower(), float(x))
            else: s.link(x, n, p)
        return n
    def mul(s, a, b): return s.op('Multiply', a, b)
    def add(s, a, b): return s.op('Add', a, b)
    def sub(s, a, b): return s.op('Subtract', a, b)
    def lerp(s, a, b, t):
        n = s.e('LinearInterpolate')
        for x, p, c in ((a, 'A', 'const_a'), (b, 'B', 'const_b'), (t, 'Alpha', 'const_alpha')):
            if isinstance(x, (int, float)): n.set_editor_property(c, float(x))
            else: s.link(x, n, p)
        return n
    def sat(s, a): n = s.e('Saturate'); s.link(a, n, ''); return n
    def sp(s, name, v): return s.e('ScalarParameter', parameter_name=name, default_value=float(v))
    def vp(s, name, v): return s.e('VectorParameter', parameter_name=name, default_value=ue.LinearColor(*v, 1))
    def desat(s, a, f): n = s.e('Desaturation'); s.link(a, n, ''); s.link(f, n, 'Fraction'); return n
    def uv(s, tile, rot=False):
        t = s.e('TextureCoordinate'); return s.mul(t, tile)
    def tex(s, name, tex, uv):
        ty = ue.MaterialSamplerType.SAMPLERTYPE_NORMAL if tex.endswith('nor_dx') else ue.MaterialSamplerType.SAMPLERTYPE_MASKS if tex.endswith(('_arm', '_disp')) else ue.MaterialSamplerType.SAMPLERTYPE_COLOR
        n = s.e('TextureSampleParameter2D', parameter_name=name, texture=T(tex), sampler_type=ty, sampler_source=ue.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS); s.link(uv, n, 'UVs'); return n
    def nstr(s, n, k): f = s.e('Constant3Vector', constant=ue.LinearColor(0, 0, 1, 1)); return s.lerp(f, n, k)
    def out(s, a, prop):
        a, o = a if isinstance(a, tuple) else (a, '')
        if not MEL.connect_material_property(a, o, getattr(ue.MaterialProperty, 'MP_' + prop)): log('OUT FAIL', s.m.get_name(), prop)
    def done(s): MEL.layout_material_expressions(s.m); MEL.recompile_material(s.m); EAL.save_loaded_asset(s.m); return s.m
def inst(name, parent, scal={}, vec={}, tex={}):
    p = '/Game/Materials/' + name; i = ue.load_asset(p) if EAL.does_asset_exist(p) else AT.create_asset(name, '/Game/Materials', ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(i, parent)
    for k, v in scal.items(): MEL.set_material_instance_scalar_parameter_value(i, k, v)
    for k, v in vec.items(): MEL.set_material_instance_vector_parameter_value(i, k, ue.LinearColor(*v, 1))
    for k, v in tex.items(): MEL.set_material_instance_texture_parameter_value(i, k, T(v))
    MEL.update_material_instance(i); EAL.save_loaded_asset(i)

if 'mat' in ONLY:
    # plaster over rubble: R = plaster left, G = blue limewash, B = dirt
    m = Mat('M_PlasterMaster'); vc = m.e('VertexColor'); ua, ub, um = m.uv(m.sp('TileA', .42)), m.uv(m.sp('TileB', .5)), m.uv(m.c(.11))
    A, AN, AR = m.tex('PlasterColor', 'rough_plasterbrick_05_diff', ua), m.tex('PlasterNormal', 'rough_plasterbrick_05_nor_dx', ua), m.tex('PlasterARM', 'rough_plasterbrick_05_arm', ua)
    A2 = m.tex('PeelColor', 'rough_plaster_broken_diff', m.uv(m.sp('TilePeel', .36))); A2N = m.tex('PeelNormal', 'rough_plaster_broken_nor_dx', m.uv(m.sp('TilePeel', .36)))
    B, BN, BR = m.tex('RubbleColor', 'rough_plaster_brick_02_diff', ub), m.tex('RubbleNormal', 'rough_plaster_brick_02_nor_dx', ub), m.tex('RubbleARM', 'rough_plaster_brick_02_arm', ub)
    mac = m.tex('Macro', 'rough_plasterbrick_05_disp', um)
    base = m.lerp(m.desat(A, m.sp('DesatA', .85)), m.desat(A2, m.sp('DesatPeel', .8)), m.sp('PeelMix', .5)); base = m.mul(base, m.vp('Tint', (2.1, 1.95, 1.7)))
    blue = m.mul(m.desat(A, m.c(1.0)), m.vp('BlueTint', (.80, 1.16, 1.62)))
    pl = m.lerp(base, blue, m.mul((vc, 'G'), m.sp('BlueAmt', .92)))
    pl = m.mul(pl, m.lerp(m.sp('MacroLo', .72), m.sp('MacroHi', 1.18), (mac, 'R')))
    col = m.lerp(m.mul(m.desat(B, m.sp('DesatB', .2)), m.vp('RubbleTint', (1.45, 1.12, .84))), pl, (vc, 'R'))
    col = m.mul(col, m.lerp(m.e('Constant3Vector', constant=ue.LinearColor(1, 1, 1, 1)), m.vp('DirtTint', (.34, .27, .20)), m.mul((vc, 'B'), m.sp('Dirt', .75))))
    nA = m.lerp(AN, A2N, m.sp('PeelNormalMix', .55)); m.out(col, 'BASE_COLOR'); m.out(m.nstr(m.lerp(BN, nA, (vc, 'R')), m.sp('NormalAmt', 1.0)), 'NORMAL')
    m.out(m.lerp((BR, 'G'), m.lerp((AR, 'G'), 1.0, .5), (vc, 'R')), 'ROUGHNESS'); m.out(m.lerp((BR, 'R'), (AR, 'R'), (vc, 'R')), 'AMBIENT_OCCLUSION'); m.out(m.c(.35), 'SPECULAR'); pm = m.done()
    inst('M_Plaster_Lime', pm, dict(NormalAmt=.8, PeelMix=.12, PeelNormalMix=.25, Dirt=.9, DesatB=.65, TileA=.5), dict(Tint=(1.62, 1.50, 1.32), BlueTint=(.50, .76, 1.12), RubbleTint=(2.0, 1.72, 1.38)), dict(PlasterColor='painted_plaster_wall_diff', PlasterNormal='painted_plaster_wall_nor_dx', PlasterARM='painted_plaster_wall_arm')); inst('M_Plaster_Ochre', pm, dict(PeelMix=.75, DesatPeel=.45, DesatA=.7, PeelNormalMix=.7, NormalAmt=.85, DesatB=0, Dirt=.6), dict(Tint=(1.78, 1.38, .72), RubbleTint=(1.45, 1.14, .84)))
    # one photoscan, tinted, with per-piece variation from vertex B
    m = Mat('M_ScanMaster'); vc = m.e('VertexColor'); u = m.e('TextureCoordinate'); uv = m.e('AppendVector'); 
    mu = m.e('ComponentMask', r=True, g=False); m.link(u, mu, ''); mv = m.e('ComponentMask', r=False, g=True); m.link(u, mv, ''); m.link(m.mul(mu, m.sp('TileU', .6)), uv, 'A'); m.link(m.mul(mv, m.sp('TileV', .6)), uv, 'B')
    D, N, R = m.tex('Color', 'sandstone_cracks_diff', uv), m.tex('Normal', 'sandstone_cracks_nor_dx', uv), m.tex('ARM', 'sandstone_cracks_arm', uv); mac = m.tex('Macro', 'rough_plasterbrick_05_disp', m.uv(m.c(.31)))
    col = m.mul(m.desat(D, m.sp('Desat', .3)), m.vp('Tint', (1, 1, 1))); col = m.mul(col, m.lerp(m.sp('VarLo', .7), m.sp('VarHi', 1.25), (vc, 'B'))); col = m.mul(col, m.lerp(m.sp('MacroLo', .65), m.sp('MacroHi', 1.25), (mac, 'R')))
    m.out(col, 'BASE_COLOR'); m.out(m.nstr(N, m.sp('NormalAmt', 1)), 'NORMAL'); m.out(m.sat(m.add(m.mul((R, 'G'), m.sp('RoughMul', 1)), m.sp('RoughAdd', 0))), 'ROUGHNESS'); m.out((R, 'R'), 'AMBIENT_OCCLUSION'); m.out(m.sp('Metal', 0), 'METALLIC'); m.out(m.sp('Spec', .4), 'SPECULAR'); sm = m.done()
    tx = lambda n: dict(Color=n + '_diff', Normal=n + '_nor_dx', ARM=n + '_arm')
    inst('M_Stone', sm, dict(TileU=.55, TileV=.55, Desat=.15, NormalAmt=.75, MacroLo=.7, MacroHi=1.2, VarLo=.75, VarHi=1.2, RoughMul=1.05), dict(Tint=(1.45, 1.17, .82)), tx('rough_plasterbrick_05'))
    inst('M_Cedar', sm, dict(TileU=1, TileV=1, Desat=.2, RoughMul=.8, NormalAmt=1.3, VarLo=.75, VarHi=1.2), dict(Tint=(.52, .27, .17)), tx('old_planks_02'))
    inst('M_CedarWorn', sm, dict(TileU=1, TileV=1, Desat=.15, RoughMul=.8, NormalAmt=1.3, VarLo=.75, VarHi=1.2), dict(Tint=(1.25, .62, .38)), tx('old_planks_02'))
    inst('M_WoodDark', sm, dict(TileU=.55, TileV=.55, Desat=.3), dict(Tint=(.85, .62, .46)), tx('old_planks_02'))
    inst('M_BlueWood', sm, dict(TileU=.6, TileV=.6, Desat=1, NormalAmt=.8), dict(Tint=(.42, .85, 1.75)), tx('old_planks_02'))
    inst('M_Terracotta', sm, dict(TileU=2, TileV=2, Desat=.1, VarLo=.55, VarHi=1.2), dict(Tint=(.62, .42, .34)), tx('sandstone_cracks'))
    inst('M_Tin', sm, dict(TileU=.6, TileV=.6, Desat=.6, Metal=.6), dict(Tint=(.30, .28, .27)), tx('rusty_metal_02'))
    inst('M_MetalPaint', sm, dict(TileU=.8, TileV=.8, Desat=.9), dict(Tint=(.95, .92, .82)), tx('rough_plasterbrick_05'))
    inst('M_Zellige', sm, dict(TileU=1, TileV=1, Desat=.10, VarLo=1, VarHi=1, MacroLo=.85, MacroHi=1.1, Spec=.5, NormalAmt=1), dict(Tint=(1.15, 1.12, 1.05)), tx('zellige'))
    # setts with sand packed in the joints (R = stone showing)
    m = Mat('M_Cobble'); vc = m.e('VertexColor'); u = m.uv(m.c(1 / 1.5)); us = m.uv(m.c(.7)); mac = m.tex('Macro', 'rough_plasterbrick_05_disp', m.uv(m.c(.17)))
    D, N, R, SD, SN = m.tex('Color', 'cobblestone_05_diff', u), m.tex('Normal', 'cobblestone_05_nor_dx', u), m.tex('ARM', 'cobblestone_05_arm', u), m.tex('Sand', 'dense_sand_diff', us), m.tex('SandN', 'dense_sand_nor_dx', us)
    col = m.lerp(m.mul(m.desat(SD, m.c(.5)), m.vp('SandTint', (.86, .82, .75))), m.mul(m.desat(D, m.c(.55)), m.vp('Tint', (1.45, 1.36, 1.25))), (vc, 'R')); col = m.mul(col, m.lerp(.65, 1.25, (mac, 'R')))
    m.out(col, 'BASE_COLOR'); m.out(m.lerp(SN, N, (vc, 'R')), 'NORMAL'); m.out(m.lerp(.95, m.mul((R, 'G'), .92), (vc, 'R')), 'ROUGHNESS'); m.out((R, 'R'), 'AMBIENT_OCCLUSION'); m.done()
    # metals and cable
    m = Mat('M_MetalMaster'); n = m.tex('Break', 'rough_plasterbrick_05_disp', m.uv(m.c(3.0))); m.out(m.mul(m.vp('Tint', (.05, .045, .04)), m.lerp(.6, 1.4, (n, 'R'))), 'BASE_COLOR'); m.out(m.sp('Metal', .7), 'METALLIC'); m.out(m.add(m.mul((n, 'R'), .25), m.sp('Rough', .42)), 'ROUGHNESS'); mm = m.done()
    inst('M_Iron', mm); inst('M_Cable', mm, dict(Metal=0, Rough=.5), dict(Tint=(.018, .017, .016)))
    # leaves
    m = Mat('M_LeafMaster', two=True, shading=ue.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE); vc = m.e('VertexColor'); c = m.lerp(m.vp('ColA', (.05, .11, .02)), m.vp('ColB', (.14, .22, .05)), (vc, 'B')); m.out(c, 'BASE_COLOR'); m.out(m.mul(c, 1.3), 'SUBSURFACE_COLOR'); m.out(m.sp('Rough', .5), 'ROUGHNESS'); lm = m.done()
    inst('M_Leaf', lm); inst('M_Flower', lm, {}, dict(ColA=(.42, .02, .05), ColB=(.65, .06, .12))); inst('M_DryGrass', lm, dict(Rough=.8), dict(ColA=(.16, .13, .05), ColB=(.30, .25, .11))); inst('M_DryLeaf', lm, dict(Rough=.8), dict(ColA=(.06, .03, .015), ColB=(.20, .11, .05)))
    m = Mat('M_Glass', two=True, blend=ue.BlendMode.BLEND_TRANSLUCENT); m.m.set_editor_property('translucency_lighting_mode', ue.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING); m.out(m.e('Constant3Vector', constant=ue.LinearColor(.55, .55, .5, 1)), 'BASE_COLOR'); m.out(m.c(.22), 'OPACITY'); m.out(m.c(.12), 'ROUGHNESS'); m.done()
    # light function: a skewed wedge with a ragged edge, like sun falling between two roofs
    m = Mat('M_SunWedge', blend=ue.BlendMode.BLEND_OPAQUE); m.m.set_editor_property('material_domain', ue.MaterialDomain.MD_LIGHT_FUNCTION); t = m.e('TextureCoordinate')
    a = m.e('ComponentMask', r=True, g=False); m.link(t, a, ''); b = m.e('ComponentMask', r=False, g=True); m.link(t, b, ''); n = m.tex('Ragged', 'rough_plaster_broken_disp', m.mul(t, m.c(.35)))
    x = m.add(m.sub(a, .5), m.mul(m.sub((n, 'R'), .5), .05)); y = m.sub(b, .5); edge = lambda v: m.sat(m.mul(v, m.c(45)))
    e1 = edge(m.add(m.add(x, m.mul(y, .55)), .17)); e2 = edge(m.sub(.13, m.add(x, m.mul(y, -.25)))); e3 = edge(m.add(y, .30)); e4 = edge(m.sub(.27, m.add(y, m.mul(x, .5)))); m.out(m.mul(m.mul(e1, e2), m.mul(e3, e4)), 'EMISSIVE_COLOR'); m.done()
    m = Mat('M_Bulb'); m.out(m.e('Constant3Vector', constant=ue.LinearColor(.8, .75, .65, 1)), 'BASE_COLOR'); m.out(m.c(.2), 'ROUGHNESS'); m.done()
    m = Mat('M_PersonMaster'); t = m.tex('Color', 'ped3_diff', m.e('TextureCoordinate')); m.out(m.mul(m.desat(t, m.sp('Desat', .1)), m.vp('Tint', (.8, .74, .7))), 'BASE_COLOR'); m.out(m.c(.88), 'ROUGHNESS'); m.out(m.c(.2), 'SPECULAR'); pp = m.done()
    inst('M_Person', pp); inst('M_Person_Grey', pp, dict(Desat=.9), dict(Tint=(1.15, 1.12, 1.05)))

# ---------------------------------------------------------------- meshes
if 'mesh' in ONLY:
    o = ue.FbxImportUI(); o.set_editor_property('import_mesh', True); o.set_editor_property('import_as_skeletal', False); o.set_editor_property('import_materials', False); o.set_editor_property('import_textures', False); o.set_editor_property('mesh_type_to_import', ue.FBXImportType.FBXIT_STATIC_MESH)
    d = o.static_mesh_import_data; d.set_editor_property('combine_meshes', True); d.set_editor_property('vertex_color_import_option', ue.VertexColorImportOption.REPLACE); d.set_editor_property('generate_lightmap_u_vs', False); d.set_editor_property('auto_generate_collision', False); d.set_editor_property('normal_import_method', ue.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    want = [n for n in K['meshes'] if not os.environ.get('R2_MESH') or any(w in n for w in os.environ['R2_MESH'].split(','))]
    AT.import_asset_tasks([imp(f'{ROOT}/kit/{n}.fbx', '/Game/Kit', n, o) for n in want])
    SES = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
    for n in want:
        s = ue.load_asset('/Game/Kit/' + n)
        if not s: log('MISSING MESH', n); continue
        mat = K['meshes'][n]; s.set_material(0, ue.load_asset('/Game/Materials/' + mat))
        ns = s.get_editor_property('nanite_settings'); ns.set_editor_property('enabled', mat not in ('M_Glass',)); SES.set_nanite_settings(s, ns, True)
        s.get_editor_property('body_setup').set_editor_property('collision_trace_flag', ue.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE); EAL.save_loaded_asset(s)
    b = ue.load_asset('/Game/Kit/SM_Wall_L_Pier').get_bounding_box(); log('PIER BOUNDS', b.min, b.max)

# ---------------------------------------------------------------- people: clothes and fabrics
if 'people' in ONLY: exec(open(HERE + '/ue_r2_people.py').read())

# ---------------------------------------------------------------- level, light, camera
if 'level' in ONLY or 'light' in ONLY:
    LES = ue.get_editor_subsystem(ue.LevelEditorSubsystem); EAS = ue.get_editor_subsystem(ue.EditorActorSubsystem); MAP = '/Game/Maps/L_R2'
    if EAL.does_asset_exist(MAP): LES.load_level(MAP)
    else: LES.new_level(MAP)
    exec(open(HERE + '/ue_r2_level.py').read())
    LES.save_current_level(); EAL.save_directory('/Game/Cine', False, True)
log('BUILD DONE')

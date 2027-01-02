# Shop displays from blender/shop_goods.py (step `goods`): textures, one material for each thing, meshes in /Game/Goods; run by ue_place.py
GJ = ROOT + '/kit/goods/goods.json'; GD = json.load(open(GJ)) if os.path.exists(GJ) else dict(meshes={}, mats={})
def inst2(name, parent, texs, sc={}, ve={}):
    inst(name, parent, sc, ve); i = ue.load_asset('/Game/Materials/' + name); [MEL.set_material_instance_texture_parameter_value(i, k, t) for k, t in texs.items() if t]; MEL.update_material_instance(i); EAL.save_loaded_asset(i); return i
def goods():
    KG = ROOT + '/kit/goods'; TD_ = '/Game/Goods/Tex'; TG_ = lambda n: ue.load_asset(f'{TD_}/T_{n}'); fl = {}
    for d in GD['mats'].values(): d['diff'] and fl.setdefault(d['diff'], 'c'); d['nor'] and fl.setdefault(d['nor'], 'g' if d['gl'] else 'n'); d['arm'] and fl.setdefault(d['arm'], 'm')
    new = [n for n in fl if not EAL.does_asset_exist(f'{TD_}/T_{n}')]; AT.import_asset_tasks([imp(f'{KG}/tex/{n}.jpg', TD_, 'T_' + n) for n in new])
    for n in new:
        t = TG_(n); k = fl[n]
        if k in 'gn': t.set_editor_property('compression_settings', ue.TextureCompressionSettings.TC_NORMALMAP); t.set_editor_property('srgb', False); t.set_editor_property('flip_green_channel', k == 'g')
        elif k == 'm': t.set_editor_property('compression_settings', ue.TextureCompressionSettings.TC_MASKS); t.set_editor_property('srgb', False)
        else: t.set_editor_property('srgb', True)
        EAL.save_loaded_asset(t)
    log('GOODS TEXTURES', len(new), 'of', len(fl))
    one = next(n for n, k in fl.items() if k == 'c'); nn = next(n for n, k in fl.items() if k in 'gn'); am = next(n for n, k in fl.items() if k == 'm')
    def samp(m, name, t, ty, uv): n = m.e('TextureSampleParameter2D', parameter_name=name, texture=t, sampler_type=getattr(ue.MaterialSamplerType, 'SAMPLERTYPE_' + ty), sampler_source=ue.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS); m.link(uv, n, 'UVs'); return n
    # the lamps' light is stored in the vertex colours and shown as a glow of the thing's own colour; daylight and reflections come on top of it
    m = Mat('M_Goods', two=True); uv = m.mul(m.e('TextureCoordinate'), m.sp('Tile', 1.)); D, N, A_ = samp(m, 'Diff', TG_(one), 'COLOR', uv), samp(m, 'Nor', TG_(nn), 'NORMAL', uv), samp(m, 'ARM', TG_(am), 'MASKS', uv); w = m.tex('Wear', 'rough_plaster_broken_disp', m.uv(m.c(2.3)))
    c = m.lerp(D, m.mul(m.desat(D, m.c(1.)), m.sp('Gain', 1.)), m.sp('Dye', 0.)); c = m.lerp(m.e('Constant3Vector', constant=ue.LinearColor(1, 1, 1, 1)), c, m.sp('UseDiff', 1.)); c = m.mul(c, m.vp('Tint', (1, 1, 1))); m.out(c, 'BASE_COLOR'); m.out(m.nstr(N, m.sp('Bump', 1.)), 'NORMAL')
    m.out(m.lerp(m.sat(m.mul(m.sp('Rough', .5), m.lerp(.75, 1.3, (w, 'R')))), (A_, 'G'), m.sp('UseARM', 1.)), 'ROUGHNESS'); me_ = m.lerp(m.sp('Metal', 0.), (A_, 'B'), m.sp('ArmMetal', 1.)); m.out(me_, 'METALLIC'); m.out(m.lerp(1., (A_, 'R'), m.sp('ArmMetal', 1.)), 'AMBIENT_OCCLUSION')
    pw = m.e('Power', const_exponent=2.2); m.link(m.e('VertexColor'), pw, 'Base'); m.out(m.add(m.mul(m.mul(c, pw), m.mul(m.sp('Lux', 2400.), m.lerp(1., .8, me_))), m.mul(m.vp('Tint', (1, 1, 1)), m.sp('Glow', 0.))), 'EMISSIVE_COLOR'); gm = m.done()
    for n, d in GD['mats'].items():
        if d['glass']: continue
        inst2(n, gm, dict(Diff=d['diff'] and TG_(d['diff']), Nor=d['nor'] and TG_(d['nor']), ARM=d['arm'] and TG_(d['arm'])), dict(Tile=d['scale'], Gain=d['grey'] or 1., Dye=1. if d['grey'] else 0., UseDiff=1. if d['diff'] else 0., Bump=1. if d['nor'] else 0., Rough=d['rough'], UseARM=1. if d['arm'] else 0., ArmMetal=1. if d['arm'] and not d['rough_only'] else 0., Metal=d['metal'], Glow=9000. if d['glow'] else 0.), dict(Tint=d['tint']))
    # glass shelves and the big pane: nearly clear, mirrors the street at a slant, dust and wiped streaks
    m = Mat('M_WindowPane', two=True, blend=ue.BlendMode.BLEND_ALPHA_COMPOSITE); m.m.set_editor_property('translucency_lighting_mode', ue.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING); m.m.set_editor_property('screen_space_reflections', True); vc = m.e('VertexColor'); of = m.mul((vc, 'G'), 7.3); w = m.tex('Dirt', 'rough_plaster_broken_disp', m.add(m.uv(m.c(.43)), of)); f = m.tex('Fine', 'rough_plasterbrick_05_disp', m.add(m.mul(m.e('TextureCoordinate'), k2(m, 2.1, .33)), of)); gr = m.e('ComponentMask', r=False, g=True); m.link(m.e('TextureCoordinate'), gr, ''); low = m.sat(m.sub(1., m.mul(m.sub(gr, .5), .8)))
    du = m.sat(m.mul(m.mul(m.sat(m.mul(m.sub((w, 'R'), .38), 2.)), m.add(.35, (f, 'R'))), m.mul(m.sp('Dust', .10), m.add(.5, m.mul(low, 1.4))))); fr = m.e('Fresnel', exponent=4.5, base_reflect_fraction=.02); m.out(m.mul(k3(m, .34, .31, .27), du), 'BASE_COLOR'); m.out(m.sat(m.add(m.add(m.sp('Tint', .045), m.mul(du, .8)), m.mul(fr, .35))), 'OPACITY'); m.out(m.sat(m.add(.02, m.mul(du, .6))), 'ROUGHNESS'); m.out(m.c(.75), 'SPECULAR'); m.done()
    for n, d in GD['mats'].items(): d['glass'] and glass(n, (.42, .55, .50), .07, .04)
    DN = KG + '/imported.json'; HV = json.load(open(DN)) if os.path.exists(DN) else {}; SES = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
    for n, d in GD['meshes'].items():
        if HV.get(n) == d['made'] and EAL.does_asset_exist('/Game/Goods/' + n): continue
        o = fbx_(); q_ = o.static_mesh_import_data; q_.set_editor_property('build_nanite', not n.endswith('_Pane')); q_.set_editor_property('distance_field_resolution_scale', 0.)      # lit by its own lamps: no distance field, which took minutes for each shop
        AT.import_asset_tasks([imp(f'{KG}/{n}.fbx', '/Game/Goods', n, o)]); s = ue.load_asset('/Game/Goods/' + n)
        if not s: log('MISSING MESH', n); continue
        slots(s, lambda x: x); s.set_editor_property('max_lumen_mesh_cards', 0) if 0 else None; SES.remove_collisions(s); EAL.save_loaded_asset(s); HV[n] = d['made']; json.dump(HV, open(DN, 'w')); log('GOODS', n, d['tris'], s.get_bounding_box().min, s.get_bounding_box().max); ue.SystemLibrary.collect_garbage()
if 'goods' in STEPS: goods()

# Fabrics, slippers and the draped djellabas. Executed by ue_build_r2.py (R2_ONLY=people).
AT.import_asset_tasks([imp(f'{ROOT}/textures/{f}.png', '/Game/Textures', 'T_' + f) for f in ('wool_diff', 'wool_nor_dx', 'wool_arm')])
EAL.save_loaded_asset(T('wool_diff'))
for n in ('wool_nor_dx', 'wool_arm'):
    t = T(n); t.set_editor_property('compression_settings', ue.TextureCompressionSettings.TC_NORMALMAP if 'nor' in n else ue.TextureCompressionSettings.TC_MASKS); t.set_editor_property('srgb', False); EAL.save_loaded_asset(t)
m = Mat('M_WoolMaster', two=True, shading=ue.MaterialShadingModel.MSM_DEFAULT_LIT); u = m.e('TextureCoordinate'); uv = m.mul(u, m.sp('Tile', 11))
D, N, R = m.tex('Color', 'wool_diff', uv), m.tex('Normal', 'wool_nor_dx', uv), m.tex('ARM', 'wool_arm', uv); mac = m.tex('Macro', 'rough_plasterbrick_05_disp', m.mul(u, m.c(1.3)))
mu = m.e('ComponentMask', r=True, g=False); m.link(u, mu, '')
def stripe(period, width, off=0.):       # woven warp stripes, in metres across the cloth
    f = m.e('Frac'); m.link(m.add(m.op('Divide', mu, period), off), f, ''); a = m.e('Abs'); m.link(m.sub(f, .5), a, ''); return m.sat(m.mul(m.sub(m.op('Divide', width, m.mul(period, 2) if not isinstance(period, float) else period * 2), a), m.c(60)))
st = m.sat(m.add(stripe(.030, .0035), m.mul(stripe(.030, .0016, .22), .6)))
col = m.lerp(m.vp('Tint', (.62, .54, .42)), m.vp('StripeTint', (.22, .15, .09)), m.mul(st, m.sp('Stripe', .8))); col = m.mul(m.mul(col, m.mul(D, 1.5)), m.lerp(.82, 1.12, (mac, 'R')))
fr = m.e('Fresnel', exponent=3.0, base_reflect_fraction=0.0); col = m.mul(col, m.add(1.0, m.mul(fr, m.sp('Fuzz', .55))))      # loose fibres catch light at the edges
m.out(col, 'BASE_COLOR'); m.out(m.nstr(N, m.sp('NormalAmt', .8)), 'NORMAL'); m.out((R, 'G'), 'ROUGHNESS'); m.out((R, 'R'), 'AMBIENT_OCCLUSION'); m.out(m.c(.25), 'SPECULAR'); wm = m.done()
inst('M_Wool_Cream', wm); inst('M_Wool_Brown', wm, dict(Stripe=.5), dict(Tint=(.20, .13, .08), StripeTint=(.42, .33, .22))); inst('M_Wool_Grey', wm, dict(Stripe=.7), dict(Tint=(.30, .30, .29), StripeTint=(.07, .07, .07)))
inst('M_Wool_White', wm, dict(Stripe=.25), dict(Tint=(.74, .70, .62), StripeTint=(.45, .40, .32))); inst('M_Knit', wm, dict(Tile=16, Stripe=0, NormalAmt=1.3, Fuzz=.3), dict(Tint=(.72, .70, .65)))
inst('M_Braid', wm, dict(Tile=24, Stripe=0, NormalAmt=1.2), dict(Tint=(.24, .135, .055)))
m = Mat('M_Leather'); n = m.tex('Break', 'rough_plasterbrick_05_disp', m.uv(m.c(5.0))); m.out(m.mul(m.vp('Tint', (.58, .33, .06)), m.lerp(.55, 1.2, (n, 'R'))), 'BASE_COLOR'); m.out(m.add(m.mul((n, 'R'), .3), m.sp('Rough', .42)), 'ROUGHNESS'); lm = m.done(); inst('M_Babouche', lm); inst('M_Sole', lm, dict(Rough=.7), dict(Tint=(.07, .045, .03)))
o = ue.FbxImportUI(); o.set_editor_property('import_mesh', True); o.set_editor_property('import_as_skeletal', False); o.set_editor_property('import_materials', False); o.set_editor_property('import_textures', False); o.set_editor_property('mesh_type_to_import', ue.FBXImportType.FBXIT_STATIC_MESH)
d = o.static_mesh_import_data; d.set_editor_property('combine_meshes', True); d.set_editor_property('generate_lightmap_u_vs', False); d.set_editor_property('auto_generate_collision', False); d.set_editor_property('normal_import_method', ue.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
fs = [f[:-4] for f in sorted(os.listdir(ROOT + '/people')) if f.startswith('SM_') and f.endswith('.fbx') and not f.endswith('_T.fbx')]
AT.import_asset_tasks([imp(f'{ROOT}/people/{f}.fbx', '/Game/People/Clothes', f, o) for f in fs])
for f in fs:
    s = ue.load_asset('/Game/People/Clothes/' + f); b = s.get_bounding_box(); log('CLOTHES', f, b.min, b.max); EAL.save_loaded_asset(s)
# skin: MetaHuman tones come out a little red in the alley's warm shade, so pull red down slightly
for n in json.load(open(HERE + '/men.json')):
    for p in (f'/Game/People/Built/MH_Man{n}/Face/Materials/MI_Face_Skin_Baked_LOD0_VT', f'/Game/People/Built/MH_Man{n}/Body/Materials/MI_Body_Baked_VT'):
        i = ue.load_asset(p); MEL.set_material_instance_vector_parameter_value(i, 'Basecolor Global Multiply Post-Bake', ue.LinearColor(.84, .97, .98, 1)); MEL.update_material_instance(i); EAL.save_loaded_asset(i, False)

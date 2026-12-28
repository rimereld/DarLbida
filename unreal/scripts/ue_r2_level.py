# Layout, "R2" lighting scenario, camera bookmark, sequence and render preset. Executed by ue_build_r2.py.
import math
U = lambda x, y, z: ue.Vector(x * 100, -y * 100, z * 100)      # kit metres -> Unreal centimetres
old = [a for a in EAS.get_all_level_actors() if a.actor_has_tag('R2')]; EAS.destroy_actors(old)
def spawn(cls_or_obj, loc, rot=None, label=None, folder='R2/Light'):
    rot = rot or ue.Rotator(0, 0, 0); f = EAS.spawn_actor_from_class if isinstance(cls_or_obj, type) else EAS.spawn_actor_from_object
    a = f(cls_or_obj, loc, rot); a.set_editor_property('tags', ['R2']); a.set_folder_path(folder)
    if label: a.set_actor_label(label)
    return a
def put(mesh, loc, rz=0, s=1, mat=None, label=None):
    a = spawn(ue.load_asset('/Game/Kit/' + mesh), U(*loc), ue.Rotator(roll=0, pitch=0, yaw=-rz), label or mesh, 'R2/Kit'); a.set_actor_scale3d(ue.Vector(s, s, s))
    if mat: a.static_mesh_component.set_material(0, ue.load_asset('/Game/Materials/' + mat))
    return a
for p in K['layout']:
    if not p['mesh'].startswith('SM_Man'): put(p['mesh'], p['loc'], p['rz'], p['scale'], 'M_CedarWorn' if p['mesh'] in ('SM_Door_Left', 'SM_DoorFrame_Left') else None)      # the near door stands in deep shade, so its wood is sun-bleached
BODIES = []
MENCFG = json.load(open(HERE + '/men.json'))
def man(loc, rz, n):      # a MetaHuman frozen at time t of Epic's walk loop, wearing the robe draped for that exact pose
    n = str(n); cfg = MENCFG[n]; t = cfg['step']; who = 'MH_Man' + n; rot = ue.Rotator(roll=0, pitch=0, yaw=-rz); a = spawn(ue.load_asset(f'/Game/People/Built/{who}/BP_{who}'), U(*loc), rot, who, 'R2/People')
    b = next(c for c in a.get_components_by_class(ue.SkeletalMeshComponent) if c.get_name() == 'Body'); BODIES.append((a, t))
    for l in a.get_components_by_class(ue.LODSyncComponent): l.set_editor_property('forced_lod', 0)
    for m, ms in [('SM_Djellaba_' + n, (cfg['wool'], 'M_Braid')), ('SM_Babouches_' + n, ('M_Babouche', 'M_Sole'))] + ([('SM_Taqiyah_' + n, ('M_Knit',))] if cfg['cap'] else []):
        s = spawn(ue.load_asset('/Game/People/Clothes/' + m), U(*loc), rot, m, 'R2/People')
        for i, x in enumerate(ms): s.static_mesh_component.set_material(i, ue.load_asset('/Game/Materials/' + x))
    return a
MEN = json.loads(os.environ.get('R2_MEN', '[[-0.32, 10.9, 180, 3], [0.42, 15.2, 0, 1], [0.15, 21.5, 4, 2]]'))      # x, y, turn, who
for x, y, rz, n in MEN: man((x, y, 0), rz, n)

# sun: from high on the left, slightly ahead of the camera, so the right wall catches hard light
SUN = json.loads(os.environ.get('R2_SUN', '[0.52,-0.50,-0.69]'))
sun = spawn(ue.DirectionalLight, ue.Vector(0, 0, 1500), ue.MathLibrary.conv_vector_to_rotator(ue.Vector(SUN[0], -SUN[1], SUN[2])), 'R2_Sun'); c = sun.light_component
c.set_mobility(ue.ComponentMobility.MOVABLE); c.set_intensity(46000); c.set_editor_property('use_temperature', True); c.set_editor_property('temperature', 5400); c.set_editor_property('light_source_angle', .55); c.set_editor_property('atmosphere_sun_light', True); c.set_editor_property('volumetric_scattering_intensity', 2.6); c.set_editor_property('indirect_lighting_intensity', 1.35)
spawn(ue.SkyAtmosphere, ue.Vector(0, 0, 0), None, 'R2_Sky')
sk = spawn(ue.SkyLight, ue.Vector(0, 0, 800), None, 'R2_SkyLight').light_component; sk.set_mobility(ue.ComponentMobility.MOVABLE); sk.set_editor_property('real_time_capture', True); sk.set_editor_property('intensity', 4.6); sk.set_editor_property('light_color', ue.Color(r=255, g=236, b=212, a=255))
spawn(ue.VolumetricCloud, ue.Vector(0, 0, 0), None, 'R2_Clouds')
fg = spawn(ue.ExponentialHeightFog, ue.Vector(0, 0, 0), None, 'R2_Haze').component
for k, v in dict(fog_density=.05, fog_height_falloff=.05, enable_volumetric_fog=True, volumetric_fog_scattering_distribution=.45, volumetric_fog_extinction_scale=1.3, volumetric_fog_distance=6000, volumetric_fog_albedo=ue.Color(r=255, g=240, b=218, a=255), fog_max_opacity=.9).items(): fg.set_editor_property(k, v)
pp = spawn(ue.PostProcessVolume, ue.Vector(0, 0, 0), None, 'R2_Grade'); pp.set_editor_property('unbound', True); s = pp.get_editor_property('settings')
EV = float(os.environ.get('R2_EV', '11.25'))
for k, v in dict(auto_exposure_method=ue.AutoExposureMethod.AEM_HISTOGRAM, auto_exposure_min_brightness=EV, auto_exposure_max_brightness=EV, auto_exposure_bias=0.0, bloom_intensity=.35, vignette_intensity=.45, film_slope=.86, film_toe=.54, white_temp=6500.0,
                 color_saturation=ue.Vector4(.88, .88, .88, 1), color_contrast=ue.Vector4(1, 1, 1, 1), lumen_scene_lighting_quality=2.0, lumen_final_gather_quality=2.0, lumen_scene_detail=2.0, ambient_occlusion_intensity=.6, film_grain_intensity=.12, motion_blur_amount=0.0, sharpen=.4).items():
    try: s.set_editor_property(k, v); s.set_editor_property('override_' + k, True)
    except Exception as ex: log('PP', k, ex)
pp.set_editor_property('settings', s)

# cinematic helpers: one shaft of sun onto the step and ground, and a soft fill standing in for the street behind the camera
def aim(a, b): return ue.MathLibrary.find_look_at_rotation(U(*a), U(*b))
P0, P1 = (-.55, 9.9, 5.3), (1.75, 8.15, .1); sp = spawn(ue.SpotLight, U(*P0), aim(P0, P1), 'R2_SunShaft').light_component; sp.set_mobility(ue.ComponentMobility.MOVABLE)
sp.set_editor_property('intensity_units', ue.LightUnits.CANDELAS); sp.set_intensity(1300000); sp.set_editor_property('inner_cone_angle', 20); sp.set_editor_property('outer_cone_angle', 21); sp.set_light_function_material(ue.load_asset('/Game/Materials/M_SunWedge')); sp.set_editor_property('attenuation_radius', 1100); sp.set_editor_property('use_temperature', True); sp.set_editor_property('temperature', 5400); sp.set_editor_property('source_radius', 1.0); sp.set_editor_property('volumetric_scattering_intensity', .5)
P0, P1 = (.6, -1.8, 2.6), (-.6, 3.2, 1.6); rl = spawn(ue.RectLight, U(*P0), aim(P0, P1), 'R2_Fill').light_component; rl.set_mobility(ue.ComponentMobility.MOVABLE)
rl.set_editor_property('intensity_units', ue.LightUnits.CANDELAS); rl.set_intensity(16000); rl.set_editor_property('source_width', 260); rl.set_editor_property('source_height', 260); rl.set_editor_property('attenuation_radius', 900); rl.set_editor_property('volumetric_scattering_intensity', 0); rl.set_editor_property('use_temperature', True); rl.set_editor_property('temperature', 5800)

# soft bounce on the nearest man's face, like light coming back off the sunlit wall opposite him
P0, P1 = (1.75, 9.35, 2.25), (-.32, 10.8, 1.6); bl = spawn(ue.RectLight, U(*P0), aim(P0, P1), 'R2_FaceBounce').light_component; bl.set_mobility(ue.ComponentMobility.MOVABLE)
bl.set_editor_property('intensity_units', ue.LightUnits.CANDELAS); bl.set_intensity(float(os.environ.get('R2_BOUNCE', '3000'))); bl.set_editor_property('source_width', 140); bl.set_editor_property('source_height', 140); bl.set_editor_property('attenuation_radius', 420); bl.set_editor_property('volumetric_scattering_intensity', 0); bl.set_editor_property('use_temperature', True); bl.set_editor_property('temperature', 6300)

# camera bookmark R2: 28 mm on a 36 mm back, 1.30 m high, tilted up 6 degrees and panned right
PITCH, YAW, FOC = json.loads(os.environ.get('R2_CAM', '[6.1,11.6,28]'))
EYE = json.loads(os.environ.get('R2_EYE', '[0,0,1.3]')); cam = spawn(ue.CineCameraActor, U(*EYE), ue.Rotator(roll=0, pitch=PITCH, yaw=-90 + YAW), 'R2', 'R2/Camera'); cc = cam.get_cine_camera_component()
fb = cc.get_editor_property('filmback'); fb.set_editor_property('sensor_width', 36.0); fb.set_editor_property('sensor_height', 36.0 * 1536 / 2752); cc.set_editor_property('filmback', fb); cc.set_editor_property('current_focal_length', float(FOC)); cc.set_editor_property('current_aperture', 8.0)
fs = cc.get_editor_property('focus_settings'); fs.set_editor_property('focus_method', ue.CameraFocusMethod.DISABLE); cc.set_editor_property('focus_settings', fs)
spawn(ue.PlayerStart, U(.6, 1.0, 1.0), ue.Rotator(roll=0, pitch=0, yaw=-90), 'R2_PlayerStart', 'R2/Camera')

for a in ('/Game/Cine/LS_R2', '/Game/Cine/MRQ_R2'):
    if EAL.does_asset_exist(a): EAL.delete_asset(a)
ls = AT.create_asset('LS_R2', '/Game/Cine', ue.LevelSequence, ue.LevelSequenceFactoryNew()); ls.set_display_rate(ue.FrameRate(24, 1)); ls.set_playback_start(0); ls.set_playback_end(1)
bd = ls.add_possessable(cam); cut = ls.add_track(ue.MovieSceneCameraCutTrack).add_section(); cut.set_range(0, 1); cut.set_camera_binding_id(ls.get_binding_id(bd) if hasattr(ls, 'get_binding_id') else ue.MovieSceneSequenceExtensions.get_binding_id(ls, bd))
WALK = ue.load_asset('/MetaHumanCharacter/Optional/Animation/UEFNAnimPreset/Locomotion/AS_MH_Neutral_Walk_Loop_F')
for a, t in BODIES:
    b = next(c for c in a.get_components_by_class(ue.SkeletalMeshComponent) if c.get_name() == 'Body')
    x = ls.add_possessable(b).add_track(ue.MovieSceneSkeletalAnimationTrack).add_section(); x.set_range(0, 2); r = ls.get_tick_resolution(); pr = x.get_editor_property('params'); pr.set_editor_property('animation', WALK); pr.set_editor_property('start_frame_offset', ue.FrameNumber(int(t * r.numerator / r.denominator))); x.set_editor_property('params', pr)
q = AT.create_asset('MRQ_R2', '/Game/Cine', ue.MoviePipelinePrimaryConfig, ue.MoviePipelinePrimaryConfigFactory())
f = lambda c: q.find_or_add_setting_by_class(c)
f(ue.MoviePipelineDeferredPassBase); f(ue.MoviePipelineImageSequenceOutput_PNG); os_ = f(ue.MoviePipelineOutputSetting); os_.output_directory = ue.DirectoryPath(ROOT + '/renders/ue'); os_.file_name_format = os.environ.get('R2_OUT', 'R2'); os_.output_resolution = ue.IntPoint(2752, 1536); os_.override_existing_output = True
aa = f(ue.MoviePipelineAntiAliasingSetting); aa.spatial_sample_count = 8; aa.temporal_sample_count = 1; aa.override_anti_aliasing = True; aa.anti_aliasing_method = ue.AntiAliasingMethod.AAM_NONE; aa.engine_warm_up_count = 40; aa.render_warm_up_count = 64; aa.render_warm_up_frames = True
cv = f(ue.MoviePipelineConsoleVariableSetting)
for k, v in {'r.Lumen.DiffuseIndirect.Allow': 1, 'r.VolumetricFog.GridPixelSize': 6, 'r.VolumetricFog.GridSizeZ': 160, 'r.Shadow.Virtual.SMRT.RayCountDirectional': 16, 'r.Shadow.Virtual.ResolutionLodBiasDirectional': -1, 'r.Nanite.MaxPixelsPerEdge': 1, 'r.VolumetricFog.HistoryWeight': .95}.items(): cv.add_or_update_console_variable(k, float(v))
log('ACTORS', len(EAS.get_all_level_actors()))

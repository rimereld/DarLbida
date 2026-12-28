"""One MetaHuman man for the alley: base face, skin, eyes, hair and beard. MAN_STEPS=look,groom,cloud,build
look  = (re)create the character asset; skin = tone; groom = hair and beard; cloud = face rig + high-res skin (needs the saved Epic sign-in); build = game-ready assets."""
import unreal as ue, os
STEPS=os.environ.get('MAN_STEPS','look').split(','); P='/Game/People/MH_Man1'; PRESET='/MetaHumanCharacter/Optional/Presets/Lorenzo'
def log(*a): ue.log('MHT: '+' '.join(map(str,a)))
L=ue.EditorAssetLibrary; sub=ue.get_editor_subsystem(ue.MetaHumanCharacterEditorSubsystem)
G='/MetaHumanCharacter/Optional/Grooms/Bindings/'
GROOMS={'Hair':('Hair','WI_Hair_S_BaldingStubble',.55),'Beard':('Beards','WI_Beard_M_Curly',.8),'Mustache':('Mustaches','WI_Mustache_L_Full',.7),'Eyebrows':('Eyebrows','WI_Eyebrows_M_Unruly',.4),'Eyelashes':('Eyelashes','WI_Eyelashes_S_Thin',0),'Peachfuzz':('Peachfuzz','WI_Peachfuzz_M_Thin',0)}
def find(n):
    r=[str(a.package_name) for a in ue.AssetRegistryHelpers.get_asset_registry().get_assets_by_path('/MetaHumanCharacter/Optional/Grooms/Bindings',True) if str(a.asset_name)==n]; return r[0] if r else None
if 'look' in STEPS:
    if L.does_asset_exist(P): L.delete_asset(P)
    L.duplicate_asset(PRESET,P)
log('rigtypes',[x for x in dir(ue.MetaHumanRigType) if x.isupper()]); c=ue.load_asset(P); log('edit',sub.try_add_object_to_edit(c))
if 'look' in STEPS:
    e=c.eyes_settings
    for k in ('eye_right','eye_left'):
        eye=getattr(e,k); i=eye.iris; i.primary_color_u=.92; i.primary_color_v=.12; i.secondary_color_u=.9; i.secondary_color_v=.2
    sub.commit_eyes_settings(c,e)
    log("saved",L.save_loaded_asset(c,False))
if 'look' in STEPS or 'skin' in STEPS:
    s=c.skin_settings; s.skin.u=.40; s.skin.v=.14; s.skin.roughness=1.06
    sub.commit_skin_settings(c,s)
if 'groom' in STEPS:
    col=c.internal_collection; inst=col.default_instance; keys={}
    for slot,(d,n,w) in GROOMS.items():
        f=find(n)
        try:
            k=col.try_add_item_from_wardrobe_item(slot,ue.load_asset(f)); inst.set_single_slot_selection(slot,k); ok=1; keys[slot]=(k,w); log(slot,f,ok)
        except Exception as ex: log(slot,f,'EXC',ex)
    try: inst.set_single_slot_selection('Outfits',ue.MetaHumanPaletteItemKey())      # no T-shirt: the djellaba is made in Blender
    except Exception as ex: log('outfit',ex)
    log('slots',[(str(d.selection.slot_name),str(d.selection.selected_item)[-90:]) for d in inst.get_slot_selection_data()])
    sub.assemble_for_preview(character=c)
    for slot,(k,w) in keys.items():
        ps=inst.get_instance_parameters(item_path=ue.MetaHumanPaletteItemPath(item_key=k)); 
        log(slot,'params',[str(p.name) for p in ps])
        for p in ps:
            v={'Melanin':.9 if slot!='Hair' else .85,'Redness':.12,'Whiteness':w}.get(str(p.name))
            if v is not None: p.set_float(value=v)
    log("saved",L.save_loaded_asset(c,False))
if 'cloud' in STEPS:
    p=ue.MetaHumanCharacterAutoRiggingRequestParams(); p.blocking=True; p.report_progress=False; p.rig_type=ue.MetaHumanRigType.JOINTS_ONLY; sub.request_auto_rigging(c,p); log('rig returned'); log("saved",L.save_loaded_asset(c,False))
if 'cloud' in STEPS or 'tex' in STEPS:
    for i in range(3):      # the texture server's name sometimes fails to resolve on this network
        t=ue.MetaHumanCharacterTextureRequestParams(); t.blocking=True; t.report_progress=False; sub.request_texture_sources(c,t); ok=sub.can_build_meta_human(c); log('textures try',i,'can build',ok)
        if ok: break
    log("saved",L.save_loaded_asset(c,False))
if 'build' in STEPS:
    b=ue.MetaHumanCharacterEditorBuildParameters(); b.pipeline_type=ue.MetaHumanDefaultPipelineType.CINEMATIC; b.absolute_build_path='/Game/People/Built'; b.common_folder_path='/Game/People/Common'; b.enable_wardrobe_item_validation=False
    try: sub.build_meta_human(character=c,params=b)
    except RuntimeError as ex: log('build warnings (harmless control rig links)',str(ex)[:120])
    ue.EditorLoadingAndSavingUtils.save_dirty_packages(False,True); log('built',[str(x) for x in L.list_assets('/Game/People/Built',True)][:60])
if sub.is_object_added_for_editing(c): sub.remove_object_to_edit(c)
log('MAN DONE')

"""One MetaHuman man for the alley (WHO=1, 2 or 3, described in men.json): base face, skin, eyes, hair and beard. MAN_STEPS=look,groom,cloud,build
look  = (re)create the character asset; skin = tone; groom = hair and beard; cloud = face rig + high-res skin (needs the saved Epic sign-in); build = game-ready assets."""
import unreal as ue, os, json
WHO=os.environ.get('WHO','1'); C=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'men.json')))[WHO]
STEPS=os.environ.get('MAN_STEPS','look').split(','); P='/Game/People/MH_Man'+WHO; PRESET='/MetaHumanCharacter/Optional/Presets/'+C['preset']
def log(*a): ue.log('MHT: '+' '.join(map(str,a)))
L=ue.EditorAssetLibrary; sub=ue.get_editor_subsystem(ue.MetaHumanCharacterEditorSubsystem)
G='/MetaHumanCharacter/Optional/Grooms/Bindings/'
GROOMS={'Hair':('Hair',C['hair'],0),'Beard':('Beards',C['beard'],0),'Mustache':('Mustaches',C['mustache'],0),'Eyebrows':('Eyebrows',C['brows'],0),'Eyelashes':('Eyelashes','WI_Eyelashes_S_Thin',0),'Peachfuzz':('Peachfuzz','WI_Peachfuzz_M_Thin',0)}      # colours are set on the built materials by ue_mh_export.py
GROOMS={k:v for k,v in GROOMS.items() if v[1]}; EMPTY=[k for k in ('Hair','Beard','Mustache') if k not in GROOMS]
def find(n):
    r=[str(a.package_name) for a in ue.AssetRegistryHelpers.get_asset_registry().get_assets_by_path('/MetaHumanCharacter/Optional/Grooms/Bindings',True) if str(a.asset_name)==n]; return r[0] if r else None
if 'look' in STEPS:
    if L.does_asset_exist(P): L.delete_asset(P)
    L.duplicate_asset(PRESET,P)
log('rigtypes',[x for x in dir(ue.MetaHumanRigType) if x.isupper()]); c=ue.load_asset(P); log('edit',sub.try_add_object_to_edit(c))
if 'look' in STEPS:
    e=c.eyes_settings
    for k in ('eye_right','eye_left'):
        eye=getattr(e,k); i=eye.iris; i.primary_color_u,i.primary_color_v=C['eyes']; i.secondary_color_u=.9; i.secondary_color_v=.2
    sub.commit_eyes_settings(c,e)
    log("saved",L.save_loaded_asset(c,False))
if 'look' in STEPS or 'skin' in STEPS:
    s=c.skin_settings; s.skin.u,s.skin.v=C['skin']; s.skin.roughness=1.06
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
    for slot in EMPTY:
        try: inst.set_single_slot_selection(slot,ue.MetaHumanPaletteItemKey())
        except Exception as ex: log(slot,'empty',ex)
    log('slots',[(str(d.selection.slot_name),str(d.selection.selected_item)[-90:]) for d in inst.get_slot_selection_data()])
    sub.assemble_for_preview(character=c)
    for slot,(k,w) in keys.items():
        ps=inst.get_instance_parameters(item_path=ue.MetaHumanPaletteItemPath(item_key=k)); 
        log(slot,'params',[str(p.name) for p in ps])
        for p in ps:
            v={'Melanin':.9 if slot!='Hair' else .85,'Redness':.12,'Whiteness':w}.get(str(p.name))
            if v is not None: p.set_float(value=v)
    log("saved",L.save_loaded_asset(c,False))
if 'cloud' in STEPS or 'tex' in STEPS:
    import time
    for i in range(6):      # this network sometimes fails to resolve Epic's servers, so ask again until the man is complete
        t=ue.MetaHumanCharacterTextureRequestParams(); t.blocking=True; t.report_progress=False
        try: sub.request_texture_sources(c,t)
        except Exception as ex: log('tex',str(ex)[:120])
        if 'cloud' in STEPS and not sub.can_build_meta_human(c):
            p=ue.MetaHumanCharacterAutoRiggingRequestParams(); p.blocking=True; p.report_progress=False; p.rig_type=ue.MetaHumanRigType.JOINTS_ONLY
            try: sub.request_auto_rigging(c,p)
            except Exception as ex: log('rig',str(ex)[:120])
        ok=sub.can_build_meta_human(c); log('textures and rig, try',i,'can build',ok)
        if ok: break
        time.sleep(20)
    log("saved",L.save_loaded_asset(c,False))
if 'build' in STEPS:
    b=ue.MetaHumanCharacterEditorBuildParameters(); b.pipeline_type=ue.MetaHumanDefaultPipelineType.CINEMATIC; b.absolute_build_path='/Game/People/Built'; b.common_folder_path='/Game/People/Common'; b.enable_wardrobe_item_validation=False
    try: sub.build_meta_human(character=c,params=b)
    except RuntimeError as ex: log('build warnings (harmless control rig links)',str(ex)[:120])
    ue.EditorLoadingAndSavingUtils.save_dirty_packages(False,True); log('built',[str(x) for x in L.list_assets('/Game/People/Built/MH_Man'+WHO,True)][:3])
if sub.is_object_added_for_editing(c): sub.remove_object_to_edit(c)
log('MAN DONE')

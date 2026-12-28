"""Exports the man's body, head and Epic's walk loop as FBX for the djellaba drape in Blender. Also greys his hair and beard."""
import unreal as ue, os, json
WHO=os.environ.get('WHO','1'); C=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'men.json')))[WHO]; WH,WB,WE=C['white']
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','people'); B='/Game/People/Built/MH_Man'+WHO+'/'; L=ue.EditorAssetLibrary
def log(*a): ue.log('MHT: '+' '.join(map(str,a)))
def ex(path,name,cls):
    o=ue.FbxExportOption(); o.set_editor_property('level_of_detail',False); o.set_editor_property('collision',False); o.set_editor_property('export_morph_targets',False); o.set_editor_property('ascii',False)
    t=ue.AssetExportTask(); t.object=ue.load_asset(path); t.filename=os.path.join(D,name); t.automated=True; t.prompt=False; t.replace_identical=True; t.exporter=cls(); t.options=o
    log(name,ue.Exporter.run_asset_export_task(t))
ex(B+'Body/SKM_MH_Man'+WHO+'_BodyMesh','man'+WHO+'_body.fbx',ue.SkeletalMeshExporterFBX); ex(B+'Face/SKM_MH_Man'+WHO+'_FaceMesh','man'+WHO+'_head.fbx',ue.SkeletalMeshExporterFBX)
import json
an=ue.load_asset('/MetaHumanCharacter/Optional/Animation/UEFNAnimPreset/Locomotion/AS_MH_Neutral_Walk_Loop_F'); X=ue.AnimPoseExtensions; o=ue.AnimPoseEvaluationOptions(); o.optional_skeletal_mesh=ue.load_asset(B+'Body/SKM_MH_Man'+WHO+'_BodyMesh'); o.should_retarget=True; o.extract_root_motion=False
names=None; F=[]
for i in range(0,121,2):
    p=X.get_anim_pose_at_time(an,i/30,o); names=names or [str(n) for n in X.get_bone_names(p)]; fr=[]
    for n in names:
        t=X.get_bone_pose(p,n,ue.AnimPoseSpaces.WORLD); l,q,k=t.translation,t.rotation,t.scale3d; fr.append([round(v,4) for v in(l.x,l.y,l.z)]+[round(v,6) for v in(q.x,q.y,q.z,q.w)])
    F.append(fr)
def row(t): l,q=t.translation,t.rotation; return [l.x,l.y,l.z,q.x,q.y,q.z,q.w]
p0=X.get_anim_pose_at_time(an,0,o); ref=[row(X.get_ref_bone_pose(p0,n,ue.AnimPoseSpaces.WORLD)) for n in names]
json.dump(dict(ref=ref,names=names,step=2/30,frames=F),open(os.path.join(D,'walk'+WHO+'.json'),'w')); r=names.index('root'); pe=names.index('pelvis'); hl=names.index('hand_l'); log('walk',len(names),[ (f[r][:3],f[pe][:3],f[hl][:3]) for f in F[:40:8]])
M=ue.MaterialEditingLibrary
for p in L.list_assets(B+'Grooms'):
    m=ue.load_asset(p)
    if isinstance(m,ue.MaterialInstanceConstant):
        k=m.get_name(); w=WB if 'Beard' in k or 'Mustache' in k else WH if 'Hair_S' in k else WE if 'Eyebrows' in k else 0
        names_=[str(n) for n in M.get_scalar_parameter_names(m)]
        if 'WhiteAmount' in names_: M.set_material_instance_scalar_parameter_value(m,'WhiteAmount',w); M.set_material_instance_scalar_parameter_value(m,'hairRedness',.12); M.set_material_instance_scalar_parameter_value(m,'hairMelanin',.86); M.update_material_instance(m); L.save_loaded_asset(m,False)
bp=ue.load_asset(B+'BP_MH_Man'+WHO); w=ue.get_editor_subsystem(ue.EditorActorSubsystem).spawn_actor_from_object(bp,ue.Vector(0,0,0))
log('comps',[(x.get_name(),x.get_class().get_name()) for x in w.get_components_by_class(ue.ActorComponent)])

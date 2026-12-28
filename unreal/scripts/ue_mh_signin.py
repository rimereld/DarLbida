"""Opens the Epic sign-in page and rigs the alley man with it. Run by 'Sign in to Epic.command'.
The sign-in itself happens in the browser, on Epic's own page. Unreal keeps it for later runs."""
import unreal as ue, time, os
P='/Game/People/MH_AlleyMan'; PRESET='/MetaHumanCharacter/Optional/Presets/Jorge'
MARK=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','Sbitar36Slice','Saved','mh_signin.txt')
def log(*a): ue.log('MHS: '+' '.join(map(str,a)))
def mark(s):
    log(s); open(MARK,'w').write(s)
L=ue.EditorAssetLibrary
if not L.does_asset_exist(P): L.duplicate_asset(PRESET,P)
c=ue.load_asset(P); sub=ue.get_editor_subsystem(ue.MetaHumanCharacterEditorSubsystem)
S={'t':time.time(),'n':0,'h':None}
def tick(dt):
    if time.time()-S['n']<3: return
    S['n']=time.time()
    if sub.can_build_meta_human(c):
        ue.unregister_slate_post_tick_callback(S['h'])
        sub.remove_object_to_edit(c); L.save_loaded_asset(c); mark('rigged'); ue.SystemLibrary.quit_editor()
    elif time.time()-S['t']>1500:
        ue.unregister_slate_post_tick_callback(S['h']); mark('timeout'); ue.SystemLibrary.quit_editor()
log('edit',sub.try_add_object_to_edit(c))
p=ue.MetaHumanCharacterAutoRiggingRequestParams(); p.blocking=False; p.report_progress=True; p.rig_type=ue.MetaHumanRigType.JOINTS_ONLY
mark('waiting for sign-in'); sub.request_auto_rigging(c,p)
S['h']=ue.register_slate_post_tick_callback(tick)

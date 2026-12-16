"""Local Fab animation compatibility test. Only run in the disposable FabLab."""
from pathlib import Path
import unreal as ue

if Path(ue.Paths.get_project_file_path()).name != "FabLab.uproject":
    raise RuntimeError("Use the local FabLab project")
lib = ue.EditorAssetLibrary
tools = ue.AssetToolsHelpers.get_asset_tools()
folder = "/Game/VaelMotion01"
base = "/Game/Characters/UEFN_Mannequin"
if lib.does_directory_exist(folder):
    raise FileExistsError(folder)
src = ue.load_asset(base+"/Meshes/SKM_UEFN_Mannequin")
rig = ue.load_asset(base+"/Rigs/IK_UEFN_Mannequin")
dst = ue.load_asset("/Game/Review/vael_basalt_014_06/Vael")
chains = dict(Root=("Vael","Vael"), Spine=("torso","torso"), Head=("head","head"))
for side,suffix in (("Left","_L"),("Right","_R")):
    chains[side+"Arm"] = ("shoulder"+suffix,"hand"+suffix)
    chains[side+"Leg"] = ("hip"+suffix,"foot"+suffix)
target = tools.create_asset("IK_Vael",folder,ue.IKRigDefinition,ue.IKRigDefinitionFactory())
c = ue.IKRigController.get_controller(target)
if not c.set_skeletal_mesh(dst) or not c.set_retarget_root("pelvis"):
    raise RuntimeError("Vael rig setup failed")
for name,(start,end) in chains.items():
    if str(c.add_retarget_chain(name,start,end,"None")) != name:
        raise ValueError(name)
rt = tools.create_asset("RTG_Vael",folder,ue.IKRetargeter,ue.IKRetargetFactory())
ctrl = ue.IKRetargeterController.get_controller(rt)
for side,asset,mesh in [(ue.RetargetSourceOrTarget.SOURCE,rig,src),(ue.RetargetSourceOrTarget.TARGET,target,dst)]:
    ctrl.set_ik_rig(side,asset)
    ctrl.set_preview_mesh(side,mesh)
if not ctrl.get_num_retarget_ops():
    ctrl.add_default_ops()
ctrl.auto_map_chains(ue.AutoMapChainType.EXACT,True)
for name in chains:
    if str(ctrl.get_source_chain(name))!=name:
        raise RuntimeError("Missing mapping "+name)
ue.log("FABLAB mapped "+str(len(chains)))
for item in (target,rt):
    if not lib.save_loaded_asset(item):
        raise RuntimeError("Cannot save local rig")
clips = [lib.find_asset_data(p) for p in lib.list_assets(base+"/Animations") if "M_Neutral_" in p]
if len(clips)!=8:
    raise ValueError(len(clips))
inputs = ue.IKRetargetBatchOperationInputs()
inputs.set_editor_properties(dict(assets_to_retarget=clips,source_mesh=src,target_mesh=dst,
    ik_retarget_asset=rt,prefix="Study_",target_path=folder,include_referenced_assets=False))
baked = ue.IKRetargetBatchOperation.run_batch_retarget(inputs)
ue.log("FABLAB returned "+str(len(baked)))
for item in baked:
    seq=item.get_asset()
    if seq.get_editor_property("skeleton")!=dst.get_editor_property("skeleton") or seq.get_play_length()<=0:
        raise RuntimeError("Unexpected result")
    lib.save_loaded_asset(seq,False)
    ue.log("FABLAB "+seq.get_name()+" "+str(seq.get_play_length()))
if len(baked)!=8:
    raise RuntimeError("Incomplete trial")

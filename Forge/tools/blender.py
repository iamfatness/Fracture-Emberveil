"""Run with Blender in background mode. Uses an empty scene in this isolated process."""
import bpy, json, hashlib, sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
out=root/'build'
report=json.loads((out/'report.json').read_text())
source=root/report['file']
if hashlib.sha256(source.read_bytes()).hexdigest()!=report['sha256']:
    raise RuntimeError('Source changed after validation')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps=30
bpy.ops.import_scene.gltf(filepath=str(source))
rig,=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
rig.name='Vael'
assert len(rig.data.bones)==report['bones']
for o in list(bpy.context.scene.objects):
    if o.type=='MESH' and o.find_armature()!=rig:
        bpy.data.objects.remove(o,do_unlink=True)
actions={a.name.split('_')[0]:a for a in bpy.data.actions}
assert set(report['clips'])<=set(actions)
for track in list(rig.animation_data.nla_tracks):
    rig.animation_data.nla_tracks.remove(track)
for name,action in actions.items():
    action.name=name
    action.use_fake_user=True
rig.animation_data.action=actions['Idle']
bpy.context.scene.frame_start=0
bpy.context.scene.frame_end=120
bpy.context.scene.frame_set(0)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Vael.blend'))
bpy.ops.export_scene.fbx(filepath=str(out/'Vael.fbx'),object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,path_mode='COPY',embed_textures=True)
# Include the skin so FBX retains the scaled head bind pose. Import clips as animation only in UE.
for name,act in actions.items():
    rig.animation_data.action=act
    bpy.context.scene.frame_end=round(act.frame_range[1])
    bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=True,bake_anim_simplify_factor=0,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False)
# Separate round-trip to check each interchange file.
for name in ['Vael',*actions]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(out/(name+'.fbx')))
    arm,=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
    assert len(arm.data.bones)==report['bones']
    if name=='Vael':
        assert any(o.type=='MESH' and o.find_armature()==arm for o in bpy.context.scene.objects)
    else:
        assert any(a.frame_range[1]-a.frame_range[0]>1 for a in bpy.data.actions)
    print('CHECKED',name)

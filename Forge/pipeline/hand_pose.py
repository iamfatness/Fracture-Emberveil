"""Bind each rigid plate to its joint and bake a one-second fist-to-open pose library."""
import bpy
from mathutils import Matrix, Vector


def matrix(values):
    return Matrix([values[i:i+4] for i in range(0,16,4)]).transposed()


def bake(obj, data, target):
    clip = target.with_name("Hold.fbx" if target.stem=="Clasp" else "Release.fbx")
    if clip.exists():
        raise FileExistsError(clip)
    names, parents = data["names"], data["parents"]
    bind = list(map(matrix,data["bind"]))
    if len(names)!=15 or len(data["frames"])!=31 or len(data["weights"])!=len(obj.data.vertices):
        raise ValueError("Unexpected glove topology")
    for poly in obj.data.polygons:
        poly.use_smooth = True
    obj.data.normals_split_custom_set_from_vertices(data["normals"])
    scene = bpy.context.scene
    scene.render.fps = 30
    scene.frame_start, scene.frame_end = 0,30
    rig = bpy.data.objects.new("GauntletRig",bpy.data.armatures.new("Hand"))
    scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for i,name in enumerate(names):
        bone = rig.data.edit_bones.new(name)
        bone.head = bind[i].translation
        bone.tail = bone.head + Vector((0,.025,0))
        if i:
            if not 0<=parents[i]<i:
                raise ValueError("Non-hierarchical joint")
            bone.parent = rig.data.edit_bones[names[parents[i]]]
    bpy.ops.object.mode_set(mode="OBJECT")
    for i,name in enumerate(names):
        indices = [v for v,w in enumerate(data["weights"]) if w==i]
        if not indices:
            raise ValueError(name)
        obj.vertex_groups.new(name=name).add(indices,1.,"REPLACE")
    obj.parent = rig
    obj.modifiers.new("Hand","ARMATURE").object = rig
    kwargs = dict(object_types={"ARMATURE","MESH"},add_leaf_bones=False,
                  mesh_smooth_type="FACE",colors_type="SRGB",use_mesh_modifiers=False)
    bpy.ops.export_scene.fbx(filepath=str(target.resolve()),bake_anim=False,**kwargs)
    for frame,transforms in enumerate(data["frames"]):
        delta = [matrix(t) @ b.inverted() for t,b in zip(transforms,bind,strict=True)]
        for i,name in enumerate(names):
            channel = rig.pose.bones[name]
            relative = delta[parents[i]].inverted() @ delta[i] if i else delta[i]
            channel.rotation_quaternion = relative.to_quaternion()
            channel.keyframe_insert("rotation_quaternion",frame=frame)
    worst = 0.
    for frame in range(31):
        scene.frame_set(frame)
        evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
        offsets = [matrix(t) @ b.inverted() for t,b in zip(data["frames"][frame],bind,strict=True)]
        for v in evaluated.data.vertices:
            expected = offsets[data["weights"][v.index]] @ obj.data.vertices[v.index].co
            worst = max(worst,(v.co-expected).length)
    print("Max joint deformation error (m)",worst)
    if worst>1e-5:
        raise ValueError("Hand pose mismatch")
    bpy.ops.export_scene.fbx(filepath=str(clip.resolve()),bake_anim=True,bake_anim_simplify_factor=0,
                             bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,**kwargs)

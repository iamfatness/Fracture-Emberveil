"""Check exported clip transforms against the packed source at 30 Hz."""
import hashlib
import json
import math
import sys
from pathlib import Path

import bpy


def sample(rig, frame):
    bpy.context.scene.frame_set(frame)
    result = {}
    for bone in rig.pose.bones:
        transform = rig.matrix_world @ bone.matrix
        location, rotation, scale = transform.decompose()
        if not all(math.isfinite(n) for n in (*location, *rotation, *scale)):
            raise ValueError(f"Nonfinite pose at {frame} on {bone.name}")
        result[bone.name] = location, rotation
    return result


def check(folder, destination):
    files = json.loads((folder / "review.json").read_text())["files"]
    root = folder / "build"
    for name in ("Vael.blend", "Run.fbx", "Walk.fbx", "Guard.fbx", "Jump.fbx", "Idle.fbx", "Sweep.fbx"):
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != files[name]:
            raise ValueError(f"Changed source {name}")
    bpy.ops.wm.open_mainfile(filepath=str(root / "Vael.blend"), use_scripts=False)
    rig, = [obj for obj in bpy.context.scene.objects if obj.type == "ARMATURE"]
    source = {}
    for action in bpy.data.actions:
        if action.name not in ("Run","Walk","Guard","Jump","Idle","Sweep"):
            raise ValueError("Unexpected clip")
        rig.animation_data.action = action
        source[action.name] = [sample(rig, i) for i in range(round(action.frame_range[1])+1)]
    if len(source) != 6:
        raise ValueError("Missing clip")
    report = {}
    for name, expected in source.items():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.render.fps = 30
        bpy.ops.import_scene.fbx(filepath=str(root / (name + ".fbx")), anim_offset=0)
        rig, = [obj for obj in bpy.context.scene.objects if obj.type == "ARMATURE"]
        if tuple(rig.animation_data.action.frame_range) != (0, len(expected)-1):
            raise ValueError(f"Clip length mismatch {name}")
        distance = angle = 0
        for frame, pose in enumerate(expected):
            actual = sample(rig, frame)
            if actual.keys() != pose.keys():
                raise ValueError(f"Bone mismatch {name}")
            for bone, (position, rotation) in pose.items():
                point, orientation = actual[bone]
                distance = max(distance, (position-point).length*1000)
                gap = math.degrees(rotation.rotation_difference(orientation).angle)
                angle = max(angle, min(gap, 360-gap))
        report[name] = {"frames": len(expected), "max_mm": distance, "max_degrees": angle}
    print(report)
    with destination.open("x") as output:
        json.dump(report, output, indent=2)
    if any(row["max_mm"] > 1 or row["max_degrees"] > .25 for row in report.values()):
        raise ValueError("Pose review needed")


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve(), Path(sys.argv[2]))

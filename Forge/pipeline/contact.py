"""Scan all sampled frames for cape intersections with limbs and ground."""
import argparse
import json
import hashlib
import math
from pathlib import Path

import bpy
from mathutils.bvhtree import BVHTree

from lod import open_source


def select(meshes, bones):
    parts = []
    for obj in meshes:
        groups = {g.index for g in obj.vertex_groups if g.name in bones}
        chosen = {v.index for v in obj.data.vertices if any(g.group in groups and g.weight > 0 for g in v.groups)}
        triangles = [t.vertices[:] for t in obj.data.loop_triangles if chosen.issuperset(t.vertices)]
        if triangles:
            indices = sorted({i for tri in triangles for i in tri})
            order = {i:j for j,i in enumerate(indices)}
            parts.append((obj, indices, [[order[i] for i in tri] for tri in triangles]))
    if not parts:
        raise ValueError(f"No surface for {bones}")
    return parts


def trees(parts, graph):
    for obj, indices, triangles in parts:
        obj = obj.evaluated_get(graph)
        verts = obj.data.vertices
        matrix = obj.matrix_world
        points = [matrix @ verts[i].co for i in indices]
        if any(not math.isfinite(c) for p in points for c in p):
            raise ValueError(f'Nonfinite deformed vertex on {obj.name}')
        yield min(p.z for p in points), BVHTree.FromPolygons(points, triangles, all_triangles=True)


def scan(path):
    scene, rig, meshes = open_source(path)
    cape = select(meshes, {"cape","tip"})
    targets = {
        region: select(meshes, {joint+"_"+side for joint in joints for side in ("L","R")})
        for region, joints in {"shoulders": ("shoulder",), "arms": ("elbow","hand"),
                               "legs": ("hip","knee","foot")}.items()
    }
    if {a.name for a in bpy.data.actions} != {"Walk","Run","Guard","Sweep","Idle","Jump"}:
        raise ValueError("Missing or unexpected clips")
    report = {}
    for action in bpy.data.actions:
        if action.frame_range[0] != 0 or action.frame_range[1] < 1:
            raise ValueError(f'Unexpected timeline for {action.name}')
        rig.animation_data.action = action
        collisions = {key:{} for key in targets}
        floors = []
        for frame in range(round(action.frame_range[1])+1):
            scene.frame_set(frame)
            graph = bpy.context.evaluated_depsgraph_get()
            cloth = list(trees(cape, graph))
            floors.append(min(z for z,_ in cloth))
            for key, parts in targets.items():
                hits = sum(len(a.overlap(b)) for _,b in trees(parts, graph) for _,a in cloth)
                if hits:
                    collisions[key][frame] = hits
        report[action.name] = {"frames":len(floors), "min_height_mm":round(1000*min(floors),2),
                               "floor_contacts":sum(z < 0 for z in floors),
                               "triangle_pairs":collisions}
        print(action.name, {k:len(v) for k,v in collisions.items()}, report[action.name]["min_height_mm"])
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("blend", type=Path)
    parser.add_argument("result", type=Path)
    parser.add_argument("--strict", action="store_true", help="Fail if any tested contact is detected")
    args = parser.parse_args()
    report = scan(args.blend.resolve())
    with args.result.open("x") as output:
        json.dump({"sha256":hashlib.sha256(args.blend.read_bytes()).hexdigest(),
                   "bpy":bpy.app.version_string, "clips":report}, output, indent=2)
    if args.strict and any(r["floor_contacts"] or any(r["triangle_pairs"].values()) for r in report.values()):
        raise SystemExit("Cape intersections require review")

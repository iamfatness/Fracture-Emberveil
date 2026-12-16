"""Run with bpy on the GLB produced by node tools/fixture.mjs --transitions."""
import argparse
import hashlib
import json
from pathlib import Path

import bpy
import numpy as np
from contact import select, trees
from lod import studio, point


def cape_metrics(cape):
    obj, indices, triangles = cape
    indices = np.array(indices)
    tris = np.array(triangles)
    edges = np.concatenate([tris[:,[0,1]], tris[:,[1,2]], tris[:,[2,0]]])
    def lengths(mesh):
        buf = np.empty(len(mesh.vertices)*3, dtype=np.float32)
        mesh.vertices.foreach_get('co', buf)
        points = buf.reshape(-1,3)[indices]
        return np.linalg.norm(points[edges[:,0]]-points[edges[:,1]],axis=1)
    rest = lengths(obj.data)
    if rest.min() < 1e-6:
        raise ValueError("Degenerate cape edge")
    def measure(graph):
        ratios = lengths(obj.evaluated_get(graph).data)/rest
        if not np.isfinite(ratios).all():
            raise ValueError("Nonfinite edge deformation")
        return float(ratios.min()), float(ratios.max())
    return measure


def scan(path, output, render):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = 60
    bpy.ops.import_scene.gltf(filepath=str(path))
    rig, = [o for o in scene.objects if o.type == "ARMATURE"]
    for track in list(rig.animation_data.nla_tracks):
        rig.animation_data.nla_tracks.remove(track)
    meshes = [o for o in scene.objects if o.type == "MESH" and o.find_armature() == rig]
    groups = {
        "cape":{"cape","tip"},
        "limbs":{joint+"_"+side for joint in ("shoulder","elbow","hand","hip","knee","foot") for side in ("L","R")},
        "shield":{"shield"},
        "free_arm":{"elbow_L","hand_L"},
    }
    parts = {k:select(meshes,bones) for k,bones in groups.items()}
    cape, = parts["cape"]
    measure = cape_metrics(cape)
    if {a.name for a in bpy.data.actions} != {"Forward","Left","Right"}:
        raise ValueError("Expected transition fixture")
    if render:
        studio(scene)
        scene.camera.data.ortho_scale = 3.1
    report = {}
    for action in sorted(bpy.data.actions,key=lambda a:a.name):
        rig.animation_data.action = action
        if tuple(action.frame_range) != (0,180):
            raise ValueError("Expected three seconds at 60 Hz")
        hits = {"cape":{}, "shield":{}}
        floors, ratios = [], []
        for frame in range(181):
            scene.frame_set(frame)
            graph = bpy.context.evaluated_depsgraph_get()
            regions = {k:list(trees(group, graph)) for k,group in parts.items()}
            floors.append(min(z for z,_ in regions["cape"]))
            ratios.append(measure(graph))
            for a,b in (("cape","limbs"), ("shield","free_arm")):
                pairs = sum(len(u.overlap(v)) for _,u in regions[a] for _,v in regions[b])
                if pairs:
                    hits[a][frame] = pairs
        stats = {"frames":len(floors),"min_height_mm":round(min(floors)*1000,2),
                 "min_ratio":min(v[0] for v in ratios),"max_ratio":max(v[1] for v in ratios),
                 "overlaps":hits}
        report[action.name] = stats
        print(action.name, stats,flush=True)
        if render and action.name in ("Forward","Right"):
            for frame in ((34,90,150) if action.name=="Forward" else (142,)):
                if action.name=="Right":
                    scene.camera.location = (3,4,2.5)
                    scene.camera.data.ortho_scale = 1.45

                    point(scene.camera, (0,0,1.3))
                scene.frame_set(frame)
                scene.render.filepath = str(output / f"{action.name}-{frame}.png")
                bpy.ops.render.render(write_still=True)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--render",action="store_true")
    args = parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    report = scan(args.source.resolve(), args.output.resolve(), args.render)
    (args.output/"transitions.json").write_text(json.dumps({
        "source":hashlib.sha256(args.source.read_bytes()).hexdigest(),
        "bpy":bpy.app.version_string,"sequences":report},indent=2))
    for name,row in report.items():
        if any(row["overlaps"].values()) or row["min_height_mm"] < 0:
            raise SystemExit(f"Surface contact in {name}")
        if row["min_ratio"] < .75 or row["max_ratio"] > 1.15:
            raise SystemExit(f"Excessive cape distortion in {name}")

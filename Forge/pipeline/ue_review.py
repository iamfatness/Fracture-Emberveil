"""Run in a disposable UE Editor test project with the Python plugin enabled."""
import hashlib
import json
import os
import re
from pathlib import Path

CLIPS = ("Idle", "Walk", "Run", "Jump", "Guard", "Sweep")


def verify(folder):
    manifest = json.loads((folder / "review.json").read_text())
    revision = manifest["revision"]
    if not re.fullmatch(r"vael-[a-z0-9-]{1,48}", revision) or manifest["status"] != "review-only":
        raise ValueError("Invalid review record")
    for name in ("Vael", *CLIPS):
        file = name + ".fbx"
        digest = hashlib.sha256((folder / "build" / file).read_bytes()).hexdigest()
        if manifest["files"].get(file) != digest:
            raise ValueError(f"Changed FBX {file}")
    return "/Game/Review/" + revision.replace("-", "_")


def run(folder):
    import unreal as ue
    target = verify(folder)
    if ue.EditorAssetLibrary.does_directory_exist(target):
        raise RuntimeError("Use a fresh review revision or test project")
    tools = ue.AssetToolsHelpers.get_asset_tools()

    def ingest(name, skeleton=None):
        task = ue.AssetImportTask()
        options = ue.FbxImportUI()
        options.automated_import_should_detect_type = False
        options.import_as_skeletal = True
        options.import_mesh = skeleton is None
        options.import_animations = skeleton is not None
        options.import_materials = options.import_textures = False
        options.create_physics_asset = False
        options.mesh_type_to_import = (ue.FBXImportType.FBXIT_SKELETAL_MESH if skeleton is None
                                       else ue.FBXImportType.FBXIT_ANIMATION)
        if skeleton is not None:
            options.skeleton = skeleton
        task.filename = str(folder / "build" / (name + ".fbx"))
        task.destination_path = target
        task.destination_name = name
        task.automated = task.save = True
        task.replace_existing = False
        task.options = options
        tools.import_asset_tasks([task])
        return [ue.load_asset(path) for path in task.imported_object_paths]

    mesh, = [obj for obj in ingest("Vael") if isinstance(obj, ue.SkeletalMesh)]
    skeleton = mesh.get_editor_property("skeleton")
    if not skeleton:
        raise RuntimeError("Missing skeleton")
    result = {"mesh": mesh.get_path_name(), "clips": {}, "status": "awaiting visual review"}
    for name in CLIPS:
        clip, = [obj for obj in ingest(name, skeleton) if isinstance(obj, ue.AnimSequence)]
        if clip.get_editor_property("skeleton") != skeleton or clip.get_play_length() <= 0:
            raise RuntimeError(f"Review {name} skeleton or length")
        result["clips"][name] = [clip.get_path_name(), clip.get_play_length()]
    (folder / "unreal-result.json").write_text(json.dumps(result, indent=2))


if __name__ == "__main__":
    run(Path(os.environ["VAEL_REVIEW"]).resolve())

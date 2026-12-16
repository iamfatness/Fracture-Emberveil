"""Run with the Python plugin in a disposable Development copy of Fracture."""
import json
import math
import os
import runpy
import tempfile
from pathlib import Path

# The Editor does not necessarily put this script's directory on sys.path.
INTAKE = runpy.run_path(str(Path(__file__).resolve().with_name("intake.py")))
SECONDS = {"Idle": 4.0, "Walk": 1.1, "Run": .75, "Jump": .7, "Guard": 1.6, "Sweep": .56}
CLIPS = tuple(SECONDS)


def verify(folder):
    manifest = json.loads((folder / "review.json").read_text(encoding="utf8"))
    provenance = folder / "provenance.json"
    record = json.loads(provenance.read_text(encoding="utf8"))
    INTAKE["validate"](record, folder / "candidate.glb")
    contract = INTAKE["CONTRACT"]
    sha = INTAKE["sha"]
    revision = record["revision"]
    if (manifest["revision"] != revision or folder.name != revision
            or manifest["status"] != "review-only" or manifest["source"] != record["sha256"]
            or manifest["provenance"] != sha(provenance) or manifest["contract"] != contract["version"]
            or tuple(contract["clips"]) != CLIPS):
        raise ValueError("Invalid review record")
    expected = {"Vael.blend", "Vael.fbx", *(name + ".fbx" for name in CLIPS)}
    if set(manifest["files"]) != expected:
        raise ValueError("Unexpected review outputs")
    for name in expected:
        path = folder / "build" / name
        if not path.stat().st_size or manifest["files"][name] != sha(path):
            raise ValueError(f"Empty or changed export {name}")
    return "/Game/Review/" + revision.replace("-", "_")


def publish(path, record):
    # Only reveal a complete JSON file to playback. Linking fails if a concurrent
    # run or an artist has already placed anything at this path.
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as staging:
        temp = Path(staging.name)
    try:
        temp.write_text(json.dumps(record, indent=2, allow_nan=False), encoding="utf8")
        os.link(temp, path)
    finally:
        temp.unlink()


def run(folder):
    import unreal as ue
    target = verify(folder)
    review_hash = INTAKE["sha"](folder / "review.json")
    result_path = folder / "unreal-result.json"
    saved = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_saved_dir()))
    playback = saved / "VaelReview.json"
    for path in (playback, result_path):
        if os.path.lexists(path):
            raise FileExistsError(path)
    if ue.EditorAssetLibrary.does_directory_exist(target):
        raise RuntimeError("Use a fresh review revision or test project")
    tools = ue.AssetToolsHelpers.get_asset_tools()

    def ingest(name, skeleton=None):
        task = ue.AssetImportTask()
        options = ue.FbxImportUI()
        options.automated_import_should_detect_type = False
        options.override_full_name = True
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
        assets = [ue.load_asset(path) for path in task.imported_object_paths]
        expected_type = ue.SkeletalMesh if skeleton is None else ue.AnimSequence
        obj, = [item for item in assets if isinstance(item, expected_type)]
        if obj.get_path_name() != f"{target}/{name}.{name}":
            raise RuntimeError(f"Unexpected object path for {name}")
        return obj

    mesh = ingest("Vael")
    skeleton = mesh.get_editor_property("skeleton")
    if not isinstance(skeleton, ue.Skeleton) or not skeleton.get_path_name().startswith(target + "/"):
        raise RuntimeError("Expected a fresh review skeleton")
    height = mesh.get_bounds().box_extent.z * 2
    if not 150 <= height <= 235:
        raise RuntimeError(f"Check Vael scale or up axis ({height} cm)")
    result = {"mesh": mesh.get_path_name(), "clips": {}, "status": "awaiting visual review",
              "heightCm": height, "revision": folder.name, "reviewSha256": review_hash}
    for name, expected in SECONDS.items():
        clip = ingest(name, skeleton)
        duration = clip.get_play_length()
        if (clip.get_editor_property("skeleton") != skeleton
                or not math.isclose(duration, expected, abs_tol=.05)):
            raise RuntimeError(f"Review {name} skeleton or length")
        result["clips"][name] = [clip.get_path_name(), duration]
    if verify(folder) != target or INTAKE["sha"](folder / "review.json") != review_hash:
        raise RuntimeError("Review changed during import")
    publish(result_path, result)
    publish(playback, {**result, "clips": {name: pair[0] for name, pair in result["clips"].items()}})


if __name__ == "__main__":
    run(Path(os.environ["VAEL_REVIEW"]).resolve())

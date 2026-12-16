"""Import an audited internal Basalt export into a disposable legacy-FBX UE project."""
import hashlib
import json
import math
import os
from pathlib import Path
import tempfile

TARGET = "/Game/Review/Basalt"
NAME = "BasaltCourt"
MESH = f"{TARGET}/{NAME}.{NAME}"
MINIMUM = (-1958, -1458, 0)
MAXIMUM = (1958, 1458, 902.8)
MATERIALS = 21
TEXTURES = 4


def digest(data):
    if not data:
        raise ValueError("Empty Basalt input")
    return hashlib.sha256(data).hexdigest()


def check_vector(actual, expected, label):
    if len(actual) != 3 or any(not math.isclose(x, y, abs_tol=1.0) for x, y in zip(actual, expected)):
        raise ValueError(f"Unexpected {label} in cm: {actual}")


def verify(folder):
    """Verify the GLB and FBX against both local records. Return their SHA-256 digests."""
    dcc = folder / "DCC"
    manifest_bytes = (folder / "Basalt.json").read_bytes()
    audit_bytes = (dcc / "audit.json").read_bytes()
    manifest = json.loads(manifest_bytes)
    audit = json.loads(audit_bytes)
    source = digest((folder / "Basalt.glb").read_bytes())
    fbx = digest((dcc / "Basalt.fbx").read_bytes())
    if (manifest["status"] != "internal-review" or manifest["units"] != "metres"
            or manifest["sha256"] != source or audit["source"] != source
            or audit["files"]["Basalt.fbx"] != fbx):
        raise ValueError("Unverified Basalt source or export")
    if (manifest["materials"] != MATERIALS or manifest["triangles"] <= 0
            or audit["glb"]["assignments"] != audit["fbx"]["assignments"]
            or len(set(audit["glb"]["assignments"].values())) != TEXTURES):
        raise ValueError("Unexpected Basalt geometry or texture assignments")
    # Source GLB is Y-up while both DCC audits and Unreal are Z-up.
    lower, upper = manifest["bounds"]
    for (x, y, z), expected in ((lower, MINIMUM), (upper, MAXIMUM)):
        check_vector([100*x, 100*z, 100*y], expected, "GLB bounds")
    for kind in ("glb", "fbx"):
        item = audit[kind]
        if (item["materials"] != MATERIALS or item["textures"] != TEXTURES
                or item["triangles"] != manifest["triangles"]):
            raise ValueError(f"Inconsistent {kind} audit")
        check_vector([100*x for x in item["minimum"]], MINIMUM, kind + " minimum")
        check_vector([100*x for x in item["maximum"]], MAXIMUM, kind + " maximum")
    return {"source": source, "fbx": fbx, "audit": digest(audit_bytes), "manifest": digest(manifest_bytes)}


def inspect_mesh(ue, mesh):
    if mesh.get_path_name() != MESH:
        raise RuntimeError(f"Unexpected mesh path {mesh.get_path_name()}")
    bounds = mesh.get_bounds()
    dimensions = [2 * getattr(bounds.box_extent, axis) for axis in "xyz"]
    origin = [getattr(bounds.origin, axis) for axis in "xyz"]
    check_vector(dimensions, [b-a for a, b in zip(MINIMUM, MAXIMUM)], "mesh dimensions")
    check_vector(origin, [(a+b)/2 for a, b in zip(MINIMUM, MAXIMUM)], "bounds origin")
    # Python commandlets may have no initialized editor subsystem.
    subsystem = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
    if subsystem is None:
        subsystem = ue.get_default_object(ue.StaticMeshEditorSubsystem)
    if subsystem.get_simple_collision_count(mesh) != 0:
        raise RuntimeError("Unexpected simple collision on visual mesh")
    slots = mesh.get_editor_property("static_materials")
    if len(slots) != MATERIALS:
        raise RuntimeError(f"Expected {MATERIALS} materials, found {len(slots)}")
    textures = set()
    for slot in slots:
        material = slot.get_editor_property("material_interface")
        if not material or not material.get_path_name().startswith(TARGET + "/"):
            raise RuntimeError("Missing or external material")
        if isinstance(material, ue.MaterialInstanceConstant):
            used = [param.get_editor_property("parameter_value")
                    for param in material.get_editor_property("texture_parameter_values")]
        else:
            used = ue.MaterialEditingLibrary.get_used_textures(material)
        for texture in used:
            if not texture:
                raise RuntimeError("Empty court texture parameter")
            path = texture.get_path_name()
            if path.startswith(TARGET + "/"):
                textures.add(path)
    if len(textures) != TEXTURES:
        raise RuntimeError(f"Expected {TEXTURES} imported textures, found {len(textures)}")
    return {"mesh": MESH, "dimensionsCm": dimensions, "originCm": origin,
            "materials": len(slots), "textures": len(textures), "status": "internal-review"}


def publish(path, receipt):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as staging:
        temp = Path(staging) / path.name
        temp.write_text(json.dumps(receipt, indent=2, allow_nan=False), encoding="utf8")
        os.link(temp, path)  # Atomic publication without replacing an existing receipt.


def run(folder):
    import unreal as ue
    hashes = verify(folder)
    saved = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_saved_dir()))
    receipt = saved / "CourtReview.json"
    if os.path.lexists(receipt):
        raise FileExistsError(receipt)
    if ue.EditorAssetLibrary.does_directory_exist(TARGET) or ue.EditorAssetLibrary.does_asset_exist(MESH):
        raise RuntimeError("Use a fresh project for Basalt review")
    options = ue.FbxImportUI()
    options.set_editor_property("automated_import_should_detect_type", False)
    options.set_editor_property("mesh_type_to_import", ue.FBXImportType.FBXIT_STATIC_MESH)
    options.set_editor_property("import_as_skeletal", False)
    options.set_editor_property("import_mesh", True)
    options.set_editor_property("import_animations", False)
    options.set_editor_property("import_materials", True)
    options.set_editor_property("import_textures", True)
    options.set_editor_property("override_full_name", True)
    data = options.get_editor_property("static_mesh_import_data")
    data.set_editor_property("combine_meshes", True)
    data.set_editor_property("auto_generate_collision", False)
    data.set_editor_property("transform_vertex_to_absolute", True)
    task = ue.AssetImportTask()
    task.filename = str(folder / "DCC" / "Basalt.fbx")
    task.destination_path = TARGET
    task.destination_name = NAME
    task.automated = task.save = True
    task.replace_existing = False
    task.options = options
    ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    objects = [ue.load_asset(path) for path in task.imported_object_paths]
    mesh, = [obj for obj in objects if isinstance(obj, ue.StaticMesh)]
    result = inspect_mesh(ue, mesh)
    if hashes != verify(folder):
        raise RuntimeError("Basalt inputs changed during import")
    publish(receipt, {**hashes, **result})


if __name__ == "__main__":
    run(Path(os.environ["COURT_REVIEW"]).resolve())

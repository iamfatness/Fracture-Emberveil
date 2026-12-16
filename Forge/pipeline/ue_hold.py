"""Import the equipped pose on the original articulated hand skeleton."""
from pathlib import Path


def run():
    import unreal as ue
    root = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
    target = "/Game/Review/Hand"
    if ue.EditorAssetLibrary.does_asset_exist(target+"/Hold"):
        raise RuntimeError("Hold already exists")
    skeleton = ue.load_asset(target+"/Palm").get_editor_property("skeleton")
    task = ue.AssetImportTask()
    task.filename = str(root/"Input/Hold.fbx")
    task.destination_path = target
    task.destination_name = "Hold"
    task.automated = task.save = True
    options = ue.FbxImportUI()
    options.automated_import_should_detect_type = False
    options.override_full_name = True
    options.import_as_skeletal = True
    options.import_mesh = False
    options.import_animations = True
    options.import_materials = options.import_textures = False
    options.create_physics_asset = False
    options.mesh_type_to_import = ue.FBXImportType.FBXIT_ANIMATION
    options.skeleton = skeleton
    task.options = options
    ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    clip = ue.load_asset(target+"/Hold")
    if not clip or clip.get_editor_property("skeleton")!=skeleton or abs(clip.get_play_length()-1)>.025:
        raise ValueError("Unexpected equipped hand skeleton or length")
    ue.log("Equipped hand animation verified")


if __name__=="__main__":
    run()

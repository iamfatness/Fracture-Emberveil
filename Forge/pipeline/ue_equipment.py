"""Import the original sun equipment in an isolated development project."""
from pathlib import Path
import os


def run():
    import unreal as ue
    source = Path(os.environ["COURT_EQUIPMENT"])
    arc = (source/"DawnArc.fbx").is_file()
    target = "/Game/Review/Solar" if arc else "/Game/Review/Equipment"
    fan=(source/"FanHub.fbx").is_file()
    if fan: target="/Game/Review/Fan"
    if ue.EditorAssetLibrary.does_directory_exist(target):
        raise FileExistsError(target)
    items = (("DawnArc",139),) if arc else (("SunEdge",108),("SunCrest",126))
    if fan: items=(("FanHub",32),("FanLeaf",50))
    for name, height in items:
        task = ue.AssetImportTask()
        task.filename = str(source / (name+".fbx"))
        task.destination_path = target
        task.destination_name = name
        task.automated = task.save = True
        ui = ue.FbxImportUI()
        ui.automated_import_should_detect_type = False
        ui.mesh_type_to_import = ue.FBXImportType.FBXIT_STATIC_MESH
        ui.import_as_skeletal = False
        ui.import_mesh = ui.override_full_name = True
        ui.import_materials = ui.import_textures = False
        data = ui.get_editor_property("static_mesh_import_data")
        data.set_editor_property("combine_meshes", True)
        data.set_editor_property("auto_generate_collision", False)
        data.set_editor_property("vertex_color_import_option", ue.VertexColorImportOption.REPLACE)
        task.options = ui
        ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        mesh, = [ue.load_asset(p) for p in task.imported_object_paths]
        bounds = mesh.get_bounds()
        ue.log("Equipment " + name + " " + str(bounds))
        if mesh.get_path_name()!=f"{target}/{name}.{name}" or abs(bounds.box_extent.z*2-height)>6:
            raise ValueError("Unexpected equipment dimensions or asset path")


if __name__=="__main__":
    run()

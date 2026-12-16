"""Import the vertex-painted review grip with no gameplay collision."""
from pathlib import Path


def run():
    import unreal as ue
    root = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
    tools = ue.AssetToolsHelpers.get_asset_tools()
    lib = ue.MaterialEditingLibrary
    target = "/Game/Review/Grip"
    if ue.EditorAssetLibrary.does_directory_exist(target):
        raise RuntimeError("Use a fresh grip review folder")
    task = ue.AssetImportTask()
    task.filename = str(root / "Input/Grip.fbx")
    task.destination_path = target
    task.destination_name = "Grip"
    task.automated = task.save = True
    options = ue.FbxImportUI()
    options.automated_import_should_detect_type = False
    options.mesh_type_to_import = ue.FBXImportType.FBXIT_STATIC_MESH
    options.import_as_skeletal = False
    options.import_mesh = True
    options.import_materials = options.import_textures = False
    options.override_full_name = True
    data = options.get_editor_property("static_mesh_import_data")
    data.set_editor_property("combine_meshes", True)
    data.set_editor_property("auto_generate_collision", False)
    data.set_editor_property("vertex_color_import_option", ue.VertexColorImportOption.REPLACE)
    task.options = options
    tools.import_asset_tasks([task])
    mesh, = [ue.load_asset(path) for path in task.imported_object_paths]
    if mesh.get_path_name() != target+"/Grip.Grip":
        raise RuntimeError("Grip path mismatch")
    m = tools.create_asset("M_Grip", target, ue.Material, ue.MaterialFactoryNew())
    v = lib.create_material_expression(m, ue.MaterialExpressionVertexColor, -300, 0)
    linear = lib.create_material_expression(m, ue.MaterialExpressionPower, -220, 0)
    linear.set_editor_property("const_exponent", 2.2)
    dark = lib.create_material_expression(m, ue.MaterialExpressionMultiply, -100, 0)
    dark.set_editor_property("const_b", .36)
    if not (lib.connect_material_expressions(v, "", linear, "Base")
            and lib.connect_material_expressions(linear, "", dark, "A")
            and lib.connect_material_property(dark, "", ue.MaterialProperty.MP_BASE_COLOR)):
        raise RuntimeError("Grip color conversion failed")
    if not ue.EditorAssetLibrary.save_loaded_asset(m, False):
        raise RuntimeError("Grip material save failed")
    ue.log("Grip bounds " + str(mesh.get_bounds()))


if __name__ == "__main__":
    run()

"""Import the optional first-person joint rig and pose animation in an isolated review."""
from pathlib import Path


def run():
    import unreal as ue
    root = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
    target = "/Game/Review/Hand"
    tools = ue.AssetToolsHelpers.get_asset_tools()
    if ue.EditorAssetLibrary.does_directory_exist(target):
        raise RuntimeError("Use a fresh hand folder")

    def ingest(name, skeleton=None):
        task = ue.AssetImportTask()
        task.filename = str(root/"Input"/(name+".fbx"))
        task.destination_path = target
        task.destination_name = name
        task.automated = task.save = True
        options = ue.FbxImportUI()
        options.automated_import_should_detect_type = False
        options.override_full_name = True
        options.import_as_skeletal = True
        options.import_mesh = skeleton is None
        options.import_animations = skeleton is not None
        options.import_materials = options.import_textures = False
        options.create_physics_asset = False
        if skeleton is None:
            options.mesh_type_to_import = ue.FBXImportType.FBXIT_SKELETAL_MESH
            data = options.get_editor_property("skeletal_mesh_import_data")
            data.set_editor_property("vertex_color_import_option",ue.VertexColorImportOption.REPLACE)
        else:
            options.mesh_type_to_import = ue.FBXImportType.FBXIT_ANIMATION
            options.skeleton = skeleton
        task.options = options
        tools.import_asset_tasks([task])
        assets = [ue.load_asset(path) for path in task.imported_object_paths]
        expected = ue.SkeletalMesh if skeleton is None else ue.AnimSequence
        obj, = [item for item in assets if isinstance(item,expected)]
        if obj.get_path_name()!=f"{target}/{name}.{name}":
            raise ValueError(obj.get_path_name())
        return obj

    mesh = ingest("Palm")
    skeleton = mesh.get_editor_property("skeleton")
    clip = ingest("Release",skeleton)
    if clip.get_editor_property("skeleton")!=skeleton or abs(clip.get_play_length()-1)>.025:
        raise ValueError("Incorrect motion")
    lib = ue.MaterialEditingLibrary
    m = tools.create_asset("M_Hand",target,ue.Material,ue.MaterialFactoryNew())
    m.set_editor_property("used_with_skeletal_mesh",True)
    v = lib.create_material_expression(m,ue.MaterialExpressionVertexColor,-300,0)
    linear = lib.create_material_expression(m,ue.MaterialExpressionPower,-200,0)
    linear.set_editor_property("const_exponent",2.2)
    dark = lib.create_material_expression(m,ue.MaterialExpressionMultiply,-100,0)
    dark.set_editor_property("const_b",.4)
    if not (lib.connect_material_expressions(v,"",linear,"Base")
            and lib.connect_material_expressions(linear,"",dark,"A")
            and lib.connect_material_property(dark,"",ue.MaterialProperty.MP_BASE_COLOR)):
        raise ValueError("Color wiring")
    for prop,value in ((ue.MaterialProperty.MP_METALLIC,.32),(ue.MaterialProperty.MP_ROUGHNESS,.41)):
        c = lib.create_material_expression(m,ue.MaterialExpressionConstant,-100,200)
        c.set_editor_property("r",value)
        if not lib.connect_material_property(c,"",prop):
            raise ValueError("Finish wiring")
    if not ue.EditorAssetLibrary.save_loaded_asset(m,False):
        raise ValueError("Material save")
    ue.log("Articulated palm ready " + str(mesh.get_bounds()))


if __name__=="__main__":
    run()

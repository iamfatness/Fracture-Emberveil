"""Build display-only review materials from the verified character atlas and Basalt sky."""
from pathlib import Path


def run():
    import unreal as ue
    root = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
    tools = ue.AssetToolsHelpers.get_asset_tools()
    lib = ue.MaterialEditingLibrary
    target = "/Game/Review/Finish"
    if ue.EditorAssetLibrary.does_directory_exist(target):
        raise RuntimeError("Use a fresh surface review folder")

    def make(name, sky=False):
        task = ue.AssetImportTask()
        task.filename = str(root / "Input" / (name + (".png" if sky else ".jpg")))
        task.destination_path = target
        task.automated = task.save = True
        tools.import_asset_tasks([task])
        texture, = [ue.load_asset(path) for path in task.imported_object_paths]
        material = tools.create_asset("M_" + name, target, ue.Material, ue.MaterialFactoryNew())
        node = lib.create_material_expression(material, ue.MaterialExpressionTextureSample, -320, 0)
        node.set_editor_property("texture", texture)
        if not sky:
            material.set_editor_property("used_with_skeletal_mesh", True)
        if sky:
            material.set_editor_property("two_sided", True)
            material.set_editor_property("shading_model", ue.MaterialShadingModel.MSM_UNLIT)
            uv = lib.create_material_expression(material, ue.MaterialExpressionCustom, -620, 0)
            uv.set_editor_property("output_type", ue.CustomMaterialOutputType.CMOT_FLOAT2)
            uv.set_editor_property("code", """
float3 dir = -Parameters.CameraVector;
float t = asin(clamp(dir.y / max(length(dir.xy),0.0001),-1.,1.));
float u = .5 + t / 3.14159265 + sin(2.*t) / 12.5663706;
float v = .72 - 1.15 * dir.z / max(length(dir.xy),0.001);
return float2(saturate(u),clamp(v,.003,.997));""")
            if not lib.connect_material_expressions(uv, "", node, "UVs"):
                raise RuntimeError("Sky UV connection failed")
        prop = ue.MaterialProperty.MP_EMISSIVE_COLOR if sky else ue.MaterialProperty.MP_BASE_COLOR
        pin = "RGB"
        if not sky:
            v = lib.create_material_expression(material, ue.MaterialExpressionVertexColor, -320, 240)
            mul = lib.create_material_expression(material, ue.MaterialExpressionMultiply, -120, 0)
            if not (lib.connect_material_expressions(node, "RGB", mul, "A")
                    and lib.connect_material_expressions(v, "", mul, "B")):
                raise RuntimeError("Armor vertex color connection failed")
            node, pin = mul, ""
        if not lib.connect_material_property(node, pin, prop):
            raise RuntimeError("Review texture connection failed")
        # The review game compiles shaders on its first rendered load.
        if not ue.EditorAssetLibrary.save_loaded_asset(material, False):
            raise RuntimeError("Material save failed")
        return material

    make("Horizon", True)
    make("VaelAtlas")


if __name__ == "__main__":
    run()

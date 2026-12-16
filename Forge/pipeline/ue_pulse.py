"""Generate Sera's emissive focus and pulse surface in an existing review."""
import unreal as ue


def build():
    target = "/Game/Review/Sera"
    if ue.EditorAssetLibrary.does_asset_exist(target+"/M_Pulse"):
        raise FileExistsError("M_Pulse")
    lib = ue.MaterialEditingLibrary
    mat = ue.AssetToolsHelpers.get_asset_tools().create_asset(
        "M_Pulse",target,ue.Material,ue.MaterialFactoryNew())
    mat.set_editor_property("shading_model",ue.MaterialShadingModel.MSM_UNLIT)
    dye = lib.create_material_expression(mat,ue.MaterialExpressionVectorParameter,-600,0)
    dye.set_editor_property("parameter_name","Color")
    dye.set_editor_property("default_value",ue.LinearColor(.04,.8,1,1))
    uv = lib.create_material_expression(mat,ue.MaterialExpressionTextureCoordinate,-600,240)
    shader = lib.create_material_expression(mat,ue.MaterialExpressionCustom,-280,0)
    shader.set_editor_property("output_type",ue.CustomMaterialOutputType.CMOT_FLOAT3)
    links = [("Dye",dye),("Coord",uv)]
    pins = []
    for name,_ in links:
        pin = ue.CustomInput()
        pin.set_editor_property("input_name",name)
        pins.append(pin)
    shader.set_editor_property("inputs",pins)
    shader.set_editor_property("code","""
float wave=sin(12.56637*Coord.x);
float bandDistance=abs(Coord.y-.5-.21*wave);
float rim=1-smoothstep(.012,.036,bandDistance);
float spark=pow(abs(cos(25.13274*Coord.x)),14)*pow(abs(sin(6.28318*Coord.y)),8);
return Dye.rgb*(.18+.52*abs(wave)+spark*3.)+float3(2.8,1.34,.35)*rim;
""")
    for name,node in links:
        if not lib.connect_material_expressions(node,"",shader,name):
            raise RuntimeError(name)
    if not lib.connect_material_property(shader,"",ue.MaterialProperty.MP_EMISSIVE_COLOR):
        raise RuntimeError("Emissive")
    if not ue.EditorAssetLibrary.save_loaded_asset(mat,False):
        raise RuntimeError("M_Pulse")


if __name__=="__main__":
    build()

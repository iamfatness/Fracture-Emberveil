"""Make view-relative enamel and cloth variants from the original Vael atlas."""
def run():
    import unreal as ue
    tools = ue.AssetToolsHelpers.get_asset_tools()
    lib = ue.MaterialEditingLibrary
    atlas = ue.load_asset("/Game/Review/Finish/VaelAtlas.VaelAtlas")
    target = "/Game/Review/Livery"
    if not atlas or ue.EditorAssetLibrary.does_directory_exist(target):
        raise RuntimeError("Expected the review atlas and an unused Livery folder")
    for role, enamel, cloth in (
            ("Ally", "0.018,0.37,0.62", "0.008,0.125,0.30"),
            ("Rival", "0.69,0.044,0.022", "0.30,0.009,0.027")):
        mat = tools.create_asset("M_" + role, target, ue.Material, ue.MaterialFactoryNew())
        mat.set_editor_property("used_with_skeletal_mesh", True)
        # The cloak and trim are open sheets in the source rig.
        mat.set_editor_property("two_sided", True)

        def node(cls, y):
            return lib.create_material_expression(mat, cls, -550, y)
        tex = node(ue.MaterialExpressionTextureSample, 0)
        tex.set_editor_property("texture", atlas)
        uv = node(ue.MaterialExpressionTextureCoordinate, 280)
        vertex = node(ue.MaterialExpressionVertexColor, 450)
        paint = lib.create_material_expression(mat, ue.MaterialExpressionCustom, -240, 0)
        paint.set_editor_property("output_type", ue.CustomMaterialOutputType.CMOT_FLOAT3)
        pins = [("Pigment", tex, "RGB"), ("Coord", uv, ""), ("Dye", vertex, "")]
        inputs = []
        for key, _, _ in pins:
            entry = ue.CustomInput()
            entry.set_editor_property("input_name", key)
            inputs.append(entry)
        paint.set_editor_property("inputs", inputs)
        # The upper left quadrant is reserved for face and hair. Keep warm metallic trim.
        paint.set_editor_property("code", """
float3 c = Pigment.rgb;
float light = dot(c, float3(.2126,.7152,.0722));
float plate = step(.50,Coord.x) * (1.-step(.50,Coord.y));
float ivory = smoothstep(.22,.59,c.b/max(c.r,.01));
float textile = step(.50,Coord.y)*smoothstep(.016,.095,c.b-max(c.r,c.g));
float3 armor = lerp(.43*c, float3(ENAMEL)*(.12+.58*light),plate*ivory);
float3 cloth = float3(CLOTH)*(.18+1.5*c.b);
// Three vertex-painted sections have no UVs. Sampling the atlas corner
// on those sections turns white hair and gold metal brown.
float3 paint = pow(saturate(Dye.rgb),2.2);
float painted = step(.002,length(Dye.rgb-float3(1.,1.,1.)));
return lerp(lerp(armor,cloth,textile),.46*paint,painted);
""".replace("ENAMEL", enamel).replace("CLOTH", cloth))
        for key, source, pin in pins:
            if not lib.connect_material_expressions(source, pin, paint, key):
                raise RuntimeError("Cannot connect " + key)
        if not lib.connect_material_property(paint, "", ue.MaterialProperty.MP_BASE_COLOR):
            raise RuntimeError("Cannot connect livery")
        if not ue.EditorAssetLibrary.save_loaded_asset(mat, False):
            raise RuntimeError("Livery save failed")


if __name__ == "__main__":
    run()

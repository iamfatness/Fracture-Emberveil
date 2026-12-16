"""Keep very close friendly bodies readable at the edges of the player's view."""


def build(base, target):
    import unreal as ue
    assets = ue.EditorAssetLibrary
    lib = ue.MaterialEditingLibrary
    if assets.does_asset_exist(target):
        raise RuntimeError("Expected an unused close ally material path")
    mat = assets.duplicate_asset(base, target)
    if not mat:
        raise RuntimeError("Missing base material for " + target)
    mat.set_editor_property("blend_mode", ue.BlendMode.BLEND_MASKED)
    mat.set_editor_property("opacity_mask_clip_value", .5)
    mask = lib.create_material_expression(mat, ue.MaterialExpressionCustom, -200, 1260)
    mask.set_editor_property("output_type", ue.CustomMaterialOutputType.CMOT_FLOAT1)
    pins = [("Viewport", ue.MaterialExpressionScreenPosition),
            ("Extent", ue.MaterialExpressionViewSize),
            ("DepthCM", ue.MaterialExpressionPixelDepth)]
    inputs = []
    for key, _ in pins:
        port = ue.CustomInput()
        port.set_editor_property("input_name", key)
        inputs.append(port)
    mask.set_editor_property("inputs", inputs)
    # All layers of an ally use the same threshold at a given screen pixel.
    # This also keeps several allies from filling each other's gaps.
    mask.set_editor_property("code", """
#if SHADOW_DEPTH_SHADER
return 1.;
#else
float2 uv = Viewport.xy;
float2 size = max(Extent.xy,1.);
float2 delta = (uv-.5)*size/size.y;
float radius = length(delta);
float nearBody = 1.-smoothstep(170.,310.,DepthCM);
// A narrow clear center and a broad translucent shoulder preserve
// one continuous silhouette when a teammate steps across the camera.
float opening = 1.-.24*smoothstep(.038,.17,radius)-.76*smoothstep(.245,.76,radius);
float2 cell = floor(uv*size);
float threshold = frac(52.982 * frac(dot(cell,float2(.06711056,.00583715))));
return step(nearBody*opening,threshold);
#endif
""")
    for i, (key, cls) in enumerate(pins):
        source = lib.create_material_expression(mat, cls, -550, 1180+i*155)
        if not lib.connect_material_expressions(source, "", mask, key):
            raise RuntimeError("Cannot connect " + key)
    if not lib.connect_material_property(mask, "", ue.MaterialProperty.MP_OPACITY_MASK):
        raise RuntimeError("Cannot attach ally mask")
    if not assets.save_loaded_asset(mat, False):
        raise RuntimeError("Cannot save close ally material")


if __name__ == "__main__":
    import os
    if os.environ.get("COURT_ALLY_GEAR")=="1":
        build("/Game/Review/Hand/M_Hand", "/Game/Review/Livery/M_AllyArc")
    else:
        build("/Game/Review/Livery/M_Ally", "/Game/Review/Livery/M_AllyClose")

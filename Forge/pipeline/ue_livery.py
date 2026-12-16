"""Make view-relative enamel and cloth variants from the original Vael atlas."""
import hashlib
from pathlib import Path


def has_portrait(atlas):
    # The facial coordinates below apply only to the known painted sheet.
    return hashlib.sha256(atlas).hexdigest() == "834f187e39fc9013b5effae594eac11d1308e74452f83c617609a3113c7f0b40"


def run():
    import unreal as ue
    root = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
    portrait = has_portrait((root/"Input"/"VaelAtlas.jpg").read_bytes())
    if not portrait:
        ue.log_warning("Unknown portrait layout. Skipping Vael face and eye accents.")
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
        normal = node(ue.MaterialExpressionPixelNormalWS, 600)
        pins = [("Pigment", tex, "RGB"), ("Coord", uv, ""), ("Dye", vertex, ""), ("Facing", normal, "")]
        # These landmarks are in the 1024 square 014-06 atlas. Limit the eye
        # accent to the portrait and fade it at long range to avoid sparkle.
        common = """
float3 c = Pigment.rgb;
float light = dot(c, float3(.2126,.7152,.0722));
float painted = step(.002,length(Dye.rgb-float3(1.,1.,1.)));
float3 paint = pow(saturate(Dye.rgb),2.2);
float face = PORTRAIT;
float2 px = Coord.xy*1024.;
float2 eye = float2(abs(px.x-269.)-98.,px.y-124.);
eye.y += .085*eye.x;
float focus = 1.-smoothstep(13.,35.,max(fwidth(px.x),fwidth(px.y)));
float socket = face*(1.-smoothstep(.5,1.,length(eye/float2(70.,39.))));
float lid = 1.-smoothstep(5.,15.,abs(eye.y)+.08*abs(eye.x));
float iris = face*focus*lid*(1.-smoothstep(7.,20.,abs(eye.x)));
float plate = step(.5,Coord.x)*(1.-step(.5,Coord.y));
float ivory = smoothstep(.22,.59,c.b/max(c.r,.01));
float textile = step(.50,Coord.y)*smoothstep(.016,.095,c.b-max(c.r,c.g));
// The warm crown locks in Web/face.js use #fff5dc. Their red/blue
// difference otherwise places them in the same band as pale gold.
float warmLock = 1.-smoothstep(.02,.08,length(paint-float3(1.,.913,.716)));
float coolLock = smoothstep(.38,.65,paint.b)*smoothstep(.035,.11,paint.b-paint.r);
float hair = painted*max(warmLock,coolLock);
float gold = lerp((1.-face)*(1.-ivory)*smoothstep(.04,.25,c.r),
                  smoothstep(.07,.32,paint.r-paint.b),painted)*(1.-hair);
float metal = saturate(gold+.35*plate*ivory*(1.-painted));
"""
        common = common.replace("PORTRAIT", "(1.-painted)*(1.-step(.5,max(Coord.x,Coord.y)))" if portrait else "0.")
        colors = """
float3 armor = lerp(.43*c, float3(ENAMEL)*(.10+.62*light),plate*ivory);
float3 cloth = float3(CLOTH)*(.15+1.55*c.b);
float3 base = lerp(lerp(armor,cloth,textile),.46*paint,painted);
base = lerp(base,base*float3(1.24,1.05,.86),gold);
float3 silver = lerp(float3(.08,.093,.17),float3(.46,.45,.50),smoothstep(-.68,.95,Facing.z));
base = lerp(base,lerp(paint,float3(.90,.86,.86),warmLock)*silver,hair);
float3 skin = float3(.355,.375,.405)*pow(max(c,.001),1.04);
skin *= 1.-.79*socket;
float beard = smoothstep(334.,437.,px.y)*smoothstep(44.,95.,abs(px.x-269.)+.8*(px.y-350.));
skin = lerp(skin,light*float3(.39,.34,.36),.85*beard);
return lerp(base,skin,face);
"""
        finish = """
float rough = lerp(.54,.39,metal);
rough = lerp(rough,.72,textile*(1.-painted));
rough = lerp(rough,.63,face);
float spec = lerp(.35,.16,face);
return float3(.72*metal,rough,spec);
"""
        ember = """
return iris*float3(.88,.255,.018);
"""
        def shader(y, code):
            expr = lib.create_material_expression(mat, ue.MaterialExpressionCustom, -220, y)
            expr.set_editor_property("output_type", ue.CustomMaterialOutputType.CMOT_FLOAT3)
            inputs = []
            for key, _, _ in pins:
                entry = ue.CustomInput()
                entry.set_editor_property("input_name", key)
                inputs.append(entry)
            expr.set_editor_property("inputs", inputs)
            expr.set_editor_property("code", common+code.replace("ENAMEL",enamel).replace("CLOTH",cloth))
            for key, source, pin in pins:
                if not lib.connect_material_expressions(source, pin, expr, key):
                    raise RuntimeError("Cannot connect " + key)
            return expr

        prop = ue.MaterialProperty
        for expr, output in ((shader(0,colors),prop.MP_BASE_COLOR),(shader(260,ember),prop.MP_EMISSIVE_COLOR)):
            if not lib.connect_material_property(expr, "", output):
                raise RuntimeError("Cannot connect livery")
        surface = shader(520,finish)
        for i, output in enumerate((prop.MP_METALLIC,prop.MP_ROUGHNESS,prop.MP_SPECULAR)):
            mask = lib.create_material_expression(mat,ue.MaterialExpressionComponentMask,20,450+i*130)
            for j, channel in enumerate("rgba"):
                mask.set_editor_property(channel,i==j)
            if not (lib.connect_material_expressions(surface,"",mask,"") and
                    lib.connect_material_property(mask,"",output)):
                raise RuntimeError("Cannot connect surface channel")
        if not ue.EditorAssetLibrary.save_loaded_asset(mat, False):
            raise RuntimeError("Livery save failed")


if __name__ == "__main__":
    run()

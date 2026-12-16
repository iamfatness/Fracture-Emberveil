"""Author the animated Dominion capture boundary on a single flat surface."""
def run():
    import unreal as ue
    tools = ue.AssetToolsHelpers.get_asset_tools()
    lib = ue.MaterialEditingLibrary
    folder = "/Game/Review/Dominion"
    if ue.EditorAssetLibrary.does_directory_exist(folder):
        raise ValueError("Use a clean Dominion import folder")
    mat = tools.create_asset("M_Seal",folder,ue.Material,ue.MaterialFactoryNew())
    mat.set_editor_property("two_sided", True)
    mat.set_editor_property("blend_mode",ue.BlendMode.BLEND_TRANSLUCENT)
    mat.set_editor_property("shading_model",ue.MaterialShadingModel.MSM_UNLIT)
    def node(cls,x,y):
        return lib.create_material_expression(mat,cls,x,y)
    uv = node(ue.MaterialExpressionTextureCoordinate,-800,0)
    dye = node(ue.MaterialExpressionVectorParameter,-800,160)
    dye.set_editor_property("parameter_name","Banner")
    dye.set_editor_property("default_value",ue.LinearColor(1,.55,.12,1))
    clock = node(ue.MaterialExpressionTime,-800,400)
    seal = node(ue.MaterialExpressionCustom,-480,0)
    seal.set_editor_property("output_type",ue.CustomMaterialOutputType.CMOT_FLOAT4)
    pins = [("Coord",uv,""),("Dye",dye,"RGB"),("Seconds",clock,"")]
    inputs = []
    for key,_,_ in pins:
        port = ue.CustomInput()
        port.set_editor_property("input_name",key)
        inputs.append(port)
    seal.set_editor_property("inputs",inputs)
    # r=1 is the scoring radius. Leave an outer margin for the finials.
    seal.set_editor_property("code","""
float2 p = (Coord.xy-.5)*2.3;
float r = length(p);
float t = atan2(p.y,p.x+.000001);
float aa = clamp(fwidth(r)*.65,.001,.025);
float edge = abs(r-1.);
float rail = 1.-smoothstep(.009,.009+aa,edge);
float stroke = 1.-smoothstep(.025,.025+aa,edge);
float track = 1.-smoothstep(.003,.003+aa,abs(r-.923));
float gap = abs(frac(t*1.9098593+.5)-.5);
float marks = 1.-smoothstep(.006,.006+aa,abs(r-.948));
marks *= smoothstep(.10,.15,gap);
float diamond = abs(r-1.)+gap*.72;
float bezel = 1.-smoothstep(.083,.083+aa,diamond);
float rim = 1.-smoothstep(.006,.006+aa,abs(diamond-.067));
float gem = 1.-smoothstep(.031,.031+aa,diamond);
float ticks = 1.-smoothstep(.005,.005+aa,abs(sin(48.*t))*.02);
ticks *= 1.-smoothstep(.009,.009+aa,abs(r-.89));
float crest = 1.-smoothstep(.004,.004+aa,abs(r-.315));
float rays = max(0.,cos(8.*t));
float star = 1.-smoothstep(.006,.006+aa,abs(r-.113-.155*pow(rays,4.)));
float pulse = pow(.5+.5*cos(3.*t-Seconds*2.),6.);
float inlay = max(rail*(1.-bezel),gem);
float gold = max(rim,max(ticks*.77,marks));
float light = max(inlay,max(track*.8,crest*.55));
float3 rgb = lerp(float3(.005,.014,.037),Dye.rgb*(1.2+1.4*pulse),light);
rgb = lerp(rgb,float3(1.7,.86,.18),max(gold,star));
float alpha = max(max(stroke,bezel),max(gold,max(light,star*.85)));
return float4(rgb,alpha*.93);
""")
    for name,source,output in pins:
        if not lib.connect_material_expressions(source,output,seal,name):
            raise ValueError(name)
    for y,channels,prop in [(0,"rgb",ue.MaterialProperty.MP_EMISSIVE_COLOR),
                            (180,"a",ue.MaterialProperty.MP_OPACITY)]:
        mask = node(ue.MaterialExpressionComponentMask,-220,y)
        for channel in "rgba":
            mask.set_editor_property(channel,channel in channels)
        if not (lib.connect_material_expressions(seal,"",mask,"") and
                lib.connect_material_property(mask,"",prop)):
            raise ValueError(channels)
    if not ue.EditorAssetLibrary.save_loaded_asset(mat,False):
        raise ValueError("Seal save failed")


if __name__=="__main__":
    run()

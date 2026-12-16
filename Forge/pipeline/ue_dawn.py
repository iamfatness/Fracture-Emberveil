"""Author the Dawn field and Silver Veil on separate spherical boundaries."""


def boundary(name, code, directional=False):
    import unreal as ue
    tools = ue.AssetToolsHelpers.get_asset_tools()
    lib = ue.MaterialEditingLibrary
    folder = "/Game/Review/" + name
    if ue.EditorAssetLibrary.does_directory_exist(folder):
        raise ValueError("Use a clean import folder for "+name)
    mat = tools.create_asset("M_"+name,folder,ue.Material,ue.MaterialFactoryNew())
    mat.set_editor_property("two_sided", True)
    mat.set_editor_property("blend_mode",ue.BlendMode.BLEND_TRANSLUCENT)
    mat.set_editor_property("shading_model",ue.MaterialShadingModel.MSM_UNLIT)
    def node(cls,x,y):
        return lib.create_material_expression(mat,cls,x,y)
    world = node(ue.MaterialExpressionWorldPosition,-1180,0)
    origin = node(ue.MaterialExpressionObjectPositionWS,-1180,140)
    delta = node(ue.MaterialExpressionSubtract,-910,0)
    if not (lib.connect_material_expressions(world,"",delta,"A") and
            lib.connect_material_expressions(origin,"",delta,"B")):
        raise ValueError("Field origin")
    dye = node(ue.MaterialExpressionVectorParameter,-910,220)
    dye.set_editor_property("parameter_name",name+"Tint")
    dye.set_editor_property("default_value",ue.LinearColor(.02,.62,1,1))
    age = node(ue.MaterialExpressionScalarParameter,-910,460)
    age.set_editor_property("parameter_name","Elapsed")
    age.set_editor_property("default_value",1.)
    screen = node(ue.MaterialExpressionScreenPosition,-910,620)
    glow = node(ue.MaterialExpressionCustom,-480,0)
    glow.set_editor_property("output_type",ue.CustomMaterialOutputType.CMOT_FLOAT4)
    pins = [("OffsetWS",delta,""),("Dye",dye,"RGB"),("Age",age,""),("Viewport",screen,"")]
    if directional:
        forward = node(ue.MaterialExpressionVectorParameter,-910,820)
        forward.set_editor_property("parameter_name","Heading")
        forward.set_editor_property("default_value",ue.LinearColor(1,0,0,1))
        pins.append(("Front",forward,"RGB"))
    inputs = []
    for key,_,_ in pins:
        port = ue.CustomInput()
        port.set_editor_property("input_name",key)
        inputs.append(port)
    glow.set_editor_property("inputs",inputs)
    glow.set_editor_property("code",code)
    for pin,source,output in pins:
        if not lib.connect_material_expressions(source,output,glow,pin):
            raise ValueError(pin)
    for y,channels,prop in [(0,"rgb",ue.MaterialProperty.MP_EMISSIVE_COLOR),
                            (180,"a",ue.MaterialProperty.MP_OPACITY)]:
        mask = node(ue.MaterialExpressionComponentMask,-220,y)
        for channel in "rgba":
            mask.set_editor_property(channel,channel in channels)
        if not (lib.connect_material_expressions(glow,"",mask,"") and
                lib.connect_material_property(mask,"",prop)):
            raise ValueError(channels)
    if not ue.EditorAssetLibrary.save_loaded_asset(mat,False):
        raise ValueError("Boundary material save failed")


def run():
    # The rotating corona climbs from boot height during the half-second warning.
    # Keep the middle open so the player can track opponents inside the field.
    boundary("Dawn","""
float3 d = normalize(OffsetWS.xyz);
float z = d.z;
float t = atan2(d.y,d.x+.000001);
float warn = 1.-step(.5,Age);
float rise = smoothstep(0.,.5,Age);
float wave = t*16.+Age*.7;
float cell = abs(frac(wave/6.2831853+.5)-.5);
float arch = 1.-sqrt(saturate(cell*2.));
float arc = .344+.118*arch;
float wavefront = lerp(-.17,arc,rise);
float aa = clamp(fwidth(z),.001,.012);
float band = 1.-smoothstep(.0025,.0025+aa,abs(z-wavefront));
float rim = 1.-smoothstep(.004,.004+aa,abs(z-wavefront-.018));
float bezel = abs(z-lerp(-.17,.44,rise))+.62*cell;
float diamond = 1.-smoothstep(.005,.005+aa,abs(bezel-.047));
float gem = 1.-smoothstep(.032,.032+aa,bezel);
float horizon = 1.-smoothstep(.006,.006+aa,abs(z+.142));
float base = (1.-smoothstep(.003,.003+aa,abs(z+.11)))*smoothstep(.06,.1,cell);
float light = max(max(band,gem),max(base,horizon));
float metal = max(diamond,rim);
float aura = exp(-32.*abs(z-wavefront))+.52*exp(-28.*abs(z+.142));
float3 color = lerp(Dye.rgb*(.17+.28*light),float3(.74,.32,.045),metal);
float fade = smoothstep(0.,.08,Age)*(1.-smoothstep(4.2,4.5,Age));
float2 center = (Viewport.xy-.5)*float2(1.6,1.);
float clearAim = smoothstep(.12,.39,length(center));
float alpha = max(max(.72*light,.53*metal),(.12+.20*warn)*aura);
alpha *= lerp(clearAim,1.,smoothstep(.105,.15,-z));
return float4(color,alpha*fade);
""")
    veil()


def veil():
    # Offset is in centimetres. Match the pawn's 70 degree half angle,
    # draw only the upper and lower rails and let depth hide intersections.
    boundary("Veil", """
float3 p = OffsetWS.xyz;
float2 aim = Front.xy;
float bearing = atan2(abs(dot(p.xy,float2(-aim.y,aim.x))),dot(p.xy,aim)+.00001);
float u = bearing/1.22173048;
float z = p.z;
float aa = clamp(fwidth(z),.45,2.5);
float sideAA = clamp(fwidth(u),.005,.035);
float trim = 1.-smoothstep(1.-sideAA,1.,u);
float endcap = 1.-smoothstep(.009,.009+sideAA,abs(u-.977));
float shoulder = 19.+9.*u*u+6.*pow(saturate(1.-u*3.),2.);
float low = -42.+18.*u*u;
float band = min(abs(z-shoulder),abs(z-low));
float railLine = 1.-smoothstep(.85,.85+aa,band);
float inner = min(abs(z-shoulder+3.),abs(z-low-3.));
float thread = (1.-smoothstep(.24,.24+aa,inner))*smoothstep(.10,.25,u);
float sides = endcap*smoothstep(low-1.,low+2.,z)*(1.-smoothstep(shoulder-2.,shoulder+1.,z));
float crest = abs(z-shoulder)+85.*min(u,abs(u-.77));
float badge = 1.-smoothstep(.7,.7+aa,abs(crest-5.5));
float star = 1.-smoothstep(2.1,2.1+aa,crest);
float rails = max(railLine,sides);
float edge = max(.62*thread,badge);
float fill = exp(-band*.22);
float3 hot = lerp(Dye.rgb*.38,float3(.32,.40,.56),max(edge,star));
float alpha = max(max(.92*rails,edge),max(star,.16*fill));
float2 screenDelta = (Viewport.xy-.5)*float2(1.6,1.);
float clear = smoothstep(.024,.082,length(screenDelta));
float life = 1.-smoothstep(1.88,2.,Age);
return float4(hot,alpha*trim*clear*life);
""",directional=True)


if __name__=="__main__":
    run()

"""Build the local Vael arc and its contact variant with one Niagara sprite per swing."""

ARC = """
float t = saturate(Progress.x);
float2 p = Coord.xy;
float x = 2.*p.x-1.;
float u = 1.-p.x;
float front = smoothstep(.005,.81,t);
float behind = front-u;
float travel = smoothstep(-.07,.015,behind)*(1.-smoothstep(.05,.53,behind));
float fade = smoothstep(0.,.09,t)*(1.-smoothstep(.63,1.,t));
float edge = 1.-smoothstep(.74,.99,abs(x));
float y = p.y-(.32+.33*x*x+.115*x+.12*t);
float w = .009+.014*travel;
float core = 1.-smoothstep(.002,w,abs(y));
float halo = exp(-abs(y)*30.);
float echo = 1.-smoothstep(.001,.009,abs(y-.046-.019*sin(5.*x)));
float shard = abs(frac(13.*u+.12)-.5);
float glints = saturate(1.-shard*7.-abs(y+.05+.045*sin(43.*u))*19.);
float head = saturate(1.-abs(behind)*18.-abs(y)*9.);
float3 tint = TINT;
float3 thread = tint*(.38*halo+.32*echo+.68*glints)+core*float3(1.05,1.12,1.18);
float3 energy = thread*travel+head*head*tint*3.;
if (CONTACT)
{
    float2 q = float2(x*2.58,y);
    float ray = saturate(1.-abs(q.x)*56.-abs(q.y)*5.);
    float shine = saturate(1.-abs(q.x)*2.7-abs(q.y)*74.);
    energy += tint*(ray+shine)*2.8*(1.-smoothstep(.04,.25,abs(t-.42)));
}
return energy*fade*edge;
"""


# A broken sun ring stays on the free gauntlet. No hit information is
# available to the observer and the center stays clear of the silhouette.
CAST = """
float t = saturate(Progress.x);
float2 q = (Coord.xy-.5)*2.;
float radius = length(q);
float angle = atan2(q.y,q.x+.00001);
float rise = smoothstep(0.,.35,t);
float fall = 1.-smoothstep(.43,1.,t);
float orbital = .53+.19*rise+.12*t;
float d = abs(radius-orbital);
float ray = abs(frac(angle*.95492966+.25*t)-.5);
float crescent = smoothstep(.04,.17,ray);
float filament = (1.-smoothstep(.01,.054,d))*crescent;
float glow = exp(-13.*d)*(.25+.28*crescent);
float facets = saturate(1.-abs(radius-orbital-.025)*7.-ray*9.);
float echo = (1.-smoothstep(.012,.046,abs(radius-orbital+.125)))*
             smoothstep(.35,.98,cos(angle*3.+t*5.));
float pulse = (glow+filament*.56+facets*1.3+echo*.46)*smoothstep(.01,.19,t)*fall;
float2 centered = (Viewport.xy-.5)*Extent.xy/max(1.,Extent.y);
float clearAim = smoothstep(.046,.094,length(centered));
return TINT*pulse*clearAim*(1.-smoothstep(.91,1.,radius));
"""


def run():
    import unreal as ue
    lib = ue.MaterialEditingLibrary
    assets = ue.EditorAssetLibrary
    folder = "/Game/Review/Sweep"
    if assets.does_directory_exist(folder):
        raise ValueError("Use a new Sweep folder")
    for code, name, tint in ((ARC,"Sweep","float3(.06,.68,1.3)"),
                             (ARC,"Contact","float3(2.4,.83,.13)"),
                             (CAST,"AllyCast","float3(.015,.52,.95)"),
                             (CAST,"RivalCast","float3(2.5,.24,.035)")):
        mat = ue.AssetToolsHelpers.get_asset_tools().create_asset(
            "M_"+name,folder,ue.Material,ue.MaterialFactoryNew())
        mat.set_editor_property("blend_mode",ue.BlendMode.BLEND_ADDITIVE)
        mat.set_editor_property("shading_model",ue.MaterialShadingModel.MSM_UNLIT)
        mat.set_editor_property("used_with_niagara_sprites",True)
        effect = lib.create_material_expression(mat,ue.MaterialExpressionCustom,-300,0)
        effect.set_editor_property("output_type",ue.CustomMaterialOutputType.CMOT_FLOAT3)
        pins = (("Coord",ue.MaterialExpressionTextureCoordinate),
                ("Progress",ue.MaterialExpressionDynamicParameter))
        if code==CAST:
            pins += (("Viewport",ue.MaterialExpressionScreenPosition),
                     ("Extent",ue.MaterialExpressionViewSize))
        inputs = []
        for key,_ in pins:
            port = ue.CustomInput()
            port.set_editor_property("input_name",key)
            inputs.append(port)
        effect.set_editor_property("inputs",inputs)
        effect.set_editor_property("code",code.replace("TINT",tint).replace("CONTACT",str(name=="Contact").lower()))
        for i,(key,cls) in enumerate(pins):
            node = lib.create_material_expression(mat,cls,-640,i*150)
            if not lib.connect_material_expressions(node,"",effect,key):
                raise RuntimeError("Missing "+key)
        if not lib.connect_material_property(effect,"",ue.MaterialProperty.MP_EMISSIVE_COLOR):
            raise RuntimeError("Sweep output")
        if not assets.save_loaded_asset(mat,False):
            raise RuntimeError("Cannot save material")
        system = ue.SweepAuthoring.create_sweep(mat,name)
        if not system or not assets.save_loaded_asset(system,False):
            raise RuntimeError("Cannot build "+name)


if __name__=="__main__":
    run()

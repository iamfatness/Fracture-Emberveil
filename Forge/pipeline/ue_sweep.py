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


def run():
    import unreal as ue
    lib = ue.MaterialEditingLibrary
    assets = ue.EditorAssetLibrary
    folder = "/Game/Review/Sweep"
    if assets.does_directory_exist(folder):
        raise ValueError("Use a new Sweep folder")
    for contact, name, tint in ((False,"Sweep","float3(.06,.68,1.3)"),
                                (True,"Contact","float3(2.4,.83,.13)")):
        mat = ue.AssetToolsHelpers.get_asset_tools().create_asset(
            "M_"+name,folder,ue.Material,ue.MaterialFactoryNew())
        mat.set_editor_property("blend_mode",ue.BlendMode.BLEND_ADDITIVE)
        mat.set_editor_property("shading_model",ue.MaterialShadingModel.MSM_UNLIT)
        mat.set_editor_property("used_with_niagara_sprites",True)
        effect = lib.create_material_expression(mat,ue.MaterialExpressionCustom,-300,0)
        effect.set_editor_property("output_type",ue.CustomMaterialOutputType.CMOT_FLOAT3)
        pins = (("Coord",ue.MaterialExpressionTextureCoordinate),
                ("Progress",ue.MaterialExpressionDynamicParameter))
        inputs = []
        for key,_ in pins:
            port = ue.CustomInput()
            port.set_editor_property("input_name",key)
            inputs.append(port)
        effect.set_editor_property("inputs",inputs)
        effect.set_editor_property("code",ARC.replace("TINT",tint).replace("CONTACT",str(contact).lower()))
        for i,(key,cls) in enumerate(pins):
            node = lib.create_material_expression(mat,cls,-640,i*150)
            if not lib.connect_material_expressions(node,"",effect,key):
                raise RuntimeError("Missing "+key)
        if not lib.connect_material_property(effect,"",ue.MaterialProperty.MP_EMISSIVE_COLOR):
            raise RuntimeError("Sweep output")
        if not assets.save_loaded_asset(mat,False):
            raise RuntimeError("Cannot save material")
        system = ue.SweepAuthoring.create_sweep(mat,contact)
        if not system or not assets.save_loaded_asset(system,False):
            raise RuntimeError("Cannot build "+name)


if __name__=="__main__":
    run()

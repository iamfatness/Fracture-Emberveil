"""Install the Sera or Cass review skin and team surfaces in a private review project."""
from pathlib import Path
import runpy
import unreal as ue

def run(cass=False):
    name="Cass" if cass else "Sera"
    root=Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
    target="/Game/Review/"+name
    if ue.EditorAssetLibrary.does_directory_exist(target):
        raise FileExistsError(target)
    tools=ue.AssetToolsHelpers.get_asset_tools()
    skeleton=ue.load_asset("/Game/Review/vael_basalt_014_06/Vael_Skeleton")
    if not skeleton:
        raise RuntimeError("Missing shared skeleton")
    task=ue.AssetImportTask()
    task.filename=str(root/"Input"/(name+".fbx"))
    task.destination_path=target
    task.destination_name=name
    task.automated=task.save=True
    opts=ue.FbxImportUI()
    opts.automated_import_should_detect_type=False
    opts.override_full_name=True
    opts.import_as_skeletal=opts.import_mesh=True
    opts.import_animations=opts.import_materials=opts.import_textures=False
    opts.create_physics_asset=False
    opts.mesh_type_to_import=ue.FBXImportType.FBXIT_SKELETAL_MESH
    opts.skeleton=skeleton
    task.options=opts
    tools.import_asset_tasks([task])
    model=ue.load_asset(target+"/"+name)
    if not model or model.get_editor_property("skeleton")!=skeleton:
        raise RuntimeError("Unexpected review skeleton")
    def texture(file):
        tex=ue.AssetImportTask()
        tex.filename=str(root/"Input"/file)
        tex.destination_path=target
        tex.automated=tex.save=True
        tools.import_asset_tasks([tex])
        result=ue.load_asset(target+"/"+Path(file).stem)
        if not result:
            raise RuntimeError("Missing "+file)
        return result
    atlas=texture("CassFace.png" if cass else "Portraits.jpg")
    if cass:
        armor=texture("Regalia.png")
    lib=ue.MaterialEditingLibrary
    for side,color in (("Ally",".016,.42,.66"),("Rival",".78,.05,.025")):
        mat=tools.create_asset("M_"+side,target,ue.Material,ue.MaterialFactoryNew())
        mat.set_editor_property("used_with_skeletal_mesh",True)
        mat.set_editor_property("two_sided",True)
        paint=lib.create_material_expression(mat,ue.MaterialExpressionTextureSample,-640,0)
        paint.set_editor_property("texture",atlas)
        uv=lib.create_material_expression(mat,ue.MaterialExpressionTextureCoordinate,-640,360)
        tint=lib.create_material_expression(mat,ue.MaterialExpressionVertexColor,-640,510)
        shader=lib.create_material_expression(mat,ue.MaterialExpressionCustom,-265,0)
        shader.set_editor_property("output_type",ue.CustomMaterialOutputType.CMOT_FLOAT3)
        pins=[]
        sources=[("Sheet",paint,"RGB"),("Coord",uv,""),("Ink",tint,"")]
        if cass:
            plate=lib.create_material_expression(mat,ue.MaterialExpressionTextureSample,-640,-320)
            plate.set_editor_property("texture",armor)
            sources.append(("Plate",plate,"RGB"))
        for key,_,_ in sources:
            pin=ue.CustomInput()
            pin.set_editor_property("input_name",key)
            pins.append(pin)
        shader.set_editor_property("inputs",pins)
        shader.set_editor_property("code","""
float3 dye=float3(COLOR);
float3 v=pow(saturate(Ink.rgb),2.2);
float3 base=Coord.x>.6 ? Sheet.rgb : v;
float clothMask=Coord.x>.6 ? step(.315,Coord.y) : step(v.r*1.5,v.b)*step(v.b,.55);
float value=dot(base,float3(.213,.715,.072));
return lerp(base,dye*(.34+value*1.8),clothMask*.88);
""".replace("COLOR",color))
        if cass:
            shader.set_editor_property("code","""
float3 dye=float3(COLOR);
float3 v=pow(saturate(Ink.rgb),2.2);
if (Coord.x>1.95) return lerp(Plate.rgb,dye*(.32+dot(Plate.rgb,float3(.213,.715,.072))*1.65),.45);
if (Coord.x>.9) return Sheet.rgb;
float clothMask=step(v.b*1.8,v.r)*step(v.g*2.,v.r);
return lerp(v,dye*(.4+v.r),.86*clothMask);
""".replace("COLOR",color))
        for key,node,output in sources:
            if not lib.connect_material_expressions(node,output,shader,key):
                raise RuntimeError(key)
        if not lib.connect_material_property(shader,"",ue.MaterialProperty.MP_BASE_COLOR):
            raise RuntimeError("Missing color")
        if not ue.EditorAssetLibrary.save_loaded_asset(mat,False):
            raise RuntimeError("Material write failed")
    runpy.run_path(str(Path(__file__).with_name("ue_sightline.py")))["build"](
        target+"/M_Ally",target+"/M_AllyClose")
    if not cass:
        runpy.run_path(str(Path(__file__).with_name("ue_pulse.py")))["build"]()
    ue.log(name+" review ready")

if __name__=="__main__":
    run()

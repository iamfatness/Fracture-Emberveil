"""Add Sera or Cass to a finished, disposable Basalt Court review."""
import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess

FORGE=Path(__file__).resolve().parents[1]


def install(project,engine,bpy,cass=False):
    name="Cass" if cass else "Sera"
    project=project.resolve()
    inputs=project/"Input"
    inputs.mkdir(exist_ok=True)
    content=project/"Content/Review"
    model=content/"vael_basalt_014_06/Vael_Skeleton.uasset"
    art=["CassFace.png","Regalia.png"] if cass else ["Portraits.jpg"]
    for path in [content/name,inputs/(name+".fbx"),*(inputs/a for a in art)]:
        if path.exists():
            raise FileExistsError(path)
    before=hashlib.sha256(model.read_bytes()).digest()
    subprocess.run(["node","tools/fixture.mjs","--"+name.lower()],cwd=FORGE,check=True)
    subprocess.run([bpy,FORGE/"pipeline/sera.py",inputs/(name+".fbx")],check=True)
    if cass:
        for image,out in zip(("cass","regalia"),art):
            subprocess.run(["ffmpeg","-loglevel","error","-n","-i",FORGE.parent/"Web"/(image+".webp"),
                            "-frames:v","1",inputs/out],check=True)
    else:
        shutil.copyfile(FORGE/"assets/atlas.jpg",inputs/"Portraits.jpg")
    editor=engine/"Engine/Binaries/Win64/UnrealEditor-Cmd.exe"
    subprocess.run([editor,project/"Fracture.uproject","-run=pythonscript",
                    "-script="+str(FORGE/"pipeline"/("ue_cass.py" if cass else "ue_sera.py")),"-unattended",
                    "-RenderOffScreen","-nop4","-nosplash","-nullrhi","-nosound"],
                   cwd=project,check=True)
    if hashlib.sha256(model.read_bytes()).digest()!=before:
        raise RuntimeError("Shared review skeleton changed")
    extra=("CassFace","Regalia") if cass else ("Portraits","M_Pulse")
    for asset in (name,*extra,"M_Ally","M_AllyClose","M_Rival"):
        if not (content/name/(asset+".uasset")).is_file():
            raise RuntimeError("Missing "+asset)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("project","engine","bpy"):
        parser.add_argument(key,type=Path)
    parser.add_argument("--cass",action="store_true")
    args=parser.parse_args()
    install(args.project,args.engine.resolve(),args.bpy.resolve(),args.cass)

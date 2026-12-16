"""Add the Sera bot to a finished, disposable Basalt Court review."""
import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess

FORGE=Path(__file__).resolve().parents[1]


def install(project,engine,bpy):
    project=project.resolve()
    inputs=project/"Input"
    inputs.mkdir(exist_ok=True)
    content=project/"Content/Review"
    model=content/"vael_basalt_014_06/Vael_Skeleton.uasset"
    for path in [content/"Sera",inputs/"Sera.fbx",inputs/"Portraits.jpg"]:
        if path.exists():
            raise FileExistsError(path)
    before=hashlib.sha256(model.read_bytes()).digest()
    subprocess.run(["node","tools/fixture.mjs","--sera"],cwd=FORGE,check=True)
    subprocess.run([bpy,FORGE/"pipeline/sera.py",inputs/"Sera.fbx"],check=True)
    shutil.copyfile(FORGE/"assets/atlas.jpg",inputs/"Portraits.jpg")
    editor=engine/"Engine/Binaries/Win64/UnrealEditor-Cmd.exe"
    subprocess.run([editor,project/"Fracture.uproject","-run=pythonscript",
                    "-script="+str(FORGE/"pipeline/ue_sera.py"),"-unattended",
                    "-RenderOffScreen","-nop4","-nosplash","-nullrhi","-nosound"],
                   cwd=project,check=True)
    if hashlib.sha256(model.read_bytes()).digest()!=before:
        raise RuntimeError("Shared review skeleton changed")
    for name in ("Sera","Portraits","M_Ally","M_AllyClose","M_Rival","M_Pulse"):
        if not (content/"Sera"/(name+".uasset")).is_file():
            raise RuntimeError("Missing "+name)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("project","engine","bpy"):
        parser.add_argument(key,type=Path)
    args=parser.parse_args()
    install(args.project,args.engine.resolve(),args.bpy.resolve())

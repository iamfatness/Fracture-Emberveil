"""Finish a disposable court and Vael review project with the authored first-person grip and sky."""
import argparse
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess

import ue_court
import ue_review

ROOT = Path(__file__).resolve().parents[2]


def atlas(blob):
    magic, version, total, size, kind = struct.unpack_from("<4sIII4s", blob)
    if (magic, version, total, kind) != (b"glTF", 2, len(blob), b"JSON"):
        raise ValueError("Invalid GLB")
    manifest = json.loads(blob[20:20+size])
    image, = manifest["images"]
    view = manifest["bufferViews"][image["bufferView"]]
    length, tag = struct.unpack_from("<I4s", blob, size+20)
    start = view.get("byteOffset", 0)
    end = start + view["byteLength"]
    if (image["mimeType"] != "image/jpeg" or view["buffer"] != 0 or tag != b"BIN\0"
            or start < 0 or end > length or 28+size+length != total):
        raise ValueError("Expected one embedded JPEG atlas")
    return blob[28+size+start:28+size+end]


def finish(project, engine, bpy):
    inputs = project / "Input"
    revision = json.loads((project / "Saved/VaelReview.json").read_text())["revision"]
    if Path(revision).name != revision or not revision.startswith("vael-"):
        raise ValueError("Invalid revision")
    folder = inputs / revision
    ue_review.verify(folder)
    receipt = json.loads((project / "Saved/CourtReview.json").read_text())
    if any(receipt[k] != v for k, v in ue_court.verify(inputs / "Basalt").items()):
        raise ValueError("Court receipt mismatch")
    with (inputs / "VaelAtlas.jpg").open("xb") as out:
        out.write(atlas((folder / "candidate.glb").read_bytes()))
    subprocess.run(["ffmpeg", "-n", "-loglevel", "error", "-i", ROOT / "Web/sky.webp",
                    inputs / "Horizon.png"], check=True)
    grip = inputs / "Grip.json"
    subprocess.run(["node", ROOT / "Forge/tools/gauntlet.mjs", grip], check=True)
    subprocess.run([bpy, ROOT / "Forge/pipeline/gauntlet.py", grip], check=True)
    editor = engine / "Engine/Binaries/Win64/UnrealEditor-Cmd.exe"
    palm = inputs / "Palm.json"
    subprocess.run(["node", ROOT / "Forge/tools/gauntlet.mjs", palm, "--rig"], check=True)
    subprocess.run([bpy, ROOT / "Forge/pipeline/gauntlet.py", palm], check=True)

    clasp = inputs / "Clasp.json"
    subprocess.run(["node", ROOT / "Forge/tools/gauntlet.mjs", clasp, "--rig", "--hold"], check=True)
    subprocess.run([bpy, ROOT / "Forge/pipeline/gauntlet.py", clasp], check=True)

    def author(script_path, gear=False):
        subprocess.run([editor, project / "Fracture.uproject", "-run=pythonscript", f"-script={script_path}",
                        "-unattended", "-RenderOffScreen", "-nop4", "-nosplash", "-nullrhi", "-nosound"],
                       cwd=project, check=True, env=dict(os.environ,COURT_ALLY_GEAR="1" if gear else "0"))

    for name in ("ue_surface.py", "ue_livery.py", "ue_sightline.py", "ue_grip.py", "ue_hand.py", "ue_hold.py", "ue_seal.py", "ue_dawn.py", "ue_sweep.py"):
        script = project / "Forge/pipeline" / name
        shutil.copyfile(ROOT / "Forge/pipeline" / name, script)
        author(script)
        if name=="ue_hand.py":
            author(script.with_name("ue_sightline.py"),True)
    for name in ("Finish/M_VaelAtlas", "Finish/M_Horizon", "Grip/Grip", "Grip/M_Grip",
                 "Sweep/M_AllyCast", "Sweep/M_RivalCast", "Sweep/NS_AllyCast", "Sweep/NS_RivalCast",
                 "Sweep/M_Sweep", "Sweep/M_Contact", "Sweep/NS_Sweep", "Sweep/NS_Contact",
                 "Dawn/M_Dawn", "Veil/M_Veil", "Dominion/M_Seal", "Hand/Palm", "Hand/Hold", "Hand/Release", "Hand/M_Hand", "Livery/M_AllyArc", "Livery/M_Ally", "Livery/M_AllyClose", "Livery/M_Rival"):
        if not (project / "Content/Review" / (name+".uasset")).is_file():
            raise ValueError("Missing " + name)
    data = project / "Content/ReviewData"
    data.mkdir()
    shutil.copyfile(project / "Saved/VaelReview.json", data / "VaelReview.json")
    add_review_settings(project)


def add_review_settings(project):
    config = project / "Config/DefaultGame.ini"
    section = "[/Script/UnrealEd.ProjectPackagingSettings]"
    if section in config.read_text():
        raise ValueError("Unexpected existing packaging settings")
    with config.open("a") as out:
        out.write("\n" + section + "\n")
        # Keep cooked review packages on the project drive through staging.
        out.write("bUseZenStore=False\n")
        out.write('+DirectoriesToAlwaysCook=(Path="/Game/Review")\n')
        out.write('+DirectoriesToAlwaysStageAsUFS=(Path="ReviewData")\n')


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("project", "engine", "bpy"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    finish(args.project.resolve(), args.engine.resolve(), args.bpy.resolve())

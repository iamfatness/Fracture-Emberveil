"""Create a clean UE project for one candidate. Engine execution is opt-in."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess

import ue_review

ROOT = Path(__file__).resolve().parents[2]


def prepare(candidate, record, destination):
    ue_review.verify(candidate)
    provenance = json.loads(record.read_text(encoding="utf8"))
    if (provenance["rights"] not in ("internal-review", "documented")
            or provenance != json.loads((candidate / "provenance.json").read_text(encoding="utf8"))):
        raise ValueError("Candidate needs matching reviewed provenance")
    destination.mkdir(parents=True, exist_ok=False)
    project = json.loads((ROOT / "Fracture.uproject").read_text())
    for name in ("PythonScriptPlugin", "EditorScriptingUtilities"):
        if not any(plugin["Name"] == name for plugin in project["Plugins"]):
            project["Plugins"].append({"Name": name, "Enabled": True, "TargetAllowList": ["Editor"]})
    (destination / "Fracture.uproject").write_text(json.dumps(project, indent=2), encoding="utf8")
    (destination / "Content").mkdir()
    for folder in ("Config", "Source"):
        shutil.copytree(ROOT / folder, destination / folder)
    for relative in ("Native/Build.ps1", "Forge/contract.json", "Forge/pipeline/intake.py",
                     "Forge/pipeline/ue_review.py"):
        out = destination / relative
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative, out)
    # Never execute scripts supplied with the candidate or write into its evidence.
    copy = destination / "Input" / candidate.name
    (copy / "build").mkdir(parents=True)
    for name in ("review.json", "candidate.glb", "provenance.json"):
        shutil.copyfile(candidate / name, copy / name)
    for name in json.loads((copy / "review.json").read_text())["files"]:
        if name not in {"Vael.blend", "Vael.fbx", *(c + ".fbx" for c in ue_review.CLIPS)}:
            raise ValueError("Unexpected file")
        shutil.copyfile(candidate / "build" / name, copy / "build" / name)
    ue_review.verify(copy)
    if json.loads((copy / "provenance.json").read_text(encoding="utf8")) != provenance:
        raise ValueError("Provenance changed during copy")
    return copy


def run_editor(engine, project, copy):
    editor = engine / "Engine/Binaries/Win64/UnrealEditor-Cmd.exe"
    if not editor.is_file():
        raise FileNotFoundError(editor)
    subprocess.run(["pwsh", "-NoProfile", "-File", str(project / "Native/Build.ps1"),
                    "Editor", "-EngineRoot", str(engine)], cwd=project, check=True)
    script = project / "Forge/pipeline/ue_review.py"
    subprocess.run([str(editor), str(project / "Fracture.uproject"), "-run=pythonscript",
                    f"-script={script}", "-unattended", "-nop4", "-nosplash", "-nullrhi", "-nosound"],
                   cwd=project, env=dict(os.environ, VAEL_REVIEW=str(copy)), check=True)
    manifest = json.loads((project / "Saved/VaelReview.json").read_text())
    target = ue_review.verify(copy)
    if (manifest["reviewSha256"] != ue_review.INTAKE["sha"](copy / "review.json")
            or manifest["mesh"] != f"{target}/Vael.Vael"
            or manifest["clips"] != {c: f"{target}/{c}.{c}" for c in ue_review.CLIPS}):
        raise ValueError("Playback manifest does not match candidate")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--record", type=Path, default=Path(__file__).with_name("basalt-014-06.json"))
    parser.add_argument("--engine", type=Path, help="Also build and import via UnrealEditor-Cmd")
    args = parser.parse_args()
    destination = args.destination.resolve()
    copy = prepare(args.candidate.resolve(), args.record, destination)
    print("Prepared", destination / "Fracture.uproject")
    if args.engine:
        run_editor(args.engine.resolve(), destination, copy)
        print("Imported six clips. Visual review pending.")

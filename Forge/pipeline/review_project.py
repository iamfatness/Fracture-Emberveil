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


def prepare_court(candidate, project):
    import ue_court
    original = ue_court.verify(candidate)
    # An exported layout from another checkout may not match this project's collision.
    manifest = json.loads((candidate / "Basalt.json").read_text(encoding="utf8"))
    for name in ("world.js", "court.js", "scene.js", "court.webp"):
        if ue_review.INTAKE["sha"](ROOT / "Web" / name) != manifest["hashes"][name]:
            raise ValueError("Stale Basalt input " + name)
    copied = project / "Input/Basalt"
    (copied / "DCC").mkdir(parents=True)
    for name in ("Basalt.glb", "Basalt.json", "DCC/audit.json", "DCC/Basalt.fbx"):
        shutil.copyfile(candidate / name, copied / name)
    if ue_court.verify(copied) != original:
        raise ValueError("Court evidence changed during copy")
    shutil.copyfile(ROOT / "Forge/pipeline/ue_court.py", project / "Forge/pipeline/ue_court.py")
    return copied


def run_editor(engine, project, copy, court=None):
    editor = engine / "Engine/Binaries/Win64/UnrealEditor-Cmd.exe"
    if not editor.is_file():
        raise FileNotFoundError(editor)
    subprocess.run(["pwsh", "-NoProfile", "-File", str(project / "Native/Build.ps1"),
                    "Editor", "-EngineRoot", str(engine)], cwd=project, check=True)
    def import_script(filename, variable, folder):
        script = project / "Forge/pipeline" / filename
        subprocess.run([str(editor), str(project / "Fracture.uproject"), "-run=pythonscript",
                    f"-script={script}", "-unattended", "-nop4", "-nosplash", "-nullrhi", "-nosound"],
                   cwd=project, env={**os.environ, variable: str(folder)}, check=True)
    import_script("ue_review.py", "VAEL_REVIEW", copy)
    manifest = json.loads((project / "Saved/VaelReview.json").read_text())
    target = ue_review.verify(copy)
    if (manifest["reviewSha256"] != ue_review.INTAKE["sha"](copy / "review.json")
            or manifest["mesh"] != f"{target}/Vael.Vael"
            or manifest["clips"] != {c: f"{target}/{c}.{c}" for c in ue_review.CLIPS}):
        raise ValueError("Playback manifest does not match candidate")
    if court:
        import ue_court
        before = ue_court.verify(court)
        import_script("ue_court.py", "COURT_REVIEW", court)
        receipt = json.loads((project / "Saved/CourtReview.json").read_text(encoding="utf8"))
        if (ue_court.verify(court) != before or any(receipt[k] != v for k, v in before.items())
                or receipt["mesh"] != "/Game/Review/Basalt/BasaltCourt.BasaltCourt"):
            raise ValueError("Court receipt does not match input")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--record", type=Path, default=Path(__file__).with_name("basalt-014-06.json"))
    parser.add_argument("--court", type=Path, help="Optional verified Basalt review directory")
    parser.add_argument("--engine", type=Path, help="Also build and import via UnrealEditor-Cmd")
    args = parser.parse_args()
    destination = args.destination.resolve()
    copy = prepare(args.candidate.resolve(), args.record, destination)
    court = prepare_court(args.court.resolve(), destination) if args.court else None
    print("Prepared", destination / "Fracture.uproject")
    if args.engine:
        run_editor(args.engine.resolve(), destination, copy, court)
        print("Imported six clips. Visual review pending.")

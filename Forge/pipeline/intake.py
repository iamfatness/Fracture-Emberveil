"""Build a private, append-only review folder using the existing Forge checks."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

FORGE = Path(__file__).resolve().parents[1]
CONTRACT = json.loads((FORGE / "contract.json").read_text(encoding="utf8"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate(record, source):
    for key in ("revision", "author", "source", "tools", "rights", "sha256"):
        if not isinstance(record.get(key), str) or not record[key].strip():
            raise ValueError(f"Missing {key}")
    if not re.fullmatch(r"vael-[a-z0-9-]{1,48}", record["revision"]):
        raise ValueError("Expected a short vael- revision")
    if record["rights"] not in ("unverified", "internal-review", "documented"):
        raise ValueError("Unexpected rights status")
    if source.stat().st_size > CONTRACT["maxBytes"] or record["sha256"] != sha(source):
        raise ValueError("Candidate exceeds contract or differs from provenance")


def prepare(record, source, destination, blender=None, bpy_python=None):
    validate(record, source)
    destination = destination.resolve() / record["revision"]
    destination.mkdir(parents=True, exist_ok=False)
    model = destination / "candidate.glb"
    shutil.copyfile(source, model)
    validate(record, model)
    (destination / "provenance.json").write_text(json.dumps(record, indent=2), encoding="utf8")
    subprocess.run(["node", str(FORGE / "tools/check.mjs"), model.name], cwd=destination, check=True)
    out = destination / "build"
    report = json.loads((out / "report.json").read_text())
    # Blender derives output names from clip names. Only permit the six pilot clips.
    if sorted(report["clips"]) != sorted(CONTRACT["clips"]) or report["sha256"] != record["sha256"]:
        raise ValueError("Unexpected animation names or changed file")
    manifest = {"status": "review-only", "revision": record["revision"],
                "source": sha(model), "provenance": sha(destination / "provenance.json"),
                "contract": CONTRACT["version"], "files": {}, "unreal": "untested"}
    if blender or bpy_python:
        # Reuse the existing exporter in an isolated workspace. It resolves paths from __file__.
        exporter = destination / "tools/blender.py"
        exporter.parent.mkdir()
        shutil.copyfile(FORGE / "tools/blender.py", exporter)
        command = [bpy_python, str(exporter)] if bpy_python else [blender, "-b", "--factory-startup", "--disable-autoexec",
                        "--python-exit-code", "1", "--python", str(exporter)]
        subprocess.run(command, cwd=destination, check=True)
        for filename in ["Vael.blend", "Vael.fbx", *[c + ".fbx" for c in CONTRACT["clips"]]]:
            path = out / filename
            if not path.stat().st_size:
                raise ValueError(f"Empty export {filename}")
            manifest["files"][filename] = sha(path)
    (destination / "review.json").write_text(json.dumps(manifest, indent=2), encoding="utf8")
    if bpy_python:
        try:
            subprocess.run([bpy_python, str(Path(__file__).with_name("pose_check.py").resolve()),
                            str(destination), str(destination / "pose.json")], check=True)
        except (OSError, subprocess.CalledProcessError):
            (destination / "review.json").rename(destination / "failed-review.json")
            raise
    return destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("record", type=Path)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--blender", help="Blender executable to run the interchange test")
    parser.add_argument("--bpy-python", help="Python with the Blender bpy module")
    args = parser.parse_args()
    print(prepare(json.loads(args.record.read_text(encoding="utf-8-sig")), args.source,
                  args.destination, args.blender, args.bpy_python))

"""Create a private Win64 preview from the current staged game. Omit local logs and symbols."""
import hashlib
from pathlib import Path
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]

def build(target, project=ROOT):
    stage = project / "Saved/StagedBuilds/Windows"
    game = project / "Saved/WindowsDev"
    review = (project / "Content/ReviewData/VaelReview.json").is_file()
    title = "textured Vael review" if review else "Vael graybox"
    if "SecurityToken=" in (project / "Config/DefaultEngine.ini").read_text():
        raise ValueError("Remove generated platform credentials before cooking")
    items = {}
    for path in stage.rglob("*"):
        if not path.is_file() or path.suffix.lower() == ".pdb" or path.name.startswith("Manifest_"):
            continue
        rel = path.relative_to(stage)
        if rel.parts[0] not in {"Engine", "Fracture", "Fracture.exe", "NOTICES.txt"} or "Saved" in rel.parts:
            raise ValueError(f"Unexpected staged entry {rel}")
        with path.open("rb") as src, (game / rel).open("rb") as dest:
            if hashlib.file_digest(src, "sha256").digest() != hashlib.file_digest(dest, "sha256").digest():
                raise ValueError(f"Package differs from stage at {rel}")
        items[rel.as_posix()] = path
    for required in ("NOTICES.txt", "Fracture.exe", "Fracture/Binaries/Win64/Fracture.exe",
                     "Fracture/Content/Paks/Fracture-Windows.pak"):
        if required not in items:
            raise ValueError(f"Missing {required}")
    with zipfile.ZipFile(target, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=4) as archive:
        for rel, path in sorted(items.items()):
            archive.write(path, rel)
        archive.writestr("PLAY.txt", f"""Emberveil Fracture | Windows development | Private internal testing
Extract the entire folder. Run Fracture.exe manually for the {title} drill.
The game can capture your mouse. Alt+F4 exits. WASD moves. Space jumps.
Left click sweeps. E guards. R rallies. X casts Dawn Wall at full charge.
This prototype has no invite checks. Keep it offline. Do not forward.
""")
    with zipfile.ZipFile(target) as archive:
        bad = archive.testzip()
        if bad:
            raise ValueError(f"Corrupt entry {bad}")
    with target.open("rb") as src:
        print(target, target.stat().st_size, hashlib.file_digest(src, "sha256").hexdigest())

if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else ROOT)

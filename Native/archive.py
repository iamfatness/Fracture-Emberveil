"""Create a private Win64 preview from the current staged game. Omit local logs and symbols."""
import hashlib
from pathlib import Path
import argparse
import zipfile

ROOT = Path(__file__).resolve().parents[1]

def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify_extraction(target, directory, expected):
    # Read back the just-created private archive into a fresh folder only.
    directory.mkdir(exist_ok=False)
    with zipfile.ZipFile(target) as archive:
        archive.extractall(directory)
    for rel, source in expected.items():
        if digest(directory / rel) != digest(source):
            raise ValueError(f"Extracted file differs from stage at {rel}")
    print("Verified extraction", directory, len(expected), "staged files")


def build(target, project=ROOT, extract=None):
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
        support=""
        if review and (project/"Content/Review/Sera/Sera.uasset").is_file():
            support="Run Fracture.exe -CourtSupport for the offline Sera bot drill. You play Vael.\n"
            if (project/"Content/Review/Sera/M_Pulse.uasset").is_file():
                support="Press 1 for Vael or 2 for Sera, then Enter to play. Esc releases the mouse. Changing heroes starts a new round.\nSera controls apply when you select her or start with -PlaySera. Aim and hold left click to heal or damage. E casts Sanctuary. R heals nearby allies with Grace. X casts Daybreak at full charge.\n"
        if (project/"Content/Review/Fan/FanLeaf.uasset").is_file():
            support+="Press 3 for Cass. LMB fans two rivals. E Forge Heart. R Temper. X Crucible.\n"
        archive.writestr("PLAY.txt", f"""Emberveil Fracture | Windows development | Private internal testing
Extract the entire folder. Run Fracture.exe manually for the {title} drill.
The game can capture your mouse. Alt+F4 exits. WASD moves. Space jumps.
F6 toggles timing. Peak is the longest interval in the latest sample.
M toggles combat sound. For Vael, left click sweeps. E guards. R rallies. X casts Dawn Wall at full charge.
{support}This prototype has no invite checks. Keep it offline. Do not forward.
""")
    with zipfile.ZipFile(target) as archive:
        bad = archive.testzip()
        if bad:
            raise ValueError(f"Corrupt entry {bad}")
    print(target, target.stat().st_size, digest(target), flush=True)
    if extract:
        verify_extraction(target, extract, items)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path)
    parser.add_argument("project", nargs="?", type=Path, default=ROOT)
    parser.add_argument("--extract", type=Path, help="Verify all staged files in a new extraction folder")
    args = parser.parse_args()
    build(args.target, args.project.resolve(), args.extract)

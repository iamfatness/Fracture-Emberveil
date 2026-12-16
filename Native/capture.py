"""Capture a cooked Development match without creating a desktop game window."""
from pathlib import Path
import argparse
import subprocess
import uuid


def check_livery(text, moon):
    for side in (0, 1):
        viewer = int(moon)
        for rival in (0, 1):
            count = text.count(f"Vael livery viewer={viewer} side={side} rival={rival}")
            if count != (5 if rival == (side != viewer) else 0):
                raise ValueError(f"Unexpected livery count for {viewer=} {side=} {rival=} {count=}")


def capture(game, review, movie=None, moon=False, advance=False):
    exe = game / "Fracture/Binaries/Win64/Fracture.exe"
    screens = game / "Fracture/Saved/Screenshots/Windows"
    existing = set(screens.glob("*.png"))
    log = game / "Fracture/Saved" / (uuid.uuid4().hex + ".log")
    args = [exe, "-RenderOffScreen", "-FractureCapture", "-unattended", "-nosplash",
            "-nosound", "-nop4", "-NoLiveCoding", "-NoCrashDialog", "-NoSteam",
            "-ResX=1280", "-ResY=720", "-d3d11", "-ExecCmds=t.MaxFPS 45",
            "-NoScreenMessages", "-abslog=" + str(log)]
    if moon:
        args.append("-CaptureMoon")
    if advance:
        args.append("-CaptureAdvance")
    if movie:
        if movie.exists() or any(path.name.startswith("MovieFrame") for path in existing):
            raise FileExistsError("Use an unused output path and an empty movie frame folder")
        args.extend(["-DUMPMOVIE", "-BENCHMARK", "-FPS=30"])
    subprocess.run(args, cwd=exe.parent, timeout=180, check=True,
                   creationflags=subprocess.CREATE_NO_WINDOW)
    text = log.read_text(encoding="utf8", errors="replace")
    if review and ("Basalt court visuals loaded" not in text or
                   text.count("Vael review mesh and six clips loaded") < 10 or
                   "missing usage flag SkeletalMesh" in text or "Failed to compile Material" in text):
        raise RuntimeError(f"Check imported review assets in {log}")
    if review:
        check_livery(text, moon)
    fresh = sorted(set(screens.glob("*.png")) - existing)
    if movie:
        if fresh != [screens / f"MovieFrame{i:05d}.png" for i in range(320)]:
            raise ValueError("Incomplete frame sequence")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-n", "-framerate", "30",
                        "-i", screens / "MovieFrame%05d.png", "-an", "-pix_fmt", "yuv420p",
                        "-c:v", "libx264", "-crf", "16", "-movflags", "+faststart", movie], check=True)
        return
    if len(fresh) != 3:
        raise RuntimeError(f"Expected three new captures, check {log}")
    print(*fresh, sep="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("--review", action="store_true")
    parser.add_argument("--movie", type=Path)
    parser.add_argument("--moon", action="store_true", help="Observe from the Moon spawn")
    parser.add_argument("--advance", action="store_true", help="Walk forward into the objective fight")
    args = parser.parse_args()
    capture(args.game.resolve(), args.review, args.movie, args.moon, args.advance)

"""Capture a cooked Development match without creating a desktop game window."""
from pathlib import Path
import argparse
import array
import math
import re
from collections import Counter
import subprocess
import uuid


def check_livery(text, moon):
    for side in (0, 1):
        viewer = int(moon)
        for rival in (0, 1):
            count = text.count(f"Vael livery viewer={viewer} side={side} rival={rival}")
            if count != (5 if rival == (side != viewer) else 0):
                raise ValueError(f"Unexpected livery count for {viewer=} {side=} {rival=} {count=}")


def audio_stats(samples, frames):
    if len(samples) != frames*2 or not all(map(math.isfinite, samples)):
        raise ValueError("Incomplete or invalid stereo recording")
    peak = max(map(abs, samples))
    rms = math.sqrt(sum(x*x for x in samples)/len(samples))
    side = math.sqrt(sum((l-r)**2 for l,r in zip(samples[::2],samples[1::2]))/frames)
    if peak >= 1 or rms < .001 or side < .0001:
        raise ValueError(f"Clipping, silence or mono recording {peak=} {rms=} {side=}")
    return peak, rms, side


def check_mix(raw, text, fight):
    if "Court stereo mix complete" not in text:
        raise ValueError("Missing audio capture marker")
    local = Counter(map(int, re.findall(r"Court cue (\d+) local 1", text)))
    remote = Counter(map(int, re.findall(r"Court cue (\d+) local 0", text)))
    print("Local cues", local, "remote cues", remote)
    if not remote[2] or (fight and not all(local[k] for k in (0,2,3,4))):
        raise ValueError("Missing remote sweep or local fight cues")
    samples = array.array("f", raw.read_bytes())
    print("Stereo peak, RMS, difference RMS", *audio_stats(samples, 320*1600))


def capture(game, review, movie=None, moon=False, advance=False, fight=False, sound=False, stats=False):
    exe = game / "Fracture/Binaries/Win64/Fracture.exe"
    screens = game / "Fracture/Saved/Screenshots/Windows"
    existing = set(screens.glob("*.png"))
    log = game / "Fracture/Saved" / (uuid.uuid4().hex + ".log")
    args = [exe, "-RenderOffScreen", "-FractureCapture", "-unattended", "-nosplash",
            "-nosound", "-nop4", "-NoLiveCoding", "-NoCrashDialog", "-NoSteam",
            "-ResX=1280", "-ResY=720", "-d3d11", "-ExecCmds=t.MaxFPS 45",
            "-NoScreenMessages", "-abslog=" + str(log)]
    if stats:
        args.append("-CourtStats")
    if moon:
        args.append("-CaptureMoon")
    if advance:
        args.append("-CaptureAdvance")
    if fight:
        args.append("-CaptureFight")
    inputs = ["-an"]
    if sound:
        args.append("-CourtMix=" + log.stem)
        raw = log.with_suffix(".f32")
        inputs = ["-f", "f32le", "-ar", "48000", "-ac", "2", "-i", raw, "-c:a", "aac", "-b:a", "192k"]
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
        if sound:
            check_mix(raw, text, fight)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-n", "-framerate", "30",
                        "-i", screens / "MovieFrame%05d.png", *inputs, "-pix_fmt", "yuv420p",
                        "-c:v", "libx264", "-crf", "16", "-movflags", "+faststart", movie], check=True)
        return
    if len(fresh) != 3:
        raise RuntimeError(f"Expected three new captures, check {log}")
    print(*fresh, sep="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    parser.add_argument("--stats", action="store_true", help="Show the F6 timing panel")
    parser.add_argument("--review", action="store_true")
    parser.add_argument("--movie", type=Path)
    parser.add_argument("--moon", action="store_true", help="Observe from the Moon spawn")
    parser.add_argument("--advance", action="store_true", help="Walk forward into the objective fight")
    parser.add_argument("--fight", action="store_true", help="Run a fixed 30 Hz opening fight")
    parser.add_argument("--sound", action="store_true", help="Record generated stereo offline for the clip")
    args = parser.parse_args()
    if (args.fight or args.sound) and not args.movie:
        parser.error("--fight and --sound require --movie")
    if args.advance and args.fight:
        parser.error("Choose either --advance or --fight")
    capture(args.game.resolve(), args.review, args.movie, args.moon, args.advance, args.fight, args.sound, args.stats)

"""Profile offscreen Development rendering. Only accept a clean exit and a complete CSV."""
import argparse
import csv
import math
from pathlib import Path
import subprocess
import uuid

FIELDS = ("FrameTime", "GameThreadTime", "RenderThreadTime", "GPUTime", "RHI/DrawCalls",
          "RHI/PrimitivesDrawn", "PhysicalUsedMB", "GPUMem/LocalUsedMB")


def summarize(path):
    csv.field_size_limit(16 * 1024 * 1024)
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file, quoting=csv.QUOTE_NONE)
        header = next(reader)
        rows = [next(reader) for _ in range(9000)]
        # Unreal appends new counters as they first appear and repeats the
        # complete header at the end. Never infer absent counter values.
        final = next(reader)
        indices = {name: final.index(name) for name in FIELDS}
        if (final[:len(header)] != header or
                any(not max(indices.values()) < len(row) <= len(final) for row in rows[500:])):
            raise ValueError("Invalid CSV capture")
    for name, column in indices.items():
        values = sorted(float(row[column]) for row in rows[500:])
        if not all(math.isfinite(v) and v >= 0 for v in values) or values[-1] == 0:
            raise ValueError(name)
        print(name, "median, P95, P99, max", *(values[math.ceil(len(values)*p)-1] for p in (.5,.95,.99,1)))
        if name == "FrameTime":
            print("Measured seconds", sum(values)/1000, "frames", len(values))
            for hz in (60, 144, 240):
                print(hz, "Hz budget exceeded", sum(t > 1000/hz for t in values))


def profile(game):
    exe = game / "Fracture/Binaries/Win64/Fracture.exe"
    saved = game / "Fracture/Saved"
    profiles = saved / "Profiling/CSV"
    existing = set(profiles.glob("*.csv"))
    log = saved / (uuid.uuid4().hex + ".log")
    args = [exe, "-RenderOffScreen", "-csvCaptureFrames=9000", "-csvNoProcessingThread", "-ExitAfterCsvProfiling", "-unattended",
            "-nosplash", "-nosound", "-nop4", "-NoLiveCoding", "-NoCrashDialog", "-NoSteam",
            "-ResX=1920", "-ResY=1080", "-d3d11", "-ExecCmds=t.MaxFPS 0,r.VSync 0",
            "-NoScreenMessages", "-abslog=" + str(log)]
    subprocess.run(args, cwd=exe.parent, timeout=180, check=True, creationflags=subprocess.CREATE_NO_WINDOW)
    path, = set(profiles.glob("*.csv")) - existing
    summarize(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", type=Path)
    args = parser.parse_args()
    profile(args.game.resolve())

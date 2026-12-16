"""Observe the timing HUD on a rendered loopback client without opening a desktop window."""
import argparse
from pathlib import Path
import subprocess
import time

from capture import check_livery
from pacing import summarize
from smoke import Sample, Session, replicated, tick_report


def capture(game, profile=False):
    exe = game/"Fracture/Binaries/Win64/Fracture.exe"
    screens = game/"Fracture/Saved/Screenshots/Windows"
    profiles = game/"Fracture/Saved/Profiling/CSV"
    existing = set(profiles.glob("*.csv"))
    if not profile and any(screens.glob("MovieFrame*.png")):
        raise FileExistsError("Use a fresh extraction without movie frames")
    session = Session(exe, 40, packaged=True)
    try:
        session.start("server")
        session.wait("Listen host ready",1)
        log = session.directory/"second.log"
        command = [exe,f"127.0.0.1:{session.port}","-game","-MULTIHOME=127.0.0.1",
                   "-RenderOffScreen","-unattended","-nosplash","-nosound","-NoSteam",
                   "-NoLiveCoding","-NoCrashDialog","-d3d11","-CourtStats",
                   "-PktLag=40","-PktIncomingLagMin=40","-PktIncomingLagMax=40",
                   f"-FractureSmoke={session.token}",f"-abslog={log}"]
        if profile:
            command.extend(["-ResX=1920","-ResY=1080","-ExecCmds=t.MaxFPS 0,r.VSync 0",
                            "-csvCaptureFrames=9000","-csvNoProcessingThread","-ExitAfterCsvProfiling"])
        else:
            command.extend(["-ResX=1280","-ResY=720","-ExecCmds=t.MaxFPS 30","-DUMPMOVIE"])
        session.peers["second"] = subprocess.Popen(command,cwd=exe.parent,
                                                   creationflags=subprocess.CREATE_NO_WINDOW)
        if profile:
            client = session.peers["second"]
            if client.wait(timeout=180)!=0:
                raise RuntimeError("Client profiling failed")
            del session.peers["second"]
            ticks = session.path(session.peers["server"],"ticks")
            session.stop("server")
            text = log.read_text(encoding="utf8",errors="replace")
            check_livery(text,True)
            if "Basalt court visuals loaded" not in text or "PktLag set to 40" not in text:
                raise ValueError("Missing client scene or lag")
            samples = [Sample.parse(line) for line in session.path(client,"csv").read_text().splitlines()]
            if len(samples)<40 or not all(row.players==2 and row.matches("second",2,True) for row in samples[4:]):
                raise ValueError("Client did not retain Moon possession")
            print("Host ticks",tick_report([float(x) for x in ticks.read_text().splitlines()],10))
            path, = set(profiles.glob("*.csv"))-existing
            summarize(path)
            return
        deadline = time.monotonic()+35
        joined = None
        while time.monotonic()<deadline:
            time.sleep(.25)
            if len(list(screens.glob("MovieFrame*.png")))>600:
                raise RuntimeError("Exceeded the preview frame limit")
            if replicated(session.collect(),2,True):
                if joined is None:
                    joined = time.monotonic()
                if time.monotonic()-joined>6:
                    break
            else:
                joined = None
        else:
            raise TimeoutError("Could not observe six seconds of replicated two-player play")
        session.stop("second")
        session.stop("server")
        frames = sorted(screens.glob("MovieFrame*.png"))
        if len(frames)<30:
            raise RuntimeError("Too few rendered frames")
        print("Rendered frames",len(frames),frames[-10])
    finally:
        for proc in session.peers.values():
            if proc.poll() is None:
                session.path(proc,"quit").touch()
        for proc in session.peers.values():
            try:
                proc.wait(timeout=8)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game",type=Path)
    parser.add_argument("--profile",action="store_true",help="Measure 1080p without saving images")
    args = parser.parse_args()
    capture(args.game.resolve(), args.profile)

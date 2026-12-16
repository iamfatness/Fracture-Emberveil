"""Local Development editor smoke test. The game writes telemetry from each process."""
import argparse
import json
import math
from pathlib import Path
import socket
import subprocess
import time
from typing import NamedTuple
import uuid


ROOT = Path(__file__).resolve().parents[1]


class Sample(NamedTuple):
    server: int
    authority: int
    players: int
    owned: int
    sun: int
    moon: int
    sun_bots: int
    moon_bots: int
    active: int
    hits: int
    sun_score: float
    moon_score: float
    elapsed: float

    @classmethod
    def parse(cls, line):
        values = line.split(",")
        sample = cls(*map(int, values[:10]), *map(float, values[10:]))
        if not all(map(math.isfinite, sample)) or not (
                0 <= sample.sun_score <= 100 and 0 <= sample.moon_score <= 100):
            raise ValueError(f"Invalid telemetry {line!r}")
        return sample

    def matches(self, name, humans, listen=False):
        server = name == "server"
        if self.server != int(server) or self.authority != int(server):
            return False
        if server and (self.players != humans or self.owned != (0 if listen else -1)):
            return False
        if not server and self.owned != {"first": 0, "second": 1}[name]:
            return False
        if not humans:
            return self[4:12] == (0,) * 8
        return (self.sun, self.moon, self.sun_bots, self.moon_bots) == (5, 5, 4, 6-humans)


def replicated(samples, humans, listen=False):
    required = {"server", "first", "second"} if humans == 2 else (
        {"server", "first"} if humans else {"server"})
    if listen:
        required.discard("first")
    if samples.keys() != required:
        return False
    host = samples["server"]
    for name, row in samples.items():
        if not row.matches(name, humans, listen):
            return False
        # Allow one second of uncontested gain for sampling and replication jitter.
        if abs(row.sun_score-host.sun_score) > 3 or abs(row.moon_score-host.moon_score) > 3:
            return False
    return True


def progressed(before, current):
    host = current["server"]
    return host.active > 0 and host.hits > 0 and all(
        row.sun_score + row.moon_score >= before[name].sun_score + before[name].moon_score + 1
        for name, row in current.items()
    )


def tick_report(times, required_seconds):
    if len(times) < 2 or not all(map(math.isfinite, times)):
        raise ValueError("Missing or invalid server tick timestamps")
    ms = [(b-a)*1000 for a, b in zip(times, times[1:])]
    seconds = times[-1]-times[0]
    if min(ms) <= 0 or seconds < required_seconds:
        raise ValueError("Server clock reversed or insufficient capture duration")
    ordered = sorted(ms)
    hz = len(ms)/seconds
    return dict(seconds=seconds, intervals=len(ms), hz=hz, meets60Hz=hz >= 60,
                p95Ms=ordered[math.ceil(.95*len(ms))-1],
                p99Ms=ordered[math.ceil(.99*len(ms))-1], worstMs=ordered[-1],
                over25Ms=sum(t > 25 for t in ms), over50Ms=sum(t > 50 for t in ms))


def movement_warnings(directory, listen=False):
    counts = {}
    for name in ("server", "first", "second"):
        if listen and name == "first":
            continue
        with (directory / f"{name}.log").open(encoding="utf8", errors="replace") as log:
            counts[name] = sum(
                "ignoring server correction" in line or
                "could not resolve the new relative movement base" in line or
                ("FNetGUIDCache::SupportsObject" in line and "StaticMeshComponent" in line)
                for line in log)
    return counts


class Session:
    def __init__(self, editor, timeout, packaged=False):
        self.packaged = packaged
        self.editor, self.timeout = editor, timeout
        self.token = uuid.uuid4().hex
        project = editor.parents[2] if packaged else ROOT
        if packaged and (editor.name.lower() != "fracture.exe" or editor.parent.name != "Win64"
                         or editor.parents[1].name != "Binaries" or not (project / "Content/Paks").is_dir()):
            raise ValueError("Expected a cooked Fracture/Binaries/Win64/Fracture.exe")
        self.directory = project / "Saved" / "Smoke" / self.token
        self.directory.mkdir(parents=True)
        self.peers = {}
        self.report = {"result": "running", "phases": [], "executable": str(editor), "packaged": packaged}
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.bind(("127.0.0.1", 0))
            self.port = sock.getsockname()[1]
        print("Local runtime evidence", self.directory, flush=True)

    def start(self, name):
        role = (["/Engine/Maps/Entry", "-server", f"-port={self.port}"]
                if name == "server" else [f"127.0.0.1:{self.port}", "-game"])
        if self.packaged and name == "server":
            role = ["/Engine/Maps/Entry?listen", f"-port={self.port}", "-ExecCmds=t.MaxFPS 64"]
        project_args = [] if self.packaged else [str(ROOT / "Fracture.uproject")]
        command = [str(self.editor), *project_args, *role,
                   "-MULTIHOME=127.0.0.1", "-RenderOffScreen", "-nullrhi", "-nosound", "-unattended",
                   "-nosplash", "-NoSteam", "-NoCrashDialog", "-NoLiveCoding",
                   *([] if name == "server" else ["-ExecCmds=t.MaxFPS 60"]), f"-FractureSmoke={self.token}",
                   f"-abslog={self.directory / (name + '.log')}"]
        peer = subprocess.Popen(command, cwd=self.editor.parent if self.packaged else ROOT, creationflags=subprocess.CREATE_NO_WINDOW)
        self.peers[name] = peer
        self.report[name] = peer.pid

    def path(self, peer, suffix):
        return self.directory / f"{peer.pid}.{suffix}"

    def collect(self):
        rows = {}
        for name, peer in self.peers.items():
            if peer.poll() is not None:
                raise RuntimeError(f"{name} exited unexpectedly ({peer.returncode})")
            try:
                text = self.path(peer, "csv").read_text(encoding="utf-8-sig")
            except (FileNotFoundError, PermissionError):
                continue
            complete, _, _ = text.rpartition("\n")
            if complete:
                rows[name] = Sample.parse(complete.splitlines()[-1])
        return rows

    def wait(self, phase, humans, condition=lambda rows: True):
        deadline = time.monotonic() + self.timeout
        previous = self.collect()
        while time.monotonic() < deadline:
            time.sleep(.25)
            rows = self.collect()
            if not replicated(rows, humans, self.packaged) or not condition(rows):
                continue
            if any(rows[name].elapsed <= previous[name].elapsed for name in previous):
                continue
            self.report["phases"].append({"phase": phase, "observed": {
                name: row._asdict() for name, row in rows.items()}})
            print(phase, rows["server"], flush=True)
            return rows
        raise TimeoutError(f"{phase} timed out with {rows!r}")

    def stop(self, name):
        peer = self.peers[name]
        if peer.poll() is not None:
            raise RuntimeError(f"{name} exited before requested disconnect")
        self.path(peer, "quit").touch()
        peer.wait(timeout=30)
        if peer.returncode:
            raise RuntimeError(f"{name} failed on shutdown ({peer.returncode})")
        del self.peers[name]

    def run(self):
        try:
            self.start("server")
            if not self.packaged:
                self.wait("empty dedicated authority", 0)
                self.start("first")
            start = self.wait("Sun possession and nine bots", 1)
            self.wait("bot hit, point occupancy and replicated score gain", 1,
                      lambda rows: progressed(start, rows))
            self.start("second")
            self.wait("Moon possession and eight bots", 2,
                      lambda rows: all(r.sun_score+r.moon_score >= 1 for r in rows.values()))
            # Measure real server frames, including hitches, while both clients
            # stay connected. The periodic scoreboard samples cannot show these.
            hold = 30
            deadline = time.monotonic() + hold
            while time.monotonic() < deadline:
                time.sleep(.25)
                if not replicated(self.collect(), 2, self.packaged):
                    raise RuntimeError("Lost replicated duel during pacing capture")
            self.stop("second")
            self.wait("bot refill after Moon leaves", 1)
            if not self.packaged:
                self.stop("first")
                self.wait("empty server and cleared score", 0)
            stamps = self.path(self.peers["server"], "ticks")
            self.stop("server")
            self.report["serverPacing"] = tick_report(
                [float(t) for t in stamps.read_text().splitlines()], hold)
            print("Listen host" if self.packaged else "Dedicated server game mode", self.report["serverPacing"])
            warnings = movement_warnings(self.directory, self.packaged)
            self.report["movementWarnings"] = warnings
            if any(warnings.values()):
                raise RuntimeError(f"Unresolved movement bases or ignored corrections {warnings}")
            self.report["result"] = "passed"
        except BaseException as error:
            self.report.update(result="failed", error=str(error))
            raise
        finally:
            for peer in self.peers.values():
                if peer.poll() is None:
                    self.path(peer, "quit").touch()
                    try:
                        peer.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        peer.kill()
                        peer.wait()
            (self.directory / "report.json").write_text(json.dumps(self.report, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("editor", type=Path)
    parser.add_argument("--timeout", type=int, default=180, help="seconds per phase")
    parser.add_argument("--packaged", action="store_true", help="Run the cooked Win64 Development executable")
    args = parser.parse_args()
    if not args.editor.is_file() or args.timeout < 1:
        parser.error("Provide an Unreal executable and a positive per-phase timeout")
    Session(args.editor.resolve(), args.timeout, args.packaged).run()

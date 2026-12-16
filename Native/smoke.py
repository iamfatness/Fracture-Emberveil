"""Local Development editor smoke test. The game writes telemetry from each process."""
import argparse
import json
import math
from pathlib import Path
import socket
import re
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


def movement_warnings(directory, listen=False, names=("server", "first", "second")):
    counts = {}
    for name in names:
        if listen and name == "first":
            continue
        with (directory / f"{name}.log").open(encoding="utf8", errors="replace") as log:
            counts[name] = sum(
                "ignoring server correction" in line or
                "could not resolve the new relative movement base" in line or
                ("FNetGUIDCache::SupportsObject" in line and "StaticMeshComponent" in line)
                for line in log)
    return counts


def motion_metrics(lines, team):
    rows = []
    for line in lines:
        sample = tuple(map(float, line.split(",")))
        if len(sample) not in (13, 15) or not all(map(math.isfinite, sample)) or sample[1] not in (0, 1):
            raise ValueError("Invalid motion sample")
        if sample[1] == team and sample[0] < 29:
            rows.append(sample)
    if (len(rows) < 80 or rows[-1][0] - rows[0][0] < 26 or
            any(b[0] <= a[0] for a, b in zip(rows, rows[1:]))):
        raise ValueError(f"Missing or invalid team {team} movement trace")
    alive = [r for r in rows if r[8] > 0]
    if not alive:
        raise ValueError("No living movement samples")
    # Exclude respawn displacements and don't count standing still as a reversal.
    steps = [math.dist(a[2:4], b[2:4]) for a, b in zip(rows, rows[1:])
             if min(a[8], b[8]) > 0 and b[0]-a[0] < .4]
    pings = sorted(r[12] for r in alive if r[12] > 0)
    result = dict(samples=len(rows), travelM=round(sum(d for d in steps if d < 190)/100, 2),
                  left=min(r[6] for r in alive), right=max(r[6] for r in alive),
                  ascent=max(r[7] for r in alive), descent=min(r[7] for r in alive),
                  sweeps=len({r[9] for r in alive if r[9] > rows[0][9]}),
                  veils=len({r[10] for r in alive if r[10] > rows[0][10]}),
                  rallies=len({r[11] for r in alive if r[11] > rows[0][11]}),
                  medianPingMs=pings[len(pings)//2] if pings else None)
    for channel, index in (("receive", 13), ("send", 14)):
        # Skip the initial connection burst and include time spent waiting for a wave.
        rates = sorted(r[index] for r in rows if r[0] >= 3 and len(r) == 15 and r[index] >= 0)
        if rates:
            result[channel + "BytesPerSec"] = dict(median=rates[len(rates)//2], peak=rates[-1])
    if (result["travelM"] < 5 or result["left"] >= -60 or result["right"] <= 60 or
            result["ascent"] < 100 or result["descent"] > -100 or
            result["sweeps"] < 3 or not result["veils"] or not result["rallies"]):
        raise ValueError(f"Insufficient team {team} motion or ability activation {result}")
    return result


def wave_returns(lines, team):
    # Require a server-confirmed defeat followed by life on the correct side.
    # One transition can explain at most one client adjustment.
    previous, returns = None, []
    for line in lines:
        row = tuple(map(float, line.split(",")))
        if row[1] != team:
            continue
        if previous and previous[8] <= 0 < row[8] and row[2]*(1 if team else -1) > 1100:
            returns.append((previous[2:4], row[2:4]))
        previous = row
    return returns


def correction_stats(log, returns=()):
    if not re.search(r'p\.NetShowCorrections\s*=\s*"?1', log):
        raise ValueError("Movement correction diagnostics inactive")
    corrections, wave = [], []
    unmatched = list(returns)
    for line in log.splitlines():
        if "*** Client: Error for" in line:
            match = re.search(r" is ([0-9.]+) LocDiff", line)
            if not match:
                raise ValueError("Unknown correction log format")
            magnitude = float(match[1])
            if not math.isfinite(magnitude):
                raise ValueError("Invalid correction distance")
            coords = re.findall(r"(?:Client|Server)Loc\(X=([-0-9.]+) Y=([-0-9.]+)", line)
            if magnitude > 300 and len(coords) == 2:
                old, new = [tuple(map(float, pair)) for pair in coords]
                # The original pose was stationary. The first live sample
                # can include a quarter second of movement after respawn.
                event = next((e for e in unmatched if math.dist(e[0], old) < 5 and
                              math.dist(e[1], new) < 150), None)
                if event:
                    unmatched.remove(event)
                    wave.append(magnitude)
                    continue
            corrections.append(magnitude)
    positive = sorted(v for v in corrections if v > 0)
    return dict(total=len(corrections)+len(wave), waveReturnsCm=wave,
                positive=len(positive), noDisplacement=len(corrections)-len(positive),
                maxCm=max(positive, default=0), above10cm=sum(v > 10 for v in positive),
                p95Cm=positive[math.ceil(.95*len(positive))-1] if positive else None)


def remote_updates(stamps):
    # Signed by whether the proxy was alive and moving at least 1 m/s.
    # Include coalesced deliveries. Only adjacent moving samples form a gap.
    if any(not math.isfinite(t) or not t for t in stamps):
        raise ValueError("Invalid remote movement clock")
    gaps = []
    for a, b in zip(stamps, stamps[1:]):
        if abs(b) < abs(a):
            raise ValueError("Remote movement clock reversed")
        if a > 0 and b > 0:
            gaps.append((b-a)*1000)
    if len(gaps) < 100 or sum(gaps) < 1000:
        raise ValueError("Too little moving proxy evidence")
    gaps.sort()
    return dict(intervals=len(gaps), movingSeconds=sum(gaps)/1000,
                meanHz=1000*len(gaps)/sum(gaps), medianMs=gaps[len(gaps)//2],
                p95Ms=gaps[math.ceil(.95*len(gaps))-1], p99Ms=gaps[math.ceil(.99*len(gaps))-1],
                maxMs=gaps[-1], above50Ms=sum(t > 50 for t in gaps))


def measure_motion(directory, report):
    def read(name, team):
        path = directory / f"{report[name]}.motion"
        return motion_metrics(path.read_text(encoding="utf-8-sig").splitlines(), team)
    result = {"authority": [read("server", side) for side in (0, 1)]}
    for name, side in (("first", 0), ("second", 1)):
        if name not in report:
            continue
        motion = read(name, side)
        log = (directory / f"{name}.log").read_text(encoding="utf8", errors="replace")
        lag = report["requestedOneWayMs"]
        if lag:
            for key in ("PktLag", "PktIncomingLagMin", "PktIncomingLagMax"):
                if not re.search(rf"LogNet: {key} set to {lag}\b", log):
                    raise ValueError(f"Missing {key} confirmation for {name}")
            if (motion["medianPingMs"] or 0) < 2*lag:
                raise ValueError("Measured ping inconsistent with requested delay")
        server = directory / f"{report['server']}.motion"
        events = wave_returns(server.read_text(encoding="utf-8-sig").splitlines(), side)
        updates = directory / f"{report[name]}.updates"
        result[name] = dict(motion, corrections=correction_stats(log, events),
                            remoteUpdates=remote_updates([float(t) for t in updates.read_text().splitlines()]))
    return result



def pacing_failures(report):
    """Local regression thresholds for the controlled two-player motion test."""
    failures = []
    ticks = report["serverPacing"]
    if ticks["hz"] < 60 or ticks["p99Ms"] > 20 or ticks["over50Ms"]:
        failures.append("server frame pacing")
    for name in (("second",) if report["packaged"] else ("first", "second")):
        peer = report["motion"][name]
        updates = peer["remoteUpdates"]
        if updates["meanHz"] < 55 or updates["p99Ms"] > 35 or updates["movingSeconds"] < 5:
            failures.append(f"{name} remote movement")
        if any(peer.get(direction + "BytesPerSec", {}).get("median", 0) <= 0
               for direction in ("send", "receive")):
            failures.append(f"{name} missing traffic counters")
    return failures


class Session:
    burst = open_burst = False
    insights = False
    full_court = False
    team_size = 5
    rendered_peer = None
    film = False
    uncombined = False
    spring = False
    catchup = False
    fast_replication = False
    host_hz = 64
    jitter = loss = 0
    variation = 'both'

    split_catchup = None
    split_remainder = None
    remainder = False
    centered = False
    continuity = True
    legacy_window = False
    split_continuity = None
    taps = False
    counters = False
    push_baseline = False
    pairs = False
    spacing = True
    ally_spacing = True
    force_spacing = False
    ease_spacing = follow = False

    def smoothing_args(self, name):
        if name=="server":
            return []
        if not self.uses_continuity(name):
            return ["-CourtBaseline"]
        if self.split_continuity:
            return ["-CourtContinuity","-CourtShortWindow"]
        return ["-CourtContinuity"] if self.legacy_window else []

    def uses_continuity(self, name):
        if self.split_continuity:
            if name=="seat9":
                return True
            return self.balanced_observer(name,self.split_continuity)
        return self.continuity and name!="server"

    @staticmethod
    def balanced_observer(name, phase):
        group = ("seat1","seat4","seat5","seat8") if phase=="first" else (
            "seat2","seat3","seat6","seat7")
        return name in group

    def uses_remainder(self, name):
        if self.split_remainder:
            # One seat at each frame cap and two on each team.
            return self.balanced_observer(name,self.split_remainder)
        return self.remainder and name!="server"

    def uses_catchup(self, name):
        if name=="server":
            return False
        if self.split_catchup:
            first = name in ("seat1","seat2","seat5","seat6")
            return name not in ("seat0","seat9") and first==(self.split_catchup=="first")
        return self.catchup

    def emulation(self):
        settings = {}
        incoming = 0 if self.variation == "upload" else self.jitter
        if self.lag:
            settings.update(PktLag=self.lag, PktIncomingLagMin=self.lag-incoming,
                            PktIncomingLagMax=self.lag+incoming)
        if self.jitter and self.variation != "download":
            settings["PktLagVariance"] = self.jitter
        if self.loss:
            settings.update(PktLoss=self.loss, PktIncomingLoss=self.loss)
        return settings

    check_pacing = False
    client_fps = 60
    motion = False
    lag = 0
    project = ROOT / "Fracture.uproject"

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

    def fps_for(self, name):
        return self.client_fps

    def start(self, name):
        role = (["/Engine/Maps/Entry", "-server", f"-port={self.port}"]
                if name == "server" else [f"127.0.0.1:{self.port}", "-game"])
        if self.packaged and name == "server":
            role = ["/Engine/Maps/Entry?listen", f"-port={self.port}", f"-ExecCmds=t.MaxFPS {self.host_hz}"]
        if name == "server" and self.full_court:
            if self.burst:
                role.append("-CourtBurst")
                if self.open_burst:
                    role.append("-CourtOpenBurst")
            if self.fast_replication:
                role.append("-CourtFastReplication")
            if self.host_hz != 64:
                role.extend([f"-ini:Engine:[/Script/OnlineSubsystemUtils.IpNetDriver]:NetServerMaxTickRate={self.host_hz}",
                             f"-ini:Engine:[/Script/Engine.Engine]:NetClientTicksPerSecond={12*self.host_hz}"])
        project_args = [] if self.packaged else [str(self.project)]
        command = [str(self.editor), *project_args, *role,
                   "-MULTIHOME=127.0.0.1", "-RenderOffScreen", "-nullrhi", "-nosound", "-unattended",
                   "-nosplash", "-NoSteam", "-NoCrashDialog", "-NoLiveCoding",
                   *([] if name == "server" else [f"-ExecCmds=t.MaxFPS {self.fps_for(name)}"]), f"-FractureSmoke={self.token}",
                   f"-abslog={self.directory / (name + '.log')}"]
        if self.insights and name in ("server",self.rendered_peer):
            command.extend(["-trace=cpu,frame",f"-tracefile={self.directory / (name+'.utrace')}"])
        if self.full_court:
            command.extend(["-FullCourt", "-corelimit=4"])
            if not self.spacing:
                command.append("-CourtCapsuleOnly")
            elif self.force_spacing:
                command.append("-CourtSpacing")
                if self.ally_spacing:
                    command.append("-CourtAllySpacing")
            if self.follow and name!="server":
                command.append("-CourtFollow")
            if self.ease_spacing:
                command.append("-CourtEaseSpacing")
            if self.pairs:
                command.append("-CourtPairs")
            if self.counters:
                command.append("-CourtCounters")
                if self.push_baseline:
                    command.append("-CourtPushBaseline")
            if self.taps:
                command.append("-CourtTaps")
            if self.team_size==6:
                command.append("-CourtTwelve")
        if name == self.rendered_peer:
            command.remove("-nullrhi")
            command.extend(["-CourtRenderTest","-d3d11","-CourtStats"])
            if self.film:
                command.extend(["-CourtFilm","-ResX=1280","-ResY=720"])
            else:
                command.extend(["-ResX=1920","-ResY=1080"])
        if self.motion:
            command.append("-FractureMotion")
            if name != "server":
                index = command.index(f"-ExecCmds=t.MaxFPS {self.fps_for(name)}")
                if not self.film:
                    command[index] += ",p.NetShowCorrections 1"
                command.extend(self.smoothing_args(name))
                if self.spring:
                    command.append("-CourtSpring")
                if self.uses_remainder(name):
                    command.append("-CourtRemainder")
                    if self.centered:
                        command.append("-CourtCentered")
                if self.uses_catchup(name):
                    command.append("-CourtCatchup")
                if self.uncombined:
                    command[index] += ",p.NetEnableMoveCombining 0"
                command.extend(f"-{k}={v}" for k,v in self.emulation().items())
        peer = subprocess.Popen(command, cwd=self.editor.parent if self.packaged else self.project.parent, creationflags=subprocess.CREATE_NO_WINDOW)
        self.peers[name] = peer
        self.report[name] = peer.pid

    def path(self, peer, suffix):
        return self.directory / f"{peer.pid}.{suffix}"

    def collect(self):
        rows = {}
        for name, peer in self.peers.items():
            if peer.poll() is not None:
                raise RuntimeError(f"{name} exited unexpectedly ({peer.returncode})")
            # Older builds may deny the read while UE appends a sample.
            # Retry only a sharing conflict. Never reuse cached player state.
            text = ""
            for attempt in range(5):
                try:
                    text = self.path(peer, "csv").read_text(encoding="utf-8-sig")
                    break
                except FileNotFoundError:
                    break
                except PermissionError:
                    if attempt == 4:
                        raise
                    time.sleep(.005)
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
            if self.motion:
                for peer in self.peers.values():
                    self.path(peer, "drive").touch()
            hold = 30
            deadline = time.monotonic() + hold
            while time.monotonic() < deadline:
                time.sleep(.25)
                rows = self.collect()
                if not replicated(rows, 2, self.packaged):
                    raise RuntimeError(f"Lost replicated duel during pacing capture {rows!r}")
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
            if self.motion:
                self.report["motion"] = measure_motion(self.directory, self.report)
                print(self.report["motion"])
                failures = pacing_failures(self.report)
                self.report["pacingFailures"] = failures
                if self.check_pacing and failures:
                    raise RuntimeError(f"Local pacing regression {failures}")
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
    parser.add_argument("--motion", action="store_true")
    parser.add_argument("--lag", type=int, default=0, help="Simulated one-way ms per direction on remote clients")
    parser.add_argument("--client-fps", type=int, default=60, choices=(60, 120, 144, 240))
    parser.add_argument("--check-pacing", action="store_true", help="Fail on local motion timing regressions")
    args = parser.parse_args()
    if args.check_pacing and not args.motion:
        parser.error("--check-pacing requires --motion")
    if not args.editor.is_file() or args.timeout < 1:
        parser.error("Provide an Unreal executable and a positive per-phase timeout")
    if not 0 <= args.lag <= 100 or (args.lag and not args.motion):
        parser.error("Use --motion with a lag between 0 and 100 ms")
    session = Session(args.editor.resolve(), args.timeout, args.packaged)
    session.check_pacing = args.check_pacing
    session.client_fps = args.client_fps
    session.report["clientFpsCap"] = args.client_fps
    session.lag, session.motion = args.lag, args.motion
    session.report["requestedOneWayMs"] = args.lag
    session.run()

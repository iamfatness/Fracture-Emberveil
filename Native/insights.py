"""Offline Unreal Insights timing export for a paired court capture."""
import argparse
import csv
import json
import math
import subprocess
from collections import defaultdict
from pathlib import Path


TIMERS = ("Fracture_*,*WaitForFrame*,*WaitUntilTasksComplete*,*FrameSync*,"
          "*Garbage*,*Sleep*,*FlushRenderingCommands*,*NetDriver*,*MaxTickRate*")


def export(exe, root, name, bounds=None):
    trace = root / (name+".utrace")
    suffix = "-peak" if bounds else "-timers"
    target = root / (name+suffix+".csv")
    if target.is_file() and trace.is_file() and target.stat().st_mtime_ns>=trace.stat().st_mtime_ns:
        return target
    if not trace.is_file() or exe.name.lower()!="unrealinsights.exe":
        raise ValueError("Expected local UnrealInsights.exe and an existing trace")
    if any(c.isspace() or c in ";|" for c in target.as_posix()):
        raise ValueError("Use an export folder without whitespace, semicolons or pipes")
    command = (f"TimingInsights.ExportTimingEvents {target.as_posix()} "
               "-columns=ThreadName,TimerName,StartTime,EndTime ")
    if bounds:
        command += (f"-threads=GameThread -timers=* -startTime={bounds[0]-.02:.7f} "
                    f"-endTime={bounds[1]+.02:.7f}")
    else:
        command += f"-timers={TIMERS}"
    # Unreal parses the raw Windows command line and needs quotes around the
    # command value only. Invoke the executable directly without a shell.
    args = subprocess.list2cmdline([exe,"-NoUI","-AutoQuit","-unattended","-nosplash","-NoCrashDialog"])
    args += f' -OpenTraceFile="{trace}" -ABSLOG="{root/(name+suffix+"-insights.log")}"'
    args += f' -ExecOnAnalysisCompleteCmd="{command}"'
    subprocess.run(args,executable=exe,cwd=exe.parent,
                   timeout=180,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
    if not target.is_file():
        raise ValueError("No timing export. Inspect the local Insights log")
    return target


def summarize(events, stamps, host):
    anchor = "Fracture_HostSample" if host else "Fracture_ViewSample"
    markers = sorted(start for name,thread,start,end in events if name==anchor and thread=="GameThread")
    if len(markers)!=len(stamps) or len(markers)<2:
        raise ValueError(f"Expected {len(stamps)} {anchor} events, found {len(markers)}")
    def gaps(times):
        if not all(map(math.isfinite,times)) or any(b<=a for a,b in zip(times,times[1:])):
            raise ValueError("Invalid timing markers")
        return [1000*(b-a) for a,b in zip(times,times[1:])]
    intervals = gaps(stamps)
    drift = max(abs(a-b) for a,b in zip(gaps(markers),intervals))
    if drift>1:
        raise ValueError(f"Timing marker disagreement {drift} ms")
    peak = intervals.index(max(intervals))
    left,right = markers[peak:peak+2]
    totals = defaultdict(list)
    overlaps = defaultdict(float)
    for name,thread,start,end in events:
        if not math.isfinite(start) or not math.isfinite(end) or start>end:
            raise ValueError("Invalid Insights timing event")
        if start<markers[0] or end>markers[-1]:
            continue
        if name.startswith("Fracture_"):
            totals[name].append((end-start)*1000)
        if start<right and end>left and thread=="GameThread":
            overlaps[name] += 1000*(min(end,right)-max(start,left))
    required = {"Fracture_Pawn","Fracture_Movement"}
    required.update(["Fracture_Dominion"] if host else ["Fracture_MovementReceived","Fracture_HUD","Fracture_EvaluatePose"])
    if missing:=required-set(totals):
        raise ValueError(f"Missing CPU scopes {sorted(missing)}")
    def stats(values):
        values.sort()
        return dict(count=len(values),p99Ms=values[math.ceil(.99*len(values))-1],maxMs=values[-1])
    return dict(samples=len(markers),maxDeltaErrorMs=drift,peakMs=intervals[peak],traceWindow=[left,right],
                gameThreadWrites=sum(name=="Fracture_WriteSample" and thread=="GameThread"
                                     and left_time>=markers[0] and right_time<=markers[-1]
                                     for name,thread,left_time,right_time in events),
                peakStartSeconds=stamps[peak]-stamps[0],peakGameThreadMs=dict(overlaps),
                scopes={k:stats(v) for k,v in totals.items()})


def peak_scopes(events, bounds):
    left,right = bounds
    # Inclusive CPU times can nest. Never add parent and child times together.
    longest = {}
    for name,thread,a,b in events:
        if thread!="GameThread" or b<=left or a>=right:
            continue
        overlap = 1000*(min(right,b)-max(left,a))
        longest[name] = max(overlap,longest.get(name,0.))
    if "Frame" not in longest:
        raise ValueError("Missing game thread frame at peak")
    return dict(sorted(longest.items(),key=lambda item:-item[1])[:16])


def read_events(path):
    with path.open(encoding="utf-8-sig",newline="") as stream:
        return [(r["TimerName"],r["ThreadName"],float(r["StartTime"]),float(r["EndTime"]))
                for r in csv.DictReader(stream)]


def analyze(exe, root):
    report = json.loads((root/"court.json").read_text(encoding="utf8"))
    peer = report["renderedPeer"]
    if not report.get("insights") or peer not in ("seat9","seat11"):
        raise ValueError("Expected a packaged listen court --insights run")
    result = {}
    for name, suffix in (("server","ticks"),(peer,"frames")):
        events = read_events(export(exe,root,name))
        stamps = list(map(float,(root/f"{int(report[name])}.{suffix}").read_text().splitlines()))
        result[name] = summarize(events,stamps,name=="server")
        bounds = result[name]["traceWindow"]
        detailed = read_events(export(exe,root,name,bounds))
        result[name]["longestPeakScopesMs"] = peak_scopes(detailed,bounds)
        result[name]["peakClock"] = stamps[0]+result[name]["peakStartSeconds"]
    (root/"insights.json").write_text(json.dumps(result,indent=2))
    return result


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("exe",type=Path)
    parser.add_argument("run",type=Path)
    args = parser.parse_args()
    print(json.dumps(analyze(args.exe.resolve(),args.run.resolve()),indent=2))

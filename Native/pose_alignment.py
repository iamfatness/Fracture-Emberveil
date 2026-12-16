"""Compare offscreen clients with the latest sampled host pose on the same PC."""
from bisect import bisect_right
import json
import math
from pathlib import Path
from statistics import median
import sys

from court_load import group


def samples(ticks, moves):
    rows = {}
    for line in moves:
        index, received, processed, x, y, speed, *_ = line.split(",")
        key = int(index)
        if key in rows or not 0 <= key < len(ticks):
            raise ValueError("Invalid host sample")
        rows[key] = float(x), float(y), float(speed)
    return rows


def distance(ticks, host, visual):
    errors = []
    for line in visual:
        t, _, _, x, y, u, v = map(float, line.split(","))
        tick = bisect_right(ticks, t)-1
        if tick not in host or tick == len(ticks)-1 or t-ticks[tick] > .05:
            continue
        hx, hy, speed = host[tick]
        # Both sides moving. Exclude stationary targets and defeated pawns.
        if speed < 100 or math.hypot(u, v) < 100:
            continue
        errors.append(math.hypot(x-hx, y-hy))
    if not errors or not all(map(math.isfinite, errors)):
        raise ValueError("No valid overlapping movement")
    errors.sort()
    return dict(frames=len(errors), median=median(errors),
                p95=errors[math.ceil(.95*len(errors))-1], p99=errors[math.ceil(.99*len(errors))-1])


def compare(root):
    report = json.loads((root/"court.json").read_text())
    ticks = list(map(float, (root/f"{report['server']}.ticks").read_text().splitlines()))
    if not all(a < b for a, b in zip(ticks,ticks[1:])):
        raise ValueError("Unordered host clock")
    host = {k:samples(ticks,v) for k,v in group(root/f"{report['server']}.moves").items()}
    result = {}
    for seat in (1,3,5,7):
        names = [f"seat{seat}", f"seat{seat+1}"]
        names.sort(key=lambda k:report["clients"][k]["continuity"])
        a,b = [report["clients"][name] for name in names]
        if a["continuity"] or not b["continuity"] or a["fpsCap"] != b["fpsCap"]:
            raise ValueError("Unmatched observers")
        shared = sorted(set(host)-{a["id"],b["id"]})
        if len(shared)!=7:
            raise ValueError("Expected seven shared remote origins")
        rows = []
        for name in names:
            visual = group(root/f"{report[name]}.visual")
            rows.append([distance(ticks,host[k],visual[k]) for k in shared])
        metrics = {}
        for field in ("median","p95","p99"):
            old,new = [[r[field] for r in row] for row in rows]
            metrics[field] = dict(engineCm=median(old),continuityCm=median(new),
                medianChangeCm=median(y-x for x,y in zip(old,new)),lower=sum(y<x for x,y in zip(old,new)))
        result[seat] = dict(fps=a["fpsCap"],frames=[sum(r["frames"] for r in row) for row in rows],**metrics)
    return result


if __name__ == "__main__":
    print(json.dumps(compare(Path(sys.argv[1])),indent=2))

"""Compare alternate remote model movement on the same recorded local frames."""
import argparse
import json
import math
from pathlib import Path

import reversals
from court_load import group, model_motion, displacement, continuity_reference


def alternate(lines, shifts, trial):
    if not len(lines)==len(shifts)==len(trial) or not lines:
        raise ValueError("Incomplete comparison")
    result = []
    for row, base, test in zip(lines, shifts, trial):
        t,x,y,m,n,u,v = map(float,row.split(","))
        stamp,dx,dy = map(float,base.split(","))
        other,a,b = map(float,test.split(","))
        if not t==stamp==other or not math.hypot(a,b)<=2.00001:
            raise ValueError("Trial clock or shift invalid")
        mx,my = m-dx+a,n-dy+b
        if (a or b) and not math.hypot(mx-x,my-y)<=20.002:
            raise ValueError("Trial pose outside distance bound")
        result.append(f"{t},{x},{y},{mx},{my},{u},{v}")
    return result


def compare(root):
    report = json.loads((root/"court.json").read_text())
    clients = report["clients"]
    ids = {c["id"] for c in clients.values()}
    if len(ids)!=10 or len(clients)!=10:
        raise ValueError("Expected ten remote clients")
    turns = {"steady":[], "trial":[]}
    for seat,c in clients.items():
        visual,base,test = [group(root/f"{report[seat]}.{suffix}") for suffix in ("visual","shift","trial")]
        if not set(visual)==set(base)==set(test)==ids-{c["id"]}:
            raise ValueError("Mismatched comparison streams")
        c["streams"] = {}
        for player,lines in visual.items():
            continuity_reference(lines,base[player])
            alt = alternate(lines,base[player],test[player])
            if all(float(s.split(",")[1])==float(s.split(",")[2])==0 for s in test[player]):
                raise ValueError("Inactive trial")
            pair = c["streams"][player] = {}
            for name,rows in (("steady",lines),("trial",alt)):
                pair[name] = displacement(rows)
                turns[name].extend(reversals.reversals(rows))
    result = {}
    for name,events in turns.items():
        details = result[name] = model_motion(clients,field=name)
        details["reversals"] = reversals.summary(events).get("shown")
        details["count"] = len(events)
        details["caps"] = {cap:model_motion(clients,[seat for seat,c in clients.items()
                               if c["fpsCap"]==cap],name)["medianP99Cm"]
                           for cap in sorted({c["fpsCap"] for c in clients.values()})}
    return result


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path)
    print(json.dumps(compare(parser.parse_args().directory),indent=2))

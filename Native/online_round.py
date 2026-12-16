"""Check a complete Dominion match and private results on offscreen loopback."""
import argparse
import json
import math
from pathlib import Path
import re
import subprocess

from smoke import Session


def snapshots(text):
    records = {}
    for line in re.findall(r"Court final ([^\r\n]+)", text):
        key,side,winner,local,point,damage,blows,downs = line.split()
        row = (int(side),int(winner),int(local),float(point),float(damage),int(blows),int(downs))
        if (int(key)<0 or any(v not in (0,1) for v in row[:3]) or
                not all(math.isfinite(v) and v>=0 for v in row[3:])):
            raise ValueError("Invalid round snapshot")
        records.setdefault(int(key),[]).append(row)
    if any(len(series)<30 or len(set(series))!=1 for series in records.values()):
        raise ValueError("Short or unstable round snapshot")
    return {k:v[0] for k,v in records.items()}


def check_results(server, client, winner):
    host, peer = snapshots(server), snapshots(client)
    if len(host)!=2 or len(peer)!=1 or {v[:3] for v in host.values()}!={(0,winner,1),(1,winner,0)}:
        raise ValueError("Missing server records or wrong result audience")
    key,row = next(iter(peer.items()))
    if row[:3]!=(1,winner,1) or key not in host or row[3:]!=host[key][3:] or min(row[3:5])<=0:
        raise ValueError("Wrong personal record on Moon client")
    return dict(winner=winner, point=row[3], damage=row[4], finalBlows=row[5], defeats=row[6])


def run(game):
    session = Session(game/"Fracture/Binaries/Win64/Fracture.exe",300,packaged=True)
    session.motion = True
    session.lag = 40
    session.client_fps = 144
    report = session.report
    try:
        session.start("server")
        session.wait("Sun host",1)
        session.start("second")
        session.wait("Moon peer",2)
        # Only drive the remote player. Distinct personal records expose a swapped owner.
        session.path(session.peers["second"],"drive").touch()
        final = session.wait("Score limit",2,lambda rows: all(
            max(r.sun_score,r.moon_score)==100 for r in rows.values()))
        end = final["server"]
        session.timeout = 25
        fresh = session.wait("Next round",2,lambda rows: all(
            r.sun_score==r.moon_score==0 for r in rows.values()))
        elapsed = fresh["server"].elapsed-end.elapsed
        if not 9.25<=elapsed<=10.75:
            raise ValueError(f"Unexpected intermission {elapsed}")
        session.stop("second")
        session.stop("server")
        def log(name):
            return (session.directory/f"{name}.log").read_text(encoding="utf8",errors="replace")
        report["snapshot"] = check_results(log("server"),log("second"),int(end.moon_score==100))
        report["intermissionSeconds"] = elapsed
        print("Replicated result",report["snapshot"],"reset after",elapsed)
        report["result"] = "passed"
    except BaseException as error:
        report.update(result="failed",error=str(error))
        raise
    finally:
        for process in session.peers.values():
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
        (session.directory/"round.json").write_text(json.dumps(report,indent=2))


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game",type=Path)
    run(parser.parse_args().game.resolve())

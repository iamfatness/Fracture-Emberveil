"""Group active Veil damage frames by opposing Basalt lineup."""
import json
from collections import Counter
from pathlib import Path
from sys import argv


def exposure(file):
    groups = {name: Counter() for name in ("Dive", "Poke")}
    with file.open(encoding="utf8") as stream:
        for line in stream:
            row = json.loads(line)
            pair = {row["a"], row["b"]}
            if row["map"] != "Basalt" or row["variant"] != "reference" or "Brawl" not in pair:
                continue
            group = groups[(pair-{"Brawl"}).pop()]
            vael, = (p for p in row["stats"] if p["hero"] == "Vael")
            won = vael["team"] == row["winner"]
            if row["first"] in (0, 1):
                opening = "first" if vael["team"] == row["first"] else "behind"
                group[opening] += 1
                group[opening+"Wins"] += int(won)
            group.update(games=1, wins=int(won),
                         guarded=vael["guardedTicks"], bypassed=vael["openTicks"],
                         deaths=vael["deaths"], alive=vael["alive"])
    return groups


if __name__ == "__main__":
    print(json.dumps({Path(f).stem: exposure(Path(f)) for f in argv[1:]}, indent=2))

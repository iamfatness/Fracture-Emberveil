# Fracture 0.13 private playtest

Run python Web/build.py and then npm ci and npm run build from Forge. The competitive HTML embeds Three.js. The private Worker uses Web/worker.mjs, COURT and INVITE with a v13 room namespace. Add &solo=1 to a private link without a room to start in local practice mode. Choose a hero to start. The bracket keys adjust sensitivity, M mutes speech and sound, Tab shows kits, Q leaves. Use Review round before starting another match. Exported JSON stays local until shared. Local summary follows the slot only while connected. It estimates the wait, time alive, elevation and returns, sampling at roughly 5 Hz. A return ends at first entry after revival. A death without a subsequent entry is not a completed return.

## Multiplayer playtesting

The browser predicts up to 150 ms of local walking at 60 Hz using shared acceleration and map collision. Each 20 Hz snapshot includes the latest accepted input sequence for that socket. The client replaces its predicted pose and replays pending movement. The Worker samples held inputs, so this replay is approximate. A gap over 250 ms clears prediction. Jump, ability displacement, player separation, damage, healing, ring occupancy and victory use server results.

Press **P** in the online 3D view to see the latest input acknowledgement delay and snapshot arrival gap. Acknowledgement delay includes waiting for the server tick and browser scheduling. It measures send to snapshot receipt, not one-way latency or hit confirmation. Only newly acknowledged sequences are timed.

Press **Q** or finish a round, then choose **Review round** and **Export JSON**. The trace stays local. Compare similar matches by map, team size, heroes and bot participation.

- `objective` uses 60 Hz simulation counters through the last recorded frame. Contested seconds include tied and majority seconds. Empty rings do not count.
- `teams` lists West then East with the final recorded lineup and total effective healing, including self-heals. Slot totals persist across substitutions. Use frame history to identify swaps.
- `network` reports sample count, median, p95 and maximum for input acknowledgement delay and snapshot gaps in milliseconds, plus horizontal correction distance in meters before smoothing. Resets are excluded from corrections. Missing samples and offline network reports are null.

Objective and team totals include play before joining. Network measurements cover the local connection only. The replay records server positions.

## Checks

At project root run each Tests/*.cjs with Node and use Python Playwright with CHROMIUM set for Tests/network.py, Tests/roster.py, Tests/render.py, Tests/replay.py and Forge/tests/competitive.py. Tests/views.py takes an offline HTML and filename prefix as arguments and writes JPGs to /tmp on Linux. For comparison, run against v012 with prefix prior and v013 with prefix real.

From Balance/tempo run

```sh
bash run.sh
CONTROL=1 FIVE=1 EXPECTED=384 bash run.sh control.csv
SPREAD=2 FIVE=1 EXPECTED=384 bash run.sh spread.csv
node routes.cjs > routes.csv
python verify.py
python compare.py
python report.py
```

The PDF uses reportlab and the comparison frames above. The standard run uses 32 phases per map, both sides and all three matchups for each format. This is bot testing with correlated trials and tuning on the same seed set. Conditions change together including bot behavior, map and scoring rules. Control uses Brawl tactics, spread doubles horizontal aim error. Earlier v012 runs in ../depth use their own frozen engine.

The ring uses a 3.7, 4.65 or 5.2 meter radius for 3, 5 or 6 per team. Only living players inside count. A tie pauses scoring. A contested majority scores 1.25% per second. Sole control earns 3%. Wait time is the format minimum (2.55, 2.95 or 3.1 seconds) plus time until the next 3-second wave. A 33% return speed boost ends on attack, ability use, damage or crossing the approach threshold. Routes use the default Dive roster or a same-role substitution. Both teams run toward center with no enemies or skills. Estimated average total assumes uniformly distributed wave timing. Actual waits depend on fights and starting slots.

Known limitations include prototype models, browser-dependent synthesized speech, no human match dataset and no consumer GPU frame-rate validation.

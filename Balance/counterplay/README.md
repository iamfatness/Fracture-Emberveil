# Fracture 0.11 / counterplay

Run from the project root with Node 22+ and Python 3. Build the web client with python Web/build.py. In Forge run npm ci and npm run build, which emits the v011 offline client. Return to the root and run each Tests/*.cjs with Node. Tests/render.py and Tests/roster.py use Playwright with CHROMIUM pointing to Chromium.

Run from Balance/counterplay

```sh
bash run.sh
CONTROL=1 FIVE=1 EXPECTED=384 bash run.sh control.csv
SPREAD=2 FIVE=1 EXPECTED=384 bash run.sh spread.csv
python verify.py
python compare.py
python report.py
```

The PDF requires reportlab. The v010 baseline in ../roster is pinned to world-v010.js. Standard matchups use 32 phase seeds (24 through 55), both sides, and both maps. Pilot seeds 0 through 7 and 16 through 23 are excluded. Same-tactics controls set both teams to Brawl logic. Spread controls double each side's horizontal error. Bots decide at 10 Hz, simulation at 60 Hz. Live rooms use seed 17. Timing, playstyle and hero changes shipped together, so the differences cannot identify an individual change as causal. Scores below 10 use the rounded CSV score. A flip counts a different uncontested owner even if the first owner scored very briefly.

Web/worker.mjs uses the existing COURT Durable Object and INVITE secret with a v11 room namespace. Use the base playtest link for a new room. Invite links must stay private.

# Fracture v0.10

From Fracture, run python Web/build.py and node Tests/integrity.cjs. In Forge run npm ci and npm run build to make the standalone competitive HTML. Return to Fracture and run Tests/roster.py and Tests/render.py via Python with Playwright and CHROMIUM set to the browser executable.

Web/worker.mjs is the online module. Keep the existing COURT Durable Object (Court) and the INVITE secret. No secrets belong in build artifacts.

From Balance/roster run

```sh
bash run.sh
SPREAD=2 FIVE=1 EXPECTED=1200 bash run.sh spread.csv
CONTROL=1 FIVE=1 EXPECTED=1200 bash run.sh control.csv
python verify.py
python report.py
```

Report generation uses reportlab. Balance files one directory above are historical v0.09 experiments using v09/world.js. Their optional lab build needs the old v009 standalone HTML. Current results use Web/world.js directly. Success means each expected pairing completed, score reached 100 and KO totals reconcile. It makes no assertion about fairness. Each seed varies a deterministic movement and aim phase. Reversed sides are paired trials. Online bots use phase seed 17.

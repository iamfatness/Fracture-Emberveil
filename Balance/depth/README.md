# Fracture 0.12

Run python Web/build.py, then npm ci and npm run build inside Forge. The v012 competitive HTML embeds Three.js. Deploy Web/worker.mjs with existing COURT and INVITE bindings. Room keys use the v12 namespace. From the root run all Tests/*.cjs with Node and the Python browser tests in Tests with Playwright and CHROMIUM set to a Chromium executable.

## Reproduce the measurements

From Balance/depth run

```sh
bash run.sh
CONTROL=1 FIVE=1 EXPECTED=384 bash run.sh control.csv
SPREAD=2 FIVE=1 EXPECTED=384 bash run.sh spread.csv
python verify.py
python compare.py
python report.py
```

Report generation requires reportlab. The sibling counterplay directory holds the v011 reference. The initial subdirectory preserves the pre-tuning v012 engine and its three CSVs. The final 1,920 rounds use Web/world.js with the same seeds as that first pass. They are in-sample bot results. The controllers activate skills and move toward objectives but do not deliberately use terraces. Verify the flank routes with humans. A 32-seed set for each map is played from both sides. The reversed trials are correlated. Control trials set both teams to Brawl behavior. Spread doubles horizontal aim error.

## Provisional format rules

Charge accrues per second alive. Respawns use a minimum delay followed by the next three-second wave. Attack rate modifiers affect primary casts including direct heals. The Tab panel shows the active modifier.

| Format | Charge/s | Min delay | Rate changes |
|---|---:|---:|---|
| 3v3 | 3.6 | 2s | Iven +30%, Iskar +15% |
| 5v5 | 3 | 2.5s | Vael -15%, Tala +10%, Kael +8% |
| 6v6 | 2.6 | 2.8s | Kael +12%, Nyra +8% |

## Tactical review

Press Q or finish the match. Select Review round to play or scrub. A client keeps the current round from join time in memory. Export before choosing another hero or refreshing. JSON contains team plans, map, player positions and cumulative stats at up to 5 Hz. R and X totals follow the slot, including its previous bot. Missing snapshots can hide short events. There is no external analytics service, persistent match history or JSON importer. Do not share the private room URL in bug reports.

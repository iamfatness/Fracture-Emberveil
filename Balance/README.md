Current private browser playtest and reproducible measurements are in [Balance/tempo](Balance/tempo/README.md).

Current release notes and test commands are in [depth](depth/README.md).

For v0.11 see [counterplay](counterplay/README.md).

Current nine-hero runs and instructions are in [roster](roster/README.md). This document covers the earlier three-hero experiment.

# Fracture 0.09 • Scrim lab

This is an offline experiment alongside the private playtest. Launch Emberveil-Scrim-Lab.html in a desktop browser with WebGL. Start with 5v5, select opposing plans and click the hero you want to play. Press Q to review a round early. Save review downloads JSON to the device. Replay other side keeps your hero and plan and moves your team to the opposite spawn. Press P to toggle the performance display. Mouse click captures the pointer again after Escape. No invite, network or reporting service is required.

The lab runs at a fixed simulation step of 1/60 second with capped catch-up. Severe rendering stalls slow local game time. The 0.09 option uses the current rules. The trial applies movement and defense first, then selects contacts, then heals and damage. This is experimental. Same-target attribution and collision ties can still depend on slot order. The named plans change teammate behavior only. Users can ignore the guidance. Both teams have exactly the same roster. Healer direct casts require line of sight, but the Sanctuary area currently heals across walls. Test whether the cues clearly distinguish the two.

## Reproduce from the Fracture directory

Use Node 24, Python 3 and Bash. For offline engine bundling use the existing Forge dependency lock. For browser checks use Playwright and set CHROMIUM to the installed Chromium executable. The report renderer uses ReportLab and the Inter typeface.

    node Tests/combat.cjs
    CANDIDATE=1 node Tests/combat.cjs
    node Balance/checks.cjs
    CANDIDATE=1 node Balance/checks.cjs
    bash Balance/run.sh
    CANDIDATE=1 FIVE=1 EXPECTED=1200 bash Balance/run.sh candidate.csv
    SPREAD=2 FIVE=1 EXPECTED=1200 bash Balance/run.sh spread.csv
    python Balance/verify.py
    python Web/build.py
    (cd Forge && npm ci && node tools/competitive.mjs)
    python Balance/build.py
    python Balance/browser.py
    python Balance/end_test.py
    python Balance/report.py

Set WORKERS to a smaller positive integer on machines with fewer cores. The experiments use precisely the 0.09 Web/world.js logic, with the alternative Balance/candidate.js supplied only when CANDIDATE=1. Reconcile the trial with any future changes to the live step function before making comparisons.

## Interpreting the data

The three CSVs are distinct conditions. results.csv is the baseline. candidate.csv uses the alternative resolution order with default aim variation. spread.csv keeps baseline ordering and doubles the angular variation. The 5v5 comparisons use the same phases across all conditions. All scenarios use the same primary cadence as human characters rather than stock bot pacing. Direction and analog movement commands are sampled every six simulation ticks. The solo practice lab uses phase 17. The benchmark changes the phase of strafe and aim for each seed. No jumps, vertical aiming, RTT, communication, matchmaking, new character picks or adaptation between rounds are modeled. Bots can query visible opponents and health directly. They favor central lanes. Seeds are repeated exposures to the same policies and provide no population confidence interval.

* Map 0 is Basalt Court and 1 is Foundry Steps. Teams 0 and 1 spawn west and east. Swap is the team index playing plan A. Winner and first are the team that won and the first to score. The scripts use fixed roles with no hero changes.
* Flips count changes of scoring team, ignoring neutral and contested intervals. Contested and seconds are simulation seconds. Role Point fields add every living teammate’s time on the objective and can exceed round length. Healing is actual restored health rounded per role. Deaths count transitions from alive to dead.
* The validator checks every expected map, size, pairing, seed and side, winning score and cross-team kill/death totals. Synthetic drills isolate same-tick trades and defense timing. Browser tests check controls, early exit, feedback export and switching sides. The end test stages a final scoring tick.
* Raw results and the review are snapshots. Never combine conditions into a universal win rate. Human feedback is still needed. No player reviews were fabricated.

## Next composition test • proposal

The current roster cannot test a true draft. Before building all nine characters, use one substitution per role and lock the rest. Keep the same players, teams, map, team size and rule revision for each paired comparison. Swap plans first, then sides. Record hero slot, spawn, map and whether each seat was human. Keep human results separate from scripted results.

| Role | Current choice | Prototype alternative | Cost the player must feel | Evidence to watch |
| --- | --- | --- | --- | --- |
| Tank | Vael can hold space and absorb a burst | A mobile initiator who can reach an exposed support | Committing the gap closer leaves no instant escape and less sustained mitigation | First arrival, support pressure and successful retreats |
| DPS | Tala offers hitscan pressure and mobility | A delayed, visible projectile that denies a lane | Travel time and a readable cue give opponents room to move | Rotations forced before a hit and ability to punish a missed shot |
| Healer | Sera sustains grouped allies | A rescue specialist who can protect an isolated ally briefly | Lower sustained group healing and an exposed window after rescue | Saved dives, rescue cooldowns punished, and outcomes of the next push |

First compare current Basalt with one mirrored piece of approach cover on either side of the ring in a future map branch. Keep a long sightline elsewhere. Test whether the diver can reach Sera with a return route and whether ranged players can relocate when threatened. Repeat without the cover before changing hero values. No geometry change was made in this validation pass.

In 3v3, watch whether losing one healer ends every contest. In 5v5, track whether duplicate supports can erase all pressure while their tank stands alone. In 6v6, measure how frequently two tanks can alternate Veil with no vulnerable interval. Ask each side to name what the other team could do differently. If a plan wins while both sides can explain and demonstrate counterplay, preserve that decision while testing numbers. Avoid forcing every matchup to 50 percent.

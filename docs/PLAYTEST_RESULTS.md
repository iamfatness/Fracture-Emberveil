# Basalt playability assessment

Evidence is scripted keyboard play, frame inspection and simulations. No human session has been recorded.

1. **First contact and positioning.** In v0.13 a forward-and-fire run left Tala and Sera on the recap by about five seconds. Vael reached the objective. The new piers initially blocked both outer origins. Entry now faces the point, and fresh screenshots show the ring. All thirty isolated slot, plan and side cases cleared the pier. With allies present, bodies can still obscure aim. Test a staggered support approach.
2. **Composition.** Poke loses disproportionately to Brawl in paired Basalt trials. Compare timing and formation with the same lineup before changing hero damage. See Balance/slice for the measured groups.
3. **Route value.** Vael reached the point in 2.75 seconds directly and 7.48 on the outside stair path. Inspect the shorter staging pocket route. Ask players whether the overhead angle justifies lost control.
4. **Readability.** Bright sky, similar capes and overlapping health bars compete for attention. The two flanks now use a moon arch and gold rays. Check the healer marker, ultimate bearing and shield edge from both teams. Test legibility at 720p and lower saturation.
5. **Motion and sound.** Pose timing, synthetic voices and the review rig still require human evaluation. Inspect Vael guard at each FOV extreme and verify that opponents hear the warning before the ability resolves.

## First human session

Use a private ten-person session. Play both sides with fixed plans and swap positions in the next pair. Save the local replay only with consent. Record role, latency, first confusing death, whether the counter was visible, regroup route, voluntary requeue and reason. Stop if an exit is repeatedly trapped. Treat a request for another game as product evidence separate from bot wins.

## Second preview

After the formation adjustment, 144 Basalt confirmation games averaged 1.64 s to contact, 3.40 s to initial entry, 4.54 s to first elimination and 98.30 s per match. West won 77. Teams with the first elimination won 77 of 143 known cases. Mean revival took 4.45 s, renewed contact 5.52 s and return to the ring 7.44 s after death. Only 6,608 of 7,815 deaths yielded a measured return. Of 859 team breaks, 736 recovered to three on point in a mean 10.85 s with a 21.93 s P90. Study those long waits with human players. The formation result addresses the bot imbalance in item 2 for this sample only.

## Offline package smoke test

The extracted preview 2 archive ran with Chrome networking disabled. Scripted Vael advanced for 3.1 seconds, held primary and tapped E and R. It did not actively steer or reposition after revival. The match ended in 50.35 seconds with a 1–100 HUD defeat. Replay review opened with 253 sampled frames, then Sera started a new match with zeroed scores. Run Tests/roundtrip.py with the extracted HTML path to repeat. This is a flow check and a poor proxy for a human teammate.

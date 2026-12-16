# v0.14 development roadmap

1. **Opening and readability** — implemented initial route, spawn, HUD and feedback revisions. Review the first death from both sides and repeat all three roles with humans. Check nearby ally occlusion and long flank travel before changing damage.
2. **Match quality** — investigate Dive pressure against Poke. Isolate formation, aim, cover and timing using matched runs. Try a shorter safe route first if players cannot stage. Do not change all four together.
3. **Online trial** — qualify an isolated staging room, then invite a consenting ten-person group. Record latency, reconnects, first elimination, return paths, swaps and voluntary requeues. Review with both sides.
4. **Native gate** — Ten packaged Win64 clients passed 5v5 loopback movement, scoring, replacement and pacing checks against an editor authority at fixed delay and 1% requested loss. Variable delay broke the remote movement budget. Authority traces showed irregular arrival of fresh movement under variable delay. An offscreen twelve-player stress run passed at fixed delay after adjusting the player threshold, though a separate run failed client pacing. Resolve delivery gaps and intermittent frame stalls before qualifying real routes. Test ten remote players and actual input-to-display time. Capture Insights and extend the loop toward 5v5 role parity.
5. **Art gate** — approve Vael silhouette, anatomy, face and materials, then validate deformation, LOD transitions, ability timing, audio cues and runtime cost. Resolve provenance before commercial use.

No additional heroes, maps or modes until people choose another round. Release needs a human playtest decision, native evidence, a reviewed asset register and repeatable performance data.

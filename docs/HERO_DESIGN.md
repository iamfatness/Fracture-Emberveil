# Hero roles

| Plan | Tank | DPS | Healer |
| --- | --- | --- | --- |
| Dive | Korr | Kael | Nyra |
| Brawl | Vael | Cass | Sera |
| Poke | Iven | Tala | Iskar |

These are identity groups. Web/world.js lineups fills extra roles for larger formats. Its heroes, kits and formats tables define the authoritative browser numbers. Keep close sweeps, projectiles, hitscan and direct healing distinct. Test range boundaries and line of sight separately.

Vael trades range for group defense. Close Sweep reaches 3.1 m for 39 base damage. Silver Veil reduces incoming damage by 75% for two seconds. Rally speeds nearby allies by 25%. Steadfast halves slow penalties. Dawn Wall gives allies within 5 m 45% mitigation for four seconds after a half-second warning. Test disengagement during that warning and shield readability from both sides.

## First-person spell studies

The three Brawl, Dive and Poke plans still share nine kits. The browser now differentiates Korr’s basalt fragments, Kael’s alternating vanes, Nyra’s articulated bloom, Iven’s frost lattice, Cass’s opening fan and Iskar’s orbiting star. Each of these six uses its own enamel and inlays. Vael retains the sun shield, Tala has embers and Sera the blue halo. They share a first-person hand rig. Their visual poses follow the local cast. Contact feedback still requires the simulation. These are procedural readability studies.

Run .venv/Scripts/python Tests/hands.py output/hands on Windows after building. The two contact sheets show the roster in array order at idle and at a sampled primary pose. They use fixed positions and scripted timing. Check the full movement in a match, including occlusion of the crosshair and any clipping into the HUD.

Web/sound.js creates original noise bursts and pitched envelopes for nine primaries. Nearby casts pan by relative angle and attenuate through cover. The mix compressor and mute control affect game sounds. Speech remains a separate operating-system voice. Tests/sound.py checks the synthesized output, independent left and right playback, silence under mute and a twelve-cast stress mix. The resulting WAV plays the nine heroes in order, Iven left and right, then the simultaneous mix. No listener recognition or professional voice recording has been validated.

### Vael | Basalt 5v5 browser experiment | 16 December 2026

Facing pressure with Silver Veil earns one push when it absorbs damage for Vael or a teammate. For 2.4 seconds, hold E and land a centered primary hit to spend it. Release E to keep dealing ordinary sweep damage. The sweep still hits multiple opponents. The push selects one by horizontal alignment, then distance and stable player ID. A facing Veil absorbs the push. Flank hits do not earn a charge for the defender.

The push travels up to 1.6 m over 240 ms with ordinary collision and steering. It adds no damage or stun. Aim across the rim to take control or away from an exposed teammate to buy time. Pushing a vulnerable opponent toward safety can cost the next elimination. Check the timing with people, especially whether continuing to hold E after casting causes unintended pushes.

### Sera | Basalt 5v5 standalone review

Sera can aim through a gap in the frontline to hit an opponent for 17 or heal the first wounded ally in her line of fire for 32. An intervening full-health teammate still intercepts the cast. Mercy boosts direct healing to 36.8 below 40 percent. Her 22 m reach lets her stay behind cover between casts. Moving within 4 m enables Sanctuary and Grace. Sanctuary sustains the group at 23 HP per second for three seconds. Grace restores up to 38 HP immediately. Both include Sera, need line of sight and have separate eight-second cooldowns.

Daybreak spends a full meter, warns for half a second, then clears healing pressure and restores 30 HP per second to visible teammates within 6 m for three seconds. The field follows Sera. Breaking sight or pulling a target away from the group prevents subsequent ticks. Pressure reduces healing by 30 percent in the browser after damage from the DPS role. The mixed native drill uses Cass to apply pressure. The isolated Sera harness simulates pressure to exercise Daybreak.

Playtest whether waiting for Grace to save a low ally rewards judgment more than stacking it immediately with Sanctuary, and whether opponents distinguish the mint Daybreak field from Vael's protection.

### Cass | Basalt 5v5 standalone player and bot

The mixed review seats Cass in lane 3 on each side. Cass has 215 HP, moves at 4.15 m/s and aims a visible cone out to 4.6 m. The nearest target takes 35 base damage and the second takes 17.5. Equal distances use the lane as a stable tie breaker. A hit applies 1.25 seconds of pressure, reducing incoming healing by 30 percent. Sera can clear it with Daybreak. A personal or shared Veil and Dawn Wall mitigate the fan.

Forge Heart boosts travel and attack speed by 30 percent for two seconds. Bellows adds 10 percent attack speed below half health. Temper restores 30 percent of actual damage for two seconds, also subject to pressure. Crucible has a half-second warning followed by four seconds of full damage against all eligible targets. The bot tries to keep 3.4 to 4.1 m from a nearby opponent on the point. Test whether this spacing leaves enough chances to close the gap. In a review with the fan installed, press 3 and Enter in the hero menu to play Cass. Use primary fire for Fan, E for Forge Heart, R for Temper and X for Crucible.

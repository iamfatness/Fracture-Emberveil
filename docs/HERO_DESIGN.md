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

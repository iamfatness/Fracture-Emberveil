# Vael • Dawn Keeper | 0.08

Open Emberveil-Forge.html after extracting the review archive. Drag to rotate and scrub each of the six clips. Inspector.png shows the 0.08 model. The concept sheet remains the original painting. The standalone Emberveil-Competitive-v008.html uses the browser renderer and runs locally with bots. Choose Tala to watch Vael from the outside. Press P in a match to display frame timing.

## Competitive art and motion pass
This is a procedural character using the hand-shaped cross sections in Web/vael.js and Web/rig.js. New shoulder, forearm, thigh, shin and boot profiles replace overlapping primitive shells. The undersuit blends across the elbows and knees. Rigid plates stay attached to one bone. The painted face has no expression rig. The browser switches between three levels of detail. The GLB and FBX use the near model.

Guard and Sweep retain the same simulation rules. Wind-up, extension and recovery layer over the recorded motion. A golden burst, a short impact tone and a gauntlet reaction indicate confirmed contact. A multi-target readout shows total damage after mitigation and remaining health caps. Silver Veil gives a separate sound when struck. Competitive and Low remove camera shake. The overlay reports frame intervals, not server latency.

The staged Basalt 6v6 test on Competitive recorded 327 draw calls and 101,250 submitted triangles compared with 328 and 103,028 in 0.07. The model dropped from 20,642 to 17,898 triangles. These counts do not establish frame rate. Use the same PC and map to compare 95th percentile frame times during crowded fights. Check for armor intersections during reversals and landing. The native Windows build is unchanged.

## F05 • Motion review
The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217. BVH conversion by Bruce Hahne. See READMEFIRST.txt. BVHs came from https://github.com/una-dinosauria/cmu-mocap/tree/09a07f54f3bbb58797325f009282d0b2048a2871/data in directories 002 and 111.

Idle uses 111_28. Walk, Run, Jump and Sweep use 02_01, 02_03, 02_04 and 02_05 respectively. Sweep adapts the recorded strike to the free arm. Guard uses a custom defense pose over captured idle. First-person hands have their own poses. Jump leaves vertical travel to the game. The rig has 19 bones and no finger or facial capture. The embedded atlas is 1024 square. See report.json for validation and the exact GLB hash.

Compare an opponent running across the point with and without legacyPose=1 appended to the private URL. Check planted feet during reversals, wrist contact at full guard and cape clearance during jump. Record the arena, hero, browser and timestamp for any pop or slip. Motion tests verify sample hashes, loop endpoints, finite transforms and socket position. They cannot certify natural foot contact or eliminate mesh intersections. Final art review, foot locking, deformation cleanup and native engine validation remain open.

# Vael • Dawn Keeper | 0.07

Open Emberveil-Forge.html after extracting the review archive. Drag to rotate and scrub each of the six clips. Inspector.png shows the 0.07 model. The concept sheet remains the original painting. The standalone Emberveil-Competitive-v007.html uses the browser renderer and runs locally with bots. Choose Tala to watch Vael from the outside. Press P in a match to display frame timing.

## F04.5 • Competitive art pass
Vael has a stronger jaw, grouped silver locks, broader ivory shoulders and a cobalt mantle. His shield has one central sun with shorter relief. The generated texture atlas reinterprets the original reference as painted fantasy art. The mesh is code-built and uses the same skeleton as 0.06. The browser uses three distance tiers. The exported model is the near tier. This revision does not change gameplay collision, ability timing or health.

The staged Basalt 6v6 test on Competitive recorded 328 draw calls and 103,028 submitted triangles compared with 343 and 105,522 in 0.06. The model dropped from 22,006 to 20,642 triangles. Render submissions do not establish a frame rate. Check sustained frame times on target PCs and look for shield clipping, sliding feet, silhouette changes and team identification in crowded fights. The face is painted and has no expression rig.

## F05 • Motion review
The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217. BVH conversion by Bruce Hahne. See READMEFIRST.txt. BVHs came from https://github.com/una-dinosauria/cmu-mocap/tree/09a07f54f3bbb58797325f009282d0b2048a2871/data in directories 002 and 111.

Idle uses 111_28. Walk, Run, Jump and Sweep use 02_01, 02_03, 02_04 and 02_05 respectively. Sweep adapts the recorded strike to the free arm. Guard uses a custom defense pose over captured idle. First-person hands have their own poses. Jump leaves vertical travel to the game. The rig has 19 bones and no finger or facial capture. The embedded atlas is 1024 square. See report.json for validation and the exact GLB hash.

Compare an opponent running across the point with and without legacyPose=1 appended to the private URL. Check planted feet during reversals, wrist contact at full guard and cape clearance during jump. Record the arena, hero, browser and timestamp for any pop or slip. Motion tests verify sample hashes, loop endpoints, finite transforms and socket position. They cannot certify natural foot contact or eliminate mesh intersections. Final art review, foot locking, deformation cleanup and native engine validation remain open.

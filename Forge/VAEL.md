# Vael • Dawn Keeper | 0.09

Choose Inspect Vael on the playtest menu. Drag to turn him or use Rotate. Pause to examine a reaction. Switch between Face and Full body, then use Back to match setup. The portrait viewer includes Idle, Guard, Sweep, Impact and Run. The impact reaction is layered at runtime. The separate Forge inspector has a Face button and a timeline for all six baked clips.

## Facial sculpt and animation

This pass uses the existing AI-painted portrait as the UV reference for a three-resolution head built in Web/face.js. The surface models the brow, sockets, cheek planes, bridge, nose tip, mouth opening and chin. The crown uses swept locks. Nine facial joints control the jaw, brows, upper and lower lids and mouth corners. The game animates them on visible near-tier characters and resets them at distance. The face animation is authored. There is no facial performance capture, independent eye tracking or speech synchronization. Inspect eyelid seams, mouth corners and hair from both profiles. This is a development asset awaiting final art review.

The near model now submits 19,964 triangles versus 17,898 in 0.08. In the staged Basalt 6v6 test on Competitive, the scene submitted 99,002 triangles and 327 calls versus 101,250 and 327. At High the same test rose from 372,434 to 379,228 triangles. Counts do not establish sustained FPS. Compare the P overlay on a baseline PC during actual fights. No change to the native Windows build, server damage or collision.

## F05 • Motion review
The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217. BVH conversion by Bruce Hahne. See READMEFIRST.txt. BVHs came from https://github.com/una-dinosauria/cmu-mocap/tree/09a07f54f3bbb58797325f009282d0b2048a2871/data in directories 002 and 111.

Idle uses 111_28. Walk, Run, Jump and Sweep use 02_01, 02_03, 02_04 and 02_05 respectively. Sweep adapts the recorded strike to the free arm. Guard uses a custom defense pose over captured idle. First-person hands have their own poses. Jump leaves vertical travel to the game. The rig has 28 bones and no finger or facial capture. The embedded atlas is 1024 square. See report.json for validation and the exact GLB hash.

Compare an opponent running across the point with and without legacyPose=1 appended to the private URL. Check planted feet during reversals, wrist contact at full guard and cape clearance during jump. Record the arena, hero, browser and timestamp for any pop or slip. Motion tests verify sample hashes, loop endpoints, finite transforms and socket position. They cannot certify natural foot contact or eliminate mesh intersections. Final art review, foot locking, deformation cleanup and native engine validation remain open.

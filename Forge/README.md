# Forge 0.10 alpha 1

Open build/Emberveil-Forge.html in desktop Chrome or Edge with hardware acceleration. The app works offline after extraction. Drag to orbit, zoom to check the face, select a clip and use the slider to check foot position. For an in-game check open build/Forge-Playtest.html and select Tala. The two Vaels are imported, independently animated characters. The solo match uses bots. No Cloudflare account, API key or paid service is required.

## Scope
The procedural model and scripted motion are reference assets from this project. This release tests file interchange. It does not contain captured motion, a new sculpt, a model generator, cloud storage or a new native executable. The browser file chooser is a preview for trusted GLBs. Use the CLI before accepting a candidate. The launcher bundles only the checked-in fixture. The studio lighting presets approximate the two arenas. Guard and Sweep are short loop previews. Secondary effects attached to the old procedural hand are omitted for imported Vael. Production pose layering and grip correction remain open.

## Rebuild from source
The source archive includes the parent Fracture project. Use the Forge directory for these commands. Node 22.13+ with npm, Python 3 and Blender 4.3.2 are the intended baseline. Rebuild the web page from the parent directory with python Web/build.py if web sources change.

    npm ci
    npm run build
    blender -b -t 2 --factory-startup --python-exit-code 1 --python tools/blender.py

npm run build regenerates assets/vael.glb from the web rig and the included JPEG atlas. Keep external candidates in a different folder. For another candidate run node tools/check.mjs path/to/candidate.glb and then the Blender command. Validation updates build/report.json on success. Blender consumes that exact file and writes to build, so archive earlier outputs first. Open GLB in the inspector selects a candidate for that session only.

    python -m pip install playwright
    python -m playwright install chromium
    python tests/browser.py

Alternatively set CHROMIUM to an installed executable. Tests block HTTPS while loading the two generated HTML files. To run the simulation checks from Forge use node ../Tests/game.cjs and node ../Tests/combat.cjs.

## Review package
Open Vael.blend in Blender or import Vael.fbx into a blank Unreal test project. Import the four separately named animation FBXs against the same skeleton. Inspect scale, texture orientation, vertex colors, bind pose and clip timing. The FBX round-trip only proves that Blender can reopen the files. Unreal materials may need manual setup. See PLAN.md for acceptance criteria. Report hashes identify content and do not grant commercial rights.

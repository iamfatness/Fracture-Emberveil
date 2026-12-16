# Architecture

Web/world.js owns fixed-step state, movement, bot tactics, abilities and scoring. Web/build.py embeds it in the browser and Durable Object host. Web/scene.js presents Three.js and Web/index.html handles input, HUD and interpolation. Forge bundles Three.js for the offline build. Replays sample authoritative state. Balance/slice runs headlessly against the same rules.

Source/Fracture holds the Unreal module, replicated state, generated arena and GAS pawn. Native/README.md describes its limits. Mirror distances in centimeters and verify changes in both implementations. Windows contains the earlier Ebitengine experiment and has no production authority.

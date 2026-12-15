# Emberveil • Fracture
Friends playtest 0.01. The browser experiment is playable. Unreal is a separate early source project.

## Browser
Open Web/Basalt-Court.html directly on desktop for offline bots. For hosted sessions use the private HTTPS invite. Choose team size and copy the room link BEFORE selecting a role. Anyone with the link can play and create rooms. Keep the link private and rotate INVITE to revoke. Slots alternate by hero, not by party. A full role requires choosing another hero. Reload to leave. All players should leave before a fresh rematch. Rooms are ephemeral. The server closes rounds after 12 minutes. WebSocket snapshots run at 20Hz with three simulation steps each. Expect latency, horizontal aim only, placeholder visuals, no audio or persistence and no competitive security guarantees.

WASD moves. Mouse or arrow keys turn. Hold left click or space for primary. E activates a timed defense for Vael, dash for Tala or healing aura for Sera. Sera targets injured allies or enemies. Solo occupation scores three percent per second. Presence from both teams pauses scoring. First to 100 wins.

## Build
Run python Web/build.py to regenerate the HTML and Worker. Use node Tests/game.cjs and g++ -std=c++17 Tests/round.cpp -o roundtest then run roundtest. To deploy to a new Worker set a fresh INVITE secret, bind COURT to the SQLite Durable Object Court and use Web/worker.mjs as entry. The existing Worker is emberveil-fracture on fracture.iamfatness.us. Do not publish keys. Existing images from iamfatness/emberveil c32b228. 

## Unreal
Associate Fracture.uproject with a local UE5 source build, generate project files and build FractureEditor for Development Win64. Game, Editor and Server targets included. ACourtState exposes replicated scoring. A future GameMode must select this class and call AdvancePoint from server-side occupancy each tick. No Unreal level, playable character, assets or packaged native build yet. The C++ scoring core has standalone tests. The UE bindings require local compilation.

## Next playtest goals
Check aim latency from different regions, measure contested time and healing, then prototype Iven, Korr, Nyra, Iskar, Cass and Kael for composition testing. Stillwater Harbor escort and Foundry Steps hybrid are planned.

## Native Windows 0.02
Windows/ is the standalone Go / Ebitengine prototype. Windows/PLAY.txt covers controls and the online invite flow. Build from Windows/ with Go 1.23.6 and GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -trimpath -ldflags="-s -w -H windowsgui" -o Emberveil.exe .
Run go test -v there. ROOM can contain a private test URL for the optional two-client test. The offline prototype adds a five-minute tiebreaker. Online clients use the same Worker simulation. Web/scene.js adds a Three.js WebGL renderer with a classic fallback. The Windows build uses a software raycaster with Ebitengine presentation, independent of Three.js. Unreal is still a separate scaffold.

## Three.js visual playtest 0.03
The browser uses the original mural for selection, a new eclipse panorama and a three-column texture atlas on articulated mesh characters. See Web/scene.js for the renderer and Web/world.js for simulation. Build with python Web/build.py. Run node Tests/game.cjs from the project root. Three.js 0.171.0 loads from jsDelivr. A WebGL failure or ?classic falls back to the 2D renderer. Use hardware acceleration on desktop.

Basalt Court remains compatible with the Windows 0.02 client. Choose Foundry Steps before copying a room to use the separate browser-only Dominion layout. The Windows client ignores map parameters, so only share Foundry links with browser players. Both layouts use horizontal aiming and the same server ability rules. Floor height, stairs, gear, embers and skyline are decorative. Do not distribute the invite secret in source archives.

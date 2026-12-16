# Emberveil Fracture

Private v0.14 development candidate for Basalt Court 5v5. Human acceptance is outstanding. The v0.13 baseline ends at c941ace. The browser is playable offline and on the private playtest site. The UE 5.9 Win64 development build runs a separate Vael-only 5v5 drill. The source checkout uses graybox visuals. The local internal review package includes textured Basalt Court, the Vael mesh and six clips. See the native instructions for build and loopback checks.

## Play

Run ./scripts/Build.ps1 -Setup from PowerShell 7, then open Forge/build/Emberveil-Competitive-v014.html in desktop Chrome. Choose West Brawl, East Poke and Vael for the reference run. Use WASD, mouse, Space, left click, E, R and X. Tab shows abilities, P shows performance, M mutes audio and Q leaves. Use Review round to export a local replay. Keep invitation URLs private.

## Develop

- [Setup](docs/DEVELOPMENT_SETUP.md) and [native launch instructions](Native/README.md)
- [Roadmap](ROADMAP.md), [game design](docs/GAME_DESIGN.md) and [map](docs/MAP_DESIGN.md)
- [Playability findings](docs/PLAYTEST_RESULTS.md) and [balance method](docs/BALANCE_METHODOLOGY.md)
- [Measured performance](docs/PERFORMANCE_BUDGETS.md) and [asset register](docs/ASSET_PROVENANCE.md)
- [Network timing and client movement tests](docs/NETWORKING.md)

## Historical notes

# Emberveil • Fracture
Friends playtest 0.09. The browser experiment is playable. Unreal is a separate early source project.

## Browser
Open Web/Basalt-Court.html directly on desktop for offline bots. For hosted sessions use the private HTTPS invite. Choose team size and copy the room link BEFORE selecting a role. Anyone with the link can play and create rooms. Keep the link private and rotate INVITE to revoke. Slots alternate by hero, not by party. A full role requires choosing another hero. Reload to leave. All players should leave before a fresh rematch. Rooms are ephemeral. The server closes rounds after 12 minutes. WebSocket snapshots run at 20Hz with three simulation steps each. Expect latency, prototype visuals, no persistence and no competitive security guarantees.

WASD moves. Mouse or arrow keys turn. Hold left click or F for primary. Use Space to jump. E activates a timed defense for Vael, dash for Tala or healing aura for Sera. Sera targets injured allies or enemies. Solo occupation scores three percent per second. Presence from both teams pauses scoring. First to 100 wins.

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

## Cloudflare browser playtest 0.04
Primary desktop controls are mouse look including vertical aim, WASD, left click or F to cast, Space to jump, E for the hero skill and M to mute. Escape releases the cursor. Reload to return to hero selection. Use a fresh invite to start a new room. The old Windows client can still send horizontal-only input. Its offline game and renderer do not include the new mechanics.

Web/rig.js assembles the weighted character meshes and skeletons used by Web/scene.js. Web/feedback.js synthesizes audio, shows server contact events and handles immediate casting feedback. The match host accepts optional pitch and jump fields, holds short presses through the next tick, and expires stale input. Playback uses local casting animation and smoothing between WebSocket snapshots. Health, positions and contacts still come from the server in online matches. Arena collision uses the two-dimensional wall footprints, so jumping cannot vault cover.

For the simulation tests run node Tests/game.cjs and node Tests/combat.cjs from this directory. Rebuild the HTML and deployable module with python Web/build.py after any JS edit. The existing Cloudflare INVITE secret must remain private.

## Emberveil Forge 0.10 alpha 2
Open Forge/PLAN.md for the product strategy, milestones and technical specification. Forge/README.md covers the local asset review pipeline. Its inspector and browser pilot run separately from the live game.

## Browser playtest 0.05
Vael uses the reference-driven mesh and sampled motion described in Forge/VAEL.md. The Windows build is unchanged.

## Competitive 0.09
Use the private Cloudflare room or run Forge/build/Emberveil-Competitive-v009.html offline after building Forge. Choose Competitive and press P during play to display frame timing. See Forge/VAEL.md for the current art direction and measured draw counts. Run CHROMIUM=/path/to/chromium python Forge/tests/competitive.py to exercise the keyboard controls and offline match. Native Windows is unchanged.

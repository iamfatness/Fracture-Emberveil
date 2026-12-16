# Network boundary

Web/host.js requires the existing INVITE and same-origin WebSocket upgrades. A room receives its own v14 namespace. The server selects slots, advances combat and returns authoritative snapshots. Clients send intent around 30 Hz, interpolate display positions and anticipate cast feedback. For the local camera they replay up to 100 ms of movement and jump inputs from the last acknowledged pose. This stops after 150 ms without a snapshot. Walls and nearby players constrain the preview. The server still owns every collision, hit, movement ability and score. There is no hit rewind. Acknowledgments echo only that client's timestamp and measure time to the latest accepted input, including snapshot scheduling.

A 50 ms timer accumulates wall time and consumes 1/60 s ticks, limiting catch-up to 150 ms per callback. Input expires after 450 ms. One-shot actions are cleared after one tick. Persistent overload still loses time. Test disconnects, packet jitter, stale inputs, reconnects and region latency before hosting.

## Local verification

From Ops run npm ci, then node smoke.mjs. DURATION_MS=60000 selects the longer scenario. Miniflare uses ephemeral random credentials. All twelve sockets must receive the full human-slot state and damage must occur. A local minute produced 59.999 Hz and at least 1,157 snapshots per peer, with 13,824 echoed samples at 21 ms median and 37 ms P95. These results exclude internet transport.

## Deployment

scripts/Worker.ps1 defaults to staging smoke and dry run. Production targets only emberveil-fracture. Check account, deployed binding, routes, latest version and rollback before using -Environment production -Publish. Preserve INVITE, never print the invite URL, and leave staging offline until it has a separate secret and room store. No change to fracture.iamfatness.us was made during this pass.

## Browser integration

After npm ci in Ops, run .venv/Scripts/python Tests/room.py from the repository root with Chrome installed. Two isolated clients connect to a local TLS Worker, check opposing slots, movement and guard replication, leave and rejoin. The test rejects replay exports containing its temporary key. Test contexts accept the local self-signed certificate and serve Three.js from the Forge install. Production settings are unchanged.

## Delayed delivery after preview 3

Run .venv/Scripts/python Tests/room.py --delay to vary client send and receive delay between 40 and 59 ms per direction. The test pauses incoming delivery for over 300 ms, preserving message order. It verifies forward prediction, fallback to the last confirmed position, a delayed-sync indicator after 200 ms and recovery without rejoining. Ring occupancy in the HUD uses the last confirmed position even while the camera moves ahead. Tests/render.py checks both sides of the boundary.

Two short local runs produced replay ACK P90 values of 41 ms normally and 394 ms with the forced interruption. These 8 and 10 frame exports are smoke checks, not representative latency distributions. The fixture can emit CertificateUnknown during initial TLS negotiation. No certificate is installed and production trust settings remain unchanged. This setup excludes WAN routing, loss and server congestion.

## Preview 6

The private domain served the v0.13 script before the update. On 2026-12-16 UTC the 63506ac bundle was uploaded as a version of emberveil-fracture, preserving the 2026-01-01 compatibility date, migration tag v1, existing Court namespace and INVITE. The deployment API set this version to 100% after binding comparison. A subsequent content check found the v14 room prefix and revised pier code. Anonymous requests to / and /play and an invalid key returned 403. A valid production session was not opened. For rollback use the preceding version 77bb5d55-2bce-4b08-a655-c1ee0a797802 after checking the active deployment. Leave triggers and secrets untouched.

Local tests with the production compatibility date served the exact generated HTML under a temporary credential and rejected missing and invalid credentials. Twelve local clients received at least 197 snapshots each in ten seconds. The simulation averaged 59.90 Hz with 21 ms median and 37 ms P95 echo. These results exclude WAN latency. The CLI warns about the missing live exports declaration. No migration or change to the existing remote class was attempted.

## Preview 6 input patch

On 2026-12-16 UTC the 6727f30 Web bundle replaced 63506ac on the private playtest. The script and bindings were checked again after deployment. The previous version 6a3a54a4-da4a-4e3c-aea0-ee8203f6a8d3 can capture the pointer on hero selection. Prefer the patched version 2eacd01c-7ec1-4eb9-a900-744dba00b715 for rollback. Reload the invite, select a hero and click the focused game to aim. Esc releases the pointer.

A 60-second local run with 12 clients measured 59.98 Hz, at least 1,165 snapshots per client, 13,932 echoes, median 20 ms and P95 36 ms. The first Windows regression run passed. A repeat timed out leaving the software-rendered pose inspector. No local browser test was repeated after the pointer confinement report.

## Temporary invite

The private Worker version e8143571-131f-4441-b777-64a8cf8ba5a3 adds a single optional GUEST_DIGEST binding. Its SHA-256 input includes the expiration in milliseconds and 32 random bytes encoded as hex. Expiration applies to each new page request and WebSocket upgrade. Existing sessions can finish. The original INVITE remains required for the service. Removing GUEST_DIGEST or rolling back to the input patch revokes new guest connections. Preserve existing bindings during later code uploads. Never put a live link in version control.

The initial guest URL returned 200 with no-store and the expected pointer guard. Missing and altered codes returned 403. Twelve local clients using a mix of both invite types joined one room. Local checks also rejected expired keys, overlong validity and missing configuration. No production match was opened during this check.

# Network boundary

Web/host.js requires the existing INVITE and same-origin WebSocket upgrades. A room receives its own v14 namespace. The server selects slots, advances combat and returns authoritative snapshots. Clients send intent around 30 Hz, interpolate display positions and anticipate cast feedback. They do not predict authoritative movement or rewind hits. Acknowledgments echo only that client's timestamp and measure time to the latest accepted input, including snapshot scheduling.

A 50 ms timer accumulates wall time and consumes 1/60 s ticks, limiting catch-up to 150 ms per callback. Input expires after 450 ms. One-shot actions are cleared after one tick. Persistent overload still loses time. Test disconnects, packet jitter, stale inputs, reconnects and region latency before hosting.

## Local verification

From Ops run npm ci, then node smoke.mjs. DURATION_MS=60000 selects the longer scenario. Miniflare uses ephemeral random credentials. All twelve sockets must receive the full human-slot state and damage must occur. A local minute produced 59.999 Hz and at least 1,157 snapshots per peer, with 13,824 echoed samples at 21 ms median and 37 ms P95. These results exclude internet transport.

## Deployment

scripts/Worker.ps1 defaults to staging smoke and dry run. Production targets only emberveil-fracture. Check account, deployed binding, routes, latest version and rollback before using -Environment production -Publish. Preserve INVITE, never print the invite URL, and leave staging offline until it has a separate secret and room store. No change to fracture.iamfatness.us was made during this pass.

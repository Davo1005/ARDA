# ARDA · Handback

[Compare the Yerevan replay](index.html) · [Before](before/comparison.webp) · [After](after/comparison.webp) · [Player receipt](player.json) · [Internal receipt](internal-server.json)

## Firing just before a switch

A shot that first arrived with the knife used to lose its trace. A miss could play the knife cue. In Gun Game the scoring shot could play through the next weapon. [LongEmitterFeedback](../../../work/full-game/PrismYard.Server/wwwroot/long-emitter-feedback.js) now checks the shooter's receipt, slot, gun key and finish before using a different weapon. Both the launch and hit cue follow that firearm. The new item keeps its own switch cue. The HUD does not apply a rifle hit marker or recoil to a knife.

The server supplies the endpoint. A manual switch uses the previous weapon's last known aim if available. This is an estimate if the shooter also turned before firing between updates. Automatic progression uses current aim. Neither rule changes damage or ammunition.

- [Shoulder](before/weapons.json) and [Handback](after/weapons.json) replay 17 guns, four blades, both teams, two viewpoints, finishes, hits and misses. The 1,088 combined cases went from 1,088 missing traces to zero. All 1,088 ordered controls passed. Sixteen Gun Game transitions previously mislabeled 32 sounds. The update mislabeled none. These are cue routing checks using synthetic deliveries.
- [Earlier](before/summary.json) and [current](after/summary.json) browser captures use native 8v8 snapshots, a scripted witness and controlled timing. They include a 1.12 radian turn after firing the M4A4 or AWP and a 1.03 radian turn before a Gun Game promotion. Scoring cases start the target at one health point. All four combined endpoints matched separate delivery. The maximum difference between origins was under 0.05 mm. WebGL and Canvas agreed. The 40 observations per build include shooter, target and witness sound events.
- [Motion](motion.json), [peer poses](rig.json), [34 live weapon states](weapons.json), [364 cover views](cover.json), [ordinary effects and sound](ordinary.json) and [five modes](matches.json) passed. Ranked entry reached the waiting room with two players. Ambient and footstep settings and saved preferences are unchanged.
- [All 24 maps](worlds.json) passed on both teams. Native checks covered 384 starts, 3,072 opening races, 150 cover tests, 2,211,840 moving sight samples, 384 pursuits and 30 bot rounds. Speeds matched Shoulder. All 3,141 player files matched the ZIP.

## Browser connections

Chrome negotiated HTTP/2 on the local HTTPS page. After successful sign-in, opening a room returned HTTP 405 on the [intermediate build](https://github.com/Davo1005/ARDA/commit/37936d4a31bc695c942c8062917f068aa04b7720). The HTTP/1.1 clients could enter. [Both WebSocket routes](../../../work/full-game/PrismYard.Server/Program.cs) now accept extended CONNECT alongside GET. Both use the same session and origin checks.

[Two private server runs](wss.json) used two fresh Chrome contexts each. The browser trusted the temporary fixture key for this process only. Each run restored 64 seats in turn with a new return proof, then paired both players through the queue. Two more runs covered eight interrupted reloads with holds of 0, 50, 150 and 400 ms. Across those four runs an overlapping 8v8 match fired 1,008 accepted shots. Two separate controls passed sign-in after restart, 1v1, 5v5 and 8v8.

A threaded HTTP/1.1 client once timed out waiting for the return handshake on Shoulder under load. Its repeat passed. The HTTP/2 rejection was reproducible independently. The cause of the intermittent timeout remains open. These tests use loopback, private certificates, test profiles and local mail. The Chrome fixture uses native sockets. Repeat through the full UI and the real hosting proxy when available.

## Local use

Both HTTP ports served all 1,249 new client assets without restarting the existing process. The new server binary ran in isolated package tests. The internal archive serves 1,244 assets. ZIPs and receipts are local under `../ARDA-Verified-a84f1bb/`. Public hosting, live mail, [media clearance](media.json) and physical device checks remain open. No public deployment.

Use Python with assertions. Omit the port for an offline check. Full replay needs .NET 10 SDK, Chrome, Playwright, Pillow, OpenSSL 3, Node and Python websockets. Use fresh output paths. ZIP replays require the original matching receipt. A rebuild produces its own receipt.

```powershell
python -I -B game/qa/handback_check.py --port 5081
python -I -B game/qa/verify_web_package.py --commit a84f1bb0001ba6c850af4e933653cccd9bfdd398 --checkpoint handback
python -B game/qa/dispatch_stage.py --commit a84f1bb0001ba6c850af4e933653cccd9bfdd398 --checkpoint handback --out .local-check/rebuild
node game/qa/handback_weapons.mjs .local-check/shoulder/player .local-check/earlier.json --before
node game/qa/handback_weapons.mjs .local-check/handback-final/player .local-check/current.json --after
python -B game/qa/handback_frames.py .local-check/shoulder/player .local-check/earlier --receipt game/verification/arda-worlds/shoulder/player.json --before
python -B game/qa/handback_frames.py .local-check/handback-final/player .local-check/current --receipt game/verification/arda-worlds/handback/player.json
python -B game/qa/crossing_wss.py ../ARDA-Verified-a84f1bb/internal-server .local-check/standard.json --checkpoint handback
python -B game/qa/handback_wss.py ../ARDA-Verified-a84f1bb/internal-server .local-check/reloads.json
python -B game/qa/handback_wss.py ../ARDA-Verified-a84f1bb/internal-server .local-check/browser.json --browser
python -B game/qa/stride_movement.py .local-check/foldsignal-r3 .local-check/handback-final/player .local-check/replay-moves --candidate-release game/verification/arda-worlds/handback/release.json
python -B game/qa/roundtrip_chase.py .local-check/safestop-final/zip-fresh/game .local-check/handback-final/player .local-check/replay-chase
```

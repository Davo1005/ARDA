# Sightline · December 21, 2026

[Watch the local match and compare the poses](index.html) · [Silent match clip](room.webm) · [Game commit](https://github.com/Davo1005/ARDA/commit/5ca5b6c84df314c982f6fe7708511744aeda9bf3)

## In the player's hands

The only game file changed since [Threshold](../threshold/README.md) is [loadout-view.js](../../../work/full-game/PrismYard.Server/wwwroot/loadout-view.js). Sprint lowers the muzzle around the grip, crouch pulls the hands in and damps footfall sway, and leaving the ground stops walking sway. Landing applies a brief dip, a small return and full recovery within 275 ms. A quick stance reversal starts at the current pose. New lives and player changes clear the previous impulse. Reduced motion suppresses all new movement. The existing 17 guns, four knives, their finishes and server behavior remain intact.

The accepted shot uses the same pivot and rotation as the rendered muzzle. The client undoes the current world zoom to place the tracer start. The server still chooses the endpoint, spread, damage and ammunition. Neither aim nor camera direction follows the hand rotation.

- [Before](before/checks.json) and [after](after/checks.json) use a fixed Coalclay C1 camera and scripted foreground poses. The M4A4 resting and recovered frames matched exactly. The other seven comparisons changed. Each of the 21 slots showed seven distinct sampled transforms with normal motion and one with reduced motion. Across 136 new launch checks the largest projection error was below 0.001 pixels. The test observes the canvas transform during the actual draw.
- [The recording](room.json) comes from a separate real two-profile Coalclay session using keyboard input. It records only the game canvas, without audio or account UI. Timestamps indicate when both clients confirmed the action. The Tokyo exercise also verified Ctrl, C, jump, one landing, reload cancellation, fresh reload and stopping on pause.
- [Live weapon checks](weapons.json) cover 34 paired states. [All 364 cover measurements](cover.json) matched Threshold, including the 3× scope. [Ordinary combat and sound](ordinary.json) matched on 36 native cases, 68 client views and 96 listener checks after checking the server build identifiers separately. Background sound and footsteps still start silent. The saved volume, mute and opt-in choices round-tripped.
- [Five live modes](matches.json) passed with keyboard and emulated touch. The 15 lobby returns covered 1280, 390 and 320 px. [Two private HTTPS/WSS rehearsals](wss.json) passed mail verification through a local test receiver, restart, return login, interrupted reload and full 5v5 and 8v8 rooms with protocol clients.
- [Both teams on 24 maps](worlds.json) passed 384 spawn checks, 150 cover checks, 3,072 races, 2,211,840 moving visibility samples, 384 bot pursuits and 30 bot rounds. Four temporary contacts cleared within 0.45 s. From rest, first-second travel remained 5.400 m walking, 7.224 m sprinting, 2.850 m crouching and 8.524 m sprinting with a knife.

## Why amber dealt first damage

[Crossing](../crossing/README.md) observed a 32–0 lead in first damage with equal seat rotations. In [1,120 scripted 5v5 openings](coalclay/summary.json) both sides first saw a torso on the same tick in every physical pair. Swapping colors reproduced all 560 physical results. In 256 independent seat combinations the script fired down the lane after one second. That made the first aimed shot the second shot. All 450 cyan rays at first contact hit one of the two pottery walls. Centered and reflected probes reached the intended opponents on those same poses. Amber hit immediately.

| Matched starts, 32 trials each | Cyan first | Same tick | Amber first |
|---|---:|---:|---:|
| Original timing | 0 | 0 | 32 |
| Omit the initial shot | 20 | 12 | 0 |
| Wait 100 ms after sight | 2 | 26 | 4 |
| Run at 20 Hz | 4 | 12 | 16 |

The [paired camera evidence](coalclay/edge.jpg) uses the Threshold archive and static poses at tick 266. [32 visibility checks](coalclay/views.json) cover [5v5](coalclay/5v5.jpg) and [8v8](coalclay/8v8.jpg), both directions, WebGL and software rendering, and four resolutions. [Cyan's reply](coalclay/reply.jpg) arrived on tick 282 or 281. Both packages repeated their own native runs byte for byte. The [Sightline run](coalclay/replay.json) matched every [Threshold row](coalclay/contact.json.gz) after accounting for the DLL digest. Keep spawn order, spread and geometry. The fixed script does not measure human win rates. The longer cyan travel time to the deck remains a separate observation.

## Delivery and repeat checks

The [player ZIP](player.json) matched all 3,141 extracted files. Both loopback ports served all 1,249 original player assets after the client refresh. The [internal server ZIP](internal-server.json) served 1,244 assets after five film-related exclusions. Both ZIPs are local to the build machine under `../ARDA-Verified-5ca5b6c/`. Neither is approved for public redistribution. [Media clearance](media.json), hosting, live mail, external clients and physical device checks remain open. No public launch occurred.

For the offline check use Python 3.10+ from the repository root. Add `--port 5081` when playing locally. To rebuild, use .NET 10 SDK and the full game commit. For fresh experiments use Chrome, Playwright, Pillow, Python websockets 15 and OpenSSL 3. Use empty result directories. The replay commands assume extracted player folders and the internal ZIP beside its receipt.

```powershell
python -I -B game/qa/sightline_check.py
python -I -B game/qa/verify_web_package.py --commit 5ca5b6c84df314c982f6fe7708511744aeda9bf3 --checkpoint sightline
python -B game/qa/dispatch_stage.py --commit 5ca5b6c84df314c982f6fe7708511744aeda9bf3 --checkpoint sightline --out .local-check/repeat-server
python -B game/qa/sightline_motion.py .local-check/threshold/player .local-check/repeat-before --reference
python -B game/qa/sightline_motion.py .local-check/sightline/player .local-check/repeat-after
python -B game/qa/sightline_clip.py .local-check/sightline/player .local-check/repeat-clip
python -B game/qa/firearm_views.py .local-check/sightline/player .local-check/repeat-weapons
python -B game/qa/threshold_cover.py .local-check/sightline/player .local-check/repeat-cover
python -B game/qa/frontdoor_lobby.py .local-check/sightline/player .local-check/repeat-lobby
python -B game/qa/crossing_wss.py ../ARDA-Verified-5ca5b6c/internal-server .local-check/repeat-wss.json --checkpoint sightline
python -B game/qa/CoalclayContact/run.py .local-check/sightline/player .local-check/repeat-contact --checkpoint sightline
python -B game/qa/coalclay_contact_views.py .local-check/threshold-internal .local-check/repeat-views
python -B game/qa/stride_movement.py .local-check/foldsignal-r3 .local-check/sightline/player .local-check/repeat-moves --candidate-release game/verification/arda-worlds/sightline/release.json
python -B game/qa/roundtrip_chase.py .local-check/safestop-final/zip-fresh/game .local-check/sightline/player .local-check/repeat-pursuit
```

The two native comparison commands require the historical Foldsignal and Safestop builds. See [the contact runner](../../../qa/CoalclayContact/README.md) for the trial definitions. The checked-in receipts identify specific ZIPs. Rebuilds can have different archive timestamps or binaries. Keep the receipt that belongs to each archive.

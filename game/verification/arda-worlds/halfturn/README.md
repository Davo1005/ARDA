# ARDA · First turn during a reload

[Compare the two builds in Armenian](index.html) · [Earlier package](../pivot/README.md) · [Player](player.json) · [Internal server](internal-server.json)

[Halfturn](https://github.com/Davo1005/ARDA/commit/fc2404a5fbaae7ee53440ac6933dd08ef514478e) reduces the work the browser does when a player rotates the screen while reloading. A free worker can prepare the moving magazine, receiver and support hand if the equipped weapon is already cached at the other size. The team, slot and finish must match. Reduced motion and devices reporting at most 2 GiB skip this extra step. An unavailable memory estimate permits it.

The main canvas, WebGL, still frame and software paths now shrink a dimension before enlarging the other. Assigning an unchanged dimension would reset the canvas, so each path skips it.

## Measurements

These are local Chrome observations on Windows. The first row covers six split-magazine weapons on both teams under standard motion, with both sizes resident. Timing includes hand setup and draw submission. It excludes readback, scene drawing and the earlier worker task.

| Observation | [Pivot](../pivot/player.json) | [Halfturn](player.json) |
| --- | ---: | ---: |
| Median first change with the second size cached | 34.6 ms | 0.5 ms |
| Foreground layer uploads in those 12 cases | 59,214,208 bytes | 0 bytes |
| Oversized intermediate assignments during 24 scoped turns | 18 | 0 |
| Assignments that repeated the existing dimension | 12 | 0 |
| Largest observed intermediate or final surface | 1,618,704 px | 1,075,680 px |
| Reload worker submissions in the fixed and rotating M4A4 rooms | 2 | 4 |

* [Earlier hand tests](fallback-start/summary.json) and [current hand tests](fallback-end/summary.json) matched all 900 displays, hand geometry and layer signatures. These cover missing sizes, mismatched teams and finishes, blocked workers, reduced motion, simulated low memory and unknown memory. Preparing layers sooner moves work to a worker. When the player stays at the same size it may do unused work. The cache still holds at most 21 hands.
* [3× AWP before](scene-start/summary.json) and [after](scene-end/summary.json) matched all 16 captured views. Both builds ran 320 samples in WebGL and software mode without drawing the hand. The first landscape return used to grow the 830 × 1296 surface to 1249 × 1296 before reducing its height to 550. Now it first shrinks to 830 × 550. [81 size pairs](catalog.json) also passed the individual dimension checks.
* [M4A4 before](reload-start/summary.json) and [after](reload-end/summary.json) show 12 shots and four reloads on each build. Both clients agreed on rounds and cues. Hand work on the first rotating frames went from 59.1 and 57.5 ms to 0.1 and 0.3 ms. Whole arena times for those same frames rose from 71.4 and 62.5 ms to 142.3 and 96.5 ms. Other tests ran concurrently. These samples do not establish an overall frame rate improvement. Missing hand images, a busy worker or slow rendering can still stall a frame.
* [Switching to the pistol before](interrupt-start/summary.json) and [after](interrupt-end/summary.json) tested 16 shots, eight swaps, four interrupted reloads and four successful reloads per build. Both players saw the rifle stay at 11/24 beyond the canceled reload deadline. No missing or wrong hand appeared in the 411 current frames.

## Map and release checks

The game includes `depot-renderer.js` in every map revision. The first package check correctly rejected the previous identifiers. Both extracted packages supplied [catalogues](catalog.json) with the same map keys, names, IDs, zones and relays. Only [five client files](media.json) changed in the uncompressed web inventory. All 24 map revisions changed. The pursuit comparison now checks each run against its own revision record before comparing every movement and contact field.

[Both teams on all maps](worlds.json) matched the [prior run](baseline/worlds.json) across 3,072 races, 384 pursuits, 2,368 bot visits and 2,211,840 moving sight samples. All six existing pursuit contacts remained, with zero exposed spawns and zero fixed-route wall contacts. The [364 cover checks](cover.json) matched. [Private rooms](rooms.json) covered 17 guns and 1,332 shots. [68 returns](handoff.json), [WSS](wss.json), [HTTPS](https.json), [profile recovery](recovery.json), [210 finishes](skins.json), [shot origins](launch/summary.json) and [reproducibility](reproduced.json) passed. Background audio and footsteps default to off. The tests kept saved choices through recovery.

The build machine holds both archives at `../ARDA-Verified-fc2404a/`. Physical phones and the public network have yet to be tested. Public delivery still needs the founder's project, address, access, persistent storage, mail service, distribution clearance and external checks.

## Recheck

Run from the repository root. Use the optional port only with the matching player build. For new browser captures on Windows, use Chrome, Playwright, isolated extracted player folders, matching receipts and fresh output paths. Omit `--warm-resident` on Pivot.

```text
python -I -B game/qa/halfturn_check.py
python -I -B game/qa/halfturn_check.py --port 5081
python -B game/qa/halfturn_catalog.py PREVIOUS PLAYER OUTPUT.json
python -B game/qa/aperture_fallback.py PLAYER RECEIPT FALLBACK
python -B game/qa/aperture_interrupt.py PLAYER RECEIPT INTERRUPT
python -B game/qa/aperture_scene.py PLAYER RECEIPT SCENE
python -B game/qa/pivot_reload.py PLAYER RECEIPT RELOAD --warm-resident
```

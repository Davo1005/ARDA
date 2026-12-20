# Springseal · Salt Archive

[Open the comparison offline](index.html) · [Explore Salt Archive](http://127.0.0.1:5081/?world=salt-archive) · [Check the shipped files](release.json)

[![The folded fox on the red binding beside the archive drawers](views/after/webgl/up.webp)](index.html)

Select **Explore world → Register walk**. At the Paper drawer, the red binding carries a folded fox onto the side of the cabinet. The villagers have put their well back into the register. The water runs under a crossed-out machine eye and the gold arrow leads toward Dish reader. The original fox seal is still visible below it.

## What changed

Only the Salt Archive revision changed, from `6bba1f13` to `3adb9626`. The [inset drawings](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/salt-archive/springseal.js) use the existing palette. The [binding](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/salt-archive/counterfoil.js) has three recesses on shelf 18. At their highest the new lines stay 1.69 mm behind the rim. The shelf group went from 1,044 to 1,567 triangles. The other 26,963 faces and shadow projection matched. No changes to collision, controls, bot logic, audio or damage.

- [61 cameras and stances](views/comparison.json) recorded in WebGL and Canvas in each edition give 244 photos. Salt peaks and Charge bank are unchanged. The gallery offers eight viewpoints with both stances and zoom levels, plus [48 exchange photographs](edges/receipt.json). The offline test cycled the viewer at 320 and 1,220 pixels wide.
- [The atlas](atlas.json) retains the original historical photos. Only the present-day Missing record image changed from Gatefoil. The [world checks](checks/README.md) include separate live station backgrounds. Archive drawers and Missing record changed at 1×. Both 2× views and all 720 actor masks matched.
- [Both local walks](live.json) reached all five stops, reopened the journal, resumed, reloaded the completion and replayed. Port 5080 used the keyboard. Port 5081 used emulated portrait touch. The package matched all 1,227 source files and both ports served the same 1,135 checked files. The [24-world comparison](checks/regression.json) includes quiet starts, saved player audio settings, 22 walks, all story exits, 2,368 bot visits and 384 pursuits.

## What the player sees

[Movement and combat](routes/README.md) match across 32 opening paths and six one-tick windows. Both teams went around the east end standing and crouched. All 256 bot assignments finished. A1 still brushes the west face of shelf 19 at tick 47 and has to plan again. Its turn falls 12.2 mm short. Keep that case for the next navigation trial.

All 2,668 [actor measurements](edges/README.md) per version match. With input released, A2 sees 286 body pixels of C5 and 144 of C7 at tick 312 in WebGL. C7 takes the shot because the line to C5 is lower and still blocked. It clears at tick 313. At the earlier opening by shelf 20, C2 receives the shot on ticks 12–14 before any C2 body or equipment pixels appear. That happens in both editions. The next cover review starts there.

## Rendering

[Paired measurements](timing.json) at 800 × 450 in Chrome alternate six-frame blocks and reverse the page creation order. Times are milliseconds through WebGL finish. Each view has 96 pairs across three detail settings. Positive paired differences mean Springseal took longer.

| View | Median, old → new | 95th percentile, old → new | Median paired difference |
|---|---:|---:|---:|
| South drawers | 5.2 → 5.2 | 8.1 → 7.6 | -0.125 |
| North drawers | 4.8 → 4.9 | 7.3 → 7.4 | 0 |
| East panel | 5.2 → 5.3 | 8 → 8.2 | 0.075 |
| Turning toward the sign | 5.75 → 5.9 | 8.5 → 8.4 | 0.1 |
| Charge bank control | 4.2 → 4.2 | 7.4 → 7.5 | 0.05 |
| All 2,880 draws per edition | 5 → 5 | 8 → 8 | 0 |

The east sign and the turn cost a little more in both load orders. The south view took less time. The overall median and 95th percentile held at 5 and 8 ms in the isolated run. A preliminary pass during other test activity had 5.4 ms medians and 7.9 and 8.1 ms at the 95th percentile. These are static local measurements. Physical phone performance remains unmeasured.

## First loadout changes

[Two fresh 8v8 practice rooms](cold.json) recorded every active full-room render at 800 × 450. Each had a keyboard player and 15 bots. The first run delivered 723 frames over 12.91 s. The second delivered 524 over 9.29 s. The 18 slot changes belong to other players. The two initial slot 19 rigs were built inside frame zero. All seven subsequent builds ran **between** arena render calls. In the first room both slot 18 rigs were ready before frame 217. In the second, the first appeared before frame 182. Later draws of cached combinations did not rebuild them.

| Room | Actor index | Slot changed | First submitted | First pixel change | Delay in ms | Pixels |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 0 | 387 | 387 | 417 | 533.5 | 92 |
| 1 | 11 | 444 | 444 | 491 | 837.2 | 3 |
| 1 | 3 | 449 | 449 | 456 | 122.6 | 37 |
| 2 | 10 | 411 | 411 | 426 | 264.6 | 6 |

Each row follows a change from slot 19 to 18. The other 14 changes produced no measured mesh difference before the slot changed again or capture ended. The audit replays submitted world draws with that actor omitted from the character pass, checks for a difference of at least two channel levels, then repeats the full draw to rule out frame drift. It includes equipment and contributions such as boot shadows. This is a world-layer difference before the first-person overlay. A few changed pixels alone cannot establish recognition.

The [earlier sampled replay](../detent/README.md) prepared three combinations in frames 58, 78 and 83. A replay that skips intermediate calls can move preparation into the measured draw. Here, the seven later builds took 1.5–8.0 ms in the browser probe outside the measured render calls. The samples record submission without a GPU wait. Frame snapshots, the concurrent walk checks and different match histories limit performance comparisons. The next test should identify the calls between draws and check the actual body behind the overlay.

Frame indices and per-room actor indices start at zero. In `cold.json`, `between.next` is the first frame after preparation, `at` is the first observed switch, `end` is exclusive and `visible` is the first changed world-layer pixel. Time is in milliseconds. All instrumentation ran in the test tab against a temporary loopback server with disposable data.

## Repeat

Use the .NET 10 SDK, Chrome, Node, Python 3.11+, Playwright, Pillow and NumPy. Publish [Gatefoil](https://github.com/Davo1005/ARDA/commit/9c316579920ef1da29c0d3d148abcc37af3d5a32) and Springseal into separate directories. Start each on its own loopback port. The [world](checks/README.md), [route](routes/README.md) and [actor](edges/README.md) reports list their commands. Run these at the repository root. Adjust the package directories and URLs as needed.

```powershell
$before = 'http://127.0.0.1:7101'
$after = 'http://127.0.0.1:7194'
$out = '.local-check/springseal-review'
python -B game/qa/springseal_views.py $before $after "$out/views"
python -B game/qa/springseal_cost.py $before $after "$out/timing.json"
python -B game/qa/springseal_live.py .local-check/springseal-live "$out/cold.json"
python -B game/qa/springseal_viewer.py --screens "$out/gallery"
python -B game/qa/springseal_routes.py verify game/verification/arda-worlds/springseal/routes
python -B game/qa/refresh_sector_atlas.py $after game/verification/arda-worlds/gatefoil/atlas.json "$out/plates" salt-archive
```

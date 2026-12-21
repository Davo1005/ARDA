# Waypane release checks

[Regression data](regression.json) compares Kilnrest and Waypane using each publication’s own server binary. The 24 playfields retained their layouts, revisions, meshes and materials.

## Glaze Circuit entrance

| Window | Before | After | Vertical overflow |
| --- | --- | --- | --- |
| 1120 × 790 | [1044 × 628](before-1120-entry.jpg) | [1044 × 562](after-1120-entry.jpg) | 57 → 0 px |
| 900 × 700 | [831 × 538](before-900-entry.jpg) | [831 × 433](after-900-entry.jpg) | 51 → 0 px |

WebGL and Canvas both kept the movement hint visible on entry, at 2× and after returning from the Seed tray. The scene at each zoom retained its original position and facing. The four Seed tray canvas PNGs matched byte for byte at their prior dimensions of 1044 × 567 or 831 × 434.

Each build passed eight first movement tests and eight reopenings. The first test closed Explore while W was down. The camera returned to its start and stayed there for a further 240 ms with no input. The second began walking after the repair route and **Return to start**. Movement distances vary with browser frame timing. The test requires more than 12 cm on every start.

The separate recovery test covered 24 requests per build. Each request started before the dialog opened. In each size and renderer we simulated a 503, delivered a late Glaze response after entering Coil Market, then rejected an older request after reopening Glaze. The current scene and controls stayed usable, the canvas received focus and Escape returned focus to the lobby.

## Player snapshots

The [native observer](../../../../qa/waypane_checks_snapshots.cs) started Classic and Gun Game in all 24 worlds. A stationary host received actual server messages for three bots and itself, on a repeating 35, 50, 45, 37 ms schedule through 12 seconds or the end of the game. Each tick used the latest queued playing state. We mapped generated player IDs to their team and seat, including the shooter and recipient in a previous shot.

All 35 existing player fields matched across 13,315 snapshots containing 53,260 player records. The new `snapYaw` flag was true only for 932 Breakwater bot observations with a current target. It stayed false for humans, untargeted movement, stale controllers and every other world. This check covers server output before client interpolation.

## Movement, combat and sound

- Both teams reached the 11 Glaze Circuit cover positions. Four team and stance circuits matched on 112 routes, 16 crossings, 16 room visits and 64 camera returns within 2 mm. Each crouched tour retained one replan by the studio.
- The 96 fixed visits and 16 pursuits finished without wall contacts. All 36 patrol legs matched. The 32 signed approaches retained 29,394 positions and all 128 race results.
- Two overlapping static sweeps accepted 124,696 and 129,056 shots with no damage. All 7,808 moving shot outcomes matched, including 20 interceptions in occupied rooms. All three bots used devices in the four separate 90-second observations per build. Live bot impacts varied between 14 and 22. The 64 fixed-clock runs reproduced the same authoritative movement and combat events by schedule.
- The 120 depth masks stayed complete. WebGL and Canvas each matched 40 occupied and empty frame pairs. Across 92,160 moving rays, 4,736 were clear.
- Silent Explore visits created no audio context. The three saved combinations with sound enabled started one. Ambient sources appeared only when selected. Mute, hidden pages, the waiting-room profile and the quiet return all passed.

## All 24 worlds

The releases matched on 384 starts, 150 cover positions, 3,072 opening races, 2,368 fixed visits and 384 pursuits. Six pursuit contacts remained unchanged. All 31 live rooms per build passed. At 276,480 positions the directional tests matched on 2,211,840 rays including 596,772 clear ones.

The 22 guided walks retained 76 stops, 9,002 camera frames and 98 saved states. Across 286 paths all 196,788 frames matched. The Dyer’s Cut checks also covered both answer routes and 48 narrow journal layouts per build.

The 480 static frames, 139,152 floor samples and 48 lighting headings matched. Across 20 Glaze Circuit views each release submitted 540 draws, 1,010 ranges and 1,068,135 vertices. A single fixed-visit loop took 2,444.02 ms on Kilnrest and 2,455.67 ms on Waypane. Glaze Circuit used 62.5 ms of CPU time in both runs. These native observations include concurrent work and do not establish a frame-rate change.

## Repeat

Use .NET 10, Node 22+, Python 3.11+, Playwright, Pillow and Chrome. Serve both publications separately, then run the [driver](../../../../qa/waypane_checks.py) from the checkout root.

```powershell
python -B game/qa/waypane_checks.py .local-check/kilnrest-release .local-check/waypane-live .local-check/waypane-repeat --old http://127.0.0.1:5081 --new http://127.0.0.1:7304
```

To split the run, append `--suite native`, then `--suite browser` and `--suite verify`. The verified report and photographs go to `verified` in the scratch directory. Use the same Chrome build and graphics backend for both releases.

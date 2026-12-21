# Kilnrest release checks

[Regression data](regression.json) compares Wakebend and Kilnrest. Both publications used their own binaries. Native captures used the first Kilnrest package. The final build retained the same server binary, world assets and revisions. Browser checks used the final client and stylesheet, including the narrow touch journal adjustment. The SHA-256 of the served stylesheet is `d23b821101f90bc4fca947105189b8c00a5f25d76fd15cd272ab607a1b7f4e6b`. All 24 map revisions stayed the same. Among 3,097 published web files only the client, stylesheet and their compressed copies changed.

## Explore entry and recovery

We pressed Enter on the lobby control in four fresh Chrome pages per release. Each size ran once with WebGL enabled and once with WebGL disabled. The driver observed the browser's actual arena request at activation, excluding background requests for lobby previews.

All 24 requests in Wakebend started after the dialog opened. All 24 in Kilnrest started before it opened. This measures ordering. The separate timing tests measure how long the user waits.

Each page took the same six actions.

1. Open Glaze Circuit, mend the bowl, then exit from the Seed tray.
2. Return a synthetic HTTP 503 on the next entry. Check the failure message and close with Escape.
3. Delay an actual Glaze Circuit response and exit while waiting.
4. Enter Coil Market and deliver the late response. Confirm the active title, view, buttons, hint and focus stay intact.
5. Exit another pending Glaze Circuit visit.
6. Reopen Glaze Circuit, reject the old request and select the first repair choice in the new visit.

Focus reached the canvas and returned to the lobby control on Escape. No page errors or unhandled promise rejections were observed.

| Seed tray | Before | After | Scroll overflow |
| --- | --- | --- | --- |
| 1120 × 790 | [1044 × 628](before-1120-tray.jpg) | [1044 × 567](after-1120-tray.jpg) | 61 → 0 px |
| 900 × 700 | [831 × 538](before-900-tray.jpg) | [831 × 434](after-900-tray.jpg) | 104 → 0 px |

The movement hint now fits at both sizes. The ordinary entrance before the repair story still needs 57 and 51 px of vertical scrolling respectively.

## Silent starts

We also clicked Explore on four fresh pages per build, covering silence, ambience alone, steps alone and both. Silent entry created an audio context on Wakebend and none on Kilnrest. Each enabled combination started a running audio context, with ambient sources present only when selected. Closing the dialog cleared sources and nodes.

A single silent click dispatched the arena request after 17.3 ms in Wakebend and 1.3 ms in Kilnrest. These are individual observations from the click handler to the fetch call. They exclude download, rendering and display latency.

## Glaze Circuit

- Both teams reached all 11 cover positions. Four team and stance circuits matched on 112 routes, 16 crossings, 16 room visits and 64 camera returns within 2 mm. Each crouching tour kept its one existing replan at the studio.
- All 36 patrol turns, 96 fixed visits and 16 pursuits matched. No fixed visits or pursuits touched a wall in this sector.
- The 32 approaches retained 29,394 positions and 128 paired race results. Two overlapping stationary sweeps accepted 124,696 and 129,056 shots with no damage. The 7,808 moving shots reproduced the original recipients, including 20 interceptions in occupied rooms.
- Across 92,160 moving sight checks, 4,736 were clear. At both zooms the 120 depth masks remained complete. Each renderer reproduced 40 pairs of occupied and empty actor views. Both bowl states retained identical tray geometry and rendered pixels across 48 scene checks. Closing the inspection released its tray references.
- Four 90-second observations per release showed all three bots using devices. Bot impacts varied from 14 to 20. In the controlled replay, both assemblies ran with both asset sets on eight schedules in each mode. The 64 runs matched by schedule for player movement, combat events and results.
- Walks and outpost returns passed with keyboard and emulated touch. One restored magnified Seed tray heading differed by one floating-point step (2.78 × 10⁻¹⁷ rad). The report retains both values. The comparison permits one such step for these restored headings. The waiting-room profile returned HTTP 200. Ambient sound and footsteps started off. Saved choices, independent steps, mute, navigation and the quiet return to the waiting room passed.

## All 24 worlds

Movement matched across 384 starts, 150 cover positions, 3,072 opening races, 2,368 fixed visits and 384 pursuits. Pursuits retained six existing contacts. All 31 live rooms per build passed. Of 2,211,840 directional samples at 276,480 positions, 596,772 remained clear.

The 22 guided walks retained 76 stops, 9,002 camera frames and 98 saved states. All 286 paths matched for 196,788 frames. The Dyer’s Cut tour and journal checks covered both routes and 48 landscape layouts per build.

All 480 static frames, 139,152 floor samples and 48 lighting headings matched. The fixed-visit loop over all sectors took 1,931.80 ms on Wakebend and 1,809.49 ms on Kilnrest. Glaze Circuit used 62.5 ms of CPU time in both runs. These single native measurements include concurrent work and do not establish a browser speedup.

## Repeat

Use .NET 10, Node 22+, Python 3.11+, Playwright, Pillow and Chrome. Serve both publications separately and run the [driver](../../../../qa/kilnrest_checks.py) from the checkout root.

```powershell
python -B game/qa/kilnrest_checks.py .local-check/wakebend-live .local-check/kilnrest-release .local-check/kilnrest-repeat --old http://127.0.0.1:5081 --new http://127.0.0.1:7303
```

To split the run, append `--suite native`, then `--suite browser` and `--suite verify`. Use the same Chrome build and graphics backend for both releases. The report and four tray photographs go to `verified` inside the scratch directory.

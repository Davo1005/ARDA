# Claylight release checks

[Regression report](regression.json) from Goldrim and Claylight. Each publication used its own server binary. Shared renderer edits changed all 24 revision IDs. The arena layouts, 814 meshes, 664,546 faces, 966 placements and material records matched.

## Glaze Circuit

We compared both seed tray states, including their packed vertex and normal buffers, against fresh triangle generation in each release. We then drew the two states twice each, rendering the repair and planting cameras at 1× and 2× in standard WebGL, smoothed WebGL and Canvas. All 48 frame hashes matched across releases. Inspection release cleared the tray, software renderer and retained mesh references.

For a separate check, a visitor advanced one metre from four lookout points and six kiln stops. With standing and crouching targets at both zooms, all 120 WebGL masks retained the complete silhouette. In both renderers each of the 40 occupied frames differed from its empty control and matched the earlier release.

| Native check | Result per publication |
| --- | --- |
| Cover | Both teams reached the ramp, crossed the deck and returned. All 11 cover positions remained available |
| Four team and stance circuits | 112 routes, 16 room visits and 16 crossings |
| Camera returns | 64, with maximum error of 2 mm |
| Bot routes | 36 patrol turns, 96 visits without wall contact and 16 successful pursuits |
| Paired arrivals | 29,394 positions on 32 walks. Cyan arrived first 66 times and Amber 59, with three ties |
| Combat | Two overlapping stationary sweeps of 124,696 and 129,056 shots caused no damage. All 7,808 moving shot results matched |
| Moving sight | 4,736 clear rays in 92,160 samples |

Two known behaviours remain. The crouched walker on each team replans once at the studio corner and recovers. When Cyan 1 aims at Amber 6 on ticks 29–38, parked Amber 2 intercepts the shot in a full room. The [arrival replay](../../../../qa/GlazeArrivals/README.md) records both assignments.

In four 90-second rooms per build, all three bots used devices. Classic recorded 17 and 17 bot impacts on Goldrim, then 11 and 14 on Claylight. Gun Game recorded 17 and 18, then 14 and 13. Snapshot counts also changed. In a separate comparison, we ran both server assemblies against both asset sets at eight fixed schedules in each mode. All 64 runs matched under the same clock.

Paper hall, Moon-jar studio, Drying rack and Kiln courtyard resumed from a saved stop and replayed after reload. Seed tray and Sorting belt restored the visitor’s camera and supported postcards and both exits. Ambience and steps started silent. Saved choices, isolated footsteps, turns in place, mute and tab hiding passed.

## Dyer’s Cut

The [two answer routes](../../../../qa/quill_tour_check.py) matched across 18 steps at each of 320 and 1120 pixels. We also exercised six journal filters at both zoom levels, with and without simulated left, right and bottom insets of 44, 44 and 21 px. At 468 × 320, all 24 layouts lost their previous 94–154 px of vertical panel overflow. Minimum canvas height rose from 64 to 90 px and the filter from 39 to 44 px. The 24 layouts at 470 × 320 stayed unchanged. Chrome emulated touch and cutouts. Physical phones remain untested.

## All 24 worlds

- 384 starts, 150 cover positions, 96 deck rays, 3,072 paired race outcomes and 31 live rooms per build.
- 2,368 fixed visits without wall contact. All 384 pursuits arrived with six existing contacts.
- 596,772 clear rays among 2,211,840 directional samples at 276,480 positions.
- 22 guided walks, 76 stops, 9,002 camera frames, 98 saved states and 196,788 matching frames across 286 paths.
- 480 static frames, 139,152 floor samples and 48 lighting headings. Glaze Circuit submitted 540 draws, 1,010 ranges and 1,068,135 vertices across its 20 frames on each build. These counts measure rendering work. Frame timing is separate.

## Repeat

Use the [driver](../../../../qa/claylight_checks.py) from the checkout root with .NET 10, Node 22+, Python 3.11+, Playwright, Pillow and Chrome. Serve the two publications separately.

```powershell
python -B game/qa/claylight_checks.py .local-check/goldrim-ready .local-check/claylight-live .local-check/claylight-repeat --old http://127.0.0.1:5081 --new http://127.0.0.1:7298
```

To split the run, append `--suite native`, then `--suite browser` and `--suite verify`. The report goes to `verified/regression.json` inside scratch. Use the same browser version and graphics backend for both releases.

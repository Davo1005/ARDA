# North return · isolated trial

**Test 4 mm in the next build.** Bluewire ships only the south tie. These private browser views add a second 408 × 6 mm span at X 6.55, Z −19.89, centred at Y 1.21 m. The three heights all intersect the same [82 previously unmarked paths](../../routes/isolated-north.json). The 4 mm variant leaves a stronger mark than 2 mm while taking less of the rival’s silhouette than 8 mm.

[Return comparison](return.png) · [Coverage results](comparison.json) · [Return contrast](views.json)

Columns progress from the published lamp through 2, 4 and 8 mm. Top to bottom, the rows show WebGL and Canvas at 360 × 204, then WebGL and Canvas at 960 × 540. The first pair enlarges a 64 × 24 crop 5×. The second enlarges 160 × 60 by 2×. Both use nearest-neighbour sampling. The camera looks back from X 7.62, Z −17.8, yaw −2.706 radians. The 4 mm line still looks interrupted in the small Canvas view. Check motion on a real phone before relying on the wire as a cue.

| Height | Strong changes, WebGL / Canvas at 360 | Strong changes at 960 | Smaller masks, 1,312 crossings | Smaller masks, 528 focus | Smaller masks, 11,178 broad |
|---|---:|---:|---:|---:|---:|
| 2 mm | 15 / 9 | 60 / 80 | 124 | 4 | 14 |
| 4 mm | 24 / 18 | 138 / 151 | 206 | 7 | 36 |
| 8 mm | 46 / 37 | 284 / 274 | 414 | 11 | not tested |

A strong change is a pixel with at least one colour channel differing by more than 16 from the published frame. Direct overlap between the moving rival and the wire is measured separately.

* Both directions of 82 contacts, at the native and 20 Hz presented positions, give 328 duel views. The same positions are measured in WebGL 800 × 450, WebGL 360 × 204 with smoothing off and on, and Canvas 640 × 360. All 1,312 retain a visible target. For 4 mm the largest proportional loss was 240 → 232 pixels at C6 looking at A8 on tick 426 in Canvas.
* Coordinates and movement yaw match the [direct room checks](../../routes/direct.json.gz) exactly. The renderer uses archived Fitter actors, slot 19, centre aim, the original sampled gait and both mark assignments. A leading A or B in an extra key refers to C6’s mark. All 82 have no recipient in either direction in both the duel and the occupied room. Only the duel is rendered in the new crossing measurements.
* Across the wider WebGL set the 4 mm tie changes 134 masks, the 2 mm tie changes 68. Neither hides a previously visible target. Of the 2,154 recipient-aligned controls, eight shrink with 4 mm and four with 2 mm. The largest confirmed reduction with 4 mm is 22 → 21 at A3 looking at C8 on tick 36. The occupied A3 mask at 28 remains unchanged at all heights. These sets overlap.
* This comparison omits cost measurements. Future production checks should repeat the night close-ups, northbound timings, and broad sweep with the chosen gauge.

## Run separately

After the published comparison, serve the Bluewire refresh on port 7221. It retains the same game module and map revision as 7220. Use the parent folder’s Python setup. The browser override affects only its own page. The unmodified control (0) is compared directly with the published results. No production mesh or room file is written.

```powershell
$trial = 'game/qa/bluewire_lamp_north.py'
python -B $trial 0
python -B $trial 2 --wide
python -B $trial 4 --wide
python -B $trial 8
python -B $trial views
python -B $trial seal
```

Each compressed JSON retains its source and pose hashes. The raw wide records use Fanlight as the common reference. The summary subtracts the published south-tie result and reports only the effect of the new north tie.

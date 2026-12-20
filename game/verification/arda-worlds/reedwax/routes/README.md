# Coalclay · Between the two gate signs

[Comparison](comparison.json) · [Loomshade geometry](before-triangles.json.gz) · [Reedwax geometry](after-triangles.json.gz)

**The signs stay clear of 936 grazing lines.** Their vertical range stays at 1.29–2.33 m. The two panels add 68 triangles to the scene. In a separate control, translating copies of the panels down 16 cm intersects 452 of these lines and eight successful shots in both builds.

## The gate and the jar

Every room had 16 occupied seats. These counts measure damage in the server. The geometric checks separately test the segment to each target against the published triangles.

| Shots per release | Successful | Stopped | Stopped without a corresponding surface |
|---|---:|---:|---:|
| Gate tangents, crossbars and jar | 44 | 44 | 0 |
| Additional van controls | 36 | 96 | 0 |

The two old gaps behind the jar at Z −24.738 still meet the copper faces at X −22.60 and −21.40. The [Clasp controls](../../clasp/routes/README.md) also cover 21,600 segments at the van ends. All 17,280 blocked segments meet visible geometry. The remaining 4,320 clear it. Both results were already present in Loomshade.

## Watching the other team

The replay uses [the 88 original room poses](screens.json.gz) and 256 extra gate views. The second set holds Amber at the far sightline and samples Cyan’s outbound and return paths at 16 positions per side, both standing and crouched. Each position is viewed in both directions, in both stances. These staged views use actual walking coordinates and a fixed clock for each pair. They do not add shot attempts.

The two equipment passes each use WebGL at 800 × 450, WebGL at 360 × 204 with smoothing off and on, and Canvas at 640 × 360. Together these give 2,752 paired actor readings. Every recorded value matched. In each mode the target was visible in all 44 successful shots and in 28 of the 44 blocked shots. The minimum count for a successful shot was 70 pixels at 360 without smoothing, 122 with smoothing, 182 in Canvas and 289 at 800.

Cyan or Amber was visible in 145 of the 256 approach views per mode. Hiding the carried item leaves 142. At three points on the outward walk only equipment is visible to Amber, at standing ticks 429 and 548 and crouched tick 831. These counts describe rasterised pixels in desktop Chrome and cannot establish recognition on a handset.

### Directly in front of the signs

For an additional 48 camera poses per mode, we placed the Wayfinder from a cross-gate shot between the observer and a sign. Each side uses three recorded positions, four distances and two heights. All 192 geometric masks matched. In both releases the actor contributed colour in 19 of the 24 east views and 22 of the 24 west views per mode.

WebGL recorded different colour deltas against the new background in 13 views per setting. Only smoothed 360 changed the count of pixels with a colour difference. One view gained a pixel and five lost pixels. The largest drop was **7,647 → 7,638** from standing Cyan at X 5.00, Z −20.75 looking at Amber at X 3.10, Z −19.58. No rival disappeared. The [saved counts](comparison.json) give each change under `masks.plate.modes.smooth`.

[Equipped](before-equipped.json.gz) · [Item hidden](before-bare.json.gz) · [In front of the signs](before-plate.json.gz) · [Changed readings](after-plate.json.gz)

## Walking and bot returns

Both teams completed the east ramp, deck, gate, mended jar, drying rack and return. The eight runs cover **13,232 simulation ticks** at 60 Hz. There were no player wall contacts and the tightest margin around the van was 48.993 mm. The two publications agree on all 224 door returns, 12 kiln sightlines, four boundary checks and 60 patrol legs.

The [Imprint departure fix](../../imprint/routes/README.md) holds. Each team cleared the troublesome van legs in 81 and 79 ticks. The 42 signed goals and 42 alternate-row goals required no retries. Five ordinary Classic rooms from 1v1 to 8v8 and four directed team-ping runs retained their complete Imprint logs.

## Verify

Run `python -B game/qa/reedwax_routes.py verify` at the repository root with Python, Playwright and Pillow. The verifier rebuilds shared records using [Sunplume](../../sunplume/routes/README.md), Clasp and Imprint and checks the digests of both releases. It restores the second mask set from the full baseline and a file of changed readings.

To capture new evidence, use Chrome, Node and .NET 10 and run the [driver](../../../../qa/reedwax_routes.py) with `before`, `after`, then `seal`. The defaults use Loomshade on 5081 and Reedwax on 7256. Use `--publication` and `--url` to select different local copies. The recorder adds a read-only snapshot in a temporary copy of the Sunplume replay.

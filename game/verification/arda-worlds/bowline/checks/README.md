# Bowline · Spindle Quay and 24 worlds

The [paired results](regression.json) compare [Shutter](../../shutter/checks/regression.json) to the final Bowline publication. Only Spindle Quay changed revision, from `d1daf87778be` to `bb2f4f2829c9`. All 24 served layouts match. The server assemblies have different file digests. The separate method comparison matched 3,987 compiled bodies with digest `26c2ce7f6c7c64d39b710ef21d5f81a30ec1af58f548be7786ead90926355fb4`.

## Sail patches and camera

Of 3,097 web files the changes were `selvedge.js`, `client.js`, `yard.css`, `frontline-tour.js`, their compressed copies and the Twin sails atlas photo. The other 143 atlas photos matched. The checks cover 814 meshes and 966 placements. Only `frontline-salvage` changed, from 604 to 676 faces and 1,460 to 1,868 vertices. All 454 retained faces match, including the steel stays. Each of the six patches moved 25 painted faces out by 15 mm and gained 12 faces. The flat inset clears the outer steel by 6.3 mm at a depth of 546 mm. The folded sides taper back into the sack.

We compared all 3,104 files in the first preview with the recut. Only the tour script, its two compressed copies and the generated endpoints manifest differed. The server and art were identical. We repeated the browser checks on the recut. The only destination changes were `lowPanel=false` on Twin sails and the opening of Pass the scan. The other 15 story views matched. Only the automatic 2× Twin sails view changed among 144 station frames since preview. Both Twin sails frames changed since Shutter. All 720 actor masks, 720 depth controls and 48 occupied colour frames per renderer matched.

The fixed cameras compare 28 views at 480 × 270, including both sides of all three sacks, standing and low angles, 1× and 2×. The opposing Cyan Fitter stands 1.7 m along the approach, or 2.9 m at Water point. The checks wait for the panorama to decode. We repeated 12 views twice per build in fresh browsers. All 28 captures and their 28 coverage files matched the first preview byte for byte.

| Fixed standing view | Changed WebGL pixels, empty / occupied | Changed Canvas pixels, empty / occupied |
|---|---|---|
| Twin sails 1× | 3,863 / 2,406 | 2,878 / 1,641 |
| Twin sails 2× | 13,330 / 8,291 | 10,441 / 6,422 |
| Water point 2× | 4,572 / 2,671 | 3,220 / 1,738 |
| Sail patches 2× | 9,390 / 3,576 | 7,454 / 2,714 |

Every actor silhouette matched. Two WebGL colour samples changed only with the actor present. At Twin sails 2×, pixel (337, 173) had alpha 191. At the low south middle sack 1×, pixel (280, 55) had alpha 128. Both lie on partially covered edges adjacent to changed paint. The report retains the four colours and coverage at those points. Canvas had no such samples.

## Access and encounters

Both teams reached cover, crossed the ramp to the 1.25 m deck and returned to ground level. Minimum cover clearance across eight starts per team was 3.3 m for Cyan and 11.956 m for Amber. The fixed run matched 136 routes, 24 room entries, 224 door returns within 2 mm, 16 clear and 24 blocked sight lines, 70 bot legs, 360 crossing samples and 72 loft samples. The 128 visits and 16 pursuits had no wall contacts. Moving sight matched on all 92,160 checks with 15,936 clear.

The 32 timed paths supplied 32,007 samples at 60 Hz. Cyan and Amber led 64 deck entries each. Water point circuits from all 16 starts completed 128 bot legs with a maximum error of 0.326 m. Another 23,786 samples cover moving and held doorway and shoulder orders.

All 256 opening checks remained protected. The 669,696 shots sampled 128 directions, 109 offsets and four stance combinations in uniform, mixed and isolated fixtures. None dealt damage at the sampled stationary starts. Independent 90-second rooms each had three device users. Gun Game impacts were 12 and 18 before, 16 and 16 after. Classic recorded 11 and 11 before, 16 and 16 after. These free-running room counts vary with snapshot timing.

Keyboard and touch both completed Market ramp, Stitched sail and Quay landing and restored the loft at 1.6 m. Sail patches and Crane sling retained postcard and return controls at widths of 320 and 1,120 pixels.

## All 24 worlds

| Matched check | Result per build |
|---|---|
| Access | 384 starts, 150 cover positions, 96 deck rays and 31 active rooms |
| Fixed visits | 2,368 arrivals in 1,963,292 updates and zero wall contacts |
| Pursuits | 384 arrivals, six existing contacts and no empty plans |
| Opening races | 3,072 outcomes |
| Moving sight | 276,480 positions and 2,211,840 checks with 596,852 clear |
| Guided walks | 22 walks, 76 stops, 9,002 matching frames and 98 saved states |
| Travel | 286 paths, 196,788 matching frames and 24 story returns |
| Renderer | 480 fixed views, 139,152 floor checks and 48 lighting headings |

Ambience and footsteps started off in Chrome. Saved choices returned on reload. We checked footsteps alone, silent turns, mute, hiding the tab and closing the waiting room preview.

The 160 Spindle Quay loft visits and 38,720 Frostwheel schedules matched without contact. Salt Archive retained six timing traces and 256 shelf orders, including the existing cabinet contact on step 47.

## Repeat

Run from the repository root with .NET 10, Node 22+, Chrome, Playwright, Pillow and Python 3.10+. Keep the two publications inside the checkout for route fixtures. The [driver](../../../../qa/bowline_checks.py) uses isolated databases and ports 7256–7259, 7268, 7269, 7271, 7288, 7289 and 7296.

```powershell
python -B game/qa/bowline_checks.py .local-check/shutter-live .local-check/bowline-loft-live .local-check/bowline-repeat
dotnet run --file game/qa/daypost_checks_methods.cs -- .local-check/shutter-live .local-check/bowline-loft-live
```

If the optional sibling publication `.local-check/bowline-live` is present, the driver checks the final package against that first preview as well. The first command accepts `--stage before` followed by `--stage after`. For split runs the local suite needs the native bot checker. The `explore` suite captures 28 fixed Spindle Quay views and two rounds of 12 additional captures. The `local` suite includes the outpost controls and the paired route and shot checks. Use `--suite verify` to produce `verified/regression.json` under scratch. Keep the browser and renderer the same for pixel comparisons.

To include the optional preview frame comparison, run the next two commands before the full pair. Otherwise the preview file count in `stations` remains zero.

```powershell
python -B game/qa/bowline_checks.py .local-check/shutter-live .local-check/bowline-live .local-check/bowline-repeat/preview --suite browser --stage after
python -B game/qa/bowline_checks.py .local-check/shutter-live .local-check/bowline-live .local-check/bowline-repeat/preview --suite explore --stage after
```

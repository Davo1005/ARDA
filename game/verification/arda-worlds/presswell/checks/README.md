# Presswell · Ink Junction and 24 worlds

The [paired results](regression.json) compare [Giltbarb](../../giltbarb/checks/regression.json) with Presswell. Only Ink Junction changed map revision, from `cbb531c595b0` to `c3cab534b890`. All 24 arena layouts matched. The 3,097 web files differed only in `hand-press.js`, `client.js`, `yard.css`, their compressed copies and the current Last edition atlas photo. A separate comparison of both server assemblies matched 3,987 method bodies with digest `26c2ce7f6c7c64d39b710ef21d5f81a30ec1af58f548be7786ead90926355fb4`.

## Press van

Only `frontline-salvage` changed across 814 meshes. It retained 596 faces, lost 34 and gained 93 on each side, for a total of 782 faces and 2,470 vertices. The deepest additions stop 23 mm inside the existing cover. Placement stayed fixed.

Last edition accounts for both changed station frames out of 144. All 720 actor masks and their depth controls matched. We took 50 additional views at 480 × 270 with empty and occupied backgrounds on both renderers, including crouched views at the van, its reverse, the ink swatches, the lane and both poster faces. The Cyan Fitter advances 1.7 m from each camera except at Delivery lane and On air, where we used 0.9 m. Each pose also checks standing and crouching targets at three levels of detail.

| Changed pixels at 2×, empty / occupied | WebGL | Canvas |
|---|---|---|
| Last edition | 3,356 / 1,679 | 2,696 / 1,311 |
| Front wheel | 2,414 / 1,122 | 2,005 / 901 |
| Reverse wheel | 2,881 / 1,164 | 2,435 / 935 |
| Crouched facing the reverse ink swatches | 6,118 / 5,154 | 5,675 / 4,860 |
| Printer’s mark and both poster faces | 0 / 0 | 0 / 0 |

All actor silhouettes matched. WebGL changes touching the actor were confined to partially covered pixels. In the crouched reverse 1× view, pixel (218, 46) changed only in the actor frame and had coverage 128/255. On Canvas the crouched Press van 1× frame had two blended samples at (262, 149) and (262, 150), within three pixels of the mask edge. Both also changed against the empty van. The report retains those RGBA samples.

## Routes and shots

Both teams reached cover, crossed the 1.25 m deck and returned to ground. Minimum cover clearance across eight starts per team was 1.515 m for Cyan and 4.191 m for Amber. The physical circuits covered 28 visits, 16 crossings, 16 routes and 320 door returns, with at most 2 mm door return error. All 62 patrol turns used one plan. The 144 fixed visits and 16 pursuits had no wall contacts.

All 32 opening paths matched independent native replays over 17,468 positions. Amber reached the deck first 65 times and Cyan 63. Both builds agreed with the older Lampline opening table except for Amber seat 5, which now travels 19.500 m to either mark instead of 19.492 m in the same 331 ticks. The [driver](../../../../qa/presswell_checks.py) checks both historic differences and uses the current 1 cm turn offset at ticks 86–101 for those two paths. All other movement inputs use the ordinary grid distances.

All 256 protected sight and pulse checks held. Moving sight retained 17,768 clear samples of 92,160. The occupied aim sweep retained 2,064 damaging shots among 115,976 attempts. All reached their intended target. The moving duel and occupied repeat each recorded 236 hits and eight misses.

| Independent 90-second rooms | Giltbarb bot impacts | Presswell bot impacts |
|---|---|---|
| Classic | 7, 7 | 6, 6 |
| Gun Game | 7, 7 | 12, 5 |

Three bots used their devices in each room except the two Presswell Classic runs, which had two users. We crossed the two assemblies and two asset trees at eight fixed schedules in each mode. All 64 runs matched their counterparts, including full tick and impact histories. The 37/38 ms schedule produced two users on every build combination. We did not record the independent room clocks.

## Book walk and impressions

Keyboard and touch completed the workroom, book exchange and tram stop. On air and Delivery lane retained their postcards, returns and exits at widths 320 and 1,120. Six Imprint runs per build covered 136 visits and three exact-frame postcards. The two mobile postcards grew from 288 × 197 to 334 × 205. The wider frame extends beyond the 320 px viewport. The desktop postcard matched exactly. All story stages and camera poses matched. The portable press generated identical geometry across 17 states and animation instants, with zero press faces in active play.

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

Use Python 3.10+ with assertions, Chrome, Playwright, Pillow, Node 22+ and .NET 10. Run the [driver](../../../../qa/presswell_checks.py) from the checkout root with two local publications. The browser runs use isolated data on ports 7256–7259, 7268–7269, 7271 and 7288–7289.

```powershell
python -B game/qa/presswell_checks.py .local-check/giltbarb-inset-live .local-check/presswell-live .local-check/presswell-repeat
dotnet run --file game/qa/daypost_checks_methods.cs -- .local-check/giltbarb-inset-live .local-check/presswell-live
```

For split runs, supply `--stage before` and then `--stage after`. The local suite requires the native bot fixture. It includes both story inputs, the public walk, both panels and the arrival and shot tests. The `explore` suite renders both sides of the van and the comparison poses. The Imprint transcripts here came from the parallel public story run. The local suite can reproduce them independently. Use `--suite verify` to write the paired report to `verified/regression.json` inside scratch. Keep Chrome version and renderer consistent for pixel comparisons.

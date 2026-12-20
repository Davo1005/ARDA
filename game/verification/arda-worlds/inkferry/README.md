# Inkferry · through the ice

Open the [offline comparison and bot replay](index.html). At the [local game](http://127.0.0.1:5081/?world=stockholm), choose **Skip trailer → Explore world → Ferry walk**. At the chart table follow the original island arrow left through the wide opening. The new print roller on the exchange wall points right along the quay. Find the matching roller on the red building and look through the open door.

![Four impressions lead from the closed lock to the nursery ferry](views/after/webgl/door.webp)

## Follow the ink

- At [the opening](views/after/webgl/exit.webp) a ferry carrying seedlings rides on the arrow. The [print shop](views/after/webgl/bank.webp) repeats the roller and hooked island alongside the original door marker. Both passages and the market arch remain open.
- [The printer](views/after/webgl/master.webp) lays down the first line. The four sheets in the existing clips show the islands, a refused passage, the new route and its cargo mark. Follow the gold line below the gate to [the loaded ferry](views/after/webgl/cargo.webp). A [small panorama](views/after/webgl/high.webp) above the two relief plates shows the crossing. The full sequence fits at 1× from the doorway. At 2× the door view favours the proofs and crops the printer. At the closest crouched 2× bench angle the panorama is above the frame.
- At [the pavilion](index.html#passage) the 0.74 m gap between the post and the chest admits a level shot. The player is 0.90 m across. On direct orders both teams independently choose the 3.07 m opening. The replay plots the first bot from each side at native 20 or 60 Hz, with both outward and return choices. All 842 plotted samples come from [the archived runs](routes/printer.json.gz). The circle is the player's diameter. The red line marks the shot through the gap.

## Evidence

[Camera checks](views/comparison.json) repeated all 14 old WebGL views exactly before the edit. Both builds were captured from 46 cameras each in both renderers. All 42,691 old triangles retained their byte order. The five decorations add 340 convex faces and 934 triangles. The ticket office, porch, pavilion, chart table and reverse post controls match. The new exchange paint shows behind the old arrow. The changed bridge view starts at x 516, on the wall beyond the right jamb.

The photo comparison first picked up a small WebGL lighting change on the right of the bench. Baking both [old](views/before/relit/print.webp) and [new](views/after/relit/print.webp) with the original shadow geometry confines the edit to x 89–543 and y 21–91 at 640 × 360. Canvas reports the same bounds. Both relief plates below are intact. The distant exchange sign originally showed bands from overlapping paint at the signal relay. Spacing those layers 2.5 mm apart cleared the bands. Two [atlas](atlas.json) images now show the sign and all 142 others retain their previous hashes. Both old views remain available in the preceding commit. No camera moved.

[Routes](routes/README.md) cover 49.348 m each way, 544 prescribed bot legs without contacts, 64 independent detours, both stances, both teams, both nursery loading orders and the receiver loop. [All 24 worlds](checks/README.md) retained 384 spawns, 150 cover points, 2,368 fixed visits, 384 moving pursuits, 3,072 races, 22 walks and silent defaults with independent saved audio choices. All 2,400 local masks and 213,640 shot outcomes matched. The existing [Icewire rule](../icewire/README.md) still stops a shot at the canal footprint when a runner is visible on tick 320. A moving shot clears on 321. The surface marker, shots and cover rules remain intact.

[Local release](release.json) verified 1,218 packaged assets and 1,126 served files on each port. [Keyboard and emulated portrait touch](live.json) completed all three stops including reload and replay. Physical phone checks remain open.

## Cost

Each [paired measurement](timing.json) used 96 alternating six-frame blocks per camera per edition at 800 × 450 in Chrome. Runs used both page loading orders, three detail settings, 1× standing and 2× crouched. These are synchronous draws on one machine. They exclude the rest of a running match.

| View | Median ms, before → after | p95 ms, before → after | Median paired difference, ms |
|---|---:|---:|---:|
| Exit | 5.7 → 5.4 | 8.4 → 8.1 | −0.15 |
| Bank | 5.1 → 5.2 | 8.8 → 8.8 | −0.05 |
| Door | 5.5 → 5.4 | 8.4 → 8.3 | 0 |
| Plates | 7.0 → 6.9 | 9.4 → 9.3 | −0.05 |
| Chart table | 5.6 → 5.4 | 8.3 → 8.3 | 0 |
| All 2,880 draws per edition | 5.7 → 5.6 | 8.8 → 8.8 | −0.05 |

## Repeat

Use Python with Pillow, Playwright and Chrome. Serve the preceding release and this release on two separate test endpoints. Both normal player ports now run Inkferry. The viewer test runs offline and checks every picture, switch and route position at widths 320 and 1,220.

```powershell
$before = 'http://127.0.0.1:7101'
$after = 'http://127.0.0.1:7122'
$out = '.local-check/inkferry-review'
python -B game/qa/inkferry_views.py $before $after "$out/views"
python -B game/qa/inkferry_cost.py $before $after "$out/timing.json"
python -B game/qa/inkferry_viewer.py --screens "$out/gallery"
python -B game/qa/refresh_sector_atlas.py $after game/verification/arda-worlds/kilnmark/atlas.json "$out/plates" stockholm
```

The [next survey](coil/README.md) follows the market kitchen to the umbrella repair yard.

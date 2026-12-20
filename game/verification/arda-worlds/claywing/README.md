# Claywing · Rosevault

[Open the Armenian guide](index.html) in a local browser. Choose one of eight close views and drag the divider. The map plays the recorded walk from the station to the jar yard. Below the map, switch between 21 original viewpoints with the normal photographic background or the terrain displayed when that photo is unavailable. The guide works offline.

[In the game](http://127.0.0.1:5081/?world=yerevan) use **Skip trailer → Explore world → Station walk**. Turn right outside the clockmaker's side door. Follow the bird left to the pottery sign. After the third stop, take the north arch beside the shelf, turn left by the parapet and follow two amber feathers into the yard. On the finished jar the potter shields a clockwork bird from inspection with a raised hand. Its winding key is painted around the other side. The unfinished vessel is still bare. Return through the side gate.

## Before and after

* [Goldfold](../goldfold/README.md) left the outer buildings suspended above a pink strip. The new terrace joins the old flags to the roofline beyond the gate. The three decorative meshes add 2,822 triangles for the terrace, 227 for the sign and 1,119 for the curved enamel. The routine checks the original triangle streams after removing the three named additions.
* [Prepared scene](views/comparison.json) retains all 127,132 original triangles. The [fallback](views/fallback/comparison.json) retains 127,280. Both reproduce the same camera placements. Nine of the original 21 normal views remain pixel-identical in both renderers, including the clock face, the view through the side door, the jug sign and the shelf. The near view from under the arch changes by 142,629 WebGL pixels. All 21 original WebGL baseline hashes match [the earlier survey](../goldfold/rose/cameras.json).
* The first test landscape stretched the 512-pixel shadow texture across a wider area, changing lighting back at the station. The outer ground now ends at z 92, within the original projection. The [sunlight check](platform/survey.json) compares both light vectors and bounds. Every one of the 144 [atlas photographs](atlas.json) and 144 station backgrounds remains byte-identical.
* [Both teams](routes/README.md) followed the 114.623 m route including a 30.90 m return loop. The 800 bot legs had no wall contacts. The 48 control runs reproduced the original 25 mm margin at the first platform cabinet. Six clockwork tours preserved 192 visits and six postcards.
* [The 24-world tests](checks/README.md) retained 384 starts, 150 cover positions, 2,368 visits, 384 pursuits, 3,072 opening races, all 22 walks and 24 story returns. Sound starts silent for ambience and footsteps. Saved preferences and mute passed. The 387,168 stationary and 1,952 moving shot results matched. No visible opponent disappeared. Of the 4,224 local comparisons, 115 masks changed. Lost samples touched the bottom three rows of the silhouette. One higher alpha change had no effect on the visible count.
* Ten existing directions have successful offset shots without a visible WebGL target in the 120 sampled cases. Their cause remains open. Inspect the [exposure controls](checks/README.md) before considering a change to collision or combat.
* [Player release](release.json) checked 1,223 package files and 1,131 HTTP assets per port. [Keyboard and emulated portrait touch](live.json) finished, reopened and replayed Station walk. Compare the [baseline walk](original-walk.json). Live inputs stopped within the original radii. The keyboard detour measured 2.51 m before and 2.47 m after to the shop waypoint. Its display correctly rounded to 3 m and 2 m. No physical phone was used.

## Measured draw time

[Timings](timing.json) use 96 six-frame blocks per view and edition at 800 × 450 in local Chrome. Both load orders, alternating leaders, three detail settings, standing at 1× and crouched at 2× are included. The paired figure is the median of the differences within matched blocks. These measurements cover synchronous draws only.

| View | Median ms, before → after | p95 ms, before → after | Median paired difference, ms |
|---|---:|---:|---:|
| Window sign | 10.1 → 10.1 | 14.5 → 14.9 | 0.025 |
| North gate | 6.1 → 7.5 | 11.8 → 12.6 | 0.8 |
| West turn | 8.9 → 9.5 | 13.6 → 14.1 | 0.6 |
| Fired jar | 7.75 → 8.3 | 11.9 → 12.9 | 0.8 |
| Clock control | 9.4 → 9.35 | 14 → 13.9 | 0.05 |
| All 2,880 draws per edition | 8.6 → 8.8 | 13.6 → 13.9 | 0.45 |

## Repeat

Use Python 3.11+, Pillow, Playwright and Chrome. Navigation and room controls also use Node and .NET 10 SDK. Serve [Goldfold](https://github.com/Davo1005/ARDA/commit/a494c1c855841bd834265f1377d7ca8965886982) and Claywing separately. Example ports below are for temporary servers. Player ports 5080 and 5081 now serve Claywing. The viewer check is offline and exercises both display widths, all 242 photo hashes, the walk samples and both backgrounds.

```powershell
$before = 'http://127.0.0.1:7101'
$after = 'http://127.0.0.1:7143'
$out = '.local-check/claywing-review'
python -B game/qa/claywing_views.py $before $after "$out/views"
python -B game/qa/claywing_platform.py $before $after "$out/platform"
python -B game/qa/claywing_cost.py $before $after "$out/timing.json"
python -B game/qa/claywing_viewer.py --screens "$out/gallery"
python -B game/qa/refresh_sector_atlas.py $after game/verification/arda-worlds/goldfold/atlas.json "$out/plates" yerevan
```

[Next survey](platform/README.md) covers the cabinet on the first straight of Station walk.

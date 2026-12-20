# Goldfold · Coil Market

[Open the Armenian gallery and route guide](index.html) locally. Select a view, switch between WebGL and Canvas, compare both stances and magnifications, or drag the divider. The map below plays the standing Explore trace along the market walk and through both umbrella gates. Its eight selections jump to measured positions. Only the original three stops save progress.

[Play locally](http://127.0.0.1:5081/?world=tokyo) with **Skip trailer → Explore world → Market walk**. Look over the bowls at the third stop. Follow the sealed letter left to the lanterns, then right down the rail. The patch on the umbrella identifies the courier who carries a letter past the machine. Look back from the other gate to see the bamboo frame and the finished canopy opposite the mural.

## Comparison with [Inkferry](../inkferry/README.md)

* [The same 14 original cameras](../inkferry/coil/README.md) reproduce the prior WebGL hashes. [All 208 captures](views/comparison.json) cover 52 cameras, two renderers and two releases. The view from the walk start, fish counter, both exhibits and the open kitchen threshold remains identical. At the old lantern camera, changed pixels stay in columns 463–625 across the two stances and renderers.
* The kitchen sign, exit sign and repair wall add 159, 130 and 679 triangles. All 120,677 previous triangles have the same combined digest. The additions use existing pigments. The yard module also changes CRLF line endings to LF. [The atlas](atlas.json) records the updated revision. All 144 photographs retain their hashes.
* [Both teams](routes/README.md) completed the 55.177 m route. The 16 bots finished 512 legs on one plan each. The offline guide uses the [camera trace](routes/camera.json.gz) and layout footprints. All 559 forward samples plus the start were checked at widths 320 and 1,220.
* [Glaze Circuit](turn/README.md) keeps its steering. The scripted crouched walk can stall on a corner. All 16 production steering tests passed on their first plan, including those starting after crouched movement. An imposed crouch after steering reproduced additional contacts.
* [24-world regression](checks/README.md) retained 384 starts, 150 cover objects, 2,368 visits, 384 pursuits, 3,072 races, 22 walks, story progress and sound settings. All 3,776 Coil masks and 345,312 shot results matched. A visible standing opponent across the counter still cannot be hit at the tested angles. Oblique spawn shots can still do damage. Both behaviours predate these signs.
* [The local release](release.json) matched 1,220 packaged assets and 1,128 served files per port. [Keyboard and emulated portrait touch](live.json) completed, reloaded and replayed the original three stops. A physical phone was not tested.

## Rendering time

[Repeated measurements](timing.json) use 96 six-frame blocks per camera per edition in Chrome at 800 × 450. The test alternates the leading build, reverses page creation order, and includes three detail levels, standing at 1× and crouched at 2×. These are local synchronous draws. They exclude multiplayer simulation and input latency.

| Camera | Median ms, before → after | p95 ms, before → after | Median paired difference, ms |
|---|---:|---:|---:|
| Bowls | 10 → 10.8 | 15.7 → 16 | 0.125 |
| Lanterns | 8.8 → 8.8 | 15.2 → 15 | -0.05 |
| Mural | 10.65 → 11.8 | 17.3 → 17.9 | 0.8 |
| East gate | 12.75 → 13.15 | 18.3 → 18.5 | 0.175 |
| Frame control | 9.6 → 10.75 | 17.3 → 17.3 | 0.1 |
| All 2,880 draws per edition | 10.2 → 10.9 | 17.3 → 17.6 | 0.2 |

[First run](timing-under-load.json) overlapped other checks. Median time was 6.9 → 7.1 ms and p95 was 16.9 → 17.3 ms. The table reports the repeat after the mask tests finished.

## Reproduce

From the repository root use Python 3.11+, Pillow, Playwright with Chrome, Node and .NET 10 SDK. For comparisons, separately serve [the baseline commit](https://github.com/Davo1005/ARDA/commit/d694f31a40c397cc9d74e46f367434eb30b97607) and this release, for example on the two ports below. Normal player ports 5080 and 5081 now serve Goldfold. The viewer test runs offline.

```powershell
$before = 'http://127.0.0.1:7101'
$after = 'http://127.0.0.1:7132'
$out = '.local-check/goldfold-review'
python -B game/qa/goldfold_views.py $before $after "$out/views"
python -B game/qa/goldfold_cost.py $before $after "$out/timing.json"
python -B game/qa/goldfold_viewer.py --screens "$out/gallery"
python -B game/qa/refresh_sector_atlas.py $after game/verification/arda-worlds/inkferry/atlas.json "$out/plates" tokyo
python -B game/qa/goldfold_scout.py $after "$out/rose"
```

The [next survey](rose/README.md) follows the station walk into the jar yard. Inspect the ground beyond the north gate first.

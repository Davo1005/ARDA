# Nutfall · Rosevault

[Open the comparison](index.html) locally. The eight stops support both stances, both zoom levels and both renderers. The lower panel compares the old build, a trial of the west frame alone and the finished scene. The magnifier crops the same 160 × 40 region from both original 640 × 360 photographs. It follows the top of the recovered silhouette, or the centre of the image in the two fully concealed controls. The count is the full-frame change when the actor appears.

[In the game](http://127.0.0.1:5081/?world=yerevan) choose **Skip trailer → Explore world → Station walk**. Approach the shop from the station. Stand just outside the west frame and look in. A clock powers the bird on the back wall. The folded shield breaks the blue eye's view. The winding key and wheel mark the way back to the pottery lane.

## What changed

The west walnut uprights sit within 1 mm of the stone opening. The south door has thinner uprights and recessed apricot stone. The shelf and north gate jambs are 422 and 452 mm deep. Their capitals and footings keep the old relief. These changes affect the rendered edges. The room, weapon rules, route graph, map collision data and audio defaults retain their previous behaviour.

| Check | Shutterfin | West frame trial | Nutfall |
|---|---:|---:|---:|
| Body visible in both renderers at 120 accepted angles | 0 | 36 | 96 |
| Shots meeting visible trim before target entry | 80 | 48 | 0 |
| Body visible in both renderers at 60 shifted poses | 29 | 30 | 31 |
| Hidden contacts among 32 shifted hits | 3 | 2 | 1 |

[The edge study](edges/README.md) separates body and equipment. The 96 recovered views include small, low-contrast fragments. At the two residual static corners and one shifted angle, the damage radius clears stone while the posed actor stays behind it. Cutting back the timber further would leave this mismatch in place. [Movement and cover](routes/README.md) matched through all four openings, 800 bot goals, six bird trips and four unguided returns.

[The all-world report](checks/README.md) covers both teams on 24 maps, 22 guided walks, 384 starts, 150 cover checks, 2,368 bot visits and silent defaults with saved sound choices. [The local walk](live.json) includes keyboard on 5080 and emulated portrait touch on 5081 with replay and reload. A physical phone remains untested. [The release record](release.json) identifies the three changed client modules and the single new map revision. [The atlas](atlas.json) keeps its historical source and all 144 photo hashes.

[Coil Market](checks/README.md) keeps its existing layout. All 108 accepted kitchen side shots have visible targets. In 46 cases the shot crosses older decoration before the target radius. The [five cover experiments](routes/README.md) also reproduce ten vulnerable opening directions. Wider plates stop all sampled advancing shots but change 44 of 48 bot arrival times. These plates exist only in the test harness.

## Coil Market · browser trial

[Replaying the same 508 server rays](slot.json) isolates the old decorative edges. The browser substitutes only the two test modules, leaving the published game untouched. The room inputs include 108 accepted gap headings and 400 direct shots. Count the first opaque triangle strictly before target entry.

| Test | Rays crossing trim |
|---|---:|
| Shipped | 46 |
| Recess sign alone | 27 |
| Narrow east wall slats alone | 33 |
| Reduce right counter overhang alone | 43 |
| All three | 1 |
| All three with shallower paint | 0 |

Some rays meet more than one surface. With the three structural edges recessed, the remaining ray clips the painted canopy at `gap/4/amber/CS/0/107`. Reducing layer separation on the gate sign from 0.36 to 0.09 mm clears this sample. Inspect flicker and visibility under movement on both renderers before shipping any of these changes. This geometric replay does not measure actor masks or certify the trial as playable.

## Rendering

[Normal views](views/comparison.json) cover 60 poses per renderer and publication. The [fallback](views/fallback/comparison.json) blocks the skyline panorama and repeats eight views on WebGL. The jug control is pixel-identical in both normal renderers. Each sky keeps its own sunlight transform. Excluding the room, yard and plan leaves 124,207 identical prepared triangles in normal light and 124,355 with the fallback ridge.

[Timings](timing.json) use Chrome on this computer, alternating six-draw blocks in both load orders. Each camera has 96 paired blocks. Values are milliseconds. Positive deltas indicate a longer draw.

| View | Median | p95 | Paired median change |
|---|---:|---:|---:|
| West door | 9.45 → 10.2 | 14.9 → 15.8 | 0.375 |
| Close to the plan | 8.7 → 9.4 | 13 → 14.6 | 0.525 |
| South door | 9.3 → 8.6 | 14.9 → 14.8 | -0.2 |
| North gate | 7.6 → 7.95 | 12.6 → 13 | 0.2 |
| Jug control | 8.7 → 8.8 | 13.9 → 14.1 | 0.1 |
| All 2,880 draws per edition | 8.8 → 9 | 14.2 → 14.6 | 0.2 |

Close to the drawing, the paired change was +0.925 ms with Shutterfin loaded first and +0.275 ms in reverse. Outside the west door it was +0.375 and +0.350 ms. The unchanged jug view also shifted slightly. Measure the plan separately on target hardware before attributing the difference to the new mesh.

## Repeat

Use Python 3.11+, Pillow, Playwright, Chrome, Node and the .NET 10 SDK. Serve [Shutterfin](https://github.com/Davo1005/ARDA/commit/24f5a76ddf36fd623dad25f1cc6440f61db7b65d) and Nutfall on separate ports. Run the commands from the Nutfall root. The viewer verifies the committed gallery, including all 328 archived images, slider, 128 view selections and 72 photo pairs per viewport. The three linked reports above include the room, actor, route and world checks.

```powershell
$before = 'http://127.0.0.1:7101'
$after = 'http://127.0.0.1:7173'
$out = '.local-check/nutfall-review'
python -B game/qa/nutfall_slot.py $after "$out/slot.json"
python -B game/qa/nutfall_views.py $before $after "$out/views"
python -B game/qa/nutfall_cost.py $before $after "$out/timing.json"
python -B game/qa/nutfall_viewer.py --screens "$out/gallery"
python -B game/qa/nutfall_routes.py verify game/verification/arda-worlds/nutfall/routes
python -B game/qa/refresh_sector_atlas.py $after game/verification/arda-worlds/shutterfin/atlas.json "$out/plates" yerevan
```

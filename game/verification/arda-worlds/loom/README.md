# ARDA · Loom

[Open the crossing atlas](index.html) · [Keyboard](heron-1120.png) · [Touch](meter-320.png) · [Reproduce checks](../../../../context/TECHNICAL.md#loom-checks)

In **Explore world**, choose **Visit front line → Visit crossing**. **Other side** faces back across the same deck. Use **First side** to switch back. You can move, visit the district, return to your chosen approach, save a postcard or continue the original tour. The shortcut is confined to exploration.

## Dyer’s Cut

The dyers mark the household water supply with a tiled heron and an improvised repair on the copper pipe. Across the lane, a machine valve feeds the settling tanks on the old pottery. [Heron](heron-dyer’s-cut.jpg) · [Water house](east-bank-dyer’s-cut.jpg) · [Meter](meter-dyer’s-cut.jpg) · [Pottery](pottery-dyer’s-cut.jpg). These four native comparisons show [Folio](../folio/README.md) at `e802472` alongside Loom. Both cameras use the same world position. [Fixture checks](landmarks.json) constrain the wall relief to under ten centimetres and the tanks to the roof footprint.

The deck moved 0.25 m along X and 0.125 m along Z, a total of 0.280 m. Both slopes, the deck dimensions and all cover footprints stayed fixed. All 64 opposing start pairs remain screened.

| Controlled runs at 60 Hz | Folio | Loom |
|---|---:|---:|
| Median centre trip, Cyan | 40.224 m · 15.492 s | 40.222 m · 15.592 s |
| Median centre trip, Amber | 49.829 m · 15.425 s | 49.325 m · 15.600 s |
| Absolute median time gap | 0.067 s | 0.008 s |
| First on the flat deck, Cyan / Amber | 65 / 63 | 63 / 65 |

Amber travels 0.504 m less. The median centre trips take 0.100 s longer for Cyan and 0.175 s longer for Amber. The remaining 9.103 m distance gap matters when interpreting the close times. [Layout trials](dye.json) screened 112 layouts including the original. [Paired runs](races.json) replayed all 16 starts with 128 side-swapped races per sector across four maps on each build. First entry and exact centre trips have separate finish conditions. [30 directed routes](paths.json) kept all 20,043 movement frames. The hanging strips remained the first surfaces on [18 sight rays](cloth.json).

## All 24 crossings

* The [atlas](index.html) shows 72 before/after pairs, with both approaches and one wider view per map. The slider reveals the original game before Frontlines (`568ef29`) and the current release at the same coordinates. Both sets of images are stored locally. Each pair links to an uncropped comparison.
* [Both approaches](crossings.json) passed 144 traversals in walk, sprint and crouch at 60 Hz. We checked every step against collision bounds, the support plane and rendered floor. Seven return approaches start closer to the ramp to keep the entire walk clear. [Keyboard](tour-1120.json) and [touch](tour-320.json) each tested 72 stops, 72 district returns and a side change on every map. [Wider poses](districts.json) use independent camera targets.
* [Server routes](routes.json) include all 384 starts, 128 solid structures and a ground return for each side. [128 trips](access.json) and [176 more](pier.json) checked individual entrances. The route checker now handles a legal position at Z = 2.375 m whose nearest half-metre grid point would be inside the wall clearance. It checks the corners of the enclosing cell and still requires the exact destination. Replaying Folio gave the identical historical route report.
* [Opening checks](balance.json) retain 13 direct sightlines across 1,536 opposing pairs. [Switchyard trials](rail.json) found that shifting the first two opposing starts closed three lines but changed four of 34 rail traces. Moving a second pair also blocked a centre return. The release preserves the original starts.
* The [navigation tests](races.json) cover 2,368 trips, 31 rooms, 96 deck sight checks and 22 fixtures. The short Dyer’s Cut sample ended at 14.03 s before a bot used a device. [Four 90-second rooms](encounters.json) logged four bot-to-bot impacts each. Both Dyer’s Cut samples reached that first hit after 19 s. In each Cinder Library sample two of the three bots used a device. In a [separate run with movement logging](activity.json), all three bots in each room used a device. In Dyer’s Cut, sampled advances totalled 36.39–43.79 m per bot in the first 14 s. The earliest device use came at 16.592 s in both repeats. The bots moved before making contact. These observations cannot establish win rates in human play.
* [Audio](audio.json) retains a quiet start for ambience and footsteps, independent opt-in and saved settings. [Lighting](lighting.json) and the [software path](fallback.json) passed across 24 maps.

## Rendering

[Same-camera totals](views.json) over 20 views show three extra submissions and 33,234 additional vertices in Dyer’s Cut. The other 22 sectors outside Dyer’s Cut and Breakwater kept their totals. [480 static frames](static.json) matched across the two submission paths.

In [Breakwater](tug.json), trimming 426 concealed triangles saved 12,612 submitted vertices across those views, recovering 9.79% of Folio’s increase. Calls held at 151. Ranges rose from 337 to 354, and six measurements gained up to 108 vertices. The 52 static comparisons, baked shadows, four composed frames and nine actor masks matched. These counts alone do not establish a frame-time improvement.

A [16-seat replay](performance.json) in Dyer’s Cut compared Loom with multi-draw off and on, alternating 12-frame blocks across two runs per tier. The 143 frames cover 12.61 s and 66.62 m. At the 95th percentile the static pass went from 41 to 32 draw calls. Its measured GPU time went from 2.05 to 1.78 ms on High, 2.01 to 1.88 ms on Balanced, and 1.24 to 1.00 ms on Low. Sampled scene pixels, actor IDs and depth masks matched. Both runs used the new layout. These are local measurements of one rendering pass.

# Skythread · Rosevault

[Compare the old and new skies](index.html) from the station clock. Crouch and turn towards the ends of the rails. The porters' mail kite clears the canopy, with the machine eye above the bridge to its right. A thread leads back to the only lit cabin. The valley is scenery. The clockmaker and pottery route remains playable in both directions.

## What changed

The projection used to split an eight-pixel strip at a fractional screen coordinate. Underpaint showed through where the two edges met. Now the artist paints both ends of one ring when the image loads. The renderer copies a 32-pixel margin from each finished edge so it can sample across the join in one pass. A one-pixel overlap also closes the portrait fill at the top. The ring period and source centre stay fixed.

* [Two graphics adapters](edges/README.md) on a single Windows machine showed 327 and 3,680 exposed pixel locations respectively over twenty original room views per rendering path. Skythread had zero across 1,404 sky views and 240 complete room views, with eight unchanged failed-decode pairs. A second 1,404 bare draws suppressed the illustration to isolate the sampling fix.
* [Nine camera poses](views/comparison.json) provide 18 pairs of lossless photographs. Both WebGL and Canvas retain the original 55 meshes. The offline gallery was exercised at widths of 320 and 1,220 pixels. Only the front of Rosevault changed in the [144-photo atlas](atlas.json).
* [Station and cabinet routes](routes/README.md) retain 28,995 player steps through the station route, 800 station and 128 cabinet bot arrivals, and the initial 56 open and 56 covered lines. [The paired checks](checks/README.md) cover all 24 worlds, 22 guided walks, 98 progress records, 6,144 local actor masks, 720 station masks and the saved sound choices. Ambience and footsteps start silent. Some matching server traces were reused after comparing their inputs, as recorded in the checks.
* [Completed-frame costs](timing.json) were 5.5 → 5.6 ms at the median and 12.8 → 12.4 ms at p95. Median difference across 288 alternating pairs of six-frame blocks was −0.1 ms. The test samples four platform bearings, both zooms, three detail levels and both load orders with a WebGL readback at 800 × 450. This measures warm rendering on this machine. It cannot establish frame rates for other devices.
* [Clean startup](portable.json) used the indexed runtime and launcher with fresh local data. The [live keyboard and emulated touch walks](live.json) finished and resumed on the [release](release.json) at both ports. A separate computer and physical handset remain untested.

## Open work

The earlier 24 hidden targets among 120 oblique hit samples still occur at two pottery angles. Compare camera height, posed actor and sloping shot before editing cover. [Coil Market's fish gate trial](routes/return.html) is a separate in-memory experiment. Its 1.5 mm adjustment clears all 30 flagged angles in the probe. The release keeps the original fish gate.

## Reproduction

Run Reedtip (`de0b8f22`) and Skythread on independent loopback ports with separate scratch data. The scripts use Chrome, Python 3, Playwright and Pillow. The linked route, edge and regression reports give the .NET, Node and browser runs. Substitute your local ports if necessary. These commands write fresh output under the ignored scratch directory.

```powershell
$old = "http://127.0.0.1:5081"
$new = "http://127.0.0.1:7201"
$out = ".local-check/skythread-repeat"
python -B game/qa/skythread_views.py $old $new "$out/views"
python -B game/qa/skythread_cost.py $old $new "$out/timing.json"
python -B game/qa/skythread_viewer.py --output "$out/gallery"
python -B game/qa/skythread_routes.py verify game/verification/arda-worlds/skythread/routes
python -B game/qa/refresh_sector_atlas.py $new game/verification/arda-worlds/reedtip/atlas.json "$out/atlas" yerevan
```

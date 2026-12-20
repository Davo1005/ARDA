# Gillmark · the fish sellers’ key

[Open the offline comparison](index.html). Look towards the umbrella repair yard from the fish hall. The carp hides the key to the old checkpoint. The cut lead beside the machine eye signals that the crossing is open. Walk back out of the yard and the sellers’ sign reads in the same order. The other gate keeps its plain white umbrella.

## What changed

The outside face of one timber post stuck out 1.5 mm past its wall. At a grazing angle it could hide the path of a shot already accepted by the room. The face now ends at x 45.360 m. Its inside edge remains at 45.5415 m. No collision block, target radius, muzzle height or damage rule changed.

* [The two published games](routes/README.md) agree on 90,688 simulated shots. All 11,564 successful lines now clear the scenery before reaching the target. All 78,320 blocked shots still meet an opaque surface. The other 804 lines never enter the target radius. The gate retains 2.04 m of clear width and both directions of travel, with 1,312 bot legs per build.
* [The field checks](checks/README.md) include all 24 worlds, 22 walks, 98 saved progress states, 150 cover positions and saved audio choices. Ambience and footsteps start off. In a separate 860-pose sample, all 576 accepted shots retain a visible body, including all 38 kitchen controls. A visible shoulder can still be behind cover for a shot aimed at the centre.
* [Nine views](views/comparison.json) pair lossless frames in WebGL and Canvas. The first frame and two close-ups use an elevated inspection camera. The others use ordinary standing or crouched height. Both sides retain the old umbrella emblem. The print adds 440 triangles and eight dyes. All [144 atlas photos](atlas.json) match Skythread.
* [Timings](timing.json) cover four views, two magnifications, three detail levels and both load orders. They include a posed courier in the return view. At 800 × 450 with synchronous WebGL readback, each build rendered 1,728 measured frames. Median completion was 14.1 → 14.2 ms and p95 was 17.7 → 18 ms. The median across 288 paired block differences was +0.100 ms. On the return view the median paired difference was +0.225 ms. It changed sign with the load order (−0.225 and +0.425 ms). This sample does not establish how much time the cloth itself costs.
* [Clean startup](portable.json) used a fresh runtime tree from the Git index with empty player data on this Windows PC. [The live walks](live.json) ran with a keyboard and emulated touch on the [two local ports](release.json). Physical phone testing and a second computer remain outstanding.

## Reading the corner diagram

The diagram looks straight down on a four-millimetre strip along the timber. A dashed outline marks the old edge. Choose any of the [30 return shots](routes/comparison.json) to show the path in turquoise. The first readout measures the actual path through the old wood in 3D. The red line is its horizontal projection, which is slightly shorter on the 15 mixed-stance shots. The second readout measures from the white dot to the new corner along the edge. It ranges from 0.097 to 1.483 mm. This inspection tool does not change the game camera.

The offline gallery was tested at widths of 320 and 1,220 pixels. Its verifier checks the ray coordinates and both readouts against the saved measurements, plus the 36 image digests, zooms, keyboard and full-size links.

## Repeat the comparison

Use separate published Skythread (`8647242f`) and Gillmark builds on isolated loopback ports. Substitute your actual test addresses. The [route](routes/README.md) and [regression](checks/README.md) instructions cover .NET 10, Node, Python 3, Chrome, Playwright and Pillow. The viewer and route verifiers work with the committed evidence.

```powershell
$old = "http://127.0.0.1:5081"
$new = "http://127.0.0.1:7211"
$out = ".local-check/gillmark-repeat"
python -B game/qa/gillmark_views.py $old $new "$out/views"
python -B game/qa/gillmark_cost.py $old $new "$out/timing.json"
python -B game/qa/gillmark_viewer.py --output "$out/gallery"
python -B game/qa/gillmark_routes.py verify game/verification/arda-worlds/gillmark/routes
python -B game/qa/refresh_sector_atlas.py $new game/verification/arda-worlds/skythread/atlas.json "$out/atlas" tokyo
```

## Next experiment

[The Cerulean Lift trial](lamp/README.md) compares three small enamel ties. The south tie marks eight more blocked lines with the original A3 silhouette. The paired design gives no further coverage and reduces that silhouette. The published lamp stays unchanged until the next separate build.

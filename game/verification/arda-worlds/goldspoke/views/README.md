# Goldspoke · Frostwheel workshop and delivery yard

Compare the [old turn](before/turn-s-1x.webp) and [new turn](after/turn-s-1x.webp) at ordinary standing height. The mounted bicycle runs across the mural. Look left for the [worker reclaiming spokes](after/salvage-s-2x.webp) and right for the [medical courier](after/courier-s-2x.webp). From the [workshop exit](after/exit-s-1x.webp) the doorway frames the wheel in the yard.

## Coverage

The 14 cameras include the [five original workshop angles](../../punchmark/workshop/workshop.json), two mural details and seven views along the delivery route. The script checks each origin against the map boundary, blocks expanded by 0.45 m and floor support. It renders the actual Explore camera at 4,500 ms without actors. Each edition contains 56 WebGL and 22 Canvas fallback images, all lossless 640 × 360 WebPs.

* WebGL covers each camera standing (`s`) and crouched (`c`) at both zooms in `before/` and `after/`.
* Canvas repeats standing 1× and crouched 2× in each edition’s `canvas/` folder, excluding `freight`, `rail` and `studio`.
* All five original standing 1× WebGL captures from Punchmark match the earlier archive byte for byte. After excluding only `goldspoke-repair` and `courier-yard`, all 43,987 prepared static triangles have the same binary digest in both builds.

## Results

The images differ in 47 of 56 WebGL pairs and 19 of 22 Canvas pairs. A strong change is a pixel with an absolute difference of at least 32 on any RGB channel. Counts below are for standing 1×. They describe image changes only. Actor occlusion and collision need separate checks.

| Camera | WebGL strong pixels | Canvas strong pixels |
|---|---:|---:|
| Entry | 55,158 | 55,854 |
| Turn | 119,529 | 121,378 |
| Bench | 11,271 | 11,208 |
| Rear | 57,057 | 58,480 |
| Exit | 22,826 | 23,494 |
| Gate | 86,671 | 87,220 |
| Turn left | 111,600 | 113,408 |
| Delivery | 3,834 | 4,014 |
| Home | 503 | 487 |

At the [bench](after/bench-s-1x.webp), crouched 2× framing excludes the upper ribbon. The ground cues at [delivery](after/delivery-s-1x.webp) and [home](after/home-s-1x.webp) fall outside the 2× crop in either stance. All four studio views are unchanged.

[The manifest](visibility.json) records map revisions, geometry digests, camera poses, file hashes and per-pair results. Bounds use a top-left origin with right and bottom excluded. A null bounds value means identical RGB.

## Replay

Use the published Punchmark and Goldspoke servers in that order, with Chrome, Python, Playwright and Pillow available. From the repository root run the command below with a fresh output directory.

```sh
python game/qa/goldspoke_views.py http://127.0.0.1:5081 http://127.0.0.1:7032 .local-check/goldspoke-replay
```

Exact pixels can vary by browser and GPU. The runner checks the earlier reference images on the capture machine.

# Shutterfin · Coil Market

[Open the Armenian comparison](index.html) in a local browser. Slide between the two games at eight viewpoints. Below the gallery, try both sides of the counter, change stances and compare the 24 pairs of first-person views. The gallery works offline.

[Play Coil Market](http://127.0.0.1:5081/?world=tokyo) using **Skip trailer → Explore world → Market walk**. Follow the indigo curtains to the bowls. A red and white carp carries a sealed letter away from the machine eye. The painted umbrella and brass arrows point left to the white lantern. Take the side lane to reach the repair yard.

![The letter between the bowls](views/after/webgl/soba.webp)

## What changed

The counter has always stopped shots above the cutting board. A lacquered screen behind the bowls now shows the protected area. Its brass top is 1.715 m high. A full-width prototype obscured an opponent through a live opening at the east end. Shortening the screen by 310 mm keeps that angle readable. The narrowest successful sample shows 14 WebGL pixels and 18 software depth samples. The original counter, furnishings and collision shapes stay in place.

* [Picture comparison](views/comparison.json) has 68 cameras on each renderer per release. The original 121,645 triangles keep the same buffer hash. One decorative mesh adds 690 faces and 1,654 triangles. The old letter at the side exit and all [144 atlas plates](atlas.json) retain their framing. The new screen enters the rightmost 73 columns of the exit view.
* [Paired room checks](checks/README.md) matched all 460,416 stationary shot outcomes. In the original counter fixtures, 59 of 72 views previously showed a rival behind a blocked line. Five still have small visible fragments. The central views show no body or gun in either renderer. All 108 sampled successful side angles still show a rival.
* [Path checks](routes/README.md) retained 512 original and 320 additional bot goals. The customer side is reachable from both teams. The space behind the counter is an isolated test fixture. A bot can report arrival at the nearest valid point on the customer side without reaching that fixture. The two views below use the same staged players.

| Customer side, before | Customer side, after |
|---|---|
| ![Before](edges/photos/before/counter-north-ss-webgl.webp) | ![After](edges/photos/after/counter-north-ss-webgl.webp) |

## Open questions

The [opening replay](routes/comparison.json) uses 764 fresh classic rooms per release. A centred shot missed in ten previously identified directions. With off-centre aim, first-frame damage was possible in every pair in both versions. The tests found no timed immunity on respawn. Movement, weapons and damage rules are unchanged. These are controlled server tests. They do not estimate human match frequency.

In [Rosevault's isolated browser trial](edges/README.md), recessing two walnut boards restored body visibility in 36 of 120 offset tests on both renderers. The remaining 84 need further investigation. The trial is recorded in the comparison files. Rosevault retains its Brassline map revision.

## Rendering

[Local Chrome timing](timing.json) measures synchronous 800 × 450 draws in alternating groups of six. Each camera has 96 paired blocks, both page creation orders, three quality settings, standing 1× and crouched 2×. These figures exclude network and input delay.

| Camera | Median ms, before → after | p95 ms, before → after | Median paired change, ms |
|---|---:|---:|---:|
| Bowls | 8.35 → 9.9 | 16 → 17 | 0.875 |
| Booth | 13.1 → 14 | 16.4 → 17.1 | 0.7 |
| Scanner | 15.3 → 15.9 | 18.5 → 19.2 | 0.825 |
| Side door | 13 → 13.5 | 16.5 → 17.5 | 0.45 |
| Yard control | 11.25 → 11.75 | 18.9 → 18.9 | -0.05 |
| All 2,880 draws per edition | 12.5 → 13.3 | 18.1 → 18.6 | 0.55 |

The median paired change was +0.55 ms. All four screen views took longer in both creation orders. The yard control changed by −0.05 ms overall. Profile the timber and both layers of paint separately before reducing detail.

### Repair wall

[Independent camera test](mural.json) at (48.75, −11.36), facing the mural. Each browser comparison temporarily omits one group while retaining the full baked light map and solid wall. The markings are picture symbols. The emblems group includes the envelope and two winged seals. The complete mural row includes the skyline, emblems and figures. Each variant leads twice across 12 matched six-frame blocks per order, at high detail and standing 1×. A positive value means the full scene took longer.

| Temporarily omitted | Triangles | First, ms | Reversed, ms | Repeat, ms | Repeat reversed, ms |
|---|---:|---:|---:|---:|---:|
| Kitchen and lantern signs | 289 | -0.6 | 0.125 | -0.55 | -0.325 |
| Skyline and rain | 214 | -1.45 | 0.05 | 0.8 | 1 |
| Winged seals and letter | 139 | -1.825 | 0.3 | 0.6 | 0 |
| Courier, parasol and scanner | 326 | 0.65 | 1.825 | 1.125 | 0.375 |
| Entire painted mural | 679 | 2.05 | 1.175 | -0.1 | -0.35 |

The first pair of runs overlapped local verification. The [second pair](mural-repeat.json) ran after the other browser jobs finished. Removing the entire mural changed the sign of the measured difference between these runs. The figures alone showed a positive cost in all four. The short samples support further profiling on target hardware. Keep the full painting in this build.

## Reproduce

Use Python 3.11+, Pillow, Playwright, Chrome, Node and the .NET 10 SDK. Publish [Brassline](https://github.com/Davo1005/ARDA/commit/424b2706971d41278bc88df55c4eff0213bf26ca) and Shutterfin in separate folders. The commands assume temporary comparison servers. The movement, room and edge reports include their own replay commands.

```powershell
$before = 'http://127.0.0.1:7101'
$after = 'http://127.0.0.1:7165'
$out = '.local-check/shutterfin-review'
python -B game/qa/shutterfin_views.py $before $after "$out/views"
python -B game/qa/shutterfin_cost.py $before $after "$out/timing.json"
python -B game/qa/shutterfin_mural.py $after "$out/mural.json"
python -B game/qa/shutterfin_viewer.py --screens "$out/gallery"
python -B game/qa/refresh_sector_atlas.py $after game/verification/arda-worlds/brassline/atlas.json "$out/plates" tokyo
```

[Local verification](release.json) covers all 24 map revisions, 1,225 package files and 1,133 HTTP assets per port. [Keyboard and portrait touch replays](live.json) completed Market walk, resume, reload and restart. Portrait touch used browser emulation. All 22 guided walks, default silence for ambience and footsteps, and saved audio settings passed. The [other world checks](checks/regression.json) include 384 starts and 2,368 visits.

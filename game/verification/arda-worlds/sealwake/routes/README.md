# Tideglass Works • from Check seals into a match

[Comparison](comparison.json) · [Tuglight room](before-live.json) · [Sealwake room](after-live.json)

**The extra two faces stay in Explore.** We selected *Check seals*, closed Explore while all three seals were visible, and immediately entered Gun Game with 15 bots. We kept the same browser tab and never rewound the crossing or reloaded the page.

| Publication | Faces at the checked gate | Full 8v8 frames | Active callbacks | Active frames with a seal flag, travel value or ferry faces |
|---|---:|---:|---:|---:|
| Tuglight | 112 | 294 | 294 | 0 |
| Sealwake | 114 | 294 | 294 | 0 |

The callback observer forwarded the published code and counted returned faces. Keyboard movement and bot decisions ran on private servers with temporary accounts. The position samples span 5.194 s and 5.223 s. These independent matches test whether Explore state carries over. They do not establish a frame-rate difference.

## Views from the bank

[West](west.webp) · [East](east.webp) · [Close view](detail.webp) · [Back of the float](rear.webp) · [Before](before-angles.json) · [After](after-angles.json)

Five cameras, both stances, Explore and active mode, WebGL and Canvas give 40 paired views. At each camera we drew a completed crossing without the check, with it, then without it again. We also provided the signal deliberately in the isolated active-mode renders. All 40 unchecked frames matched between releases and every replay was stable.

| Standing camera at 640 × 360 | WebGL pixels changed at 2× in Explore | Canvas pixels changed at 2× in Explore | Active mode changes |
|---|---:|---:|---:|
| West bank (−10, −39) | 150 | 147 | 0 |
| East bank (13, −39) | 149 | 146 | 0 |
| Water carriers (3, −37) | 157 | 155 | 0 |
| Detail (1.32, −62) | 1,777 | 1,746 | 0 |
| Rear (1.32, −82) | 0 | 0 | 0 |

The seal is near Z −72.068. The detail and rear cameras sit beyond the playable boundary at ±48 m. The face count test covers missing travel, departure, halfway, progress 0.999999 and completion. Only a checked, complete crossing seen from the bank side adds the two faces. Changes remained inside the projected seal bounds with one pixel of rasterisation tolerance.

## Occupied fire and movement

[Tuglight shots](before-native.json.gz) · [Sealwake shots](after-native.json.gz) · [Before paths](before-paths.json.gz) · [After paths](after-paths.json.gz)

The two native runs matched [Ferryman](../../ferryman/README.md) on 27,054 positions across 32 walks, 128 opening assignments, four circuits and both 41-leg patrols. Cyan arrived first in 56 pairings and Amber in 72. The median arrival gap stayed at 1.625 s.

At each sample the two racers replayed their 60 Hz movement in a fresh 16-player room while 14 bystanders stayed at spawn. Both players aimed at the other’s centre in all four standing and crouching combinations. The server accepted **1,168 shots** per release. In both runs 448 hit the intended rival and 720 were blocked. Sight, pulse and actual recipients agreed throughout.

| Pair | Cyan mark | First clear tick | Sampled ticks | Hits | Blocked |
|---|---|---:|---|---:|---:|
| C2 / A6 | A | 14 | 0–60 | 168 | 320 |
| C2 / A6 | B | 14 | 0–60 | 184 | 304 |
| C5 / A3 | A | 254 | 112–117 and 251–256 | 24 | 72 |
| C5 / A3 | B | 115 | 112–117 and 251–256 | 72 | 24 |

At tick 13 the C2/A6 line runs 9.738 mm inside screen 12 along Z at the west face. At tick 14 it clears the corner by 3.948 mm on A and 3.913 mm on B. The first openings last through ticks 34 and 36 respectively.

## What A6 sees before the line opens

All **3,360 paired actor readings** matched. Each graphics mode and equipment pass covers 172 clear shots, 176 blocked shots and 72 additional views using client presentation at 20 Hz. The second pass suppresses only the carried item mesh. All 172 clear targets contributed visible pixels in every pass.

| Graphics mode | Minimum distinguishable pixels at a clear native shot | Tick 9 equipped / item hidden | Tick 10 equipped / item hidden |
|---|---:|---:|---:|
| WebGL 800 × 450 | 46 | 2 / 0 | 6 / 5 |
| WebGL 360 × 204 | 14 | 0 / 0 | 2 / 2 |
| Smoothed WebGL 360 × 204 | 50 | 4 / 0 | 7 / 7 |
| Canvas 640 × 360 | 30 | 1 / 0 | 3 / 2 |

The tick columns show A6 looking at C2 on mark A with client presentation. Removing the carried item removes the sliver visible on tick 9. These few pixels precede the first clear shot and do not establish human recognition.

## Reproduce

From the repository root with Python, Playwright and Pillow available, run `python -B game/qa/sealwake_routes.py verify`. This reconstructs the paired readings and checks the hashes against the shared Ferryman movement records. For new captures with Chrome and .NET 10, run the [driver](../../../../qa/sealwake_routes.py) with `before`, `after`, then `compare`. Defaults use Tuglight on 5081 and Sealwake on 7253. The independent live-room servers use 7280 and 7281. Override with `--publication`, `--url` or `--port`.

[Occupied room](../../../../qa/sealwake_routes.cs) · [Live transition](../../../../qa/sealwake_routes_live.py) · [Angles](../../../../qa/sealwake_routes_angles.py) · [Equipped](before-masks.json.gz) · [Equipped changes](after-masks.json.gz) · [Carried item hidden](before-bare.json.gz) · [Hidden-item changes](after-bare.json.gz)

# Quilltip · Coil Market

The [comparison](comparison.json) covers the shot and movement fixtures from [Sealcut](../../sealcut/routes/README.md) and adds both directions of the Market walk beside the letter. We ran each published server, captured each renderer separately and matched the Sealcut baseline to the earlier archive. The SHA-256 digest of the final shelter script starts with `36f24dee8ca1`. Its Coil Market revision begins with `edff7fba508b`.

## Passing the shelter

The courier’s mark sits just behind a possible opponent. At each visit the observer faces the centre of the wall at x 48.75, z −9.95. The camera positions come from the recorded walk. The rival occupies one of the nine gate-side positions at z −10.425, keeping the orientation measured by the room harness. Standing and crouched rivals give 18 views per visit. These are sight checks with the full roster at each position. They do not issue extra shots.

| Visit | Standing frames | Crouching frames |
| --- | --- | --- |
| Towards the shelter | 474, 475, 476 | 939, 941, 943 |
| Returning through the gate | 82, 83, 84, 85 | 163, 165, 167, 168 |

The return path ends with a short step. Its last four camera positions are x 52.85, 52.95, 53.05 and 53.075 m. The final position meets the first forward position. The middle positions differ by 25 mm between directions.

## Cover and visibility

Both builds produce 200 intended recipients and 32 stops over 232 shots in occupied rooms. Both teams fire from standing and crouched stances against both heights. The lane wall, kitchen wall and two gate posts block all their intended lines. Five of these 32 blocked aims still show part of the rival at the edge.

Each renderer measures 232 aimed views, 72 fixed gate and shelter views and 252 views on the walk. Chrome repeats these 556 poses with equipment and with the held item hidden, for **4,448 paired readings** across WebGL 800 × 450, WebGL 360 × 204 with smoothing off and on, and Canvas 640 × 360. The archived body hashes measure the projected footprint. The `onBody` count measures pixels on that footprint that visibly differ when the target appears.

All 4,448 footprint hashes match. The smallest moving view on unsmoothed WebGL 360 retains 2,678 visible pixels. Only smoothed WebGL changes the number of contrasting pixels on the body, by one pixel each in 12 equipped and 10 item-hidden views. At forward step 475 with both players standing, the equipped opponent in position +3 changes from 7,822 to 7,823 such pixels. The new background also changes contrast strength where the footprint and count stay fixed. Canvas readings match throughout.

The historical 480 × 270 checks add 2,108 matched readings. All 430 previously accepted directions retain a visible body on both renderers. These measurements describe the tested Chrome views. Physical phone readability remains untested.

## Movement and geometry

The tested scene gains two triangles, from 125,217 to 125,219. The 90,688 moving-room probes preserve 11,564 clear hits, 78,320 blocked lines and 804 headings outside the target. The 2.04 m gate retains 13,692 crossings and 24 stops at the outer offsets. Both teams repeat 1,312 bot legs over 252,988 steps in the market, workshop, counter detour and gates. The south counter remains unreachable as a direct destination. An artificial shoulder stress pose beyond the normal hit reaction still produces 18 contacts.

## Repeat

Run [the driver](../../../../qa/quilltip_routes.py) from the repository root with Python, Playwright, Pillow, Chrome, Node and the .NET SDK. It reuses the [occupied-room harness](../../../../qa/sealcut_routes.cs) and [Sealcut runner](../../../../qa/sealcut_routes.py). Defaults use Sealcut on 5081 and Quilltip on 7258. Override the published directories and matching URLs with `--publication` and `--url`.

```
python -B game/qa/quilltip_routes.py before
python -B game/qa/quilltip_routes.py after
python -B game/qa/quilltip_routes.py seal
python -B game/qa/quilltip_routes.py verify
```

The last command alone checks the archived evidence offline. It validates the route and geometry digests against the project’s earlier ledgers, checks the roster and pose sets, reconstructs each after pass from the before readings and changed rows, and recomputes the comparison. Each renderer’s `motion` entries give the smallest visible area, the range of pixel count changes and the number of changed readings at each visit.

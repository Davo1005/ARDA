# Sealcut · Coil Market

Reedwax and Sealcut agree on **200 aimed hits and 32 blocked shots**. The revised wax adds two triangles to the scene tested here. Neither body coverage nor the recorded routes change. [The comparison](comparison.json) includes the server hashes, map revisions, tests and compressed file digests.

## Opponents near the letter

The [room harness](../../../../qa/sealcut_routes.cs) walks C1 and A1 to 29 pairs of positions in an occupied 16-seat room. Both players reach their positions within 2 mm. They face each other and alternate shooting in all four combinations of standing and crouching. The roster, first wall distance, navigation visibility, torso test and actual recipient agree across releases. Both gate posts, the kitchen wall and the lane wall stop the aimed shots.

Eighteen pairs place the rival in front of the shelter wall at z −10.425 m. Two rows of nine test the gate approach and the close view of the wax. The renderer also holds the original gate and shelter bearings for 72 additional views of those opponents. These fixed views do not add shots.

Each build supplies 304 poses with equipment and again with just the held item hidden. The resulting 2,432 pairs cover WebGL at 800 × 450, WebGL at 360 × 204 with smoothing off and on, and Canvas at 640 × 360. All footprint hashes match. The visible rival changes pixels on all 200 open lines and all 72 fixed bearings in each pass. Five blocked lines still show a fragment around cover. A visible fragment does not guarantee a torso hit.

| Smallest visible area on an open line | Pixels with equipment | Pixels with item hidden |
| --- | ---: | ---: |
| WebGL 800 | 2,714 | 2,714 |
| WebGL 360 | 578 | 578 |
| WebGL 360 smoothed | 734 | 734 |
| Canvas 640 | 1,700 | 1,700 |

The new background changes actor-to-background colour differences. Only smoothed WebGL changes the number of visibly different pixels on the body, by at most two pixels in 12 equipped and 10 item-hidden views. This measures Chrome projections. Physical phone readability remains untested.

## Market and cover

Both publications repeat [Gillmark’s controls](../../gillmark/routes/README.md). The market, counter detour, print workshop and gates retain 1,312 bot legs over 252,988 steps. The 2.04 m gate allows player centres from −570 to +570 mm at 1 mm spacing. The 13,692 crossings and 24 stops agree. Earlier limits remain. The south counter target still has no successful direct arrival, and the artificial shoulder stress test still produces 18 contacts beyond normal reaction range.

The 90,688 moving-room probes yield 11,564 clear hits, 78,320 blocked lines and 804 angles outside the target. Chrome repeats 218 equipped and 836 body views in each renderer at 480 × 270. The same 430 accepted directions show the opponent, with minima of 22 pixels in WebGL and 19 in Canvas.

## Reproduce

Run from the repository root with Python, Playwright, Pillow, Chrome, Node and the .NET SDK. Use both published directories and matching running URLs. [The driver](../../../../qa/sealcut_routes.py) permits overrides with `--publication` and `--url`. The defaults use Reedwax on 5081 and Sealcut on 7257.

```
python -B game/qa/sealcut_routes.py before
python -B game/qa/sealcut_routes.py after
python -B game/qa/sealcut_routes.py seal
python -B game/qa/sealcut_routes.py verify
```

Only the last command is needed for offline verification. It checks route and room digests against the earlier ledgers, validates the archived rosters and reconstructs each after pass from the corresponding before pass and changed rows. It checks both full digests and recomputes the comparison.

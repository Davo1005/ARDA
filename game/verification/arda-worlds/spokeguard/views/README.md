# Spokeguard · Frostwheel workshop photographs

Compare the [original stand](before/rear-s-1x.webp) with the [new wire rack](after/rear-s-1x.webp) from behind. The open rails leave the chain and wheel visible between them. From the [front](after/straight-c-1x.webp) the gear on the splash apron matches the latch on the [tool tray](after/side-s-2x.webp).

## Reading the photographs

The first five angles repeat the [Goldspoke archive](../../goldspoke/views/visibility.json). All 30 repeated baseline photographs match the previous files byte for byte. Five more views show the workstations from the aisle and from either end.

| Camera | What to look for | WebGL strong pixels | Canvas strong pixels |
|---|---|---:|---:|
| Entry | Wheels in front of the rack | 11,128 | 11,393 |
| Turn | Narrow post against the courier mural | 2,530 | 2,628 |
| Bench | Blue first aid badge at the near end | 13,708 | 14,042 |
| Rear | Rack seen from behind | 13,127 | 13,927 |
| Exit | Unchanged doorway and yard | 0 | 0 |
| Straight | Bicycle and apron head on | 13,422 | 13,541 |
| Side | Brass latch and blue badge | 10,035 | 10,887 |
| Caddy | Tray from the south | 15,691 | 17,102 |
| Tool | Wheel between tins and tray | 6,816 | 7,573 |
| Other | Upright tools seen from the north | 2,932 | 3,022 |

Counts use 1× standing. A strong pixel changed by at least 32 levels in any RGB channel. The [manifest](visibility.json) lists all poses, file hashes and paired results including the bounding rectangle for any change, with right and bottom edges excluded.

* Each edition includes 40 WebGL frames at both zooms standing and crouched, plus 20 Canvas frames at standing 1× and crouched 2×. The filenames encode camera, stance (`s` or `c`) and zoom.
* 32 WebGL pairs and 16 Canvas pairs changed. All exit pairs match. At 2× the bench and tool angles crop the tray out entirely. For a closer look use [side](after/side-s-2x.webp) or [caddy](after/caddy-s-2x.webp).
* The renderer supplied the same 46,538 existing static triangles in both builds after filtering only the new decorative mesh `frostwheel-apron`. That mesh adds 420 faces and 1,062 triangles. The render comparison contains no actors. Collision and visibility through individual openings need separate ray and actor checks.

## Replay

Use a published Goldspoke build first and Spokeguard second. From the repository root with Chrome, Playwright and Pillow installed, run the following command into a fresh directory.

```sh
python game/qa/spokeguard_views.py http://127.0.0.1:5081 http://127.0.0.1:7042 .local-check/spokeguard-replay
```

The script verifies level ground, block and map clearance for each origin. It photographs Explore at a fixed 4,500 ms and saves the 640 × 360 images as lossless WebPs. The reference assertions use exact RGB values. A browser or graphics driver change can cause differences.

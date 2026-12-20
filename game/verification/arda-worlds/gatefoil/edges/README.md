# Gatefoil · Looking through the stall and around the pottery walls

## Coil Market

The opponent occupies more of the picture in **eight of ten** previously intercepted views on both renderers. The count holds steady in the other two and in both clear controls. Each of the ten came from a valid shot whose centre line crossed visible trim in [Nutfall](../../nutfall/slot.json). The line can clip a beam even if a different part of the opponent is visible.

| Matched 640 × 360 views | WebGL pixels before → after | Canvas pixels before → after |
|---|---:|---:|
| Low beam · [before](photos/before/beam-low-webgl.webp) / [after](photos/after/beam-low-webgl.webp) | 732 → 803 | 678 → 753 |
| Rim at x 52.090 · [before](photos/before/rim-90-canvas.webp) / [after](photos/after/rim-90-canvas.webp) | 23 → 309 | 15 → 243 |
| Rim at x 52.095 · [before](photos/before/rim-95-webgl.webp) / [after](photos/after/rim-95-webgl.webp) | 23 → 211 | 15 → 157 |
| Counter lip · [before](photos/before/lip-edge-webgl.webp) / [after](photos/after/lip-edge-webgl.webp) | 285 → 455 | 145 → 353 |
| Clear approach · [before](photos/before/gap-clear-canvas.webp) / [after](photos/after/gap-clear-canvas.webp) | 2,379 → 2,379 | 2,360 → 2,360 |
| Return lane · [before](photos/before/lane-return-webgl.webp) / [after](photos/after/lane-return-webgl.webp) | 2,621 → 2,621 | 2,513 → 2,513 |

The [receipt](receipt.json) lists all 24 pairs. Each lossless WebP is a first-person render with the local weapon and one equipped opponent, Wayfinder slot 19, at 4.5 seconds. We replayed the [recorded headings and stances](../../nutfall/checks/coil.json.gz) with smoothing off. The images have no overlays. To measure the opponent's contribution we repeated the same view with the rival omitted. `rgb` counts any pixel that changed, including the weapon and boot shadows. `high` requires a change of at least 32 levels in one colour channel. `bbox` encloses the changed pixels in top-left coordinates [x, y, width, height]. Even the improved rim view shows only a thin sliver.

## Rosevault · How far must the player step?

**At both starting corners the offset shot hit while the opponent changed zero pixels.** The first body colour appeared after two or three steps from rest. A stronger signal needed about 67 mm at the northern gate and 67–104 mm at the shelf. A shot aimed straight at the rival's centre required considerably more travel.

| Observer → target | Stance | First body RGB, steps | Stronger signal, steps / travel | First centre hit, steps / travel |
|---|---|---:|---:|---:|
| North A1 → C1 | SS, SC | 3 | 4 / 66.7 mm | 7 / 204.2 mm |
| North A1 → C1 | CS, CC | 3 | 4 / 66.7 mm | 7 / 200 mm |
| Shelf C1 → A1 | SS | 3 | 5 / 104.2 mm | 10 / 416.7 mm |
| Shelf C1 → A1 | SC | 2 | 4 / 66.7 mm | 10 / 416.7 mm |
| Shelf C1 → A1 | CS | 3 | 5 / 104.2 mm | 11 / 400 mm |
| Shelf C1 → A1 | CC | 2–3 | 5 / 104.2 mm | 11 / 400 mm |

S means standing and C means crouched, observer first. Each test starts from the same position. We stepped laterally to the observer's right for 0–12 ticks at 60 Hz, with separate controls one and five ticks left. A fresh 16-seat room used the published movement and firing code for each origin. The rival stayed in place. We aimed once at the centre and once 440 mm off centre at North or 400 mm at Shelf, preserving the original side and the 450 mm target radius. Both builds agreed on all 240 shots per build, with 108 offset hits and 34 centre hits. There were no wall contacts.

We rendered these 120 camera positions on the unchanged Rosevault map in Nutfall. Each engine sampled the standing or crouching rival at 3.8, 4.5 and 5.2 seconds with the local weapon present. These are independent idle poses at measured sidestep positions. They exclude network delay and running gait. We measured both the fully equipped view and a diagnostic pass omitting the rival's prop and boot shadows. Each pass used the same time and aim as its empty reference.

A stronger signal here requires at least 32 high-contrast body pixels including one solid 2 × 2 patch, in both renderers at all three times. Requiring 16 or 64 pixels instead moves the first qualifying sample into the range 3–4 at North and 4–6 at Shelf. These thresholds describe screen contrast. Human recognition still needs a player test. The [original wall measurements](../../nutfall/edges/README.md) explain why shaving more decoration from these doorways would leave the underlying problem.

## Reproduce

Use .NET 10, Chrome, Python, Playwright and Pillow. With the corresponding unmodified packages already running, use the repository root.

```powershell
python -B game/qa/gatefoil_edges.py before .local-check/nutfall-live http://127.0.0.1:5081
python -B game/qa/gatefoil_edges.py after .local-check/gatefoil-live http://127.0.0.1:7184
python -B game/qa/gatefoil_edges.py seal
```

The default output is `.local-check/gatefoil-art/verified`. The [trace archive](traces.json.gz) stores the selected Coil Market shots, shared Rosevault motion and shot results, and all 720 renderer samples. Within `modes[engine][site/stance/step]` each time entry contains `full` and `body` triples [RGB count, high count, 2 × 2 patch present]. The receipt records the map revisions, server digests, frame hashes and trace digest. Pixel counts can vary with the browser or graphics driver.

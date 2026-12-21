# Coalclay · Follow the three feathers

Choose **Explore Coalclay → Light a kiln**. At 2×, look below the rescued jars, above the wheel. On the old van the dark square covered the roots of the three feathers. The gold stamp now sits to its left. Expand the view to see the ring under the three feathers. The turquoise jar above shows the same motif.

| View | Bowline | Quillmark |
| --- | --- | --- |
| Open the story, 320 | [Jar](before-jar-320.jpg) | [Jar](after-jar-320.jpg) |
| Expand, 320 | [Wheel and stamp](before-jarExpanded-320.jpg) | [Wheel and stamp](after-jarExpanded-320.jpg) |
| Expand, 1120 | [Rescued pair](before-jarExpanded-1120.jpg) | [Rescued pair](after-jarExpanded-1120.jpg) |
| Turn the key, 320 | [Firebox](before-lit-320.jpg) | [Firebox](after-lit-320.jpg) |
| Choose the missing feather, 320 | [Three choices](before-choose-320.jpg) | [Three choices](after-choose-320.jpg) |
| Keep the bird, 320 | [Tile postcard](before-whole-320.png) | [Tile postcard](after-whole-320.png) |

**Find key → Trace power → Follow reel → Feather → Right kiln → Turn key → Tile → Open → Middle** repairs the bird. The survey opens the Mended jar stop at the same van via **Visit front line → Crew mark → 2×** without starting a firing.

## What changed

The [320 postcard](after-jar-320.png) contains 1,031 changed RGB pixels in the 288 × 123 scene. The [1120 postcard](after-jar-1120.png) contains 24,087 in 1,044 × 628. These are full lossless comparisons against [320 before](before-jar-320.png) and [1120 before](before-jar-1120.png). Both bounding boxes end above the caption. The browser checked each downloaded scene against the exact source canvas at the time of the click.

The old compact toolbar applied a percentage cap inside a grid cell that already occupied half a row. At 320, **Scenic view** and **Return to start** had 9 and 11 px of horizontal text overflow. The final grid lets those two controls use their cells on active kiln stops. The three story choices keep their order and their original widths.

| Touch viewport | Old widths, px | Final widths, px | Final height, px |
| --- | --- | --- | --- |
| 320 × 568 | 31 / 31 | 143 / 143 | 44 |
| 390 × 844 | 39 / 39 | 178 / 178 | 44 |
| 420 × 740 | 42 / 42 | 193 / 193 | 44 |
| 421 × 740 | 72 / 86 | 72 / 86 | 44 |

The measurements repeat at the firebox, feather selection and completed tile. All twelve final samples fit. At 320 the visible frame grows by 5.390625 CSS pixels at the firebox and all five tile steps. Its bottom edge stays fixed. The saved tile scene grows from 288 × 130 to 288 × 135. The desktop tile remains byte-identical. No recorded camera coordinates, zoom or crouch settings changed.

## Scope and replay

[Tour data](tour.json) pairs the published Bowline and final Quillmark builds. Chrome ran muted with reduced motion at 1120 × 790 via keyboard and 320 × 568 via touch emulation. Each run exercised 70 steps covering all 32 labelled choices including the opening, steel jaws, wrong kiln, both wrong feathers, retries, vent closure, reopening, replay, restart and return. Twelve survey observations cover the crossing, Mended jar, Drying yard, Power diversion and Cold kilns. Two separate ten-step ground camera probes advanced one metre each, from the jar and charger. The public routes restored the starting pose and reopened with the kiln inactive. This test uses browser emulation and the story buttons. Physical phones and animation timing need separate checks.

The gallery holds 40 matched JPEG pairs. The dimmed lobby behind the 320 dialog can differ between runs. The ten unaffected mobile views match inside the dialog at [33, 33, 287, 535) in screen pixels. The sixteen desktop views away from the van match as complete JPEG files. Use the PNG comparisons for exact stamp changes.

`builds.before` and `builds.after` list 1120 then 320. The `photos` index maps a gallery name such as `jar-320.jpg` to the two file digests. Add `before-` or `after-` to open a file. `compact` records [width, height, horizontal overflow] in CSS pixels. `jarChanges` uses exclusive right and bottom bounds.

From the repository root, run the offline checks with Python and Pillow.

```powershell
python -B game/qa/quillmark_story.py verify
```

To repeat with Playwright and Chrome, point the two URLs at the matching builds. Only `seal` replaces the archive. For a single serving check, import `quillmark_story` from `game/qa` and call `live(url, touch, folder)` with a scratch `Path`.

```powershell
python -B game/qa/quillmark_story.py http://127.0.0.1:5081 .local-check/quillmark-story/repeat/before
python -B game/qa/quillmark_story.py http://127.0.0.1:7280 .local-check/quillmark-story/repeat/after
python -B game/qa/quillmark_story.py seal .local-check/quillmark-story/repeat
```

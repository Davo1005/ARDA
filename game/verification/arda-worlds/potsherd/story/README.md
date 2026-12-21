# Reedline Conservatory · the clay labels

From **Explore → Save a bloom → Notice → Pipe → Wings → Two**, choose **Reeds** to see the three tags close up. On desktop use [expanded 1×](after-reedsExpanded1-1120.jpg) for the pots, shoots and lamps together. On the small screen, [expanded 2×](after-reedsExpanded-320.jpg) shows all three clearly. Compare the earlier [desktop](before-reedsExpanded1-1120.jpg) and [portrait](before-reedsExpanded-320.jpg) views.

Return via **Pollen → Bells → Vault → Light** to see the opposite face at [Nursery lamp](after-light-1120.jpg). The middle lamp still shines amber. [Before](before-light-1120.jpg) and [after](after-light-1120.jpg) were photographed at the same location.

## What fits

Each row counts raw canvas pixels that changed in each of the three projected label regions. The order follows increasing world X, which reads right to left at Nursery lamp and left to right at Reed cuttings. Counts include the antialiased edges.

| Public view | 1120 × 790 | 320 × 568 |
| --- | ---: | ---: |
| Nursery lamp, 2× | 292 / 289 / 297 | 29 / 28 / 29 |
| Nursery lamp, expanded 2× | 386 / 388 / 383 | 50 / 49 / 50 |
| Nursery lamp, 1× | 86 / 87 / 87 | 9 / 9 / 10 |
| Nursery lamp, expanded 1× | 119 / 124 / 117 | 14 / 14 / 14 |
| Reed cuttings, 2× | 1952 / 1742 / 1532 | 293 / 259 / 222 |
| Reed cuttings, expanded 2× | 3017 / 2661 / 2323 | 334 / 286 / 259 |
| Reed cuttings, 1× | 575 / 503 / 431 | 90 / 78 / 71 |
| Reed cuttings, expanded 1× | 842 / 741 / 650 | 94 / 85 / 78 |

All 48 centres darkened. The red channel fell by 71–192 levels. Every visible lamp centre matched across releases, 39 in total. At Reed cuttings the 2× view looks too low to show the lamps on desktop and in the normal portrait frame. Expanding portrait makes room for them. All 48 brass rim samples remained gold. In the [smallest 1× Nursery lamp frame](after-wide-320.jpg), three changed from RGB (148, 109, 59) to (153, 123, 66). Each distant tag has just two to four newly dark pixels there. Use the close view to examine the seed impression.

**Expand now sits below the pots at Reed cuttings.** During the art preview the upper button covered 81 of the rightmost tag’s 222 changed pixels at 320 × 568 in normal 2×. See the [overlap](../layout/original-320.jpg) beside the [corrected frame](after-reeds-320.jpg). Mapping raw pixel centres to the 44 px button rectangles now gives zero covered changes across all 16 frames. The [layout study](../layout/README.md) also checks actual control positions across five sizes.

## Evidence

[Tour data](tour.json) pairs Waxmark `8775ce0b` with Potsherd `0654c4a3`. Chrome ran muted with Enter at 1120 × 790 and emulated taps at 320 × 568. Each run visits 44 story steps and all 20 choices, including the wrong wing count, the reeds, retries, the vault, replay and return. The driver also checks 31 short camera walks, 10 ordinary tour stops and 11 Guide moth states including the shutter alarm, exposed flight, both wrong flowers and the successful bloom. The first story pass uses ordinary motion. The repeated pass and raw crops use reduced motion.

The [driver](../../../../qa/potsherd_tour.py) observes the public camera and reads RGBA before JPEG compression. Each compressed crop contains the visible portion of the three pots and their lamp panels. A two-pixel allowance around the projected tags accommodates the offset backing and raster edges. No differences fell outside those regions within the crops. `dark` counts pixels with red below 95 and green below 105 that lost more than 35 red levels. Changes to dark borders and cord holes also count. The photographs show the final interface. The crops contain the game image behind it. These checks cover Chrome and emulated touch only.

## Repeat

From the repository root with Python and Pillow, run the offline verification. It checks photograph hashes and dimensions, crop hashes, probe colours, camera poses and paired counts.

```sh
python -B game/qa/potsherd_tour.py verify
```

With Playwright and Chrome, replace the example addresses with the corresponding publications. The seal command replaces this archive. The live command writes only to scratch.

```sh
python -B game/qa/potsherd_tour.py http://127.0.0.1:5081 .local-check/potsherd-tour/story-before
python -B game/qa/potsherd_tour.py http://127.0.0.1:7274 .local-check/potsherd-tour/story-after
python -B game/qa/potsherd_tour.py seal .local-check/potsherd-tour
python -B game/qa/potsherd_tour.py live .local-check/potsherd-tour/live-touch --touch --url http://127.0.0.1:7274
```

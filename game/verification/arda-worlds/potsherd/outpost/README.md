# Visit outpost · desktop framing trial

The [shipped game](https://github.com/Davo1005/ARDA/commit/e87c804604c8641b46bfc4c4e2488e409033e068) still scrolls at the two ordinary outpost signs. The private trial fits the scene and keyboard help on all four tested desktop sizes. In Chrome the panel lays out the controls first and lets the picture take the space that remains.

| Reedline Conservatory | Public | Private |
| --- | --- | --- |
| Reed cuttings | [1120 keyboard](before-1120-crew.jpg) | [Full picture](after-1120-crew.jpg) |
| Nursery lamp | [1120 keyboard](before-1120-lamp.jpg) | [Full picture](after-1120-lamp.jpg) |
| Reed cuttings | [844 landscape](before-844-crew.jpg) | [Landscape control](after-844-crew.jpg) |
| Nursery lamp | [844 landscape](before-844-lamp.jpg) | [Landscape control](after-844-lamp.jpg) |

| Viewport | Ordinary sign overflow, px | Trial overflow, px | Space below trial hint, px |
| --- | ---: | ---: | ---: |
| 1120 × 790 | 126 | 0 | 29.8 |
| 1280 × 720 | 61 | 0 | 32.2 |
| 1366 × 768 | 64 | 0 | 33.5 |
| 1440 × 900 | 66 | 0 | 34.6 |
| 320 × 568 | 0 | 0 | 21.0 |
| 844 × 390 | 37 | 37 | −11.8 |

The 1120 canvas previously ended 47.27 px below the screen. In the trial it ends 78.80 px above the bottom. All three tag centres remain dark in the desktop crew views. Switching back from expanded mode restores the fitted picture. Both emulated touch layouts retain their previous dimensions. Landscape touch still requires scrolling to read the end of the hint.

## Reproduce

Use [the layout driver's](../../../../qa/potsherd_layout.py) sequence through the crew and lamp buttons. At the lamp press Expand twice and sample after each press. Use a fresh Chrome page with reduced motion for each combination. For the trial only, override the `yard.css` response in the browser. In the three fine-pointer flex rules add `#inspect-platform:not([hidden]):not(.expanded-view *)` to the existing selector list after the second story button. The [measurements](study.json.gz) include the exact insertion, normalized stylesheet hashes, poses and element rectangles.

Run `python -B game/qa/potsherd_outpost.py` to check the 66 pairs and eight photographs. Add `--url http://127.0.0.1:5081` to check the baseline and proposed stylesheet hashes against a running Potsherd game. The verifier reads the published CSS without changing it.

## Next decision

The platform button is shared across worlds. Compare affected ordinary signs across the 24 maps before adopting a general rule, or limit the change to the affected visits and repeat the checks. Include short desktop windows, zoom, the journal, return from a walk, postcards and any additional toolbar rows. Test landscape touch separately.

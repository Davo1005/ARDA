# Outpost signs · fit and return

In **Explore → Reedline Conservatory**, visit the front line, then the crossing and the outpost. Choose **Crew mark** to see Reed cuttings. Select **Nursery lamp** for the reverse view. Both signs now fit at 1120 × 790 with the complete keyboard hint underneath.

| Sign | Potsherd | Rivetmark |
| --- | --- | --- |
| Reed cuttings | [Clipped base](before-1120-crew.jpg) | [Three seed labels and base](after-1120-crew.jpg) |
| Nursery lamp | [Old view](before-1120-lamp.jpg) | [Fitted view](after-1120-lamp.jpg) |
| Short window | [Lamp at 960 × 540](before-960-lamp.jpg) | [Hint in view](after-960-lamp.jpg) |
| Portrait touch | [Crew at 320 × 568](before-320-crew.jpg) | [Same control layout](after-320-crew.jpg) |
| Landscape touch | [Lamp at 844 × 390](before-844-lamp.jpg) | [Same control layout](after-844-lamp.jpg) |

The three fine-pointer sizing rules in `yard.css` now also apply when the next sign button is available outside expanded mode. The controls take their usual space first. The canvas uses the remaining height. This changes the projected size of distant details in short windows. Use **2×** or Expand to inspect the stamps. Every desktop crew view retained all three dark label centres and the bright middle lamp.

## Coverage

The [report](report.json) summarizes [the paired records](samples.json.gz). The [driver](../../../../qa/rivetmark_layout.py) used muted Chrome with reduced motion. A private response override repeated the [earlier trial](../../potsherd/outpost/README.md) at 1120, 960 and 844 px. Measurements matched the actual new publication. Photos and downloaded postcards are from the unmodified builds.

* Across 24 worlds at 1120 × 790, 610 paired states include both outposts, the first story stop and return, and 20 complete platform circuits across the ten worlds with crossing signs. Of those, 316 visits show the next sign button, covering 168 distinct world and clue combinations. All 316 previously needed 57–145 px of scrolling and 82 canvases extended below the viewport. Each now fits with 485–573 px of canvas height and 29.8 px below the keyboard hint. The other 294 visits kept their measured layout. This compares controls, clues and poses. Opal Viaduct also carries new artwork.
* Eight Reedline screen sizes add 23 visits per size. The driver checks 1×, 2×, Expand and restore, the journal, a story opening, Weaver walk, Scenic view and return. Separate held W and held touch walks add 11 states per device. Each build restored the exact walked position through both detours. Independent frame clocks can produce slightly different walking distances.
* Four downloaded postcards preserved every source pixel and the Nursery lamp caption. The [desktop image](after-1120-card.png) now has a 1044 × 502 scene above the caption, down from [1044 × 628](before-1120-card.png). Both [portrait](after-320-card.png) files match byte for byte.

| Window | Sign overflow before → after | New canvas height | With journal open |
| --- | ---: | ---: | ---: |
| 1120 × 790 | 126 → 0 | 504 | 225 |
| 960 × 540 | 121 → 0 | 259 | 65 |
| 1024 × 600 | 123 → 0 | 317 | 103 |
| 1280 × 720 | 61 → 0 | 499 | 244 |
| 1366 × 768 | 64 → 0 | 544 | 273 |
| 1440 × 900 | 66 → 0 | 674 | 364 |
| 320 × 568 touch | 0 → 0 | 138 | 64 |
| 844 × 390 touch | 37 → 37 | 64 | 64 |

**Follow-up.** Landscape touch still needs 37 px of scroll at the signs and 107 px with the journal open. Test a shorter toolbar there while retaining the 44 px touch targets and the existing 64 px minimum picture. Other regular views without a next sign button can still scroll. Touch checks use emulation.

## Repeat

From the repository root, Python and Pillow suffice for the archived checks. Live checks use Playwright with Chrome. The live command checks both signs at 1120 and 320 and leaves the archive untouched.

```sh
python -B game/qa/rivetmark_layout.py verify
python -B game/qa/rivetmark_layout.py live --url http://127.0.0.1:5081 --scratch .local-check/rivetmark-live-layout
```

To rebuild, serve the original Potsherd and Rivetmark publications separately. Use an empty scratch folder for fresh captures. Capture resumes completed cases. Seal writes the evidence here.

```sh
python -B game/qa/rivetmark_layout.py capture --before http://127.0.0.1:5081 --url http://127.0.0.1:7275 --scratch .local-check/rivetmark-layout-repeat
python -B game/qa/rivetmark_layout.py seal --scratch .local-check/rivetmark-layout-repeat
```

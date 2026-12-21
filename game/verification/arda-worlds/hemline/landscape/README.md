# Hemline · Outposts in landscape

On the short touch screens tested, the clue remains above the sign and the movement controls below it. Opening Field journal puts the scrollable list beside the view. The outer dialog no longer needs scrolling in the 876 paired sign observations.

| Touch viewport | Signs needing outer scroll, Rivetmark → Hemline | Smallest view height, CSS px | Reed cuttings | Nursery lamp | Field journal |
|---|---|---|---|---|---|
| 740 × 360 | 292 → 0 | 64 → 80.83 | [before](before-740-crew.jpg) · [after](after-740-crew.jpg) | [before](before-740-lamp.jpg) · [after](after-740-lamp.jpg) | [before](before-740-journal.jpg) · [after](after-740-journal.jpg) |
| 844 × 390 | 95 → 0 | 64 → 110.83 | [before](before-844-crew.jpg) · [after](after-844-crew.jpg) | [before](before-844-lamp.jpg) · [after](after-844-lamp.jpg) | [before](before-844-journal.jpg) · [after](after-844-journal.jpg) |
| 915 × 412 | 14 → 0 | 64 → 145.5 | [before](before-915-crew.jpg) · [after](after-915-crew.jpg) | [before](before-915-lamp.jpg) · [after](after-915-lamp.jpg) | [before](before-915-journal.jpg) · [after](after-915-journal.jpg) |

## What was checked

- The first pass visits crew, machine, their signs, cover, journal and story in all 24 maps. A second pass follows ten sign circuits in both directions through the return stop. The 990 paired observations include repeated views, journal states and the three sizes. The 876 sign states retain camera pose, clue, 14 px clue text and action IDs. Visible buttons and selectors outside the journal measure at least 44 × 44 CSS px, up from 38 px on the shortest side. The controls are checked for overlap and clipped labels.
- The remaining 114 cover and story controls match their original readings. **53 still scroll** across the three sizes, including 33 story and 20 cover states. Those panels have different controls. The landscape rules apply to touch outpost signs from 700 px wide through 440 px high in landscape orientation.
- At Reedline Conservatory, each of three touch sizes plus 1120 × 790 with keyboard has 13 further paired steps. Check 2×, expand, restore, 1×, journal, Nursery lamp, return to Reed cuttings and exit to route. The desktop checks retain original readings. The ↑ compass glyph is asserted in computed style on both publications. At 844 × 390, opening the journal previously added 107 px of outer overflow. The new dialog fits. Swiping changes the inner scroll by 45 px and leaves the outer dialog at zero on all three sizes. The four filter checks visit All places, Walks, Landmarks and All places again, reaching each list end and returning to the top.
- The three pairs of 2× expanded postcard downloads preserve the exact view and match byte for byte. Each matching pair shares one file, [740](740-card.png), [844](844-card.png) or [915](915-card.png). The saved PNG has a caption below the measured camera frame.
- Seven rotation observations follow 390 × 844 → 844 × 390 → 390 × 844. With simulated 44 px side insets and 21 px below, the canvas remains inside the safe area in ordinary, journal and expanded states. Six additional layout probes temporarily populate existing postcard and journal status text on each build. They test space for messages without triggering storage failures. The smallest Hemline view height in those probes was 77.25 px.

These are muted Chrome captures with reduced motion and emulated touch. They do not establish fit on every handset, browser or font scale. The journal's own list intentionally scrolls. The paired pages use their published CSS. The first preview had a damaged compass character. The final comparison uses the corrected UTF-8 stylesheet.

## Repeat

From the repository root, use Python 3.10 or newer. The offline check reads [samples.json.gz](samples.json.gz), checks paired observations and image hashes, and rebuilds the values in [report.json](report.json) in memory.

```sh
python -B game/qa/hemline_landscape.py verify
```

With Chrome, Playwright and Pillow, check one running Hemline publication against the archived 844 × 390 Reedline reference. The temporary visit captures are discarded afterwards.

```sh
python -B game/qa/hemline_landscape.py live --url http://127.0.0.1:5081
```

To repeat everything, use a fresh scratch folder and supply the URLs of Rivetmark and Hemline respectively. Capture resumes completed cases in that folder. The optional seal command rewrites the evidence for these exact builds. The stylesheet hashes normalize line endings. Cinder Library is the only expected map revision change.

```sh
python -B game/qa/hemline_landscape.py capture --scratch .local-check/hemline-repeat --before http://127.0.0.1:5081 --url http://127.0.0.1:7274
python -B game/qa/hemline_landscape.py seal --scratch .local-check/hemline-repeat
```

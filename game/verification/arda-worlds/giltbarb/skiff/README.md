# Deliver case at 512–638 px

In Saffron Tideworks, open **Deliver case**, select the case with two stripes, then choose **Shutter**, **Sail** and **Signal**. Look for the switch with two bars. The bow lamp ends the run. Replay from the two outer choices to test Retry. To see the extra return button, start in Kiln Arcade and travel through **Field journal** → **Landmarks** → **Saffron Tideworks**.

The change is confined to the landscape touch layout of this story. A left toolbar and a clipped stand keep the centre and spacing of the artwork and touch points together. The stand has a minimum rendering surface of 291 × 179 CSS px. Below 422 px of usable width the gutter narrows to keep at least 222 px of the image visible. The narrowest journal footer uses 10 px for two labels and retains 44 px controls. Expand shows more of the background. The client and story scripts and map revision match Slingpost.

## Matched measurements

The table uses 320 px height and 44 px side insets, 21 px at the bottom. Width means the effective horizontal ownership of the middle case at its centre, limited by the nearer neighbour or the picker diameter. Scroll is excess panel height in the clear view. All figures are CSS pixels.

| Width | Clear middle at 1× before → after | Scroll before → after | Visible image after | With both messages after |
| ---: | ---: | ---: | ---: | ---: |
| 512 | 15.738 → 44 | 72 → 0 | 222 × 169 | 222 × 116.25 |
| 520 | 15.738 → 44 | 72 → 0 | 230 × 180 | 230 × 127.25 |
| 521 | 26.205 → 44 | 0 → 0 | 225 × 180 | 225 × 127.25 |
| 568 | 33.325 → 44 | 0 → 0 | 272 × 226 | 272 × 186.4375 |
| 638 | 43.928 → 44 | 0 → 0 | 291 × 226 | 291 × 186.4375 |

- Each build ran 40 full visits with Chrome touch emulation across these five widths, clear and inset screens, both zooms and both renderers. Of 280 canvas taps per build, 80 deliberately targeted the middle case or switch at +21 or −21 px. Correct first choices rose from 32 to 80. Each run also touched the outer choices, retried, tapped the lamp and restored the exact starting pose. After a wrong middle choice on the old build the labelled button continued the story.
- Each build includes 168 journal views with the extra return button. They cover all three stages, both zooms, with and without the two simulated status texts, including 512 and 521 with 47 px side insets, 20 px at the top and 21 px at the bottom. The smallest final distance from any projected target centre to a visible frame edge was 22.967 px. All five probes per target reached the canvas at its centre and at ±21 px on each axis.
- A separate set of 38 landscape configurations per renderer covered the ordinary, status and expanded case layouts. At the 47 px inset boundary the previous 72 and 120 px of overflow at 512 and 521 both fell to zero. Checks include 512–517 and 521–524, plus larger controls through 1366 × 900. The 511 px, portrait and fine pointer comparisons are unchanged.

## Scope and limits

The checks use desktop Chrome with emulated touch and safe areas, WebGL and the Canvas fallback. No physical handset was available. Notice text was inserted for layout checks. The checks exercise actual touch input in normal visits and use projected geometry and hit testing for the boundary sweep. At 2× on the narrowest frames the edges of the outer cases and some scenery are cropped. About 6.4 px of the outer pickup radius can be hidden while the central 44 px remains available. The bright marks and all three choices stay visible. Use Expand to inspect the whole stand. Below 512 px or 416 px of available content the stacked fallback can still scroll. The unchanged 320 × 568 portrait has 43.928 px of horizontal ownership at 1×.

## Replay

From the repository root, with Python and Pillow, run `python -B game/qa/giltbarb_skiff.py verify`. It reconstructs [the report](report.json) from [the samples](samples.json.gz), checks projections and actual choices, compares the two engines, and checks dimensions and digests of all 30 photo pairs. The photos named `inset-1` and `inset-2` show the 47 px stress case with both notices and the journal return.

For new captures use Playwright with Chrome and separate local builds of Slingpost and Giltbarb. Use a fresh scratch folder for every comparison. The seal command replaces the evidence here.

```powershell
python -B game/qa/giltbarb_skiff.py before --url http://127.0.0.1:5081 --folder .local-check/skiff-replay
python -B game/qa/giltbarb_skiff.py after --url http://127.0.0.1:7283 --folder .local-check/skiff-replay
python -B game/qa/giltbarb_skiff.py seal --folder .local-check/skiff-replay
python -B game/qa/giltbarb_skiff.py live --url http://127.0.0.1:7283
```

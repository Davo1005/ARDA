# Opal Viaduct · Private toolbar trials

**Try the trim rule across the remaining eligible detours before release.** At 320 × 568 both candidate layouts recover 50 CSS px for the scene. Trimming the three final actions keeps the eleven controls in their current order and leaves the other button widths alone. Equal columns put the two long destinations on the same row, but also make the Field journal label wrap. Neither layout was applied to the game.

| Touch viewport | Published height | Trim | Equal columns |
|---|---:|---:|---:|
| 320 × 568 | 71.16 | 121.16 | 121.16 |
| 340 × 640 | 162.83 | 212.83 | 212.83 |
| 360 × 640 | 210.83 | 212.83 | 212.83 |
| 390 × 844 | 407.83 | 407.83 | 407.83 |

These are frame heights in CSS px on **Broken span** with the initial journal count. A separate text-width check substituted 11/11 in the local page. At 360 × 640 that extra digit pushed the published view down to 162.83 px. Both trials retained 212.83 px. The substitution changed only the counter text during measurement. It did not award journal progress.

All eleven toolbar actions had at least 44 × 44 px of space with no measured overlap, clipped labels or obscured centre points. Tapping Footpath chart and returning restored the same view. At 320, Expand retained a 454 px frame and Exit returned to the lobby. The 390 px test lies outside the CSS condition and stayed unchanged.

## Compare the 320 px views

| Local page style | 1× | 2× |
|---|---|---|
| Published | [Original](after-original-1x.jpg) | [Original](after-original-2x.jpg) |
| Trim | [Trim](after-trim-1x.jpg) | [Trim](after-trim-2x.jpg) |
| Equal columns | [Columns](after-columns-1x.jpg) | [Columns](after-columns-2x.jpg) |

The same local stylesheet was applied to both editions on isolated pages. In the [matching canvas samples](comparison.json), both trials increase the drawing height from 69 to 119 px. All eight washers register changed pixels. At 1× seven of the eight centre colours remain unchanged across the art update, up from four. At 2× all eight remain unchanged, up from five. The lower plate still has one mixed centre sample at 1×. Expand remains the clearest option.

The proposed trim rule uses a 4 px toolbar gap, a 4 px bottom margin and 2 px of inline padding on Save postcard, Field journal and Exit. Both trials require a coarse pointer at most 360 px wide and 650 px tall, the non-expanded panel, a platform sign, a second destination and a walk button. The exact rules are in the [comparison](comparison.json). Other sectors, real phones, different text scales, landscape and localization still need testing.

## Reproduction

The [trial driver](../../../../qa/rivetmark_pocket.py) uses the revisions recorded in the [public tour](../story/README.md). Run from the repository root with Playwright, Chrome and Pillow. The last command checks the [compressed observations](trials.json.gz), both rules and six photo pairs offline with Python and Pillow.

```text
python -B game/qa/rivetmark_pocket.py capture .local-check/rivetmark-tour --before http://127.0.0.1:5081 --after http://127.0.0.1:7275
python -B game/qa/rivetmark_pocket.py verify
```

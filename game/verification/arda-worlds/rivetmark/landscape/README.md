# Outpost signs on landscape touch screens · private trial

In Reedline Conservatory, visit the front line, the crossing and then the outpost. Select **Crew mark**, then **Nursery lamp**. The current landscape layout can push the walking hint below the visible area. The trial shortens the toolbar gaps, keeps the clue at 14 px and uses two columns for an open journal. Only the list needs scrolling. The experiment injects CSS only in a private Chrome page. It changes no published assets.

| Touch viewport | Regular overflow before → trial | With journal before → trial | Trial scene heights, regular / journal |
| --- | ---: | ---: | ---: |
| [740 × 360](trial-740-crew.jpg) | 66 → 0 | 137 → 0 | 93.5 / 93.5 |
| [844 × 390](trial-844-crew.jpg) | 37 → 0 | 107 → 0 | 123.5 / 171.5 |
| [915 × 412](trial-915-crew.jpg) | 18 → 0 | 38 → 0 | 145.5 / 193.5 |

Measurements use CSS pixels. At 844 × 390, compare the [original crew clue](before-844-crew.jpg) and [trial](trial-844-crew.jpg), [original lamp](before-844-lamp.jpg) and [trial](trial-844-lamp.jpg), or [original journal](before-844-journal.jpg) and [trial](trial-844-journal.jpg). The 320 × 568 portrait control retained its previous layout.

The [driver](../../../../qa/rivetmark_landscape.py) replays 11 states per viewport in muted Chrome using emulated taps. It measures both signs, 2×, expansion, collapse, return to 1×, journal open and closed on both sides and return. The trial brings the expanded postcard control from 38 to 44 px tall. It retains the same poses. The [results](report.json) include the CSS, measured rectangles and photo hashes. Journal checks select All places, Guided walks, Landmarks and All places again. An emulated upward swipe moved the list by 45 px at each landscape size while the dialog stayed still. The driver also scrolls the list to its end and back through the DOM and checks that the surrounding dialog stays put.

All six expanded postcards matched the source pixels and the Reed cuttings caption. Each pair also matched byte for byte, so the archive keeps one copy for [740](expanded-740.png), [844](expanded-844.png) and [915](expanded-915.png).

**Recommendation.** Try the two-column journal and compact toolbar in a separate release. Keep the inner list scrollable. The [smallest landscape journal](trial-740-journal.jpg) leaves only 93.5 px for the list, so the player has to scroll to reach its entries. Test all 24 worlds, longer text, physical touch scrolling, safe areas and transient messages before shipping. This CSS uses the existing next sign button as its condition. It could affect other worlds that show the same control.

## Repeat

Run from the repository root with Python and Pillow. Capture additionally requires Playwright and Chrome. Supply a Rivetmark publication. Seal replaces the trial evidence.

```sh
python -B game/qa/rivetmark_landscape.py verify
python -B game/qa/rivetmark_landscape.py capture --url http://127.0.0.1:7275 --scratch .local-check/rivetmark-layout/landscape-repeat
python -B game/qa/rivetmark_landscape.py seal --scratch .local-check/rivetmark-layout/landscape-repeat
```

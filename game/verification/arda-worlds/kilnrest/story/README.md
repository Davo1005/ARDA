# Glaze Circuit · Keep the controls in view

The repair used to put controls below the window. At 1120 × 790 the standard repair canvas now gives 61 px to the footer. On narrow touch screens the journal leaves room for movement and Expand stays clear of the bowl.

| View | Wakebend | Kilnrest |
| --- | --- | --- |
| Take shard at 900 px | [Before](before-fit-webgl-900-closed-2-shard.jpg) | [After](after-fit-webgl-900-closed-2-shard.jpg) |
| Repair with journal | [Before](before-fit-webgl-1120-all-2-repair.jpg) | [After](after-fit-webgl-1120-all-2-repair.jpg) |
| Repair with simulated cutouts at 400 × 320 | [Before](before-rotate-400-1-all-2-repair.jpg) | [After](after-rotate-400-1-all-2-repair.jpg) |
| Sow seeds on landscape touch | [Before](before-rotate-568-0-all-2-grow.jpg) | [After](after-rotate-568-0-all-2-grow.jpg) |

## What passed

* WebGL and Canvas ran both orders of Take shard and Find gold, Check stamp, Fit leaves, Sow seeds, Before and After, movement, reset, three returns and reopening. The keyboard and emulated touch journeys covered 108 paired stops.
* All 32 downloaded postcards matched the rendered view and caption checks, including eight captured in the click handler. Twenty-eight matched the previous PNG bytes. The four ordinary desktop repair cards changed with the canvas from 1044 × 628 to 1044 × 567. See the [first repair frame](after-webgl-1120-repair-2.png).
* Across 920 layout pairs, 428 desktop and 48 touch cases stopped scrolling. All expanded sizes stayed unchanged. A separate WebGL rotation sweep removed scrolling and restored control access in all 240 cases at 400, 420, 470, 568 and 699 px wide by 320 px tall. This included both journal states, with and without simulated 44 px side and 21 px bottom insets. All 4,010 sampled touch targets there measured at least 44 × 44 CSS px.
* In 564 repaired or planted views the recorded lens projected 112 bowl vertices inside the frame. Minimum clearance was 9.383 CSS px for the profile and 11.663 for the rim. The profile bounds cleared the overlay controls.

The main capture used port 7302. The final change moves Expand for touch landscape under 568 px with an open journal. The entire rotation sweep was repeated on 7303. The main capture has no landscape touch widths under 568 px. Chrome emulation does not certify physical devices.

## Replay

Use Python 3.10+, Pillow, Playwright and Chrome from the repository root. The [summary and photo hashes](tour.json) reference the [compressed measurements](layouts.json.gz). Offline verification checks both archives and all 63 photo pairs.

```sh
python -B game/qa/kilnrest_story.py verify
```

For a new comparison, point before at a running Wakebend build and after at Kilnrest. Seal replaces this evidence.

```sh
python -B game/qa/kilnrest_story.py before --url http://127.0.0.1:5081
python -B game/qa/kilnrest_story.py after --url http://127.0.0.1:7303
python -B game/qa/kilnrest_story.py seal
```

Once both player ports serve Kilnrest, replay the WebGL journey with the following calls.

```python
import sys
sys.path.insert(0, "game/qa")
import kilnrest_story as story
print(story.live("http://127.0.0.1:5081", True, ".local-check/kilnrest-story/live-touch"))
print(story.live("http://127.0.0.1:5080", False, ".local-check/kilnrest-story/live-keyboard"))
```

# Hemline · Two destinations on a narrow screen

The two signs with both a second destination and a detour walk are in Opal Viaduct and Frostwheel. These visits previously wrapped the final toolbar actions. The shipped change trims the spaces around three buttons for coarse pointers up to 360 × 650 CSS px when the platform, second destination and walk controls are present. Button text, locations and clues remain the same.

| Opal Viaduct | Before | After | Height gained with an empty journal |
|---|---|---|---:|
| 320 × 568 | [71 px](before-crew-320.jpg) | [121 px](after-crew-320.jpg) | 50 px |
| 360 × 640 | [Original](before-crew-360.jpg) | [Compact](after-crew-360.jpg) | 2 px |
| 390 × 844 | [Original](before-crew-390.jpg) | [Control](after-crew-390.jpg) | 0 px |

[Original postcard](before-crew.png) · [New postcard](after-crew.png) · [Paired heights and photo hashes](report.json) · [Live results](live.json)

The [earlier sign sweep](../../rivetmark/layout/README.md) identifies the eligible worlds. In 176 paired visits we compared the pose, text and return path. The 107 sign observations also include separate measurements with simulated full journal text and a temporary save message. No achievements were granted. All those controls fit and passed centre hit tests with at least 44 × 44 CSS px. At 360 px a full count gains 50 px. Frostwheel’s ordinary 320 px views gain 38.27 to 50 px. At 340 × 640 both worlds gain 50 px. The 69 remaining states retain their frame height. At 320 px we also downloaded the actual card, zoomed, expanded the view, collapsed it, visited the next sign and returned.

## Top inset experiment

[Eight views at three simulated insets](edges.json) compare Hemline with a browser-only padding rule. With zero inset the rule preserves the frame. The first button normally begins 21 to 21.4 px below the screen edge. With a forced top inset of 24 or 44 px this would leave part of the target inside the reserved area. The trial places the first button at least one pixel inside the safe area at a cost of 4 or 24 px of view height. This only probes the ordinary Crew view in Chrome. Repeat with messages, the journal and physical devices before adopting the rule.

## Repeat

From the repository root run `python -B game/qa/hemline_pocket.py verify` for the stored measurements. To record again with Chrome, Python Playwright and Pillow, use separate Rivetmark and Hemline servers. The last two commands replace the archived evidence.

```sh
python -B game/qa/hemline_pocket.py http://127.0.0.1:7270 .local-check/hemline-phone/before
python -B game/qa/hemline_pocket.py http://127.0.0.1:7274 .local-check/hemline-phone/after
python -B game/qa/hemline_pocket.py edges --url http://127.0.0.1:7274
python -B game/qa/hemline_pocket.py seal .local-check/hemline-phone
```

# Tideglass Works · Ferryman in Explore

[Frame differences](comparison.json) · [Capture and check](../../../../qa/tuglight_ferry.py)

**The water carriers move in the world.** The two outer flasks float towards the middle flask as their towlines shorten and wakes spread. After the pair arrives, choosing “Check seals” keeps the same scene on both screens.

| Explore viewport | Ready | Sailing | Safe |
| --- | --- | --- | --- |
| Desktop, 1,120 × 790 | [Load](1120-ready.png) | [Underway](1120-sail.png) | [Delivered](1120-safe.png) |
| Touch, 320 × 568 | [Load](320-ready.png) | [Underway](320-sail.png) | [Delivered](320-safe.png) |

The driver follows the [Ferryman route](../../../../qa/ferryman_tour_check.py) through the real Explore controls and records the actual scene canvas immediately after rendering. It never injects a travel value. All frames use the same magnified camera at (3, 1.21, −37) and yaw −3.093629 rad. The interface and ferry badge are outside this canvas.

| Native canvas | Ready → sailing | Sailing → safe | Ready → safe | Tow complete → safe |
| --- | ---: | ---: | ---: | ---: |
| 1,044 × 552 | 31,919 | 14,770 | 26,487 | 0 |
| 288 × 141 | 2,283 | 1,116 | 1,898 | 0 |

Counts are pixels where at least one RGB channel changed. Sailing was sampled at 45.43% and 45.28% progress respectively. This check used normal motion and Chrome touch emulation. The captures confirm visible movement in these views. They do not measure every renderer or physical phone.

Python with Pillow and Playwright can verify the stored frames. For a fresh capture, supply the URL of the matching publication and installed Chrome.

```powershell
$script = 'game/qa/tuglight_ferry.py'
python -B -X utf8 $script verify game/verification/arda-worlds/tuglight/ferry
python -B -X utf8 $script capture .local-check/tuglight-ferry-repeat --url http://127.0.0.1:7252
```

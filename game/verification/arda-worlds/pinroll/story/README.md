# Resonance · Beat the loop

Open [Resonance](http://127.0.0.1:5081/?world=rio-de-janeiro) and choose **Beat the loop**. Follow the five pale pins from left to right on the small barrel beside the red crank. The pin heights give the musicians’ call. The [machine relay](after-machine-320.jpg) repeats four teeth at one height and leaves a fifth socket empty.

Follow **Radio lane → Speaker bank → Carrier loop → Centre strip → Send call**. At [pin 2](after-pin2-320.jpg), compare the second pin with the first. Continue with **Higher → Lower → Higher → Lower**. A [miss](after-miss2-320.jpg) offers **Retry pin** or **Read pins**. The [last note](after-pin5-320.jpg) sends the call to the square. From the [delivered message](after-sent-320.jpg), try **See relay** or **Play again**.

## The player’s view

The table counts changed pixels inside the rectangle around the five pins in the downloaded postcards. A strong change is at least 32 levels in any RGB channel. The region includes the dark sockets and windings. These counts measure the whole patch. See the [individual pin checks](../heads/) for each head and both faces.

| View | Saved scene size | 1× changed / strong | 2× changed / strong |
| --- | --- | --- | --- |
| WebGL touch | 288 × 136 | [Before](before-webgl-wide-320.png) → [155 / 99](after-webgl-wide-320.png) | [Before](before-webgl-crew-320.png) → [493 / 380](after-webgl-crew-320.png) |
| Canvas touch | 288 × 136 | [Before](before-canvas-wide-320.png) → [84 / 82](after-canvas-wide-320.png) | [Before](before-canvas-crew-320.png) → [418 / 397](after-canvas-crew-320.png) |
| WebGL keyboard | 1044 × 628 | [Before](before-webgl-wide-1120.png) → [2,140 / 1,867](after-webgl-wide-1120.png) | [Before](before-webgl-crew-1120.png) → [7,808 / 7,138](after-webgl-crew-1120.png) |

The 1× WebGL background also varies on repeats of the same build. The repeat changed 160 pixels at [320](repeat-webgl-wide-320.png) and 448 at [1120](repeat-webgl-wide-1120.png). All pixels inside the projected pin rectangle matched. At 2× the whole WebGL card scene matched on repeat. The [speaker bank postcard](after-webgl-sent-320.png) matched across builds and on repeat.

## Checks and limits

Each build ran the [Downbeat story](../../../../qa/downbeat_tour_check.py) with keyboard at 1120 × 790 and Chrome touch emulation at 320 × 568, using WebGL and Canvas. The [record](tour.json) includes 140 paired visits, 24 screenshot pairs and seven matched postcard pairs. Each postcard retained the captured scene and correct caption. The artwork and challenge use static visual clues. Mute and volume values stayed unchanged in the extra walks. Chrome was launched muted for the checks, so these results do not establish audible playback.

- Each of the four tours starts with a 1× return and then saves a 2× origin. Both camera restores matched, including the zoom setting. The tour reviews the pins after a miss, retries each of the four comparisons, delivers twice, revisits the relay and replays the call.
- The scripted camera test covers 15 views per run including the manual 1× radio view. Eight additional walks per build use a held W key or a held forward touch. Each goes at least one metre before release. The 2× close-up drops the lens 0.5 m, and walking resumes at floor height. The settled pose and both return positions were checked.
- All recorded choice labels, camera and screen geometry, reachable button centres and visible clue lines match. The 320 view needs no panel scroll and each touch choice has at least 44 px per side. On desktop, single-choice screens retain 57–76 px of vertical overflow on 14 visits per run. The choice remains accessible, while the footer may require scrolling. No physical phone was used.

## Repeat the checks

From the repository root, run `python -B game/qa/pinroll_story.py verify` with Python and Pillow. It validates the recorded visits, walks and images and recomputes the differences from PNGs. To refresh, use Python Playwright and Chrome with Waystitch and Pinroll served separately. The seal command replaces the archived evidence. The live command runs both input methods against the recorded Pinroll route.

```powershell
python -B game/qa/pinroll_story.py before --url http://127.0.0.1:5081
python -B game/qa/pinroll_story.py after --url http://127.0.0.1:7287
python -B game/qa/pinroll_story.py seal
python -B game/qa/pinroll_story.py live --url http://127.0.0.1:7287
```

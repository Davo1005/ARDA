# Resonance · Read the five pins

[Play the silent exercise](index.html) or [return to the comparisons](../index.html). Find the marked head, then choose whether it sits higher or lower than the one immediately to its left. A wrong answer holds your place. Four correct comparisons light the fifth lamp. Change sides, switch zoom or toggle **Մինչև** at any point. In the main game use **Beat the loop**.

The musicians' call travels left to right on both faces of the drum. Clear gaps between the pins distinguish its uneven rhythm from the AI relay's four level pulses. The rear crank now points up so the raised plaque beside it leaves the red grip visible. The dark seats on the drum separate the ivory dots from the windings.

## Comparing the views

[Measured contributions](report.json) come from two intact renders per build and a separate browser run for each omitted head or crank grip. The comparison keeps the bases and seats. It removes a head together with its glint, or the red grip with its glint. Each mask counts pixels changed by at least 32 on any colour channel. Distances are between the nearest qualifying pixel centres of the fifth head and grip. The retained [mask values](masks.json.gz) also include differences below the threshold.

| WebGL AA 288 × 136 | Earlier five counts | Current five counts | Grip before → after | Nearest centres |
| --- | --- | --- | ---: | ---: |
| [Front](before-smooth-288-front-1.webp) → [1×](after-smooth-288-front-1.webp) | 6, 7, 6, 8, 6 | 16, 15, 15, 16, 15 | 8 → 21 | 4.00 px |
| [Front](before-smooth-288-front-2.webp) → [2×](after-smooth-288-front-2.webp) | 26, 25, 24, 26, 24 | 52, 53, 55, 51, 54 | 35 → 75 | 7.00 px |
| [Reverse](before-smooth-288-back-1.webp) → [1×](after-smooth-288-back-1.webp) | 6, 4, 6, 5, 5 | 13, 11, 14, 12, 12 | 0 → 18 | 9.06 px |
| [Reverse](before-smooth-288-back-2.webp) → [2×](after-smooth-288-back-2.webp) | 22, 22, 23, 21, 22 | 48, 45, 48, 44, 46 | 0 → 68 | 17.03 px |

All five pixel counts increased in each of 16 settings. All 32 sets of projected centres preserved the order and the higher, lower, higher, lower pattern. The [original experiment](../../waystitch/pins/README.md) enlarged each head without a dark seat. Here the final art also adds a collar and glint. The comparison measures visible area. A player study would be needed to measure how often people read the notes correctly.

The [browser test](browser.json) uses the positions measured for each image to drive the exercise. At each of four widths it checks all 16 settings on both builds, one incorrect answer followed by the right answer at each step, the completion state and replay.

```powershell
python -B game/qa/pinroll_heads.py verify
python -B game/qa/pinroll_quiz.py
```

To refresh the recorded evidence, host the older build and Pinroll separately and run the following in an isolated checkout. The quiz test rebuilds its guide data from the captured centres.

```powershell
python -B game/qa/pinroll_heads.py capture --before http://127.0.0.1:5081 --after http://127.0.0.1:7287
python -B game/qa/pinroll_quiz.py
```

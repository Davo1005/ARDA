# Resonance · The five radio pins

Start [Resonance](http://127.0.0.1:5081/?world=rio-de-janeiro) and choose **Beat the loop → Radio lane → Speaker bank → Carrier loop → Centre strip → Send call**. Read the pale pin heads from left to right, ending at the crank. The human call goes higher, lower, higher, lower. The [four identical pulses](downbeat-320-machine.jpg) belong to the machine.

The [current tour](report.json) covers 35 visits per input including four wrong answers, retries and both returns. Compare the [small radio](downbeat-320-crew.jpg), [second pin](downbeat-320-pin2.jpg), [miss](downbeat-320-miss2.jpg) and [successful call](downbeat-320-sent.jpg). Both keyboard and emulated touch passed.

## Visibility experiment

All five heads are present. At 1× on a 288 × 136 test canvas, each contributes only six to eight strongly changed pixels. A browser-only trial increased the disk radius from 0.037 to 0.049 in panel coordinates, retaining all five centres and the spacing. The shipped game still uses 0.037.

| 288 × 136 | Current | Trial | Pixels per head, current → trial |
| --- | --- | --- | --- |
| 1× | [Radio](smooth-288-wide-all.webp) | [Larger heads](trial-smooth-288-wide-all.webp) | 6, 7, 6, 8, 6 → 12, 11, 14, 12, 13 |
| 2× | [Radio](smooth-288-all.webp) | [Larger heads](trial-smooth-288-all.webp) | 26, 25, 24, 26, 24 → 46, 46, 46, 44, 47 |

The [probe](../../../../qa/waystitch_pins.py) omits a single pale head at a time. It counts pixels that change by 32 or more on at least one RGB channel. It repeats both intact renders and checks the camera at ground height for 1× and −0.5 m for 2×. All eight views had a larger count at every head. This measures contrast area. It leaves recognition, spacing against the crank, surface depth, cost and play checks for the next pass.

## Next task

Test the larger heads with dark collars that keep the near end clear of the crank. Preserve the music box, the higher and lower sequence, the four-tooth loop and the empty fifth socket. Check both radio faces, side views, the two zoom levels and the Five beats atlas plate. Keep the actual sound choice with the player.

Run `python -B game/qa/waystitch_pins.py verify` to check the saved study. To replace the archive in a clean checkout with Waystitch running, use the following commands.

```powershell
python -B game/qa/downbeat_tour_check.py http://127.0.0.1:5081 .local-check/pin-tour
python -B game/qa/waystitch_pins.py capture --url http://127.0.0.1:5081 --folder .local-check/pin-tour
```

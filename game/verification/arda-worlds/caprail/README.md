# Caprail · Spindle Quay stair landing

[Հայերեն դիտիչ](index.html) · [Before and after](views/README.md) · [Movement and timings](traces/README.md) · [24-world comparisons](checks/README.md) · [Extra clocks](sweep/comparison.json)

At the eastern workshop a bot could turn its head while its feet were still moving toward the wall. The old steering rule could accept a corner up to 75 mm early. It missed an approaching runner who still had enough sideways speed to slide into the wall. Watch Cyan 4 and Amber 2 in the viewer. Select 16 or 36 ms and advance from the shortened step to the next long stride. The first pair matches and the second shows the effect of braking.

[BotRoute](../../../work/full-game/PrismYard.Server/BotRoute.cs) now checks the remaining distance and how much movement the bot will carry through the turn. It releases movement input for one update when the projected stride is blocked and checks again on the next update. It keeps the target, viewing direction and plan. [Player](../../../work/full-game/PrismYard.Server/Player.cs) exposes the current walking velocity internally. [MovementPhysics](../../../work/full-game/PrismYard.Server/Worlds/MovementPhysics.cs) supplies the same speed and acceleration values as before. The game still uses its normal braking, floor and collision rules.

## Results and limits

| Replay | What changed |
|---|---|
| 2,048 main visits | All recorded results and planned cells match. The fixed 60 Hz eastern reference also matches at 20,554 steps. |
| 3,456 interval variations | 906 wall contacts across 532 visits fell to zero. 74 finished earlier, 3,106 tied, 276 finished up to 335 ms later. |
| 512 visits replacing every 71 ms with 90 ms | All 538 contacts cleared. The 256 east visits took 5–335 ms longer. All western visits matched. |
| 8,192 visits with 16 different clocks | All 3,140 previously affected visits cleared. All 5,052 previously clear visits kept their arrival times. |

These sets overlap. For the last row, [Sailframe](sweep/before.json.gz) and [Caprail](sweep/after.json.gz) use both lofts, both headings, 16 starting seats and all eight starting offsets. Only the second duration in the repeated sequence of 3, 71, 36, 100, 5, 43, 2 and 56 ms changes. This includes the original 71 ms case and all 512 visits at 90 ms. The 5,536 old contacts were at walls 20 and 22, rail 26 and block 40. The last accounted for 18, including C5 approaching the low wall at step 268 with 16 ms and phase 3. The plans matched on every run. In 20 previously clear runs, the only recorded difference was less than 0.018 mm in the final distance to the goal.

In that wider check 334 visits finished earlier, 6,116 tied and 1,742 finished later. With **100 ms, C5, phase zero**, looking along the route, the bot used to hit walls 20 and 22. It now arrives cleanly in 21,289 ms, up from 20,644 ms. Keep this 645 ms delay as a follow-up. The four CPU passes measured an extra 9.30 µs of steering per east visit at 60 Hz and 35.61 µs with 90 ms substitutions. No managed allocations occurred during steering. Timing covers local simulation on one machine.

The 24-world checks retained all 2,368 fixed visits, 384 pursuits, 3,072 opening races, 2,211,840 moving sight decisions and 9,356 additional route controls. Six existing pursuit contacts outside Spindle Quay remain. The workshop ramps, rain boundary, cover, player controls and saved audio preferences are unchanged. Ambient sound and footsteps start silent on a fresh profile.

## Recheck on another computer

From the repository root with Python 3.10+ and .NET 10 SDK, run the first command to build a temporary game and replay the main, varied and wider sets. To test an existing publication instead, append the directory containing `PrismYard.Server.dll`. The last two commands check saved results with Python alone.

```powershell
python -B game/qa/caprail_smoke.py
python -B game/qa/caprail_smoke.py --verify
python -B game/qa/caprail_trace.py verify
```

Use the [movement procedure](traces/README.md) to reconstruct the two releases. To regenerate the wider evidence with those same assemblies, run `python -B game/qa/caprail_smoke.py .local-check/caprail-live --before .local-check/sailframe-live`. [Photo checks](views/README.md) include 28 pairs in WebGL and Canvas and the offline viewer at two sizes.

The [clean build](portable.json) used 1,319 tracked inputs. The [installed release](release.json) retained all 24 map revisions and 1,237 web files. Each port served 1,145 checked assets. The [atlas](atlas.json) retains Sailframe's historical comparison and poses. Its `after` identifiers apply to both releases here. The [two live walks](live.json) reached Market ramp, Stitched sail and Quay landing on keyboard and emulated touch, with checkpoint resume, reload and replay.

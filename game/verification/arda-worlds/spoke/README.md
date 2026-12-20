# Spoke · Frostwheel market stairs

[Հայերեն դիտիչ](index.html) · [Photo guide](views/README.md) · [Four builds and CPU measurements](traces/README.md) · [Extended trials](intervals/comparison.json) · [24-world controls](checks/README.md)

At the market stairs the Amber runner used to begin turning, turn back towards the ledge and then try the exit again. Open the comparison at step 159. The two runners are in the same place. At 160 they look in different directions. By 165 only the new runner is facing down the lane. At step 284 it has arrived, while the previous runner is still 422 mm from the goal.

## Why the exit changed

The bot follows a raised edge with a safe offset. It can start steering back to the exit when the distance along the edge falls below 75 mm. In the 99/54 ms trial A2's momentum then carried it beyond that band. Reapplying the old offset on updates 160–163 cost six updates at the turn.

The [steering change](../../../work/full-game/PrismYard.Server/BotRoute.cs) keeps aiming for a clear exit once the bot is alongside it, on the open side and still more than 150 mm off the line. It uses the existing walkability test and keeps the same target cell. The rise side and small offsets keep their earlier behaviour. Entry speed, player physics, collision radius and map geometry are unchanged.

A2 now selects the next straight at 6,469 ms instead of 6,647 ms. It reaches the goal in **11,169 ms**, 102 ms earlier than Caprail. The 99/54 ms Cyan run stays at 13,673 ms. On the original 100/56 ms clock C2 retains its 632 ms gain. Four local timing runs measured an extra 0.541 µs of steering per 99/54 ms Amber visit with zero managed allocations during steering.

## How much changed

* All 4,736 main trials match Caprail, including trajectories, plans and arrival times. Of the original 2,992 variations, 49 finish earlier and the rest tie. Compared with the older Typebar release, 21 of the 32 former late arrivals still finish up to 45 ms later. Keep A2 at 94/60 ms, phase zero, as a follow-up.
* The [extended replay](../../../qa/spoke_smoke.py) covers 25,344 visits. Both runners use two headings and all eight phases of the repeating clock. Vary the fourth step from 79–100 ms and the eighth from 40–75 ms in one-millisecond increments. Keep the other six at 3, 71, 36, 5, 43 and 2 ms in order. This set **includes** the original 2,992 variations.
* [Before](intervals/before.json.gz) and [after](intervals/after.json.gz), both teams reached the same planned goals with no wall contacts, axis corrections or airborne steps. All 12,672 C2 visits match exactly. A2 completed 106 visits 100–208 ms earlier, split equally between fixed and following gaze. Another 60 A2 records changed without affecting the finish time. No visit finished later than Caprail.
* All 24 worlds kept their 2,368 fixed visits, 384 pursuits, 3,072 opening races and 2,211,840 moving sight decisions. Six existing pursuit contacts outside Frostwheel remain. The [Spindle Quay checks](../caprail/README.md) also matched across the main, varied and extended loft trials. Ambient sound and footsteps start silent and respect saved settings.

## Recheck on another computer

Use Python 3.10+ and the .NET 10 SDK at the repository root. The first command publishes a temporary game and replays the standard and extended sets. It also accepts an existing publication directory. The last two commands verify the archives with Python alone.

```powershell
python -B game/qa/spoke_smoke.py
python -B game/qa/spoke_smoke.py --verify
python -B game/qa/spoke_trace.py verify
```

To rebuild the interval archive from the same publications used in the [movement study](traces/README.md#reproduce), run `python -B game/qa/spoke_smoke.py .local-check/spoke-live --before .local-check/caprail-live`. The script checks the 2,992 common records and their assembly identities before writing the new archives.

The [clean launch](portable.json) used 1,319 tracked inputs. The [installed release](release.json) retained all 24 revisions and 1,237 uncompressed web files. Both ports served all 1,145 checked assets. The inherited [atlas](atlas.json) preserves the original photo comparisons. Its `after` identifiers apply to both builds. The [live walks](live.json) covered Market aisle, Workshop lane, Repair stand and Delivery yard with keyboard and emulated touch, including resume, reload and replay.

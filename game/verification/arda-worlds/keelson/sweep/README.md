# Spindle Quay · Two approaches to wall 40

[Results](comparison.json) · [Replay driver](../../../../qa/keelson_sweep.py) · [Fallboard single changes](before-dense.json.gz) · [Keelson changes](changes.json.gz)

**All 244 recorded touches of wall 40 clear on Keelson.** Of those visits, 220 also finish earlier and 24 keep their arrival times. Another 224 previously clear visits arrive earlier. These figures describe the 25,600 single-interval checks below. They cover two specific clocks and a single starting seat.

## Contact positions

Cyan 5 follows the route to the eastern sailmaker’s loft on the clock 3, 99, 36, 100, 5, 43, 2, 56 ms or the same clock with 100 ms in place of 99. The clock repeats from one of eight starting phases. In each case, change one interval at step *reference − phase*. Steps start at zero. Each visit runs once facing the direction of travel and once holding a fixed aim.

The [Windlass checks](../../windlass/sweep/README.md) had retained 20 wall contacts. On the 100 ms clock at reference 199, changing the interval to 16 ms caused 16 contacts across all phases. On the 99 ms clock at reference 209, changing to 70 ms caused four contacts in phases 2 and 3. Fallboard reproduces those records.

The wider test covers every duration from 1 to 100 ms at references 198, 199, 200, 201, 207, 208, 209 and 210. It captures **244 wall contacts** on Fallboard, including the original 20. Each affected visit touches the wall once.

| Second interval | Reference step | Replacements yielding a contact on Fallboard | Affected visits |
|---:|---:|---|---:|
| 99 | 199 | 19–21 ms | 12 |
| 99 | 201 | 61–63 ms | 12 |
| 99 | 207 | 17–21 ms | 44 |
| 99 | 209 | 61–63, 66, 67, 70 ms | 36 |
| 99 | 210 | 3, 4, 7 ms | 12 |
| 100 | 199 | 16–18 ms | 48 |
| 100 | 201 | 59–62 ms | 64 |
| 100 | 207 | 17 ms | 16 |

The player moves along X first and Z second. Accounting for the player’s 450 mm radius, the wall stops the X move at 11.6 m or the Z move at 3.64995 m. The verifier checks each event against its start position, the correct wall face and the interval clock. At navigation index 75, 104 visits touch the Z face during a 99 or 100 ms update. At index 76, 140 visits touch the wall during a 36 ms update, 68 on X and 72 on Z. The original 20 cover only the Z face.

## Controls and prior delays

| Replay | Visits | Earlier | Same time | Later | Contacts before | Contacts after |
|---|---:|---:|---:|---:|---:|---:|
| Full eastern loft, repeating intervals | 25,600 | 0 | 25,600 | 0 | 0 | 0 |
| Both lofts, four original clocks | 2,048 | 0 | 2,048 | 0 | 0 | 0 |
| Historical replacements | 3,456 | 0 | 3,456 | 0 | 0 | 0 |
| Windlass Cyan 5 probes | 8,640 | 40 | 8,600 | 0 | 20 | 0 |
| Wider Cyan 5 single changes | 25,600 | 444 | 25,156 | 0 | 244 | 0 |

The wider set contains 1,920 visits already covered by Windlass, including all 20 of its original wall touches. Of the 23,680 additional runs, 404 finish earlier. All 256 unchanged intervals in the wider set reproduce the corresponding repeating clocks. On the 99 ms clock, 220 runs save 344 ms each. On the 100 ms clock, 224 save 345 ms each. The remaining 25,156 tie. Only the contact lists change for 24 of these ties.

The first three sets reproduce every recorded visit, including plans, wall counts and final distances. The full eastern grid covers every second interval from 1 through 100 ms, both teams, every seat, eight phases and both headings. The [Bluewake reference](../../breakwater/traces/before-stress.json.gz) fixes the historical replacement steps. At 60 Hz, all 20,554 movement samples on the [Keelturn tape](../../keelturn/traces/after.json.gz) match.

The 16 previously touching visits on the 100 ms clock in the Windlass set all finish 345 ms earlier. The four on the 99 ms clock keep their times. Another 24 clear visits on that clock save 344 ms, at step 199 in phases 0 and 1 or step 207 in phases 4–7 with a replacement of 16 or 43 ms.

**The 124 earlier delays relative to Eyelet remain.** They were already present in Fallboard. On the 99 ms clock, 60 visits lose one 344 ms cycle relative to Eyelet. On the 100 ms clock, 64 lose 345 ms. All 124 keep their Fallboard arrival times on Keelson. The `earlierIssues` section of [the comparison](comparison.json) lists the three times and clock parameters for every prior delay and retained contact.

## Local CPU timings

[Four fresh processes](bench.json.gz) ran on logical CPU 4 in Fallboard, Keelson, Keelson, Fallboard order with tiered compilation disabled. Each warmed up four times and recorded 13 rounds. The standard batches visit all 16 seats. Two additional batches repeat specific Cyan 5 visits 16 times, following movement. The numbers below average the two process medians for each build.

| East loft clock | Fallboard µs per visit | Keelson µs per visit | Fallboard ns per steering call | Keelson ns per steering call |
|---|---:|---:|---:|---:|
| 60 Hz | 133.381 | 130.175 | 103.828 | 101.333 |
| 71 ms | 101.232 | 104.369 | 204.921 | 211.273 |
| 90 ms | 98.641 | 101.275 | 215.755 | 221.517 |
| 100 ms | 100.422 | 101.578 | 224.250 | 226.832 |
| 100 ms, reference 199 to 16 ms, phase 0 | 120.978 | 112.959 | 246.391 | 233.870 |
| 99 ms, reference 209 to 70 ms, phase 2 | 111.785 | 114.188 | 227.666 | 232.561 |

The first direct case takes eight fewer steering calls per visit, dropping from 491 to 483. The second holds at 491. Both batches go from 16 contacts to zero. All batches allocate zero managed bytes during steering. The measured cost per visit falls in the first direct case and rises slightly in the second. These are local CPU timings for steering alone. The raw batches also store planning, movement and western controls.

## Reproduce

Python 3.10 or later can verify the saved results offline from the repository root.

```text
python -B -X utf8 game/qa/keelson_sweep.py verify
```

The verifier restores the Fallboard controls from [Windlass](../../windlass/sweep/README.md), checks the saved publication identifiers, loads the extended Fallboard records and applies full replacement rows for each Keelson difference. It recomputes trial clocks, contact counts, plan comparisons, timing summaries and digests.

A new run needs the .NET 10 SDK, Python with psutil and two Release publications with their web assets. Keep the machine idle for the timing step and select an available logical CPU in place of 4 if necessary.

```text
python -B -X utf8 game/qa/keelson_sweep.py before .local-check/fallboard-live
python -B -X utf8 game/qa/keelson_sweep.py after .local-check/keelson-live
python -B -X utf8 game/qa/keelson_sweep.py compare
python -B -X utf8 game/qa/keelson_sweep.py bench .local-check/fallboard-live .local-check/keelson-live 4
python -B -X utf8 game/qa/keelson_sweep.py seal .local-check/keelson-sweep/replay
python -B -X utf8 game/qa/keelson_sweep.py verify .local-check/keelson-sweep/replay
```

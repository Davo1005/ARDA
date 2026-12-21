# Salt Archive · The same elapsed time on uneven updates

Private movement study against Stitchrail at `56cefaa75`. All results use the server’s native walking physics. A6 leaves at 1,400 ms. When A1 resumes its route at 2,800 ms, the first eight updates last 3, 71, 36, 99, 5, 43, 2 and 54 ms, then return to 60 Hz. Both planning orders reproduce the [same motion](focus.json.gz).

## Why both passes matter

The [Stitchrail selective rule](../../stitchrail/salt/README.md) brakes at step 303, time 5,213 ms. During this hold, A6 closes to 830.83 mm on step 317. A6 resumes at 342, time 5,863 ms. The second turn reaches 783.72 mm on 358. The two intervals below 900 mm last 212.02 and 147.40 ms.

| [Private trial](comparison.json) | A6 brake → resume | Minimum gap | Time below 900 mm |
|---|---:|---:|---:|
| Stitchrail selective (`limited`) | 303 → 342 | 783.72 mm | 359.42 ms |
| Anticipate the crossing (`cross`) | 301 → 340 | 824.80 mm | 127.40 ms |
| Anticipate and wait (`wait`) | 301 → 346 | 1,039 mm | 0 |

On step 301 the heading cosine is 0.809, above the crossing cutoff of 0.4. Holding current inputs for 100 ms in a copy predicts 0.124 and a gap below 900 mm. The added check requires a slow moving A1, A6 moving at least 4.8 m/s, and the predicted turn near their shared route point. It reads no future update or input. The earlier warning clears the first pass. Extending the 650 ms cap to 750 ms only for this projected crossing clears the second. A1 still arrives at 11,796.33 ms. A6 arrives 116.67 ms later than under the selective rule.

## Equal steps or equal time?

A [separate diagnostic](clock.json.gz) forces neutral input across fixed intervals. For an intervention inside an update it splits the motion at that instant, preserving steering choices and total update time. No route planning is repeated. The controlled clock is used only in this comparison.

| Forced interval | Minimum gap on the eight-update burst |
|---|---:|
| Steps 313–352, now 5,379.67–6,029.67 ms | 369.5 mm |
| Steady clock, 5,200–5,850 ms | 803.9 mm |
| Earlier start, 5,150–5,850 ms | 960.9 mm |
| Later release, 5,200–5,950 ms | 926.7 mm |

Matching elapsed time alone still leaves an overlap. Velocity and position also changed during the burst. The adaptive trial with the longer cap clears both alternating bursts and the reversed eight-update sequence. It preserves the steady 313 → 352 visit with 960.81 mm minimum.

## Limits and replay

All 7,191 [control visits](replay.json.gz) per planning order were rerun. The additional warning changes only five of them. It preserves A1 arrivals, wall contacts, bookings and plans. It leaves the 1,202 paired clocks and 42 marker controls unchanged. Four previously overlapping visits clear. A6 can arrive 816.67 ms later when the selective rule previously issued no warning.

**Keep this private.** At the [1,300 ms steady departure](remaining.json.gz), A6 brakes at 310 and resumes at 355. The minimum on step 327 is 830.86 mm during the hold. The second pass clears at 929.39 mm. Next test warning timing before 310 without changing the steady 1,400 ms departure.

Control verification checks full endpoint digests and replays stored decisions against the Boundleaf and Stitchrail records. The focus and fixed-time studies also sample partial movement within updates. [Timing](cost.json) rotates the four policies on one logical processor over 22 trips with four warmups and 20 measured repetitions. The companion pass isolates time spent checking the follower.

Across 440 measured trips per policy, median time in the checks was 36.9 µs for Boundleaf, 61.3 µs for Stitchrail selective and 60.5 µs for the projected crossing with the longer cap. Median allocations in those checks were 21,824, 39,424 and 38,400 bytes respectively. Relative to Boundleaf, the paired median increase in whole-trip time was 10.4 µs for selective and 6.0 µs for the longer cap. This benchmark does not establish a speed improvement.

Run from the checkout. The final command verifies the archives offline.

```text
python -B game/qa/crestmail_salt.py capture .local-check/stitchrail-live .local-check/crestmail-salt
python -B game/qa/crestmail_salt.py seal .local-check/crestmail-salt
python -B game/qa/crestmail_salt.py timing .local-check/stitchrail-live .local-check/crestmail-salt
python -B game/qa/crestmail_salt.py verify
```

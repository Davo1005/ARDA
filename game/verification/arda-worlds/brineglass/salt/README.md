# Salt Archive · Releasing A6 as A1 clears the turn

Private movement checks on Daypost `176b1e316`. The [native replays](focus.json.gz) use the existing walking physics and both planning orders. These rules live only in the QA harness.

## The 1,170 ms departure

A6 brakes on step 301. [Daypost's 850 ms cap](../../daypost/salt/README.md) releases A6 at step 352. A1 still has 82.69 mm to travel toward the shared point, measured along the line from the waiting A6 to that point. This gives 876.38 mm between player centers on step 371, with 80.25 ms below the combined 900 mm diameter.

The private `progress` rule uses the route's 75 mm arrival radius. On step 353 A1 has 67.70 mm left, so A6 resumes then. The minimum becomes **919.88 mm** on 373. A6 arrives at 10,916.67 ms, one update later than with the 850 ms cap. This check runs only for Daypost's added warning and retains the lateral clearance condition and a one-second upper bound. It uses the players’ current positions.

## The delay trade-off

Each planning order repeats [335 schedules](near.json.gz). Five clocks run every 10 ms of departure time from 1,100 to 1,400 ms and every millisecond from 1,280 to 1,320 ms, counting each schedule once. All 205 in the dense range remain above 900 mm with either new rule.

| [Policy](comparison.json) | Overlaps after a warning | Overlaps without one | Previously clear visits delayed | Longest added A6 trip |
|---|---:|---:|---:|---:|
| Crestmail reference, `wait` | 16 | 234 | 0 | 0 |
| Daypost, `cap850` | 1 | 33 | 38 | 916.67 ms |
| Release by progress | 0 | 33 | 0 | 933.33 ms |
| Release by progress plus earlier entry | 0 | 4 | 0 | 1,200 ms |

Delays use Crestmail as the reference. A6 now arrives 16.67 ms earlier than that reference in all 38 previously delayed clear visits. Progress alone preserves all plans, bookings, wall contacts and A1 arrivals. It still adds time to 201 trips that previously had an overlap. The five schedules at 1,400 ms retain their old timings, including the steady 313 → 352 turn.

## Testing entry separately

The `entry` experiment tests players whose current headings differ but whose issued inputs predict parallel motion in 100 ms. It checks projected braking distance while A1 is still 1.20–1.35 m from the shared point. At 1,100 ms, the unwarned pair reaches 785.41 mm on 307. Braking at 295 raises the minimum to 1,134 mm. A6 replans at 357 and arrives 1,200 ms later. The extra warning clears 29 of 33 skipped visits but causes ten extra A6 plans per order. A1 plans, arrivals, bookings and wall contacts stay unchanged.

**Keep both trials private.** The four [remaining steady departures](entry.json) start at 1,130, 1,140, 1,150 and 1,160 ms. At 1,130 ms, A6 is moving at 4.45 m/s on step 298, below the original 4.8 m/s threshold. The heading cosine is already 0.974, so the new turning test also skips this update. At 299, A1 exceeds the speed cutoff. At 300, the lead is down to 842 mm. Next test a warning for already aligned players while they accelerate, keeping the 1,100 ms replan as a cost control.

## Checks and replay

All [7,191 historical schedules per order](replay.json.gz) were rerun, including the 1,202 paired clocks and 42 marker controls. Against Crestmail's private reference, the progress rule changes ten historical visits and the extra entry check changes five more. The rest retain their endpoints. These comparisons test changes to existing visits. Other pre-existing overlaps outside the selected crossing remain.

Copies of the native movement state sample prefixes at intervals no longer than 1/16 ms near the crossing. Endpoint checks compare those copies with actual movement. The [four entry traces](missing.json.gz) include steps 297–302. Offline verification also checks the previous Daypost controls and reconstructs unchanged visits from earlier archives.

[Timing](cost.json) rotates the four policies over 22 trips on one logical processor with four warmups and 20 measured repetitions per trip. A separate pass measures time spent checking A6.

Median check times across 440 measured trips per policy were 59.0 µs for Crestmail, 57.9 µs for Daypost, 58.25 µs for progress and 58.8 µs with the added warning. Each of the last three allocated a median of 38,400 bytes in the checks. The 95th percentiles varied from 95.8 to 204.5 µs, so the data do not establish a speed improvement.

Run from the repository root. The last command verifies the records offline.

```text
python -B game/qa/brineglass_salt.py capture .local-check/daypost-live .local-check/brineglass-salt
python -B game/qa/brineglass_salt.py seal .local-check/brineglass-salt
python -B game/qa/brineglass_salt.py timing .local-check/daypost-live .local-check/brineglass-salt
python -B game/qa/brineglass_salt.py verify
```

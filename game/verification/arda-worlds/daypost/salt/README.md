# Salt Archive · One update before the corner

Private navigation study on Crestmail `04cd2545d`. This changes no game code. [Both planning orders](focus.json.gz) give identical movement at the 1,300 ms departure even though the recorded bookings differ by order. All comparisons below use [Crestmail's private wait rule](../../crestmail/salt/README.md) as their reference.

## Why step 309 matters

A1 is moving at 0.9 m/s. At 309, A6 is already travelling at 5.43 m/s. A 100 ms copy of their issued inputs predicts parallel headings and 933.81 mm between centers. The projected crossing becomes visible at 310, when A6 has reached 5.92 m/s. Braking then still leaves the players within their combined 900 mm diameter for 211.98 ms. They are closest during the hold, on step 327.

| [Trial](comparison.json) | A6 brake → resume | During hold | After release | A6 delay |
|---|---:|---:|---:|---:|
| Prior crossing, `wait` | 310 → 355 | 830.86 mm | 929.39 mm | 0 |
| Add a 60 mm warning margin, `edge` | 309 → 354 | 953.27 mm | 946.02 mm | 0 |
| Predict braking distance, `brake` | 308 → 353 | 1,069.76 mm | 956.06 mm | 16.67 ms |
| Same prediction, 800 ms cap, `hold` | 308 → 356 | 1,069.76 mm | 1,039.07 mm | 66.67 ms |

The three alternatives check parallel motion near a shared cell. A6 must already be moving at least 4.8 m/s behind a slow A1. The braking estimate projects both positions 100 ms and adds stopping distances using velocities inferred from the final millisecond. It uses current inputs and the unit movement scale of the walking fixture. At 308 the straight prediction is 983.65 mm, but the estimated separation after braking is 834.99 mm. A1 arrives at 11,783.33 ms in all four trials. The first two yield an A6 arrival of 10,916.67 ms.

## How far the result carries

All four policies replayed [7,191 visits per order](replay.json.gz). Only ten visits per order changed, all at 1,200 and 1,300 ms. A1 arrivals, wall contacts, plans and reservations were unchanged within each order. All 1,202 paired clocks and 42 marker cases retained their endpoints. All five 1,400 ms movement traces match Crestmail, including the steady 313 → 352 turn. The 800 ms cap clears all five 1,300 ms schedules. It leaves all five 1,200 ms visits below 900 mm.

The [nearby departures](near.json.gz) cover 1,280–1,320 ms by 1 ms across five clocks. There are 205 visits in each order. The reference has 160 overlaps including 144 visits with no follower warning. Each 750 ms alternative leaves 128 overlaps. The 800 ms cap leaves 48.

A [separate 850 ms trial](release.json.gz) reuses the braking warning. It clears the 205 nearby visits, with 919.84 mm minimum. Its wider sample includes those visits and adds departure times from 1,100–1,400 ms at 10 ms spacing, for 335 distinct visits per order. Of 250 reference overlaps it clears 216. A6 arrives later in 255 visits, up to 916.67 ms later. That includes 38 of the 85 previously clear visits with up to 116.67 ms added. This extra cap only ran on the 335 visits.

**Keep this private.** At 1,170 ms, braking on 301 and releasing at 352 leaves 876.38 mm on 371 for an 80.25 ms overlap. Another 33 visits receive no warning at all. The next test should use the leader's progress at release to clear 1,170 ms and reduce avoidable holds. Keep the 1,100 ms no-warning visit as a separate entry test. It reaches 785.41 mm on 307.

## Reproduction

The driver replays native physics with each order. Copies sample movement prefixes at up to 1/16 ms spacing near the crossing and check their endpoints against live movement. The gaps describe center separation on level ground. The replay archive stores changed visits and endpoint digests. Offline verification rebuilds unchanged visits and the five 1,400 ms tapes using earlier checked-in evidence.

[Timing](cost.json) rotates the four main policies on a single logical processor. Each of 22 trips runs four warmups and 20 measured repetitions per policy. A separate pass times the accumulated checks for A6.

Across 440 measured trips per policy, median check time was 59.2 µs for the reference, 60.7 µs with the warning margin, 60.5 µs with the braking estimate and 60.7 µs with the longer hold. Median allocation for these checks was 38,400 bytes in every trial. The paired median whole-trip differences against the reference were +0.5, +1.1 and +4.7 µs. The measurements support no claim of a speed improvement.

From the repository root, run the final command alone for offline verification.

```text
python -B game/qa/daypost_salt.py capture .local-check/crestmail-live .local-check/daypost-salt
python -B game/qa/daypost_salt.py seal .local-check/daypost-salt
python -B game/qa/daypost_salt.py timing .local-check/crestmail-live .local-check/daypost-salt
python -B game/qa/daypost_salt.py verify
```

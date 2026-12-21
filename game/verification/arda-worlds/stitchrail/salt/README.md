# Salt Archive · Two passes at the same corner

**Private replay against Boundleaf at `b4dda0a90`.** A6 departs at 1,400 ms. A1 heads back to its starting point at 2,250 ms and resumes its original route at 2,800 ms. Both planning orders give the same [60 Hz traces](residual.json.gz). The first overlap occurs while A6 has neutral input, the second after A6 starts moving again. Overlap means the centers are within 900 mm.

| Test | Brake → release | First overlap | Second overlap | Closest gap | A6 delay |
|---|---:|---:|---:|---:|---:|
| Boundleaf | 316 → 352 | 191.74 ms | 147.38 ms | 783.78 mm | — |
| Earlier warning | 313 → 349 | 0 | 122.29 ms | 832.97 mm | 16.67 ms |
| Longer hold | 316 → 361 | 191.74 ms | 0 | 830.86 mm | 150 ms |
| Both changes | 313 → 358 | 0 | 0 | 1,095.61 mm | 166.67 ms |

[The original stop](../../boundleaf/salt/README.md) starts at 5,250 ms. The centers close below 900 mm from 5,324.91 through 5,516.65 ms. They separate, then A6 resumes at 5,850 ms when A1 still moves at 0.9 m/s. A second overlap runs from 6,066.23 through 6,213.60 ms and reaches its minimum on step 368. A1 arrives at 11,783.33 ms across all four tests.

## Separating warning and release

The earlier warning enlarges the projected distance allowed between A1 and the shared route point from 960 to 1,020 mm. On step 313 this distance is 972 mm. The longer hold raises the time limit from 600 to 750 ms while A1 remains near A6’s original line. Both checks use current state. No future updates enter a decision.

Keeping a 600 ms duration while braking earlier also moves the release three steps earlier. A [second experiment](matched.json.gz) keeps the release step fixed at either 352 or 358. At 352 an earlier brake alone now clears both encounters, leaving 960.81 mm at the closest approach. At 358 the original brake still leaves the first 191.74 ms overlap. [Full measurements](comparison.json) include each passage’s intervals and minimum.

## What the controls show

Each planning order has 7,191 visits. These include 1,202 paired clocks, 42 waypoint tests, both 2,640 and 2,750 ms departures and six stationary controls. The four main policies clear all 1,202 pairs. The longer hold delays A6 on 897 of them, by up to 150 ms. Combining the two changes preserves A1 arrival, route plans, cell reservations and wall contacts across the complete sample. The broader historical traffic set still contains overlaps.

A [selective follow-up](limited.json) keeps the original policy whenever it would already issue a warning. Only a warning issued by the wider check can use a 650 ms cap. On the steady 1,400 ms departure A6 brakes at 313 and releases at 352. It arrives at 10,933.33 ms, 66.67 ms later than Boundleaf. All 1,202 paired clocks and 42 marker controls retain their original arrivals. This follow-up changes the warning in five historical visits and 17 early visits per order. Its CPU cost is unmeasured.

**Next check the uneven 1,400 ms departure.** With updates of 3, 71, 36, 99, 5, 43, 2 and 54 ms after A1 turns back toward the goal, the selective cap leaves a 783.72 mm minimum on 358 after braking on 303 and releasing on 342. The combined longer hold still has 830.83 mm on 317. Compare the first approach and the later turn separately. Alternating 1/100 and 100/1 ms bursts also remain below 900 mm under the selective cap. Keep these trials out of gameplay.

## Replay

Both harnesses rerun every visit. [Main evidence](replay.json.gz) stores changes against the Boundleaf archive, with digests of the reconstructed rows. The [selective archive](limited.json.gz) checks unchanged native endpoint results and stores changed outcomes. Closest distances include repeated partial movement updates around each measured pass. The supplemental policy probes partial updates only from an advanced warning, with full coverage of the steady focus case.

The [timing pass](cost.json) rotates the four main policies on one logical processor. Each has 440 measured trips after warmup. It excludes partial movement probes and A6 continuation beyond A1 arrival. Boundleaf and the combined change took median times of 568.75 and 568.55 µs. The median paired increase was 1.65 µs, with the same median allocation. These results establish no clear speed advantage.

Run from the checkout. The final two commands verify both archives offline.

```text
python -B game/qa/stitchrail_salt.py capture .local-check/boundleaf-live .local-check/stitchrail-salt
python -B game/qa/stitchrail_salt.py seal .local-check/stitchrail-salt
python -B game/qa/stitchrail_salt_limited.py capture .local-check/boundleaf-live .local-check/stitchrail-salt
python -B game/qa/stitchrail_salt_limited.py seal .local-check/stitchrail-salt
python -B game/qa/stitchrail_salt.py timing .local-check/boundleaf-live .local-check/stitchrail-salt
python -B game/qa/stitchrail_salt.py verify
python -B game/qa/stitchrail_salt_limited.py verify
```

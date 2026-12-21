# Kiln Arcade · A6 and C7

**Keep the return private.** It closes the widest opening in [Cobaltshift](../../cobaltshift/checks/README.md#existing-exposure-at-the-starts). It also changes when Cyan reaches the deck, reversing one of 128 races. The moving-sight regression correctly rejected that change.

## Where the hits pass

A6 and C7 stand on x = 12 m, 50 m apart. The fourth cover ends at x = 12.122 m. A shot towards the right edge of C7 can pass beyond the screen. A shot back from C7 has much less room to move sideways before reaching that screen.

We compared [13 returns](comparison.json) attached to the fourth cover or the greenware board near A6. A 250 mm extension left 128 hits in the dense check. The 300 × 200 mm side extension stopped the hits but opened a mutual C5/A3 sightline. Three board placements added 100 directional sightings apiece. Only the two returns on the front of the screen closed the gap without adding a moving sightline in the sampled six seconds.

Both front returns extend 300 mm past the screen and run 100 mm along its face. The 280 mm deep version limited the longest extra bot trip to 65 ticks, compared with 168 for the 80 mm version. The wider test used that deeper return, centered at (12.222, −17.735), 400 mm across and 1.85 m high. The private copy adds one physical box and a matching six-face mesh in the existing yard material. Node checked its corners and placement. No published map or server code changed.

## Occupied rooms

| Direction | Original damaging angles | With return |
|---|---:|---:|
| A1 → C8 | 3 | 3 |
| A5 → C6 | 20 | 20 |
| A6 → C7 | 37 | 0 |
| A7 → C6 | 32 | 32 |
| A8 → C8 | 3 | 3 |

Counts are out of 109 angles per roster and shooter/target stance combination. With eight players on each team, all 128 directions ran on uniform Fitter and Wayfinder rosters in all four standing and crouching combinations. The reverse directions in the table dealt no damage in either build. The two uniform runs totalled 111,616 shots per build. Damaging shots fell from 760 to 464. Every remaining angle hit its original target. Four asymmetric openings remain.

The five pairs and three earlier controls also ran in both directions with nine combinations of player models and with just the two selected seats occupied. These bring each build to 181,376 shots. In an additional 14,416-shot A6/C7 check, offsets from −450 to +450 mm ran in 1 mm increments. The original A6 hits ran from −449 through −143 mm, 2,456 hits over both rosters and all stances. The return stopped all of them. These are stationary starts with standing bystanders and finite samples.

## Movement and next test

All 256 directed centre checks stayed blocked. Both teams completed the same 136 routes, 24 crossings including both ramp directions, 16 room visits, 32 sight checks, eight signal views and 82 bot legs. All 160 door returns stayed within 2 mm. Five recorded return errors changed within tolerance. The additional 160 bot visits from all 16 starts reached six cover approaches, both ramps, the deck and the bypass without wall contacts. Eight arrivals were later, three earlier.

Across 92,160 moving sight checks the return screened 208 directions and exposed zero. The [native evidence](trials.json.gz) retains the failed position check. C5 moved differently on ticks 317–359 in both assignments, 86 samples. C5 reached the deck 56 ticks earlier and C8 65 ticks later. The only changed race paired C5 at mark B against A6 at mark A. C5 went from 577 ticks to 521 while A6 stayed at 568. The Cyan/Amber tally moved from 62/66 to 63/65.

Next vary the exposed tip near x = 12.422 and z = −17.595. Compare the C5 path from tick 317 and both C8 arrivals while retaining the A6 block and all 128 race results. Before adopting any change, test the appearance in the live renderer and repeat occupied approaches in motion.

## Reproduction

From the repository root, use Python, .NET 10 and Node 22+ with a separate scratch directory. The [driver](../../../../qa/dewlace_kiln.py) makes a private copy, builds the [native checks](../../../../qa/dewlace_kiln.cs) against the supplied assembly and uses no network ports. The final command checks the archived evidence offline using only Python.

```text
python -B game/qa/dewlace_kiln.py capture .local-check/cobaltshift-player .local-check/dewlace-kiln
python -B game/qa/dewlace_kiln.py verify
```

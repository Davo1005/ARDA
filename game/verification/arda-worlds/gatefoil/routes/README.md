# Gatefoil · Coil Market routes and first shots

## Market walk and room checks

The Nutfall and Gatefoil movement and room recordings agree after restoring the two version stamps. The new art leaves the protected counter and the exposed opening angles unchanged.

- Both teams completed the [market walk](../../goldfold/routes/README.md) and return in both stances. The camera took 3,332 steps. Native players took 16,166. The route retained 56 viewpoints, 64 open lines, 48 blocked lines and 512 bot goals.
- The booth detour and both exits added 9,052 player steps and 320 assigned bot legs. All 16 seats reached the customer side. All 16 stopped about 2.148 m short of the isolated south pocket despite the planner marking its own route complete. The counter still stopped standing, crouched and jumping attempts.
- Chrome completed the walk and 43 courier visits on each of keyboard and emulated portrait touch. The tests include hiding, resuming, reloading and replaying the guide.
- The [original 764 occupied rooms](../../shutterfin/routes/README.md) and 13,080 stationary trials repeated per build. All ten recorded opening shots stripped armour. Four second shooters hit immediately after a respawn.

## Individual cover trials

**Keep the live layout.** In the closest test, six plates kept every bot trajectory identical and intercepted all ten recorded headings. Seven pairs could immediately hit again by changing aim. For example, A1 toward C8 was blocked at −3.1335 radians but hit at −3.1328. C8 still met cover 111 at 400 ms, z −22.275. A1 and A8 could still hit C8 immediately after a controlled respawn.

These are isolated in-memory experiments. Each used the published game rules. A fresh 16-seat room tested each first pulse, with both players moving forward for 50 to 600 ms in 50 ms increments. The aim survey also tested time zero. Each new heading came from the same 109 historical angles or integer mouse shifts between −180 and +180. The four second-shooter tests used an explicit spawn at 600 ms when the plate had prevented the preceding defeat. The [plate comparison](plates.json) counts those substitutions in `forced`.

| Plate and width | Original hits / 10 | Pairs hit after aiming again / 10 | Moving hits / 120 | Returns hit / 4 | Goal times changed / 48 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Live | 10 | 10 | 100 | 4 | 0 |
| 105 west, 360 mm | 7 | 7 | 78 | 2 | 8 |
| 111 west, 120 mm | 8 | 8 | 76 | 2 | 9 |
| 105 east, 330 mm | 9 | 9 | 91 | 4 | 19 |
| 107 west, 80 mm | 9 | 9 | 97 | 4 | 13 |
| 108 east, 260 mm | 9 | 9 | 97 | 4 | 0 |
| 110 east, 240 mm | 8 | 8 | 84 | 4 | 6 |
| 105 west, 760 mm | 6 | 6 | 52 | 2 | 8 |
| 108 east, 600 mm | 9 | 9 | 88 | 4 | 17 |
| Six fitted together | 0 | 7 | 73 | 2 | 0 |

Each fitted end stopped 1 mm short of the next 400 mm navigation column after allowing for the player's 450 mm radius. The widths in the same order as the first six individual plates above were 199, 24, 199, 49, 349 and 24 mm. We tested each one alone and all six together. Every fitted trial preserved all 48 position and yaw traces. In combination they left 981 of 13,080 stationary hits, down from 2,157. The three pairs that lost all sampled initial angles reopened with both players moving. A1 toward C7 reopened at 200 ms. C7 toward A2 and C7 toward A8 reopened at 400 ms.

## Where a route first changes

Bots followed assigned goals at 60 Hz. Each of 16 seats received three separate orders from spawn, one for each deck mark and one for the customer side of the kitchen. Each order reached the requested point within half a metre on one plan, without a wall contact. The first steering change can occur far before a bot would reach the new obstacle.

| Single plate | First changed order | Steering tick | Target before → after, metres | Arrival change, ticks |
| --- | --- | ---: | --- | ---: |
| 105 west, 360 mm | C7 to A | 14 | (−6.8, −13.6) → (−6.8, −13.2) | −52 |
| 111 west, 120 mm | C8 to A | 110 | (−1.2, −8.4) → (−1.2, −10) | −55 |
| 105 east, 330 mm | C3 to A | 60 | (−1.6, −16.8) → (−1.2, −16.8) | +34 |
| 107 west, 80 mm | C1 to A | 59 | (0, −17.6) → (0.4, −17.6) | −4 |
| 110 east, 240 mm | A6 to kitchen | 14 | (−6.4, 22.8) → (−0.8, 22.8) | −212 |
| 105 west, 760 mm | C7 to A | 14 | (−6.8, −13.6) → (−6.8, −15.6) | +74 |
| 108 east, 600 mm | A2 to A | 10 | (−2.8, 11.2) → (−2.8, 13.6) | +97 |

The 120 mm plate at 111 changed nine orders even though none of those original grid paths entered its expanded footprint. The planner charges more for a cell with fewer than four neighbours. A changed route alone does not establish a collision. The 349 mm end at 108 is a useful isolated control for further work. It delayed C7 toward A2 until 400 ms while preserving every route tested, but left nine other directions open.

In `plates.json`, `first` picks the earliest one-based steering tick, breaking ties by order name. Each `divergence` entry records both steering targets, the first differing grid cell, the first old cell inside the new footprint if any, and arrival and deck-entry deltas. Grid and turn indices are zero-based. `isolation.json.gz` retains the complete waypoint histories, hashes of per-tick movement, first impacts and recipients. The comparisons cover the prescribed orders and sampled headings. They do not measure other destinations, visibility or reaction time.

## Repeat

Use Python with Playwright, Chrome, Node and .NET 10 from the repository root. Serve both publications separately. The driver uses the [Nutfall harness](../../nutfall/routes/README.md) with a replacement test loop in scratch and the original room controls. The last command verifies the saved receipts offline.

```sh
python -B game/qa/gatefoil_routes.py before .local-check/nutfall-live http://127.0.0.1:7101
python -B game/qa/gatefoil_routes.py after .local-check/gatefoil-live http://127.0.0.1:7184
python -B game/qa/gatefoil_routes.py seal .local-check/gatefoil-nav/proof
python -B game/qa/gatefoil_routes.py verify game/verification/arda-worlds/gatefoil/routes
```

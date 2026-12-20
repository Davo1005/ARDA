# Clasp · the two ends of the potters’ van

In both builds, the van stopped the two original standing Wayfinder shots near Z −24.73819. This is the **nose**, where the grille faces south. Clasp puts copper faces 550 and 576 on those two lines at X −22.60 and −21.40, Y 1.25. The control shots 20 mm farther south still pass.

| Test per publication | Successful or open | Stopped | Stops without a static surface in Sunplume | In Clasp |
| --- | ---: | ---: | ---: | ---: |
| Original room shots | 44 | 44 | 2 | 0 |
| Additional room shots at the van | 36 | 96 | 30 | 0 |
| Nose segments | 1,728 | 7,776 | 4,292 | 0 |
| Rear segments | 2,592 | 9,504 | 2,696 | 0 |

Every open segment stayed clear. Each room shot used all 16 seats, read the damaged recipient and checked bot sight. C1 and A1 approached from opposite sides. The additional shots use each of the three models standing and crouched, with a collision-checked device step to close the final 2 mm or less. They reach 0.1 mm either side of the collision edge.

The separate grid traces finite pulses to the near side of the intended target and compares them with the first intersected static triangle. It combines six torso heights in all 36 orders, both directions, both corners and slopes from 0 to 0.45. Cases with an unoccupiable endpoint are excluded. These segments measure surface coverage, not damage or screen pixels. The grid samples offsets from 10 mm outside to one metre inside each end. It does not exhaust all shot angles.

## How to reproduce the bot pause

The player walks match across all 13,232 ticks, both teams and stances, with zero contacts. The 224 door returns, 60 original bot legs, 936 tangent lines beside the gate and both 42-goal circuits also match. On the prescribed 60 Hz rack circuit, two bots each brush the van once going out and once coming back. Each replans at tick 96. The same routes with goals 6 and 7 on Z −20.40 finish without retries.

Five unprompted Classic rooms of 1, 2, 3, 5 and 8 seats per side used one stationary host and 33 bots in total. Across 1,800 calls per room to the game tick at 50 ms intervals, the closest bot remained 10.44 m from the van’s expanded collision bounds. Patrols visit three indoor goals and opposing spawns. They do not have an assigned stop at the van.

**A team ping can cause the delay in the production bot controller.** In a 2v2 room with one bot per team, start C2 from its normal spawn. Have C1 repeat a ping every three seconds. The test stages the host by native walking between pings, with the room clock held during that walk. The bots use ordinary room decisions and movement at 20 Hz. Tick numbers start at zero.

1. Ping (−19.90, −22.40) at ticks 0, 60 and 120, then (−19.90, −20.75) at 180 and 240. C2 settles at (−19.99997, −20.83134). This is within the 75 mm arrival radius of the grid point, but 31.34 mm south of the safe row.
2. Ping (−24.982, −20.75) at tick 300. The westward run meets X −20.95, Z −20.82351 at tick 311. C2 resumes by tick 340. Its first sampled X below −24.70 occurs at 356. The return ping at 480 brings C2 past X −20.10 by tick 508.
3. Repeat with both crossing goals at Z −20.40. C2 clears the van by at least 357 mm and passes X −24.70 at sample 324. Starting directly at the east ping without the southern approach also works on the original row, with only 0.14 mm to spare.

The position log samples every fourth tick. Contacts are checked every tick. The one-second progress timeout explains the recovery. A future routing test should check the sweep from the bot’s actual arrival position before it combines the straight run. The movement and server geometry remain unchanged in this comparison.

## Repeat

Use Python 3, .NET 10 and Node from the repository root.

```powershell
python -B game/qa/clasp_nav.py before .local-check/sunplume-kiln .local-check/clasp-nav
python -B game/qa/clasp_nav.py after .local-check/clasp-release .local-check/clasp-nav
python -B game/qa/clasp_nav.py seal .local-check/clasp-nav .local-check/clasp-nav/report
python -B game/qa/clasp_nav.py verify game/verification/arda-worlds/clasp/routes
```

`comparison.json` pins both builds and the uncompressed records. The original walk, gate shots, signs and return files reuse the [Sunplume archive](../../sunplume/routes/). Verification reconstructs only the publication identifiers and checks both sets of hashes. `rooms`, `van`, `probes` and `fan` are shared after byte comparison. Each fan row contains start XYZ, target XYZ, native stop distance (−1 if open), side sign, slope magnitude, offset and end sign (−1 for the nose). Each build’s `nose.hits` array follows that order and records the first mesh, face, material and XYZ, or null. `triangles` records the original controls.

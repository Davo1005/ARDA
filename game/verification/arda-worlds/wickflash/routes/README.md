# Wickflash · recipient and steering checks

## Published rooms

[Results](comparison.json) compare Larkstamp and Wickflash. Both accepted the same 2,400 shots. [Shot order](shots.json.gz), damage, recipient, new sequence and retained history matched on both builds. Each hit produced exactly one new confirmation with the right source and target spawn, pulse, slot and combined health and armour loss. No miss produced a new confirmation. This verifies the server snapshot only.

| Native replay | Accepted | Hits | Misses with earlier impacts still in the snapshot |
| --- | ---: | ---: | ---: |
| [Salt Archive](../../threadwell/routes/README.md) | 1,680 | 720 | 240 |
| [Rosevault](../../larkstamp/routes/README.md) | 720 | 320 | 254 |

Salt repeats ticks 10–16 in the full room, in duels and without the intervening player. These include A2 aiming at C5 and hitting C2. Rosevault repeats six directions or offsets at each of 120 north gate and shelf poses. The runners compare original poses, recipients and solid traces against their archived controls. The compact event ledger is shared because the two outputs matched exactly.

## Salt Archive · isolated experiments only

**Keep the live controller unchanged.** The [earlier pilot](../../larkstamp/routes/README.md) changed velocity before a new goal arrived. Here a trial can adjust only after a wall contact and a failed advance on the same run while the requested goal is current. A sweep checks that the planner's intended line is clear but the line 0.1 mm toward the obstruction is blocked. The trial verifies the side step and continuation before issuing each adjustment. At most six adjustments are allowed per cursor.

At A1, request (30.5, −2.85), reverse to spawn (18, 5) at 400 ms and restore the shelf order at 800 ms. All three trials and the original now take three plans, zero contacts and 130 ticks at 20 Hz or 425 at 60 Hz. All four headings agree. The 400 ms reversal by itself avoids the shelf. A lone reversal at 800 ms happens after the first touch at step 16 or 47. Repeating the original goal at 800 ms leaves the route active.

[Trials](trials.json.gz) retain both clocks, free, east, west and northeast headings and 85 schedules. Five controls include a delayed start. The other 80 combine ten initial lifetimes from 200 to 1,200 ms with eight gaps from 50 to 1,200 ms. Each row ends at the last requested goal. A request can precede its plan because of the 400 ms planning cooldown.

| Trial | Equal arrival | Faster | Slower | More contacts | Changed room pairs out of four |
| --- | ---: | ---: | ---: | ---: | ---: |
| Immediate on failed advance | 432 | 136 | 112 | 84 | 1 |
| Require another 400 ms of stalled progress | 572 | 76 | 32 | 0 | 0 |
| Same wait, skip plans replacing a destination | 664 | 16 | 0 | 0 | 0 |

The delayed trial still loses time with a 750 ms initial order and short gaps. In this first set the third trial helps only uninterrupted and reaffirmed orders. It leaves the first contact intact. The timing sweep ends at 1,200 ms, just before the first adjustment at steps 26 and 73.

**Late reversals rule out the third trial too.** The [second sweep](late.json.gz) uses the same headings, rates and gaps with first changes at 1,250–2,200 ms. All 640 paired cases reach the last requested goal, but 336 take longer and 252 have more contacts. At 20 Hz, reverse at 1,300 ms and restore the shelf at 1,350 ms. The trial takes 152 steps instead of 136. A current goal at the time of correction does not guarantee a safe turn after it changes. Next compare steering from matched feet with and without the lateral velocity already accumulated. Leave the released controller untouched.

The same 1,300/1,350 ms pair at 60 Hz takes 576 instead of 442 steps. Both controllers plan at offsets 0, 78 and 102 and touch once at step 47. Request and plan offsets count completed steps from zero. The recorded contacts and adjustments identify the step just taken. At 20 Hz the adjustment on step 26 finishes before the new order at offset 26.

* All 288 legacy cases reached the goal. The third trial changed only A1's uninterrupted runs, 182 → 163 and 606 → 540 ticks. Legacy cases check plans on command intervals. The 680 extra schedules poll every physics tick, so their uninterrupted originals take 178 and 593 ticks. Each trial ran eight 12-second room tests in four matched pairs with or without pings.
* The [extra shelf circuit](aisle.json.gz) compares the third trial to Threadwell. The first of 256 legs saves 66 ticks and one replan. A1 still touches block 19 at tick 47. A1's first nine endpoints differ slightly, all other leg timings match, and the other 15 seats retain their full trajectories. All four walks, 48 sight checks and both bot patrols match.
* Each trial reproduced all 2,368 standard visits, 384 pursuits and 3,072 opening races. Per-group hashes are ordered original, immediate, delayed, held. The verifier recomputes the expected hashes from [Threadwell's archived rows](../../threadwell/routes/global.json.gz).

## Repeat

From the repository root, Python and .NET 10 use the two publication directories for shots and an isolated build of this checkout for experiments. All generated code stays in the scratch directory. The final command checks the committed evidence offline with Python alone.

```sh
python -B -X utf8 game/qa/wickflash_routes.py before .local-check/larkstamp-live
python -B -X utf8 game/qa/wickflash_routes.py after .local-check/wickflash-live
python -B -X utf8 game/qa/wickflash_routes.py pilot .local-check/larkstamp-live
python -B -X utf8 game/qa/wickflash_routes.py global .local-check/larkstamp-live
python -B -X utf8 game/qa/wickflash_routes.py delayed-pilot .local-check/larkstamp-live
python -B -X utf8 game/qa/wickflash_routes.py delayed-global .local-check/larkstamp-live
python -B -X utf8 game/qa/wickflash_routes.py held-pilot .local-check/larkstamp-live
python -B -X utf8 game/qa/wickflash_routes.py held-global .local-check/larkstamp-live
python -B -X utf8 game/qa/wickflash_routes.py shelf .local-check/larkstamp-live
python -B -X utf8 game/qa/wickflash_routes.py extended .local-check/larkstamp-live
python -B -X utf8 game/qa/wickflash_routes.py seal .local-check/wickflash-nav/proof
python -B -X utf8 game/qa/wickflash_routes.py verify game/verification/arda-worlds/wickflash/routes
```

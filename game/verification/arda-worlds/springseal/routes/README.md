# Springseal · Access to shelf 18

Both Gatefoil and Springseal let Cyan and Amber reach both faces and the east end, standing and crouched. The six camera points all have a clear line to the shelf itself. The new marks leave the measured movement and damage unchanged.

## Walking around the shelf

The shelf ends at x 32.287 m. A horizontal shot just east of that line can pass between the two faces. The centre of a player needs another 450 mm of space. Walking around at x 33.8 leaves 1.063 m beyond that limit.

| View | Near point (x, z) | Far point (x, z) |
| --- | --- | --- |
| South | 30.5, −7.35 | 30.5, −9.45 |
| East | 33.8, −6.15 | 34.8, −6.15 |
| North | 30.5, −4.90 | 30.5, −2.85 |

[Four traversals](shelf.json) from seat 8 on both teams used normal movement inputs at 60 Hz. They totaled 11,078 player steps, 44 face checks and 48 reciprocal probes, with no wall contact. The tests include 1 mm either side of both the shot and foot boundaries.

From all 16 seats, bots reached all 256 assigned goals in 22,453 ticks. **A1 still catches on shelf 19** while approaching the north view. On tick 47 the centre reaches x 21.175, z 4.7878. The turn needs z 4.8000, leaving a 12.2 mm shortfall. The bot chooses another path on tick 121 and reaches its goal on tick 606. This was the only contact and retry. Both builds produced the same movement hashes.

The independent [return checks](salt-returns.json.gz) cover all seats in both stances, four circuits and two 49-leg patrols. The [opening races](salt-openings.json.gz) preserve all 32 paths, 23,366 movement samples, 128 pairings, 109 split windows and six single-tick first openings.

## What the room awarded

Each build reproduced [236 Wellmark snapshots and 944 accepted shots](reopening.json). At 15 snapshots adding the other seats changed the outcome. The [Drawell controls](exclusions.json) added 204 shots with and without C5 and C7. The full [pose ledger](poses.json.gz) includes three runs of 321 frames with all 16 actors.

A2 enters the deck on tick 239. When A2 keeps moving, the later exchange with C5 opens on tick 268. Releasing the controls lets A2 coast 30 cm and opens it on 313. Freezing the entry pose delays it to 314. In the occupied room C7 takes the return shot on 311–312 while braking, or 310–313 under the freeze.

Three more replays tested 1,388 shots, including overlap at the control ticks.

- [Common approach](approach.json), ticks 0–229. In the duel C5 and A2 hit each other on 12–64. With everyone present A2 hits C2 instead on 12–14. The aim toward C5 clears block 20 by 21.48 mm on tick 12. C2 is nearer and falls 276, 335 and 398 mm off that bearing on those three ticks, within the 450 mm target radius. On tick 15 the offset reaches 466 mm and the shot reaches C5. The [comparison](comparison.json) records these geometric offsets separately from the damage results.
- [Deck approach](early.json), ticks 230–262 under all three policies. Neither direction records damage during these ticks.
- [Six one-tick windows](single.json). Both mark orders open at tick 18 for C2/A3, 34 for C4/A1 and 40 for C7/A1. The adjacent ticks stay blocked. On 40 the full roster gives A1's return shot to C4, while the duel gives it to C7.

These are server measurements. Visibility, smoothing and the player’s ability to identify a figure are separate questions.

## Repeat

Use Python and .NET 10 at the repository root. The first command can optionally take a precomputed Gatefoil work directory containing the Salt Archive and Wellmark measurements under `sealed`. The last command verifies the compressed archive offline.

```sh
python -B game/qa/springseal_routes.py before .local-check/gatefoil-live
python -B game/qa/springseal_routes.py after .local-check/springseal-live
python -B game/qa/springseal_routes.py seal .local-check/springseal-nav/proof
python -B game/qa/springseal_routes.py verify game/verification/arda-worlds/springseal/routes
```

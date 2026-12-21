# Coalclay first contact

Run from the ARDA repository root with Python 3.10+, the .NET 10 SDK and the extracted Threshold player package.

```sh
python -B game/qa/CoalclayContact/run.py .local-check/threshold/player .local-check/sightline-coal/verified
```

Use the extracted Sightline player and add `--checkpoint sightline` to compare every row to the archived Threshold controls.

The default runner checks the inventory and server DLL against the [Threshold receipt](../../verification/arda-worlds/threshold/player.json). It compiles against the packaged DLL and runs the same 1,120 occupied Classic rooms in a second process. It requires identical JSON bytes and matches the [32 previous openings](../../verification/arda-worlds/crossing/rotated.json.gz) by damage tick, source and target.

## What varies

Each 5v5 room uses the existing eight spawn locations on each side. Offsets C and A select cyclic windows of five starts. The checker creates an in-memory world with the chosen spawn order and verifies the same blocks and walk surfaces. It uses the original navigation mesh. Every mirrored room exchanges team labels while keeping physical starts, marks, firing priority and player models fixed. C and A in the evidence always denote physical origins. Actor labels use original, one-based spawn slots.

The main matrix crosses all 64 window pairs with both mark assignments and both firing orders. The 256 physical cases and their mirrors run at 60 Hz. Each actor fires one lane shot after one second. Aimed fire starts upon torso sight and selects the nearest visible enemy. Each actor can retry every 250 ms. The first controller acts first in each occupied seat pair. All target choices precede the tick’s shots.

The following controls use equal offsets on both teams. They change one condition at a time.

| Trial | Difference from the main matrix |
| --- | --- |
| cold | Omit the lane shot. |
| third | Add a second lane shot after two seconds. |
| slow | Retry after 450 ms. |
| 20Hz | Advance the room at 20 Hz. |
| react | Each actor waits at least 100 ms from its own first sight before firing at a visible opponent. |
| ramps | Walk to opposing ramp centres. |
| centre | Both teams approach the same deck centre, so there is only one mark assignment. |
| far | Select the farthest visible opponent. |
| yard | Approach via the wheelwright yard. |
| pottery | Approach via the pottery room. |

The trial ends once both sides have dealt damage, the round finishes or 12 seconds elapse. A missing first hit stays null. When exactly one side hits, it leads and the trial is excluded from the timing range. A tie means both sides damaged someone on the same tick.

## Reading the data

- `summary.json` gives physical-case counts, excluding duplicate color swaps. `bothHitGapSeconds` ranges from the minimum to maximum cyan hit time minus amber hit time. Positive values mean amber was earlier.
- `contact.json.gz` contains the complete rows. `rawSha256` covers the decompressed bytes. Divide ticks by the row's `hz`. Each side records first torso visibility, first aimed shot, first successful damage and the actual damaging pair. Additional same-tick rays are retained for the main matrix. A victim may differ from the intended target when another player intercepts.
- `shot.pos` holds source x/z followed by target x/z in metres. The blocker index addresses the original map's block list. The runner verifies block dimensions and positions before naming the struck walls.
- Each accepted shot uses the actual server weapon profile. The checker also tests a centered ray, the reflected spread angle and all six signed offsets measured from a separate moving reference. Bit zero of `phaseMask` means that the first angle reaches the intended target. These probes reuse the same pose without delivering damage. Changing the number of lane shots in a real trial also changes recoil and can shift the route.

The 32-case amber lead arises when immediate aimed fire uses the second angle at the pottery corner. All mirrored physical traces match. Earlier visibility and a team-color advantage are unsupported by this test. Keep the geometry and compare natural firing patterns before drawing conclusions about human play.

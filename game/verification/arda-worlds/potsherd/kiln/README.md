# Kiln Arcade · How far must C7 move to reply?

**Keep the original screen.** With A6 at its start, C7 could land a grazing hit after moving 79 mm towards positive x. With the shallow return from [Waxmark](../../waxmark/kiln/README.md), C7 needed 340 mm. Even at 400 mm neither centre aim was open with that return. Shorter pieces that preserved the original replies and sight clocks provided little extra cover.

We used the published Waxmark package and private copies. Every change was a solid, floor-mounted box with a matching six-face mesh in the existing yard material. Node checked the geometry and compressed assets. The original screen, game code, player settings and service ports stayed untouched.

## A narrow gap between two objects

From C7, a reply must pass the right edge of the screen near C7 and the left edge of the greenware board near A6. The visible angle gets very small where the two edges nearly align.

| Screen | First C7 displacement | Successful offsets at that step | First mutual centre hit |
|---|---:|---:|---:|
| Original | +79 mm | 416.246–418.134 mm | +143 mm |
| Shallow return | +340 mm | 403.158–403.391 mm | None through +400 mm |

The offsets are signed distances from the shot line to the target centre. We tested every millimetre of C7 travel from 0 through +400 with A6 fixed. The earlier 27 fixed aims first caught the original reply at +81 mm. Probes within 1 µm of both projected edges found the earlier gap at +79 mm. It closed at +78 mm. For the shallow return the gap stayed closed through +339 mm. These measured openings are too narrow to infer a practical reaction time.

## Twelve private pieces

A front piece overlaps the original face by 100 mm. A side strip starts at the old end and sits back from the front by half its own depth. Every piece is 1.85 m tall. Sizes below give extension past x = 12.122 m and depth, both in millimetres.

The original 81 positions move both A6 and C7 independently from −200 to +200 mm in steps of 50 mm. The extra 36 move C7 to +250, +300, +350 or +400 mm with the same nine A6 positions. A position counts as two-way when both players could land at least one shot. The reply column uses the separate 1 mm sweep. A6 hits count the original 14,416-shot stationary test in both directions. Only A6 dealt damage in that test.

| Piece | Two-way / 81 | Extra two-way / 36 | Reply mm | C7/A4 tick | C7/A6 tick | A6 hits |
|---|---:|---:|---:|---:|---:|---:|
| Original | 26 | 36 | 79 | 37 | 15 | 2,456 |
| Front 2 × 8 | 26 | 36 | 79 | 37 | 15 | 2,440 |
| Front 6 × 80 | 26 | 36 | 80 | 38 | 16 | 2,400 |
| Front 7 × 80 | 25 | 36 | 81 | 38 | 16 | 2,392 |
| Front 20 × 80 | 24 | 36 | 97 | 40 | 16 | 2,272 |
| Front 60 × 80 | 15 | 36 | 144 | 45 | 17 | 1,896 |
| Front 100 × 80 | 6 | 36 | 191 | 53 | 17 | 1,520 |
| Front 155 × 80 | 0 | 27 | 256 | 62 | 19 | 1,008 |
| Front 227 × 80 | 0 | 16 | 340 | 65 | 20 | 336 |
| Side 4 × 80 | 26 | 36 | 79 | 37 | 15 | 2,424 |
| Side 5 × 20 | 26 | 36 | 79 | 38 | 15 | 2,408 |
| Side 6 × 80 | 26 | 36 | 81 | 37 | 16 | 2,400 |
| Side 7 × 80 | 25 | 36 | 82 | 37 | 16 | 2,392 |

The 4 mm strip kept the first reply and both sight clocks while removing 32 stationary hits, about 1.3%. It still moved the first centre hit to +147 mm. The 6 mm side strip removed 56 stationary hits but delayed C7/A6 by a tick and the first reply by 2 mm. We repeated the broader 181,376-shot opening test per build on that 6 mm strip and the original. Every damaging aim and recipient stayed identical, including all 37 damaging A6 angles against C7.

## Controls and limits

- All 13 editions retained the same 128 race results and deck arrival clocks in both assignments. The same 32 tracks matched through deck entry, including position, velocity and wall contact count. C5 entered at tick 577 and C8 at 1,085. All 160 additional visits matched in plan count, arrival time and endpoint error without touching walls.
- Both teams retained 136 routes, 82 bot legs, 24 crossings, 16 room visits, 160 door returns and 256 blocked centre lines. None of the twelve private pieces added exposure or changed a position over 92,160 directed movement checks per comparison.
- In the C7/A4 control all sixteen actors moved towards the deck. Each edition repeated 728 actual centre shots covering ticks 0–90 at 60 Hz, both assignments, both directions and both uniform rosters. Sight and damage began together at the tick in the table. C7/A6 is the paired race sight observation.
- The lateral grid used both uniform Fitter and Wayfinder rosters in all four stance combinations. The finer single-mover scan used standing Fitter players. Normal acceleration and braking produced each position with 12 ticks of lateral input and four ticks to stop. Other players stood at their starts. Each aim was sampled independently. These observations do not measure sustained fire, human accuracy or play balance over a full match.
- The geometric check found at most one exact tangent disagreement per edition. The archive keeps the server outcome where rounding at a corner can put an aim on either side. The first reply bands above are bounded by actual occupied shots.

Next test how the greenware board affects replies when A6 also moves in 1 mm increments. Start around C7 displacements +79 and +340 mm. Check whether the reply survives an A6 sidestep and record the useful width of that interval before considering another change to the screen.

## Reproduce

From the repository root, capture with Python, .NET 10 and Node 22+ using a separate scratch directory. The second command verifies the [archive](trials.json.gz) and [summary](comparison.json) offline with Python alone.

```text
python -B game/qa/potsherd_kiln.py capture .local-check/waxmark-fit-live .local-check/potsherd-kiln
python -B game/qa/potsherd_kiln.py verify
```

The [driver](../../../../qa/potsherd_kiln.py) reuses Waxmark’s room movement and Dewlace’s route checks. The [native trial](../../../../qa/potsherd_kiln.cs) generates additional aims around the measured corners. Identical route data, visits, tracks and observation positions are stored once, with a digest per edition. Each packed ray row contains the A6 and C7 shifts in millimetres, a reverse flag for C7 fire, the number of matching roster and stance samples, extra offsets in micrometres and the inclusive hit indices in the sorted union of those offsets and the shared aims. Capture checks every sample before packing.

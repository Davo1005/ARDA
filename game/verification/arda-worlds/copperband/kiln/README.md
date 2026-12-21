# Kiln Arcade · A6 cover and C5 timing

**Keep the change private.** A shallow return reduces damaging A6 → C7 shots by 86% on a millimetre scan and preserves every deck arrival. Six of the 37 original damaging aim directions still hit. No tested return closed the whole measured gap while preserving the required approach times.

The [comparison](comparison.json) records the original Dewlace publication and a separate package with a 327 × 80 mm return, 1.85 m tall. The new piece runs 100 mm along the front of the fourth screen and extends 227 mm beyond it. Its tip is at x = 12.349 m, z = −17.795 m. We checked the six faces and all eight corners of the yard mesh against the physical box, including compressed assets. The published map and game code stayed untouched.

## The two limits

The navigation grid samples x = 12.8 m at 400 mm spacing along z. Player clearance is 450 mm on each axis. A return ending just past x = 12.350 m blocks a previously clear column beside the corner. The selected tip leaves a 1 mm margin there. The [Dewlace return](../../dewlace/kiln/README.md) reached x = 12.422 m. We reproduced its first different C5 position at tick 317 and C8 at tick 737 in both ramp assignments.

| Tip x in m | Dense A6 hits | Changed positions in 6 s | Changed trips out of 160 | C5 / C8 deck ticks |
|---:|---:|---:|---:|---:|
| 12.349 | 336 | 0 | 0 | 577 / 1,085 |
| 12.350 | 328 | 0 | 0 | 577 / 1,085 |
| 12.351 | 312 | 86 | 10 | 521 / 1,150 |
| 12.384 | 8 | 86 | 10 | 521 / 1,150 |
| 12.385 | 0 | 86 | 10 | 521 / 1,150 |
| 12.386 | 0 | 86 | 10 | 521 / 1,150 |

Each row uses an 80 mm deep return. Every row kept all 160 destinations reachable without wall contacts. Beyond the navigation limit, C5 reaches mark B’s deck in 521 ticks instead of 577, ahead of A6 at mark A in 568 ticks. The first zero in this table covers a finite sample. A −449.99 mm grazing shot projects to x ≈ 12.38516 m at the front edge. The 1 mm grid skips this submillimetre offset. Use the 12.386 m tip for a future full-width control.

Across 210 short returns from 21 mm to 1.4 m deep, 28 kept both C5 and C8 on their original tracks. The remaining 182 repeated the same time changes. All 52 extended returns from 3.8 to 5.4 m deep lost the C8 clock. These screenings used C5 and C8 at both marks. We also checked 95 separate uprights and 72 narrow uprights paired with the selected return. Each changed at least two of the 32 seat and mark entry times. Those alternatives were rejected on movement alone. They were evaluated in native in-memory worlds, without a renderer or a damage claim for each shape.

## Shallow return

- All 128 races kept both deck entry clocks and the same winners. Cyan entered first 62 times and Amber 66. The first sight in either direction changed in eight races, with C5 against A4 or A6 and C7 against A4 or A6. Those contacts came 3–28 ticks later. At 60 Hz, 92,160 directed checks across six seconds found 164 newly screened samples, no new exposure and no changed positions.
- The 160 extra bot trips from all starts had identical plan counts, times and endpoint errors, with no wall contacts. Both teams retained 136 routes, 82 bot legs, 24 crossings, 16 room visits, 32 sight checks, eight signal checks and 160 door returns. All 256 directed centre checks stayed blocked.
- Each build accepted 181,376 stationary shots. Both full Fitter and Wayfinder rosters tested all 128 directions and four stance combinations at 109 aims. The five exposed pairs and three controls also ran in both directions with nine model combinations and isolated seats. No intervening hits occurred. A6 → C7 fell from 37 to six angles per stance and roster. A1 → C8, A5 → C6, A7 → C6 and A8 → C8 retained all 3, 20, 32 and 3 original angles respectively. The reverse directions stayed clear of damage. The two uniform rosters went from 760 to 512 hits together.
- The separate dense test accepted 14,416 shots per build across both directions, both full rosters and all four stances. With offsets from −450 through +450 mm, the original 2,456 hits from −449 through −143 mm fell to 336 hits from −449 through −408 mm.

Next compare the original screen, this shallow return and the wider control with occupied A6 and C7 moving up to 200 mm sideways in both directions. Keep the near-tangent aims and check the delayed C7/A4 contact at ticks 37–65 in both assignments. Render the corner before considering any public change.

## Reproduce

From the repository root, use Python, .NET 10 and Node 22+ for capture. The [Python driver](../../../../qa/copperband_kiln.py) reuses the Dewlace fixtures. The [native sweep](../../../../qa/copperband_kiln.cs) uses a separate world per box and leaves the loaded package untouched. No ports are required.

```text
python -B game/qa/copperband_kiln.py capture .local-check/dewlace-live .local-check/copperband-kiln
python -B game/qa/copperband_kiln.py verify
```

The second command reads the [compressed evidence](trials.json.gz) with Python alone. In `sweep` and `pair`, the empty box is the control. Other boxes contain centre x, centre z, width and depth in metres. Track rows contain seat, mark A flag, deck tick, first changed tick and wall contact count. Zero means no changed step through the shorter lap. Seats 1–8 are Cyan and 9–16 are Amber.

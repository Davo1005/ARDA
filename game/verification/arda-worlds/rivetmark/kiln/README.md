# Kiln Arcade · Can Cyan 7 reply when Amber 6 moves?

**Keep the original screen.** At +79 mm on Cyan 7, a 34 mm shift by Amber 6 towards negative x closes the last sampled reply. At +340 mm on Cyan 7 both players can hit centre aim throughout the tested range on the original screen. The shallow return removes that mutual centre aim at every tested position.

This is a private level study using Rivetmark. The greenware board, the published screen and all public game files stayed in place. The comparison used a separate copy with the [earlier shallow return](../../potsherd/kiln/README.md), extended 227 mm past the screen and 80 mm deep. Its collision box and six visible faces matched the earlier fixture.

## How far the reply survives

Each row holds Cyan 7 at the stated x displacement. Amber 6 moves in 1 mm steps from −400 through +400 mm relative to the original spawn. Amber 6 can hit Cyan 7 with at least one aim at **all 801 positions** in each row. A reply means at least one sampled hit from Cyan 7 in the other direction.

| Screen | Cyan 7 | Amber 6 positions allowing a reply | Positions | Two-way centre hits |
|---|---:|---|---:|---:|
| Original | +79 mm | −33 through +400 mm | 434 | 0 |
| Original | +340 mm | −400 through +400 mm | 801 | 801 |
| Shallow return | +79 mm | None | 0 | 0 |
| Shallow return | +340 mm | −46 through +400 mm | 447 | 0 |

At +79 mm on the original screen a leftward shift of 33 mm by Amber 6 still leaves a narrow grazing hit, but a 34 mm shift closes it. With the return and Cyan 7 at +340 mm the same boundary falls between 46 and 47 mm. The positive end of each nonempty interval is the limit of the movement test. We did not locate a closing edge farther right.

## The board and the screen

The line from Cyan 7 must pass the right edge of the screen and the left edge of the greenware board near Amber 6. Because the board is close to Amber 6, the reverse direction also needs its own board check when Amber 6 moves right. The driver samples both limiting corners in each direction. The following offsets are the lowest and highest actual hits from Cyan 7, in millimetres perpendicular to the aim line.

| Screen and Cyan 7 | Amber 6 at the first reply | Amber 6 at zero | Amber 6 at +400 mm |
|---|---|---|---|
| Original +79 mm | 449.245–449.999 | 416.246–418.134 | 16.255–18.143 |
| Shallow return +340 mm | 449.158–449.391 | 403.158–403.391 | 3.158–3.391 |

Both zero-shift results reproduce the [previous single-mover test](../../potsherd/kiln/comparison.json). Moving Amber 6 changes which aim can pass through the gap. At the spawn the successful samples span only 1.888 mm on the original at +79 mm, and 0.233 mm on the return at +340 mm. Those widths describe geometric tolerance. They do not establish a practical reaction time or player advantage.

## What was tested

- Both teams occupied all 16 seats. Each position used uniform Fitter and Wayfinder rosters, standing and crouching on both sides, and both shot directions. The other players remained at spawn.
- Each actor moved with 12 ticks of input and four ticks to stop at 60 Hz. The room rejected wall contact, invalid occupancy, motion at the final tick and hits on bystanders.
- The [driver](../../../../qa/rivetmark_kiln.py) reused the [movement and aiming harness](../../../../qa/potsherd_kiln.cs). It retained the 29 common offsets, added samples around the board on the return path from Amber 6, and tested the limiting edges to 1 µm. The room accepted 1,676,376 shots. Total hits depend on how many offsets were sampled near a corner. Use the position intervals above to compare screens.
- An independent geometric comparison retained the server outcome for four exact tangent disagreements. No sample away from those tangencies disagreed. The two rosters and four stance combinations agreed at every sampled position.
- Each edition matched the archived routes, approaches, 32 tracks, 160 visits and 128 opening races for the same fixture after accounting for the server hash. The earlier 164 screened samples with the return remain. No game content changed in this study.

## Repeat

From the repository root use .NET 10, Node 22+ and Python 3.10+. The second command checks the [packed results](trials.json.gz) and [comparison](comparison.json) against the Potsherd archive and Rivetmark server hash using Python alone.

```powershell
python -B game/qa/rivetmark_kiln.py capture .local-check/rivetmark-live .local-check/rivetmark-kiln-repeat
python -B game/qa/rivetmark_kiln.py verify
```

The archive stores Amber 6 displacement, Cyan 7 displacement, a flag for Cyan 7 firing, the model and stance count, additional offsets in micrometres, and inclusive hit indices. Indices refer to the sorted union of the common and additional offsets. The capture checks all eight outcomes before storing one shared record. It also compares each route and timing output with the prior fixture. The offline check uses that archive for shared controls and recomputes the position intervals from the new shots.

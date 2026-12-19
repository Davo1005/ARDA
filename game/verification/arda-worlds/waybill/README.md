# Rosevault · Waybill

[Open the offline album](index.html) · [Play locally](http://127.0.0.1:5081/?world=yerevan) · [Run these checks](../../../../context/TECHNICAL.md#waybill-checks)

On one side of the luggage screen, the porters tied a mountain stamp to a suitcase and punched four holes in its stub. On the other, a machine scans the same bag. Follow the paired amber stripes to find the west ends of the departure board and the optical gate. Both bindings fit inside the server boxes.

| The porters | The sorting machine | The two bindings |
|---|---|---|
| [Ridge stamp](webgl-porter-2.jpg) | [Reader and barcode](webgl-reader-2.jpg) | [Station board](webgl-binding-1.jpg) · [Optical gate](webgl-stripes-1.jpg) |
| [Canvas detail](canvas-porter-2.jpg) | [Canvas detail](canvas-reader-2.jpg) | [Canvas board](canvas-binding-1.jpg) · [Canvas gate](canvas-stripes-1.jpg) |

The album compares [Fenders](../fenders/README.md) at `58026f66` with Waybill on 19 December. It contains 26 matched views at two zoom levels in WebGL and Canvas, or 104 comparison plates. The [equipment check](waybill.json) measures seven details on the luggage and edges, keeps the older cabinet and radio checks, and compares 72 actor positions and postures at three graphics settings against the previous scene with the two new solid strips. The [station controls](radio-link.json) and [sorting arm](sorter-pause.json) remain usable at 320 and 1120 pixels.

## What changed at the start

C denotes a cyan seat and A an amber seat. Each row below is a separate experiment on each version. Samples overlap. A damaging shot is one that reduced the health or armour of a participant in the simulated room.

| Experiment | Shots per version | Fenders damaging | Waybill damaging |
|---|---:|---:|---:|
| [24 maps, 17 angles](survey.json) | 208,896 | 2,071 | 1,995 |
| [Rosevault, 17 angles](summary.json) | 8,704 | 284 | 208 |
| [Rosevault, 109 angles, Wayfinder](edges.json) | 55,808 | 1,856 | 1,348 |
| [Rosevault, 107 angles with roster and posture controls](waybill-damage.json) | 202,016 | 54,192 | 50,600 |

Only Rosevault changed damage results. There were no newly damaging samples and no transfers to a different recipient. Weapon rules, spawn points, movement, player settings and bot logic stayed the same.

- **Departure board.** The [23 mm west extension](placement.json) protects A3 when C1 or C5 aims 54 mm to the side of A7. All eight of those shots now miss. The nearest start is still 1.475 m away. The house walk has 452 mm between its centre and the new edge for a 450 mm body radius. The placement report records the board-only investigation and its scratch commands.
- **Optical gate.** The first version left 56 damaging C8 shots at A3. The board had hidden the recipient in 38 of them at 360 pixels and two at 800. One case was common to both. A [35 mm west extension at the gate](gate-trial.json) closes all 56. In the final comparison no surviving damaging shot newly hid its recipient at either size. 828 hits on recipients already invisible in Fenders remain at each resolution, including the centre shots below.
- **Open issue.** Aiming exactly at A7 still hits A3 in four posture combinations from each of C1 and C5. From C5, friendly C1 blocks the view. [Removing C1](after-c5-to-a7-omit-c1.jpg) reveals A3 without changing the victim. [Removing A3](after-c5-to-a7-omit-a3.jpg) leaves a miss. [Moving A3](rosevault-trial.json) half a metre east redirected 64 samples to A7 in the trial. The starts stayed in place.

[Before the centre test](before-centre-controls.jpg) · [After the centre test](after-centre-controls.jpg) · [C5 at +54 mm before](before-c5-to-a7-occupied-plus054.jpg) · [C5 at +54 mm after](after-c5-to-a7-occupied-plus054.jpg)

The [strict all-centre test](damage.json) still exits 1 with 456 damaging cases out of the broader 32,976-shot fixture, including repeated model and roster controls. The [west approach](west.json) passes independently. The eight Wayfinder centre cases in the all-map survey are a smaller set. See [recipient masks](recipient-controls.json) and the [occupied seats](all-seats.json). These checks sample angles in local rooms. They do not establish safety between angles or measure network latency.

## Routes and rendering

- [286 directed walks](paths.json) matched across 196,788 frames. The [station circuits](rosevault-return.json) retained all four team and posture walks, 32 door returns and both 53-leg bot patrols. The inspection points attached to the widened faces moved slightly, shortening those inspection trips. The published house check passed the stair landing and both exits.
- [Moving sight](sight.json) screened 116 of 92,160 directional samples with no new exposures or changed positions. Both teams led [64 of 128 arrivals](races.json) and the median deck time stayed at 5.783 s. Median first contact moved from 1.892 s to 1.992 s. No sampled seat saw an opponent earlier.
- [Four 90-second rooms](rosevault-rooms.json) covered Classic and Gun Game, with 60 bot-to-bot impacts. [All maps](routes.json) retained the two ramp approaches, ground bypass and 147 cover positions. The [audio test](audio.json) confirmed that the background and footsteps start silent, saved preferences survive a reload and mute still works.
- [Fixed poses](views.json) across the Rosevault sweep changed submitted vertices from 2,758,152 to 2,762,160. Draw calls stayed at 641. [Static comparisons](static.json), [lighting](lighting.json), [software rendering](fallback.json) and the [Canvas repeat](waybill-repeat.json) cover the other rendering checks.
- The [15-bot recording](rosevault.json.gz) has 144 frames over 12.69 seconds. The [replay](performance.json) toggled multi-draw on the same Waybill build. It matched pixels and actor depth masks on both paths. Local multi-draw median / p95 frame times were High 2.5 / 4.3 ms, Balanced 2.55 / 4.1 ms, Low 2.8 / 4.6 ms. These timings apply to this machine and test run.

## Next review

[Rain Gardens](next.json) has eight interceptions when C4 aims at A6. A3 takes the damage. Inspect the +378 and +432 mm angles in both stances before altering the garden path. On Breakwater the [35 mm return](breakwater.json) is still a prototype. [Keep the chart backing](fenders-cost.json) because the grazing views exposed the removed surface. Both maps retain their existing art and layout.

The clean index export used a fresh profile, verified all 43 draft versions, booted 24 worlds and checked 48 scenic returns. For another computer, start with the [checkout guide](../../../../context/START-HERE.md). Use a local account on the new machine.

# Slipcase · Glaze Circuit

19 December 2026 · [Shuttle](../shuttle/README.md) (`38a6d1c`) to Slipcase · [Run the checks](../../../../context/TECHNICAL.md#slipcase-checks)

Open [the album](index.html) from disk. Drag the divider or focus it and use the arrow keys. All 24 viewpoints have two zoom settings, with separate WebGL and Canvas frames. For a walk in the game, select Glaze Circuit → Explore world → Visit front line. Look for the short kiln beside the long bank of green tiles.

## The seed vault

The growers hide their seed packets in a drawer under the kiln. Three blue seals and the pair of green leaves above the door identify their side. From the sorting lane the same drawer shows three locked slots and a red inventory reader.

![Seed vault from the growers’ side before and after](webgl-vault-2.jpg)

![Inventory reader and slots from the sorting lane](webgl-reader-2.jpg)

Two narrow ceramic returns guard the kiln corners. The tall edge by the drawer obscured the other furnace's round vent on the return walk. The [new outlet on the long kiln](webgl-reverse-1.jpg) restores two separate vent signals from the original viewpoint. At Paper Hall, red bands mark the [far jamb](webgl-gate-1.jpg) from [both directions](webgl-inside-1.jpg).

## Damage at the starting seats

The [24-map survey](survey.json) accepted 208,896 shots per edition. Only Glaze Circuit changed. The number of damaging samples on that map dropped from **24 to zero in 8,704 trials**. No new shot reached a player and no damage switched recipients. Across the other maps, 1,935 shots reached the intended target and 144 hit an intervening player. The figures describe the sampled starting positions, stances and angles.

| Amber → Cyan | Offsets in the survey | Shuttle → Slipcase | Tighter uniform Wayfinder sweep |
|---|---|---:|---:|
| 2 → 2 | +37.8 and +43.2 cm | 8 → 0 | 48 → 0 |
| 6 → 2 | +37.8 and +43.2 cm | 8 → 0 | 60 → 0 |
| 5 → 3 | +43.2 cm | 4 → 0 | 20 → 0 |
| 7 → 1 | +43.2 cm | 4 → 0 | 16 → 0 |

The [western replay](west.json) uses 109 angles and four stance combinations. The full room is created first. The isolated trials then remove every other seat while preserving the starting coordinates of the shooter and target. [Original camera and mask data](edges.json) and [all centre views](all-seats.json) record the separate visibility checks.

| Western replay fixture | Shots per edition | Damaging before → after |
|---|---:|---:|
| All 128 directions, Wayfinders | 55,808 | 144 → 0 |
| All 128 directions, Fitters | 55,808 | 144 → 0 |
| Four directions, nine ordered model pairs | 15,696 | 1,296 → 0 |
| Four directions with only two players | 1,744 | 144 → 0 |
| Total | 129,056 | 1,728 → 0 |

The [13 pairs of camera checks](summary.json) include the [before](before-kiln-vents.jpg) and [after](after-kiln-vents.jpg) views of the two furnaces. At 360 and 800 pixels wide, none of the 6,256 matched poses per detail level exposed any extra actor pixels.

The [earlier Paper Hall test](damage.json) covered another three mixed-roster directions and the original intervening-seat controls. It shares both uniform sweeps with the table. Its 124,696 trials also recorded zero damage on Slipcase.

## Both teams and the studio

- [Placement trials](placement.json) ruled out a tab that altered Cyan 4's approach. The far jamb at z = 7.22 m preserved 32 deck tracks, [four walks, 36 patrol turns and four studio traces](glaze-return.json). All [286 directed walks](paths.json) matched for 196,788 frames.
- [Moving sight](sight.json) found 596 more screened samples across 92,160 checks. No samples gained exposure or changed position. In [128 races](sightlines-races.json), median first contact moved from 1.183 to 1.208 s. Median deck entry stayed at 14.633 s. Cyan arrived first in 66, Amber in 59, with three ties.
- [24 arenas](routes.json) have 145 cover pieces. Both [desktop](tour-1120.json) and [phone](tour-320.json) tours returned from all 48 cover approaches. [Audio](audio.json) starts with the background and footsteps off and restores the player's choices. The archived house preview loads all 11 cover pieces on Glaze Circuit.

## Rendering

The [paired captures](slipcase.json) compare 96 frames at 800 × 450. Each of 72 actor poses matched the three added plain collision boxes at all three detail levels. The feature checks isolate the packet faces, leaf motif, red beam, barcode, trim and two gate views. The [earlier post](shuttle-cost.json) keeps both end caps, which remain visible from steep angles.

[Fixed views](views.json) kept 533 draws. Ranges changed from 958 to **968** and submitted vertices rose from 1,011,129 to **1,026,429** on Glaze Circuit. The other 23 maps retained their counts. The [15-bot recording](seoul.json.gz) contains 84 frames at 800 × 450. [Two rounds per detail level](performance.json) on this machine compared single and multi-draw on the same build. The world pixels, actor IDs and depth masks matched. At High detail the recorded median was 1.6 ms for both submission modes. The 95th percentiles were 5.55 ms and 4.55 ms on this replay. This comparison measures submission modes within Slipcase. See also [lighting](lighting.json) and [fallback rendering](fallback.json).

## Next trial

The [Breakwater study](breakwater.json) identified two dock corners with eight hidden hits at −43.2 cm. The trial pieces preserved both native patrols and the archived pier walks. Breakwater is unchanged in this release. Its next review needs visible guards, both team approaches and a fresh occupied-room comparison.

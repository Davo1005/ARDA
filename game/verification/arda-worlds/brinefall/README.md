# Brinefall · Saffron Tideworks

[Open the offline album](index.html) · [Visit Saffron](http://127.0.0.1:5081/?world=saffron-tideworks) · [Launch from a fresh checkout](../../../../context/START-HERE.md) · [Repeat the checks](../../../../context/TECHNICAL.md#brinefall-checks)

The clinic crew painted [three lights on a rescue boat](webgl-sail-1.jpg). On the reverse, [the machine only sees two returns](webgl-sonar-1.jpg) and marks the missing one in red. The green [brine collector](webgl-floatpost-1.jpg) at the end of the locker protects a previously exposed corner. Follow the [raised crossing](crossing-11.jpg) or [approach from the other bank](return-11.jpg). In a checkout, open `index.html` to compare the same views with [Dewpoint](../dewpoint/README.md), commit `ae048e40`.

## Why the position matters

A player in Amber seat 4 could damage Cyan seat 3 through a gap where the locker hid every visible part of the target. A [240 mm collector](rejected-240.json) closed the gap but hid a different crouched opponent at six damaging angles on the small screen. The final fitting reaches 265 mm from the locker and its east edge sits 44 mm farther west. The [six narrow-screen controls](trap-clearance.json) regain their original target pixels. The paint and glass follow the same server geometry. No player movement, weapon, spawn, audio or bot parameters changed.

| Native test | Shots per edition | Dewpoint hits | Brinefall hits |
|---|---:|---:|---:|
| Wayfinder, full roster | 55,808 | 736 | 692 |
| Fitter, full roster | 55,808 | 736 | 692 |
| Nine model pairs, both directions | 7,848 | 396 | 0 |
| Wayfinder duel, both directions | 872 | 44 | 0 |

The [120,336-shot run](damage.json) checks the actual damage recipient at 109 angles in each of four stance combinations. It detected no new damage and no interceptions. The [older 17-angle sweep](legacy-damage.json) and [independent placement study](placement.json) also include Signal. Their grids overlap with this table.

- All [44 removed Wayfinder hits](visibility-cost.json) had zero target pixels at both sizes. [All 692 surviving silhouettes](index.json) matched the previous bitmaps on three detail tiers, at each size. At 800 × 450 every target was visible. At 360 × 204 the same 35 pre-existing misses remain. [Full masks](edges.json) cover the sampled headings. A visible pixel alone does not establish how easily a player can see an opponent.
- [Rollback](rollback.json) reproduced all 55,808 prior outcomes. In the [24-map survey](survey.json), only Saffron changed. Of 208,896 shots per edition, eight fewer damaged the intended target. Final totals were 1,723 intended hits and 100 interceptions. The shared dispatch code also changes asset revisions in the other worlds.
- [Moving sight](sight.json) screened 228 of 92,160 directional samples. No new exposure or movement change was recorded. In the [128 Saffron races](saffron-races.json) first contact for C3 and A4 moved from tick 33 to 106 on both marks. The overall median moved from 2.142 to 2.150 seconds. First deck entry remained 60 Cyan to 68 Amber, with an 8.05 second median.

## Routes, rendering and sound

The [close walk](placement.json) at z = −17.6 has 10 mm of player-centre clearance. Crossing and backing out worked in both directions, standing and crouched. [All four guided trips, 32 door runs and both 41-leg patrols](saffron-return.json) matched [the previous runs](earlier-return.json). The [286 archived walks](paths.json) matched in 196,788 frames. [Four 90-second rooms](saffron-rooms.json) in Classic and Gun Game recorded nine to sixteen bot impacts each, with the first within 4.42 seconds.

[All 24 worlds](routes.json) passed checks on 148 cover positions, [384 spawn approaches](balance.json), 3,456 races across ten suites and 2,368 navigation trips. The [crossings](crossings.json) include 144 walks from the two sides. [Touch at 320 px](tour-320.json) and [desktop at 1120 px](tour-1120.json) cover both tours. A separate launch from tracked files loaded all 24 arenas and returned from 48 scenic stops. Local profiles are outside Git.

- [Paired images](brinefall.json) include 28 poses at two zooms in WebGL and Canvas. Of 112 pairs, 52 changed. The checks also cover 336 feature views, 144 actor masks, 48 readings of the retained gauge and 72 additional checks of the new paint and glass. [All stationary views](static.json), [lighting](lighting.json) and [software rendering](fallback.json) passed.
- [Matched Saffron views](views.json) held at 341 draw calls. Submitted vertices rose from 640,740 to 648,576, about 1.2%. The other 23 maps kept the same counts. The [16-seat replay](performance.json) uses [one recording](saffron-tideworks.json.gz) in both rendering modes within Brinefall. At 800 × 450 the multi-draw run measured median frame times of 0.8 / 0.9 / 0.9 ms on High, Balanced and Low with matching actor depth masks. [Separate Canvas trials](brinefall-repeat.json) compare the two game versions. These are desktop browser samples. No physical handset was benchmarked.
- [Audio](audio.json) starts with ambience and footsteps silent. The waiting room, saved opt-ins, stereo, effects, explicit mute and background-tab cutoff were checked.

## Follow-up

[Coil Market](next.json) has ten hidden hits at the two west corners in a full room. Eight remain completely hidden in duels. In the other two, removing teammate A1 reveals one C8 pixel at 800. [Widening both cabinets](coil-study.json) also removes ten visible Wayfinder shots on the 17-angle grid. That trial was rejected. Inspect each corner separately and protect A1 to C8 and A2 to standing C2.

[Reedline contact replay](reedline-contact.json) · [Matched views](reedline-contact.jpg). C8 and A6 could only exploit the old 20-tick window by turning away from their movement direction. A thinner end plate returned two of those ticks on mark B. The later sustained opening and both deck arrivals matched. The gallery drain stays in place.

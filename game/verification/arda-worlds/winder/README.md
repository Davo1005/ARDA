# Winder · Coil Market

[Compare the two releases](index.html) · [Visit the market](http://127.0.0.1:5081/?world=tokyo) · [Start on another machine](../../../../context/START-HERE.md) · [Repeat the tests](../../../../context/TECHNICAL.md#winder-checks)

On the lower drawer of the return locker, a [folded crane](webgl-crane-2.jpg) carries an envelope over the couriers’ umbrellas. On the reverse, the [machine](webgl-sorter-2.jpg) reads a wing as a barcode and sends the letter to the wrong tray. The [striped guard](webgl-guard-2.jpg) on the longer rack protects a crouching player. Start with the offline album after checkout. All 56 paired equipment pictures compare the same views with Brinefall (`35125850`).

## A crouched player behind the rack

The [62 mm guard](placement.json) diverted the runners, exposed 3,722 moving sight samples and cost one visible shot. The final guard is **44 mm wide, 170 mm deep and 940 mm tall**. Its height keeps the standing lane open. [Both teams](close.json) passed at x = 1.600 with 6 mm left after accounting for the player radius. At x = 1.610 the guard stops the player as expected. The 112 passage trials and 16 face checks all allowed a retreat. The final publication reproduced the geometry pilot’s results.

| [Native fixture](damage.json) | Shots per edition | Brinefall hits | Winder hits |
|---|---:|---:|---:|
| Occupied Wayfinder | 55,808 | 736 | 724 |
| Occupied Fitter | 55,808 | 733 | 721 |
| Nine model pairs on six directions | 23,544 | 1,332 | 1,224 |
| Wayfinder duels on those directions | 2,616 | 148 | 136 |

The 137,776 shots per edition include both directions for A2 and C2, A8 and C8, and A1 and C8. No new damage or interceptions occurred. In a separate [three-model run](edge-index.json), the 12 removed hits per uniform lineup all went from A2 to crouching C2 with the target invisible at both widths. The 724 surviving Wayfinder hits kept identical [target masks](edge-masks.json) at 360 × 204 and 800 × 450 across three detail levels. Removing the guard alone [restored all 55,808 outcomes](edge-rollback.json).

**Limits.** In the full Wayfinder room, 90 of those 724 hits still have no visible recipient at either width. Of these, 56 go from A8 to C8, 28 from A1 to C8 and six from A2 to C2. [Removing A1](edge-c8.jpg) reveals C8 for 19 of the 56 at one or both widths. The other 37 stay hidden in duels. We kept the small locker unchanged after [33 placements](pilot.json) altered deck routes. The +440 mm standing A2 to crouched C2 shot has a single target pixel at 800. Pixel counts alone cannot establish how easy it is to spot the target. See [C2 comparisons](edge-c2.jpg) and [roster controls](edge-rosters.json).

## Routes and play

- [Four circuits](coil-return.json) covered the two teams standing and crouching, each with 60 directed routes including the umbrella yard. Both 13-leg bot patrols and all four trips match [Brinefall](earlier-return.json). [16 shelter approaches](coil-sight.json) passed. [92,160 directional observations](sight.json) showed no movement or exposure change.
- Across 24 worlds, all [286 walks](paths.json) matched in 196,788 frames. The ten race suites replayed 3,456 races with matching results, including [64 first entries for each side](dispatch-races.json) in Coil Market. The [17-angle survey](edge-survey.json) counted two fewer hits in Coil Market and unchanged totals elsewhere. This grid overlaps the denser test above.
- [Four 90-second rooms](coil-rooms.json) in Classic and Gun Game recorded 10–14 bot impacts each. [Audio](audio.json) starts with ambience and steps off. The game remembered opt-ins and stayed silent in the waiting room.
- Both [320](tour-320.json) and [1120](tour-1120.json) pixel tours returned to the original camera. The [crossings](crossings.json) include both approaches in every sector. The locker pictures reproduced byte for byte in a second run. The [equipment check](winder.json) covered 168 feature views and 72 actor masks.

## Rendering

Across [20 fixed views](views.json), Coil Market used 761 draw calls in each edition. Submitted vertices rose from 2,190,345 to 2,200,905 (+0.48%). Other sectors kept their counts. [Canvas](winder-repeat.json) median frame plus readback after image decoding was 52.30 ms before and 52.85 ms after in eight samples per version. These are desktop Chrome observations. Physical phones remain untested. The [recorded replay](performance.json) compares renderer settings on the same Winder build. [Lighting](lighting.json), [fallback](fallback.json) and [static equivalence](static.json) cover all 24 sectors.

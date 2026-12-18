# Porter · December 18

[Open the comparison album](index.html#5) from disk. Drag the divider across the clock, then choose **Other side**. The first seven entries cover Rosevault's platform. The next 24 show each sector from both approaches. Each file contains Brass (`50d566a`) on the left and Porter on the right. [Run the checks](../../../../context/TECHNICAL.md#porter-checks).

## Rosevault

The porters used pieces of the station to turn seven identical shutters into landmarks. Platform 02 and the ticket punch mark the public entrance. The clock stopped at four. The porters bridged the radio terminals with copper wire. In the game, choose **Explore world → Visit front line → Visit crossing → Cover view**. **Back to route** restores the selected approach.

| Platform fitting | First face | Opposite face |
|---|---|---|
| Platform 02 | [Ticket slot](barrier-0-near.jpg) | [Back](barrier-0-far.jpg) |
| Departure board | [04 / 17](barrier-1-near.jpg) | [Back](barrier-1-far.jpg) |
| Left luggage | [Cases](barrier-2-near.jpg) | [Back](barrier-2-far.jpg) |
| Ticket punch | [Gate](barrier-3-near.jpg) | [Back](barrier-3-far.jpg) |
| Platform relay | [Clock](barrier-4-near.jpg) | [Back](barrier-4-far.jpg) |
| Optical gate | [Reader](barrier-5-near.jpg) | [Back](barrier-5-far.jpg) |
| Points levers | [Handles](barrier-6-near.jpg) | [Back](barrier-6-far.jpg) |

The [first ramp](crossing-first.jpg) and [return ramp](crossing-return.jpg) keep their signed headings. All seven concrete sills, amber edge lights and solid bounds stay in place. The [platform check](platform.json) covered both sides at High, Balanced and Low. All 42 sampled silhouettes matched. No holes appeared in 1,157,826 interior pixel samples. All 78 comparisons of standing, crouching and control targets preserved their masks. The earlier station name remains on the overhead sign behind the departure board. Its lettering is next in the [queue](../../../../tasks/engineering/city-exploration.md#next-in-line).

## Opal Viaduct

A [survey cabinet](opal-cabinet.jpg) sits 0.9 m off the centreline at z = −6 m. A centred cabinet blocked the signed return. The trial at z = −8 m delayed one seat by up to 1.58 s. The [selected placement](opal.json) kept all 32 seat and mark arrival times and distances, all 128 first contacts, the cable and car silhouettes, the van and both ground returns.

The starting pair still sees each other. As both move, their first uninterrupted window drops from **137 to 28 ticks** (2.28 to 0.47 s). They regain sight at tick 91. Across the first six seconds their total mutual exposure falls from 141 to 78 ticks. This is a standing route test. Players can hold the centreline deliberately.

The new [moving sight check](sight-opal-viaduct.json) compares both directions for 64 pairs, two deck assignments and 360 ticks. Of 92,160 directional observations, 1,516 were newly screened, none became visible and all 11,520 sampled positions matched. [Rosevault](sight-yerevan.json) and [Coil Market](sight-tokyo.json) had no movement or sight changes.

## Rendering

Coil Market's truck drops from 1,465 to 1,435 triangles. The reverse 3× camera submits 222 fewer vertices on both paths, recovering part of the 450 added by Brass. All 40 fixed frames, 174 close and Canvas frames, 72 actor masks and controls and the baked shadow matched. See the [truck comparison](coil-rack.json) and [breakdown by path](coil-summary.json). On the 20 views, ordinary draws save 6,360 vertices and one call. Multi-draw saves 8,472 vertices with one extra range.

[Twenty fixed views per sector](views.json) give these total changes versus Brass. Counts for the other 21 sectors stayed the same.

| Sector | Submitted vertices | Calls | Ranges |
|---|---:|---:|---:|
| Rosevault | +12,105 | +4 | +7 |
| Opal Viaduct | +5,148 | 0 | 0 |
| Coil Market | −8,472 | 0 | +1 |

The seven barrier instances use 2,172 triangles, down from 2,352. Rosevault still submits 0.45% more vertices across the fixed views. The [16-seat replay](performance.json) compares Porter with multi-draw off and on. It uses 15 bots, two rounds per tier and 131 measured frames per round at 800 × 450. Actor IDs, masks, static pixels and world pixels matched. The 95th percentile frame times with multi-draw enabled were 3.30 ms on High, 3.40 ms on Balanced and 3.79 ms on Low. These are local replay timings. Hardware, background work and network play can change them.

## Regression coverage

- [Routes](routes.json) and [opening lines](balance.json) cover 384 starts and 132 cover blocks. Eleven opposing pairs retain a direct starting line across six sectors. [286 directed walks](paths.json) matched all 196,022 movement frames. [96 dispatch returns](dispatch.json), [128 canopy returns](access.json), [176 pier and library returns and 34 rail trips](pier.json) passed.
- The [opening races](races.json) and [dispatch races](truck-races.json) retained all 768 results, with 64 first entries per team in each tested sector. The shared navigation run covers 2,368 trips, 31 rooms, 96 deck rays and 22 pulse checks with zero failures. [Four separate bot rooms](encounters.json) ran in Cinder Library and Dyer’s Cut. Human match balance is still unmeasured.
- Both directions of every [crossing](crossings.json) passed at walk, run and crouch speed. The [cover stops](cover.json), district, crew and machine views returned to the route on [desktop](tour-1120.json) and [phone](tour-320.json). [Lighting](lighting.json), [static renderer parity](static.json) and [fallback rendering](fallback.json) cover all 24 sectors.
- [Audio](audio.json) starts with ambience and steps silent. Separate opt-ins persisted after reload. Stereo cues, indoor returns, muting and hidden-page cutoff passed.

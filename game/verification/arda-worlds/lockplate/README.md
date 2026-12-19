# Switchyard · Lockplate

[Interactive comparison](index.html) · [Manual switch](webgl-lever-1.jpg) · [Track reader](webgl-reader-1.jpg) · [Fuse post](webgl-fuse-1.jpg)

The driver has thrown the red handle on the west side. The gold fork matches the evacuation tram. Across the yard a blue reader watches the closed branch between two red crosses. Both panels sit on the outer faces of existing gantries. A red cap and three gold bands mark a small fuse post by the south cabinet. These are landmarks and solid cover. They have no interaction prompt or sound.

Open [Switchyard](http://127.0.0.1:5081/?world=depot). Skip the opening film and choose **Explore world → Visit front line → Crew mark → Taped lens → 2×**. Choose **Last tram** to return. Look across the track with **Visit crossing → Visit machine → Machine log → Raised signal** and choose **Rail lock** to go back.

## Who actually took damage

The previous build is [Telltale](../telltale/README.md) at `1aaf8c9`. [GameRoom trials](damage.json) reset the occupants for each shot and check whose health or armour changed. Each build received 143,008 shots. Counts are observations on a fixed grid of aim angles.

| Occupied-room fixture | Shots per build | Damaging before | Damaging after |
|---|---:|---:|---:|
| Wayfinder, 128 directions and four postures | 55,808 | 2,232 | 1,392 |
| Fitter, same 109 angles | 55,808 | 2,232 | 1,392 |
| Four corner directions, nine character pairings | 31,392 | 7,776 | 1,872 |

No new sample caused damage. In each uniform roster, 24 shots from amber 6 aimed at cyan 3 used to hit cyan 1. The post blocks those angles and the direct graze on cyan 1. [Isolating the occupants](edges.json) also checks what happens when cyan 1 crouches or moves away.

| Starting view | Earlier | Current |
|---|---|---|
| Cyan 4 | [West](before-cyan4.jpg) | [West](after-cyan4.jpg) |
| Amber 4 | [West](before-amber4.jpg) | [West](after-amber4.jpg) |
| Cyan 5 | [East](before-cyan5.jpg) | [East](after-cyan5.jpg) |
| Amber 5 | [East](before-amber5.jpg) | [East](after-amber5.jpg) |

Across those four directions the Fitter sweep fell from 864 damaging shots to 208. The closest measured outward hit moved from 1 cm to 36 cm. **An edge remains.** Amber 4 aiming at cyan 4 and cyan 5 aiming at amber 5 can still deal damage 36–45 cm outward with zero visible target pixels in the sampled 360- and 800-pixel views. This holds for Fitter and Wayfinder at all four postures. The two reciprocal directions retain some visible pixels.

## Footing and contact

[Placement trials](trials.json) and [post candidates](placements.json) explain the 149 mm panels and the separate 200 mm post. Wider covers changed a route or bot timing. A post near the west walk obstructed the approach. Extending the south post flush to the cabinet also delayed contact between the two eighth seats. The exploratory post trials used early panel sizes. The [selected layout](combined.json) keeps all 32 standing tracks and both 13-turn bot circuits.

Compare [previous](earlier-return.json) and [current](switchyard-return.json) runs. The 68 rail returns, four circuits and bot timings match. Each team took the deck first 64 times. Only cyan 1 against amber 6 made contact later, from tick 36 to tick 39 on both marks. Of 92,160 [moving sight checks](sight.json), 164 were newly screened. None opened or changed a sampled position. The [paired walks](switchyard-sight.json) retain all 32 shelter approaches from the [previous release](earlier-sight.json).

The [live rooms](switchyard-rooms.json) and [earlier rooms](switchyard-earlier.json) cover two classic and two gun-game samples per build, 90 seconds each with 15 bots. All eight runs show device use and bot impacts. Across 24 maps, [139 cover pieces](routes.json), [286 walks with 196,788 matching frames](paths.json), [both ramp approaches](crossings.json) and 2,368 bot visits passed. The [relay](relay-races.json), [signal](signal-races.json), [dispatch](dispatch-races.json), [Saffron](saffron-races.json) and [original](races.json) opening suites cover 1,664 races per build.

## Visibility and cost

[The tram comparison](lockplate.json) covers 19 cameras, two zooms, three tiers and two renderers. The 76 photo pairs include 228 feature checks and 60 checks specific to the new panels and post. [The workshop shields](shields.json) passed 168 feature checks. [The Saffron tide gauge](telltale.json) retained all 72 photo pairs. [Removing two enclosed faces](telltale-cost.json) there saved 108 submitted vertices across 20 views with either rendering path.

In [20 Switchyard views](views.json) the submitted vertex total rose from 1,093,047 to 1,142,340. Draws held at 242 and ranges went from 527 to 525. The [54.59 m replay](depot.json.gz) has one host and 15 bots. The [performance check](performance.json) compares multi-draw off and on within Lockplate. At 800 × 450 on Intel UHD 770 with multi-draw enabled, 95th percentile frame times were 2.5 ms on High, 2.3 ms on Balanced and 2.4 ms on Low. These local measurements depend on the machine. Actor masks and colours matched. See also [Canvas](lockplate-repeat.json), [lighting](lighting.json), [static controls](static.json), [fallback](fallback.json), [phone](tour-320.json) and [desktop](tour-1120.json). [The sound check](audio.json) verified silent background and footsteps at first launch and saved choices on return.

## Measuring the other maps

[The Wayfinder survey](survey.json) fired 208,896 shots on each build. Only Switchyard changed, losing 124 damaging samples and gaining none. Correcting the earlier summary, each build had 12,288 centre shots, zero hits on the selected opponent and eight on another opponent. All eight were in [Rosevault](rosevault.json). When cyan 1 or cyan 5 aimed at amber 7, amber 3 took damage. Removing amber 3 stopped the damage. Restoring amber 3 reproduced it across three character models. This is the next centre-shot investigation.

[Reproduction commands](../../../../context/TECHNICAL.md#lockplate-checks) · [Next assignments](../../../../tasks/engineering/city-exploration.md#next-in-line)

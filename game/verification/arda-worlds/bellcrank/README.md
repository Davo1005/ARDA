# Bellcrank · Switchyard

19 December 2026 · [Conductor](../conductor/README.md) → Bellcrank · [Open the offline comparison](index.html)

**The west siding now stops both shots beside the gantry. The east siding still needs work.** A tram driver has thrown the hand crank and pulled the copper lead from the automated reader. The two faces share a steel cabinet measuring 52 × 20 × 185 cm at (−7.29, −3.75). The switch, tram, ramp approaches and starting seats stay in place.

[![The red lever and dial beside the last tram](webgl-crank-1.jpg)](index.html#1)
[![The lead below the crossed-out socket](webgl-jumper-1.jpg)](index.html#3)

The [album](index.html) has 23 viewpoints at two zooms in both WebGL and Canvas. Open it from a checkout to drag between the two releases. Use [the striped edge](webgl-siding-1.jpg) to find the cabinet when approaching the siding. [The old switch](webgl-lever-1.jpg) and [the machine reader](webgl-reader-1.jpg) still face the outer rails.

## Who actually took damage

C and A denote cyan and amber. Numbers are one-based starting seats. The [focused shots](edges.json) include both postures, mixed models and occupied rooms. Each direction had 252 accepted shots per release. The table counts shots that hurt the aimed player.

| Direction | Conductor | Bellcrank | Matched view |
|---|---:|---:|---|
| A4 → C4 | 144 | 0 | [Before](before-amber4.jpg) · [After](after-amber4.jpg) |
| C4 → A4 | 144 | 0 | [Before](before-cyan4.jpg) · [After](after-cyan4.jpg) |
| C5 → A5 | 144 | 144 | [Before](before-cyan5.jpg) · [After](after-cyan5.jpg) |
| A5 → C5 | 144 | 144 | [Before](before-amber5.jpg) · [After](after-amber5.jpg) |

From A4 and C5, the world alone hid the target at 800 pixels wide for all 144 damaging angles on Conductor. At 360 pixels wide, 108 of 144 were fully hidden. The outward 0.432 m sample exposed one narrow column. In the standing Wayfinder control that column was 14 pixels tall. The glimpse on the west survives the repair, but the shot stops. The reverse directions had visible targets. The [512 centre controls](all-seats.json) and all 1,008 focused cases gained no visible actor pixels in any detail tier.

The following tests use different sets of angles and rosters. Each comparison uses identical samples in both builds.

| Test | Conductor | Bellcrank |
|---|---:|---:|
| [Switchyard occupied rooms](damage.json), 143,008 accepted shots, damaging samples | 4,656 | 3,512 |
| [24 maps](survey.json), 208,896 accepted Wayfinder shots, intended hits | 2,015 | 1,999 |
| Same 24 maps, another player hurt | 164 | 164 |
| Same 24 maps, interceptions on the 12,288 centre shots | 8 | 8 |

Only Switchyard changed in the survey. No sampled shot gained a victim or shifted damage to someone else. The dense Switchyard comparison removed 104 hits in each uniform roster and 936 in the mixed roster.

## Routes and cover

- The [placement test](placement.json) recorded the physical layout before the final corner art. The [tested positions](trials.json) include arm extensions and detached posts. In the last four searches the scout compared just the affected seat or seats, so a rejection can be made before replaying the full room. A changed path may have the same arrival tick.
- [Conductor](earlier-return.json) and [Bellcrank](switchyard-return.json) match on 68 rail returns, four team and posture walks, 26 bot turns, all 128 first contacts and all 32 deck approaches. Each team reached the deck first 64 times. The [motion check](sight.json) screened 24 of 92,160 directional samples, exposed none and changed no measured positions. The [paired movement records](switchyard-sight.json) also match the [prior traces](earlier-sight.json).
- In the [tram test](bellcrank.json), the old synthetic edge stance intersects the new cabinet. The same camera ray now extends 52 cm farther west in both builds. Four full-height angles removed the light leaks at the corners. All 36 placements at three detail tiers match the server box, including standing and crouching controls. [Platform shields](shields.json) had a separate check.
- [All 24 maps](routes.json) have 141 cover positions in total. The [286 directed walks](paths.json) match over 196,788 frames. [Two-way crossings](crossings.json), [phone](tour-320.json), [desktop](tour-1120.json), [crew](crew.json), [machine](machine.json) and [audio](audio.json) checks cover returns, zoom, default silence and saved preferences. The four [live bot samples](switchyard-rooms.json) and [previous samples](switchyard-earlier.json) cover Classic and Gun Game. These are independent runs.

## Rendering cost

Across the same [20 poses](views.json), Switchyard submitted 1,149,876 vertices, up 12,078. Ranges rose from 523 to 528. Draws stayed at 242. Rosevault submitted 2,758,152 vertices, down 1,056. The other 22 maps retained their counts. In [Rosevault](conductor.json), removing seven enclosed cabinet faces preserved the station photos, actor visibility, [end views, depth and shadows](conductor-cost.json). Both WebGL paths saved 1,056 vertices.

The [15-bot replay](performance.json) uses [one recording](depot.json.gz) for both submission paths, with matching actor IDs, depth and world pixels. The [lighting](lighting.json), [static rendering](static.json), [fallback](fallback.json) and [repeated Canvas views](bellcrank-repeat.json) checks cover the renderer independently. Frame timing depends on this machine and its workload.

## Next checks

1. [Glaze Circuit](glaze.json) has 12 hidden interceptions between C5 and A6. Removing the first victim exposes another damaging shot at an unseen player. Preserve the seed tray and sorting belt when screening the line.
2. [Switchyard](edges.json) still has the C5 → A5 graze. The tested eastern fittings altered seat seven’s approach. Retain both deck marks and the fuse post.
3. [Rosevault](rosevault.json) accounts for all eight centre interceptions. Removing C1 reveals A3 to C5. The shot still hits A3. Preserve the station-to-house walk and spawn clearance.

[Reproduction steps](../../../../context/TECHNICAL.md#bellcrank-checks) · [Work queue](../../../../tasks/engineering/city-exploration.md#next-in-line)

# Parcel · Coil Market

[Open the comparison album](index.html) · [Both starts](starts.jpg) · [Reproduce the checks](../../../../context/TECHNICAL.md#parcel-checks) · [Previous release](../rail/README.md)

The courier now starts behind the market lockers. Look for the gold wings above the sealed envelope. Turn around to find the same wings on the return box. The opposite face shows a torn ticket caught under a machine reader.

[![The crew’s return slot and torn ticket](webgl-door-1.jpg)](webgl-door-2.jpg)

[![The opposing reader, clamped receipt and matching locker behind it](webgl-back-1.jpg)](webgl-back-2.jpg)

In **Explore world**, choose **Visit front line → Crew mark → Locker row → 2×**. Choose **Sealed letter → Back to route** to return. The [locker row](locker-row-320.jpg) and [sorting tray](sorting-tray-320.jpg) are also reachable on a narrow screen. The album compares 14 fixed viewpoints with two zoom settings in both renderers. The [spawn photographs](starts.jpg) use each release’s actual seat coordinates.

## What changed at the start

Only cyan 1 moved, from (0, −19) to (3.6, −18.4). The street remains open. No other start, solid, ramp, doorway or hand-delivery stop moved. The [before](earlier-sight.json) and [after](coil-sight.json) checks use directed torso traces and aimed server pulses for both mark assignments at 60 ticks per second.

| Opponent | Former line | Initial mutual exposure on Rail, standing / crouched | First mutual sight on Parcel, standing / crouched |
|---|---:|---:|---:|
| Amber 1 | 38 m | 146 / 309 ticks | 71 / 120 ticks |
| Amber 8 | 43 m | 149 / 296 ticks | 71 / 120 ticks |

The two lines are blocked at spawn in all four stance combinations. [All 48 paired masks](starts.json) changed from visible to hidden. Clear controls remained visible. Of the other 124 standing directions checked at High, 16 still showed some of the actor, with identical counts in both releases. Cyan 3 looking at amber 3 shows 40 pixels, and the reverse shows 31. A torso test alone misses these silhouettes.

- The courier’s measured walk to shelter fell from 3.074 m to 1.548 m. Its standing deck arrivals shifted from ticks 473 and 472 to 504 and 503. [The 128 races](dispatch-races.json) still split 64/64. Median first contact stayed at 2.758 s.
- Across [92,160 directional samples](sight.json), 3,376 formerly open samples were blocked, 1,392 opened and 39,084 stayed open. Only the relocated track changed. Both assignments reduced exposure in the first second and across six seconds.
- [First contact](coil-timing.json) stayed equal 112 times, moved later 12 times and moved earlier four times. Against amber 2 the courier saw the first window at tick 70 instead of 179. It lasted 15 ticks, and total mutual sight in six seconds rose from 181 to 183 ticks. Against amber 6 first contact moved from 322 to 321, and mutual sight fell from 38 to 11 ticks.
- The earlier pairs reached shelter on all 16 measured branches. Separate seat-matched duels produced six opening shots on Rail and two on Parcel for amber 2, and none on either build for amber 6. Each pair used one schedule per release. These results describe those runs only.

## Travel, bots and rendering

The [original circuits](earlier-return.json) and [current circuits](coil-return.json) agree on 60 directed routes for each team and stance, including the 51.277 m trip through gate 07. Both bots completed 13 turns apiece. In [four new rooms](coil-rooms.json) all three bots used a device and opponent impacts ranged from 14 to 17. In the [four earlier rooms](coil-earlier.json) they ranged from 13 to 16. The 90-second observation ended during play in one new room and two earlier rooms.

| Check | Result |
|---|---|
| [Courier fittings](parcel.json) and [original landmarks](postmark-visibility.json) | 56 paired photographs with 40 changed, 168 feature views and 72 unchanged cover masks for the fittings. The previous letter, tray and gate checks passed with 108 cover masks. |
| [20 fixed views](views.json) | Coil Market went from 2,180,001 to 2,191,905 submitted vertices and from 1,686 to 1,689 ranges. Draw calls stayed at 761. |
| [16-seat playback](performance.json) | The same 143 recorded frames on Parcel with multi-draw disabled and enabled matched in actor identity, colour and depth at all three tiers. High median stayed at 0.8 ms. Balanced p95 rose from 2.80 to 4.19 ms. This comparison isolates batching within Parcel. |
| [Canvas repeats](coil-repeat.json) | Across four alternating release pairs, decoded median render time was 56.4 ms on Rail and 44.9 ms on Parcel. The small sample varied considerably. |
| [Switchyard geometry](switchyard-cost.json) | Across 20 views, reordering the workshop tools and using a single clipped face saved 768 vertices and one range with multi-draw, and 5,184 vertices without it. The 168 raw frames and 96 start trials matched. The first fallback run was slower. A reversed repeat matched at 1.7 ms median and 2.0 ms p95. |

[Switchyard’s timing review](switchyard-timing.json) compares Thaw with Rail. Twelve earlier contacts came from six pairs. Cyan 8 versus amber 4 moved from tick 109 to 21, with a 16-tick first window instead of 15. All 48 shelter walks screened both probes. The twelve separate duels produced no shots in the first six seconds. [Rail versus Parcel](relay-races.json) changed only the revision in the Switchyard race data.

## Checks across 24 worlds

- [132 cover positions](routes.json), [144 crossing traversals](crossings.json), [286 directed walks with 196,217 matching frames](paths.json), [96 dispatch trips](dispatch.json), [128 canopy trips](access.json) and [176 pier trips plus 34 rail trips](pier.json) passed. The [bot report](dispatch-races.json) records 2,368 navigation trips, 31 rooms, 96 deck rays and 22 pulse geometry checks.
- [Phone](tour-320.json) and [desktop](tour-1120.json) visits cover 72 stops and 72 returns each. All 48 optional visits were tested at both widths. [Lighting](lighting.json), [static rendering](static.json), [fallback](fallback.json) and [audio](audio.json) checks passed. Background and footsteps start silent and saved choices persist.
- [Three of 1,536 opposing start pairs](balance.json) still have direct lines, down from five. Breakwater, Opal Viaduct and Resonance each have one. At [Breakwater](breakwater.jpg) the lead pair remains exposed across 16 m until both deck arrivals in [all eight trials](breakwater-sight.json). The [reference races](races.json) split 63/63 with two ties.

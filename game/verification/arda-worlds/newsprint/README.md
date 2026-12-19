# Newsprint · Ink Junction

[Open the comparison album](index.html) from a checkout. The 38 views have a slider and a WebGL or Canvas selector. The [delivery gate](index.html#5) is easiest to find from the southern street. The [three-letter masthead](index.html#2) faces the van, and the [inspection lens](index.html#4) faces the arcade. The red diamond between the wings belongs to the printers. On the reverse the machine has bolted its lens directly over it.

[Before the reader](before-street.jpg) · [After installation](after-street.jpg) · [Delivery lane on a phone](delivery-lane-320.jpg) · [On air on desktop](on-air-1120.jpg)

## The shot that crossed the street

With all 16 seats filled, Amber 6 could hit Cyan 6 even when the target contributed zero pixels. At a +432 mm aim offset, the same shot also connected in a duel. The nearest edge of the printed cabinet hid the body, but the game's damage cylinder extended beyond it. A new 85 × 120 mm delivery reader intercepts the shot. Its bands follow all four sides of the collider, which stands 1.85 m high.

| Control at +432 mm | Result |
|---|---|
| [Dripline](before-a6-to-c6-occupied-432.jpg) | C6 lost 50 points while hidden. |
| [Newsprint](after-a6-to-c6-occupied-432.jpg) | The shot stops. |
| [Remove only the reader](after-a6-to-c6-postOffDuel-432.jpg) | The hit returns in the duel. |
| [Remove only the cabinet](after-a6-to-c6-screenOffDuel-432.jpg) | C6 becomes visible and the shot stays blocked. |

The alternative [56 mm extension](geometry-pilot.json) solved the shooting angle too. It changed a bot's reverse turn from 99 to 151 ticks. The selected [placement](placement.json) leaves 2.74 m between the reader and the cabinet. It preserves every sample on both supplemental 55-leg patrols and all 32 deck approaches. That receipt describes a geometry trial. The [published comparison](summary.json) and [photo records](edges.json) identify the final builds.

## What changed in testing

The reference is Dripline at `7c8ba987`. The shared art loader changes all map revisions. The only new collider and the only changed fixed-view draw totals belong to Ink Junction. The intro, weapon handling, movement, room rules, spawns and team routes are unchanged.

| Test | Result |
|---|---|
| [Occupied damage](damage.json) | 115,976 accepted shots per build. Each uniform roster falls from 1,068 hits to 1,032. Nine model combinations fall from 324 to zero on A6 to C6, and the isolated duel from 36 to zero. No new damage or transfers. |
| [Target visibility](edges.json) | All 1,032 retained hits have matching actor masks at both widths and all three tiers. At 360 px, 19 C5 to A5 and four A4 to C6 cases already lacked visible pixels. At 800 px all remaining recipients are visible. |
| [All 24 sectors](survey.json) | In 208,896 occupied Wayfinder samples per edition, only four hits disappear, all A6 to C6. Of 12,288 centre shots, eight still hit a different opponent in Rosevault. This 17-angle grid is coarser than the 109-angle room check. |
| [Street equipment](newsprint.json) | 76 image pairs across 19 poses, 228 equipment views and 84 additional detail views. All 144 actor masks match the previous scene plus a solid reference post. The original before and after masks are retained separately. |
| [Walking](ink-return.json) and [moving sight](sight.json) | The four [earlier circuits](earlier-return.json) match through the tower, both deck approaches, delivery lane, signed stops and return. Zero changes in 92,160 moving sight samples. [286 archived paths](paths.json) match for 196,788 frames. |
| [Opening races](signal-races.json) | Ink Junction retains 63 Cyan and 65 Amber first entries, with median first contact at 5.15 s. The seven suites cover 2,560 races per build. The candidate also passed 2,368 navigation trips and 31 room checks. |
| [Live rooms](ink-rooms.json) | Two 90-second samples in each mode had three device users and 8–15 bot impacts per sample. Compare [earlier rooms](ink-earlier.json). Counts vary with scheduling. |
| [Audio](audio.json) and [tours](crossings.json) | Background and footsteps start off independently. Saved choices survive the waiting room. The [320 px](tour-320.json) and [1120 px](tour-1120.json) routes cover all sectors. |

## Render cost

In [20 fixed views](views.json), Ink Junction submitted 1,349,406 vertices across 1,291 ranges, up 13,680 vertices and 12 ranges. The draw count stayed at 461. The new reader adds 116 triangles and the poster fittings add 158. The [143-frame recording](melbourne.json.gz) contains 15 bots and one host. [Replay](performance.json) compares two submission paths on the **same Newsprint build**. Actor IDs, depth and frame pixels matched. The two high-detail runs with multi-draw had p95 frame times of 1.55 and 1.70 ms on the test machine.

[Canvas](newsprint-repeat.json) occasionally stalled. In a [second pass](newsprint-idle.json), one candidate frame still took 425.1 ms. This measurement includes scheduling and a pixel readback. The source of the spike remains open. [Lighting](lighting.json), [static views](static.json) and [fallback](fallback.json) cover all 24 maps.

## Next investigations

- [Dyer’s Cut](next.json) has 40 A7 shots at C3 and C7 that still connect in duels with the target hidden at both widths. Four more occupied hits reach C5 from A5. [Candidate geometry](dye-trials.json) closes all 44 standard cases and 256 additional chord samples in a collision study. No new damage appeared in those samples. Isolate which parts of the thread hall and street hide the players, then test both patrols before changing the live map.
- [Breakwater](breakwater.json) needs a visible pier fitting and a route check before a second collision piece can ship.
- [Rain Gardens](dripline-cost.json) keeps its backing and trim. The faster-looking rearrangement added 1,152 vertices to the recorded trip. The crouched close-up still crops three dial marks.

[Reproduction steps](../../../../context/TECHNICAL.md#newsprint-checks) · [Work queue](../../../../tasks/engineering/city-exploration.md#next-in-line) · [Previous build](../dripline/README.md)

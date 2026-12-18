# Rail · Switchyard

![The four standing pairs before and after boarding](boarding.jpg)

The two teams now start beside the track. The crew fixed enamel plates over the first broken windows on two tram sides. Each outward face carries a wrench. Inside the yard, the crane’s red eyes still have power, but the copper leads below them have been cut. Ochre brackets mark the boarding points.

[Comparison gallery](index.html) · [Crew side](webgl-south-1.jpg) · [Machine side](webgl-innerSouth-1.jpg) · [Rear mark](webgl-cyanRear-1.jpg) · [Open centre](webgl-centre-1.jpg)

## Walk it

Launch [Switchyard](http://127.0.0.1:5081/?world=depot) and choose **Skip → Explore world → Visit front line**. Walk east along the platform towards the first window with a wrench. Look around the end of the tram to see the loose leads. The floor brackets behind you mark the two starts. In a match, seats 1 and 8 begin on this side of the tram. The raised crossing and both ground bypasses are still open.

- **Crew mark → Taped lens → Last tram → Back to route** shows who disabled the interlock. [Touch](taped-lens-320.jpg) · [Desktop](taped-lens-1120.jpg)
- **Visit crossing → Visit machine → Machine log → Raised signal → Rail lock → Back to route** follows the signal to the assembly arm. [Touch](raised-signal-320.jpg) · [Desktop](raised-signal-1120.jpg)

## Why the marks moved

A shield across the centre would obstruct a signed 26 m walk and its sightline. Both shields instead sit inside the existing metal, without changing the outer dimensions. Of [ten measured layouts](platform-trials.json), the single boarding line at x = 2.15 m screened every start, retained 64/64 deck entries and kept a straight first step on both sides. The split line at 1.75 and 2.00 m recorded 60 fewer visible directions over six seconds, but put the lead mark in line with the corner of the narrow cabinet. The single line also kept median first entry closer to Thaw. A shift to x = −1.10 m exposed five pairs.

Only the x coordinates of seats 1 and 8 changed on both teams. The lead positions remain at z = ±8 and the rear positions at z = ±13. The other twelve starts, facing, player physics, cover solids, ramps and bot steering are unchanged. Seat numbers in these results start at one.

| Test | Thaw | Rail |
|---|---|---|
| [Exposed Switchyard pairs at spawn](balance.json) | 4 of 64 | 0 of 64 |
| [Visible opponent masks at those starts](boarding.json) | 96 of 96 | 0 of 96 |
| [First deck entries, cyan / amber](relay-races.json) | 64 / 64 | 64 / 64 |
| Median first deck entry | 3.700 s | 3.983 s |
| Median first contact | 1.892 s | 2.283 s |
| [Visible directional samples through six seconds](sight.json) | 39,834 of 92,160 | 35,306 of 92,160 |
| Exposed pairs across all 24 maps | 9 of 1,536 | 5 of 1,536 |

**The timing tradeoff matters.** Of 128 races, 78 first contacts stayed at the same tick, 38 came later and 12 came earlier. All 72 races between unchanged seats matched. Cyan 8 and amber 4 first saw each other after 21 ticks instead of 109. Cyan 1 and amber 7 went from tick 353 to 115 on mark A. Their total mutual exposure in the six-second window went from seven ticks to fifteen. [The six-second comparison](sight.json) counted 6,358 newly screened directions and 1,830 visible at new times, a net drop of 4,528. The fixed-track checker still rejects any new exposure for an unchanged route. The boarding check compares the four moved positions separately and requires lower aggregate exposure during both the opening second and the first six seconds on each mark assignment.

## Evidence

- [Previous motion](earlier-sight.json) and [current motion](switchyard-sight.json) include both directions, each standing and crouched combination, both mark assignments and 32 walks to shelter. Before the move, simultaneous standing exposure at spawn lasted 0.700–0.900 s. It is now zero. On mark A, the four standing pairs reacquired sight on ticks 50, 50, 253 and 152. The nearest measured walks to adjacent shelter from the four new positions ran from 1.208 to 1.448 m.
- [Previous rail runs](earlier-return.json) and [current rail runs](switchyard-return.json) exercise all seats and both stances. All 68 returns finished within 2 mm. Seat 8 walks from the new mark to the original centre route and back. The centre and 12 cm offset routes, both 20 cm cabinet corrections and both outside rails remain intact. [House and dock entrances](pier.json) · [All 286 stored walks](paths.json) · [132 cover positions](routes.json)
- [Shield checks](shields.json) include 56 photo pairs in WebGL and Canvas, 168 feature views and 72 actor comparisons. The [older tram tour](tram-visibility.json) adds 108 actor comparisons. The [boarding masks](boarding.json) cover the four pairs, two directions, four stance combinations and three graphics settings. Depth-cleared silhouettes matched across the builds.
- [Bot checks](relay-races.json) cover 2,368 trips and 31 rooms. Four [prior](switchyard-earlier.json) and four [current](switchyard-rooms.json) 90-second matches cover Classic and Gun Game. All recorded three device users and at least one bot impact. These live samples vary between runs.
- [All 24 maps](crossings.json) passed 144 crossing traversals and 48 optional stops on [320 px touch](tour-320.json) and [1120 px desktop](tour-1120.json). Touch used browser emulation. [Audio](audio.json) was silent for new profiles and retained the selected mix through reload and a signed-in waiting room.

## Rendering

The [twenty fixed views](views.json) submitted 8,364 more vertices, two fewer ranges and the same 242 draw calls. [Static views](static.json), [lighting](lighting.json) and [Canvas rendering](fallback.json) passed on all maps. In the [16-seat replay](performance.json), multi-draw off and on matched colour and actor masks. High p95 measured 2.69 and 2.29 ms respectively. Low p95 measured 2.39 and 2.70 ms. Both are measurements of Rail. [Four alternating software pairs](switchyard-repeat.json) gave median decoded first renders of 16.05 ms on Thaw and 15.95 ms on Rail. This sample cannot establish a stable speedup.

[Rime Ferry](ferry-cost.json) retains the published geometry. Across the fixed poses, the case added 3,780 submitted vertices and the receiver added 6,624, while existing scenery contributed 3,684 fewer. None of 32,760 ordering trials reduced submissions. A separate regrouping matched the 168 frames and 144 actor masks, with the same median and p95 under multi-draw. [Unchanged sightlines](ferry-sight.json)

## Follow-up

On [Coalclay](coalclay-turns.json), all 32 arrivals matched [the swapped races](coalclay-races.json) and the previous release. Each of the ten detailed runs planned once. Cyan 1 slowed at ticks 44–52 and 61–69 through consecutive cell changes 5493 → 5366 → 5382. The request returned to full forward input on the second turn. Two further steps remained below 2 cm. No replan, strafe, stall or collision occurred. [Moving sight](coalclay-sight.json)

[Coil Market](market.jpg) has two of the five remaining open pairs. Cyan 1 sees amber 1 and 8 at 38 and 43 m along the delivery street. Compare the [four directions](market.json), [current circuit](coil-return.json), [movement](market-sight.json) and [64/64 deck baseline](dispatch-races.json) before a change. Breakwater, Opal Viaduct and Resonance have one pair each.

[Start on another computer](../../../../context/START-HERE.md) · [Run the checks](../../../../context/TECHNICAL.md#rail-checks)

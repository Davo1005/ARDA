# Sidelight · Rosevault

19 December 2026 · [Turnback](../turnback/README.md) (`542f1f1f`) to Sidelight · [Inspection album](index.html) · [First sight](step.html) · [Repeat the checks](../../../../context/TECHNICAL.md#sidelight-checks)

## Where the fourth pulse goes

At [Rosevault](http://127.0.0.1:5081/?world=yerevan), choose **Skip trailer → Explore world → Visit front line → Visit crossing → Cover view**. Press **Next sign** six times to reach **Ticket punch**, then **2×**. One hole in the ticket glows amber. The peaks and red sun match the luggage tag. Move to **Optical gate** to see the same peaks over the lens. Use **Back to route → Other side** and repeat the visit. The machine has replaced the landscape with a code and crossed out the fourth hole.

![The two ticket punches at the first approach](webgl-ticket-2.jpg)

[Ticket from the return lane](webgl-reject-2.jpg) · [Ridge over the lens](webgl-patch-2.jpg) · [The other face](webgl-scope-2.jpg) · [Touch capture](ticket-zoom-first-320.jpg)

The [four guided views](sidelight.json) passed 48 feature checks and 72 player-mask comparisons. Both zooms work in WebGL and Canvas. [The rest of the station](boards/bobbin.json) retained the two west bindings, luggage labels, departure board and counter controls across 28 camera positions. [Keyboard and simulated touch](panels.json) passed 32 stops, four postcards and all returns to the saved camera.

## Who can see Amber 3?

**All 248 occupied shots from Cyan 5 hit Amber 3 for 50 damage each.** Cyan 5 aims at Amber 7. A teammate, Cyan 1, stands in the way and then steps 1.5 m to either side. Holding or removing C1 leaves the recipient unchanged. Removing A3 makes the same shot miss. Each sample uses a fresh room. The [before](before-step.json) and [after](after-step.json) runs each accepted 1,400 shots including the controls.

[Move through the half-second recording](step.html) or open the enlarged [left](rosevault-left-800-off.jpg) and [right](rosevault-right-800-off.jpg) standing views. Each table entry gives the first tick with a colour change inside the A3 mask. A second number marks the tick from which colour persists through tick 30. Divide ticks by 60 for seconds.

| Width and smoothing | C5 / A7 | Left, server | Left, client | Right, server | Right, client |
|---|---|---:|---:|---:|---:|
| 360-off | SS | 9 | 12 | 9 | 12 |
| 360-off | SC | 9 | 12 | 9 | 12 |
| 360-off | CS | 6 | 9 | 3 / 8 | 5 / 10 |
| 360-off | CC | 6 | 9 | 3 / 8 | 5 / 10 |
| 360-on | SS | 9 | 12 | 9 | 12 |
| 360-on | SC | 9 | 12 | 9 | 12 |
| 360-on | CS | 6 | 9 | 3 / 7 | 5 / 10 |
| 360-on | CC | 6 | 9 | 3 / 7 | 5 / 10 |
| 800-off | SS | 9 | 12 | 9 | 12 |
| 800-off | SC | 9 | 12 | 9 | 12 |
| 800-off | CS | 6 | 9 | 3 / 7 | 5 / 10 |
| 800-off | CC | 6 | 9 | 3 / 7 | 5 / 10 |

S means standing and C means crouching. C1 and A3 stand throughout. Left and right denote negative and positive world X. The client interpolates a regular stream of 20 snapshots per second. The server columns use the native pose on every physics tick. A 360 px view is 360 × 204. The 800 × 450 view uses native rendering. Small-screen smoothing only operates at widths of 480 px or less.

On the smoothed 360 px view, standing C5 sees colour on A3 at tick 12, or 200 ms, in both directions. The server pose first shows it at tick 9. When C5 crouches and C1 moves right, colour appears at tick 5, disappears at ticks 7–9, then remains from tick 10. An isolated pixel does not establish that a player can recognise a target. No network jitter or physical handset was tested.

The [renderer comparison](rosevault-step.json) includes the positions with C1 held still and removed. It separates the body from its boot shadow. A colour difference elsewhere in the crop can be unrelated to A3. In the original run, some held-C1 controls at tick 17 registered colour changes outside the mask. [Eighteen repeated checks](rosevault-rgb-controls.json) at ticks 16–18 showed zero body and colour pixels. The viewer counts only changes overlapping the body mask. Across **2,976 paired rows**, the first and sustained ticks matched in both builds. The [full measurements](rosevault-frames.json) retain 12 rows with at least one differing field, including 0 changed body masks and 0 changed counts of colour pixels on the body.

## Route and rendering checks

- [All 32 door returns and both 53-leg patrols](rosevault-return.json) match [Turnback](earlier-return.json). [The binding test](waybill-damage.json) preserved 202,016 accepted samples and all recipients. The [west approach](west.json) had no new or transferred damage. Its 456 centre interceptions remain. [92,160 moving sight samples](sight.json) showed no changed positions or visibility.
- [Both teams](routes.json) and [all starts](balance.json) passed on all 24 maps. [286 directed walks](paths.json) matched over 196,788 frames. Ten opening suites matched in 3,456 comparisons. The [main suite](races.json) includes 2,368 bot trips. Two Classic and two Gun Game [room observations](encounters.json) recorded device use and bot impacts.
- [Desktop](tour-1120.json) and [emulated touch](tour-320.json) returned from 72 detours each. [Audio](audio.json) stayed silent on first launch and respected saved choices. [Lighting](lighting.json), [static views](static.json) and [Canvas](fallback.json) passed.
- Rosevault alone changed revision. Across five [fixed views](views.json), draw submissions rose from 641 to 645 and submitted vertices from 2,768,586 to 2,781,870. The other 23 maps retained their counts.
- The [moving inspection benchmark](inspection-times.json) alternated both builds over 192 samples each. Median time rose from 1.6 to 1.7 ms. The 95th percentile changed from 2.4 to 2.3 ms. A separate [16-seat replay](performance.json) compared rendering modes within Sidelight. The two High runs with multi-draw enabled measured 6.50 and 4.85 ms at the 95th percentile. Timing on a shared desktop varies with other work.

The [work queue](../../../../tasks/engineering/city-exploration.md#next-in-line) prioritises Switchyard’s moving east angle. A later Rosevault test will vary snapshot delivery.

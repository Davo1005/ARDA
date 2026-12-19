# Flagman · Switchyard

[Compare the drawers and 24 crossings](index.html) · [Inspect both sight lines](step.html) · [Repeat the checks](../../../../context/TECHNICAL.md#flagman-checks)

On December 19, 2026 we compared Flagman (`depot` revision `13d9a26f`) with [Sidelight](../sidelight/README.md) (commit `553f0420`, revision `38587b77`). The other 23 map revisions stayed the same. Open the HTML files from a checkout to use the controls offline.

## Find the last departure

Start [Switchyard](http://127.0.0.1:5081/?world=depot) and choose **Skip trailer → Explore world → Visit front line → Visit crossing → Cover view**. At **Tram interlock**, take **Hand switch → Flag locker → 2×**. The crew kept an oil lamp and a repaired pennant next to the clear track sign. Follow **Track reader → Flag scan → 2×**. The machine splits the pennant in two and crosses out the track. **Interlock** closes the loop. **Back to route → Other side → Cover view** puts the scanner first.

| View | Earlier and current game | Touch layout |
|---|---|---|
| Manual switch | [WebGL](webgl-lever-2.jpg) · [Canvas](canvas-lever-2.jpg) | [Lever](hand-switch-first-320-2x.jpg) |
| Crew drawer | [WebGL](webgl-locker-2.jpg) · [Canvas](canvas-locker-2.jpg) | [Three stitches](flag-locker-first-320-2x.jpg) |
| Track reader | [WebGL](webgl-reader-2.jpg) · [Canvas](canvas-reader-2.jpg) | [Bypass](track-reader-first-320-2x.jpg) |
| Scanner drawer | [WebGL](webgl-scan-2.jpg) · [Canvas](canvas-scan-2.jpg) | [Broken signal](flag-scan-first-320-2x.jpg) |

The [two low panels](flagman.json) share the benches’ transforms and fit behind the handles. They add 317 triangles. The manual switch and track reader serve as controls. All 48 detail views passed across the two renderers, two zoom levels and three settings. The 72 standing and crouched actor comparisons showed no pixels gained or lost at the front, edge or rear of cover.

The [walkthrough](flagman-tour.json) used keyboard input at 1120 px and emulated touch at 320 px. Both directions allowed a metre of forward travel at all five stops. The checks cover 40 photographs, 16 saved postcards, four scenic returns and four returns to the same magnified crossing.

## Which shooter can see the other?

In separate trials each fifth player steps east while the other 15 players hold their places. We compared [native damage](after-switchyard-step.json) with [the game camera](switchyard-step.json) at ticks 0–15. Each tick spans 16.67 ms. A shot uses a fresh copy of the room. The browser draws remote players from ideal 20 Hz snapshots. Continuous colour means at least one changed pixel on the target body in every remaining sample.

| Shooter and offset | First hit | Continuous colour at 800 × 450, smoothing off | Continuous colour at 360 × 204, smoothing on |
|---|---|---|---|
| A5 → C5, −378 or −432 mm | 0 | 0 | 0 |
| C5 → A5, +378 mm | 0 | 2 | 3, or 2 with the shooter standing and target crouched |
| C5 → A5, +432 mm | 0 | 2 | 3 |
| A5 → C5, −360 mm, standing | 1 | 0 | 0 |
| C5 → A5, +360 mm, standing | 1 | 2 | 3 |

**The existing visibility gap remains.** At +432 mm the small display shows an isolated trace at tick 0, hides the target on ticks 1–2, then shows it from tick 3. [Repeated standing checks](switchyard-controls.json) confirmed 52 mask pixels and 42 changed colour pixels at tick 0. A few changed pixels may be too faint for a player to recognise. Changing resolution and smoothing together leaves the cause open. No physical handset was tested.

The [native controls](../../../qa/SwitchyardStep/README.md) distinguish a 360 mm chord from the two tangent offsets. Both directions and all four posture pairs block that chord at spawn. It opens after 4.167 mm of eastward motion and closes on return. The two releases agreed on all 4,424 independent shots, 576 [rendered samples](switchyard-frames.json) and 30 [standing photo pairs](switchyard-photos.json). No hit changed recipient. The [full room sweep](room-damage.json) also matched, with 3,424 damaging shots out of 143,008 accepted per build.

## Movement and cost

- [Both teams](routes.json) reached cover, the ramps and the bypass. [Moving sight](sight.json) matched over 92,160 samples. The [rail check](switchyard-return.json) retained 68 returns, four reverse walks and both 494-tick patrol legs. All 10,609 positions on the 32 deck tracks matched. The [four room runs](encounters.json) recorded device use and bot impacts in both game modes.
- All 3,456 opening comparisons across ten suites and 24 worlds matched. The [286 existing walks](paths.json) retained 196,788 frames. [Keyboard](tour-1120.json) and [touch](tour-320.json) covered every crossing. [Audio](audio.json) kept ambience and footsteps off at first launch and restored the player's choices.
- [Five fixed views](views.json) kept 242 draw submissions in Switchyard. Submitted vertices rose from 1,135,704 to 1,145,115. [Paired inspection timings](inspection-times.json) include a one-pixel readback because some unsynchronised submissions measured below the clock resolution. Across 192 High samples per build at 800 × 450, median time went from 7.50 to 7.85 ms and p95 from 9.9 to 10.1 ms. Shared desktop scheduling can affect those differences.
- The [16-seat replay](performance.json) toggles multi-draw on the same Flagman build. Its fixed cameras and pixels matched. High medians with multi-draw enabled were 0.8 and 1.1 ms. The replay omits the inspection readback. [Static views](static.json), [lighting](lighting.json) and [Canvas fallback](fallback.json) passed all 24 worlds.

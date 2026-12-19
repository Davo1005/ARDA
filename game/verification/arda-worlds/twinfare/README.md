# Twinfare · Switchyard

19 December 2026 · [Compare the ticket drawers](index.html) · [Watch the first step](step.html) · [Repeat the checks](../../../../context/TECHNICAL.md#twinfare-checks)

One punched ticket carries two passengers. The machine behind the opposite desk has put the child in a separate cell. Find the [brass punch](twinfare-punch-2.png), the three coloured tickets and the [six-blade reader](twinfare-fare-2.png) on the west side of [Switchyard](http://127.0.0.1:5081/?world=depot).

Choose **Skip trailer → Explore world → Visit front line → Visit crossing → Cover view → Hand switch → Ticket punch → 2×**. Choose **Fare scan → 2×** to see the clamps. **Flag locker → Track reader → Flag scan → Interlock** completes the circuit. Choose **Back to route → Other side → Cover view** to walk it in reverse.

We compared Foldline (commit `5c79b0fd`, map revision `13d9a26f`) with Twinfare (`0a5f9b2c`). Only the `depot` revision changed across [24 worlds](crossings.json).

## The flash at the east reader

A player looking down the track could see a trace of the opponent for one tick, lose it for two and see the edge again on tick 3. A narrow steel strip joins the reader to the gantry inside the two existing collision volumes. The transfer crane’s outer ribs had stopped half a millimetre short of the reader. We preserved the guard silhouette, movement, server hit tests and the player's choice of edge smoothing.

[Recorded colour](switchyard-flicker.json) counts visible pixels on the standing target after excluding boot shadows. Each sequence runs from tick 0 to tick 3 at 60 Hz. The shooter steps east while tracking the opponent.

| Direction and display | Foldline | Twinfare | Twinfare with only the strip removed |
|---|---|---|---|
| C5 → A5, +432 mm, 360 × 204, smoothing off | 13 / 0 / 0 / 3 | 0 / 0 / 0 / 3 | 13 / 0 / 0 / 3 |
| C5 → A5, +432 mm, 360 × 204, smoothing on | 42 / 0 / 0 / 16 | 0 / 0 / 0 / 16 | 42 / 0 / 0 / 16 |
| C5 → A5, +432 mm, 800 × 450 | 0 / 0 / 3 / 12 | 0 / 0 / 3 / 12 | 0 / 0 / 3 / 12 |
| A5 → C5, −432 mm, 360 × 204, smoothing on | 57 / 11 / 16 / 19 | 11 / 11 / 16 / 19 | 57 / 11 / 16 / 19 |

The [camera controls](switchyard-camera.json) held the viewpoint still and advanced the rest of the room. The old trace stayed visible. Turning by one eighth of a pixel either way removed it. Changing the game’s smoothing option alone left the flash present. Two denser grids using the same field of view showed no colour on ticks 0–1 and a sliver on tick 2.

Only 16 of [1,152 paired samples](switchyard-frames.json) changed. All were at ±432 mm on the small display on tick 0. All four stance combinations lost the C5 flash. The opposite view retained colour in all four. Every later tick and every desktop sample matched. Removing only the strip restored all 1,152 original measurements. [30 photo pairs](switchyard-photos.json) include magnified views and full frames where available.

**An early hit is still possible.** At +432 mm C5 can damage A5 before the standing model shows any colour on the small display. The +360 mm chord remains blocked at spawn in both directions and all four postures. It opens after the first 4.167 mm of eastward movement and closes on return. The next Switchyard check will compare the model’s silhouette with the server’s target cylinder.

## Reliable shot timing

The [test clock](switchyard-clock.json) used to advance the shooter after the captured pose if a test ran slowly. A controlled 4 ms delay moved the shooter 24 mm in the tick 12 trial, turning a hit into a miss. The [fixture](../../../qa/SwitchyardStep/README.md) now stops the room clock before the players join and advances movement by explicit ticks. This change affects only the test harness.

- Two runs of each build produced byte-identical receipts within that build. [Foldline](before-switchyard-step.json) and [Twinfare](after-switchyard-step.json) agree on 384 complete rows and 4,040 controls. Each run recorded 1,076 hits on A5, 1,076 on C5 and 2,272 misses. The [signed input](signed-frames.json.gz) also matches these rows.
- The [occupied-room sweep](room-damage.json) retained 3,424 damaging shots among 143,008 accepted shots per build. [Moving sight](sight.json) matched across 92,160 samples.
- [Four circuits and two 13-turn patrols](switchyard-return.json), 32 deck tracks, 68 rail returns and [32 approach and 32 shelter traces](cover-approaches.json) matched. The [four local rooms](encounters.json) each recorded three bot device users and bot impacts.
- Across the 24 maps, [both teams](routes.json) reached cover and the bypass. All 3,456 opening comparisons and [196,788 frames over 286 prior walks](paths.json) matched. [Ambience and footsteps](audio.json) start silent and retain the player's choices.

## What the extra artwork costs

The punch and reader add 382 triangles and the steel strip adds 12. [Six inspection views](twinfare.json) produced 24 image pairs, 72 feature checks and 108 unchanged actor masks across WebGL and Canvas testing. The [four earlier views](equipment/flagman.json) also passed. The [native photo pairs](west-drawers.json) show identical controls at both zoom levels.

The [tour](twinfare-tour.json) covered 28 stops, 56 photos, 24 postcards, eight scenic returns and four returns to the saved magnified crossing. We tested keyboard input at 1120 × 790 and emulated touch at 320 × 568. A physical handset remains untested.

The [fixed views](views.json) kept 242 draw submissions. Vertices rose from 1,145,115 to 1,183,485. Both High inspection runs used 288 moving frames per build at 800 × 450 with a one-pixel readback.

| Run | Median before → after | p95 before → after |
|---|---|---|
| [First pass](inspection-times.json) | 7.45 → 7.60 ms | 9.7 → 9.9 ms |
| [Repeat](inspection-quiet.json) | 7.30 → 7.45 ms | 9.6 → 9.8 ms |

The [16-seat replay](performance.json) compares multi-draw disabled and enabled within Twinfare. Both paths retained identical fixed-view pixels. With multi-draw enabled the two High medians were 1.1 ms. That replay measures a different workload from the inspection runs.

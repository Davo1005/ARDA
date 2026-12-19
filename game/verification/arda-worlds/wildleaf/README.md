# Wildleaf · Reedline Conservatory

[Open the viewer](index.html) and slide the divider across the herbarium. [Sight](index.html#sight) pairs the two players’ views with the server’s timing. [Story](index.html#story) replays the choices using the actual game screenshots. [24 maps](index.html#worlds) compares 3,072 distinct starting assignments. All four sections work offline.

In Explore, choose **Save a bloom**. The AI has marked a moth as a pest. A gardener’s blue marks on the gallery pipe lead to the same spots on its wings. Follow the pollen to find which plant needs the moth. Try **Notice → Pipe → Wings → Two → Bells → Vault → Light**. A wrong count sends you to the broken feed. A wrong plant takes you to the reeds. You can retry either choice.

## Two fixes found on the walk

- **Weaver walk** used to stop at the unfinished mat. Selecting the tucked strip loaded an older scene without the nursery screen. Both mat states now include the complete gallery. The [scene test](../../../qa/wildleaf_weave_check.mjs) reproduced the failure on Tideprint and passed on Wildleaf. Both the [desktop](walk/walk.json) and [touch](walk/portrait/walk.json) runs weave and lift the strip, then check restart and reload.
- At 1120 × 790 the long place name wrapped the toolbar, placing the bottom of the picture 47 px below the viewport. The scene now shrinks vertically to fit. [Both story runs](story/wildleaf.json) check 44 visits each, including manual zoom, reduced motion and return. At 320 × 568 the smallest scene was 138 px high.

The [88 photo pairs](art/wildleaf.json) show 12 fixed views and 32 moving views on both WebGL and Canvas. The wider spacing between paint layers keeps the blue marks visible from across the yard. The original WEAVE sign overlaps part of one flower cluster on the north wall. The crescent and the pollen trail remain visible.

## Crossings and cover

The [native replay](comparison.json) matches 34,968 poses over 32 paths against [Tideprint](../tideprint/README.md) at `4eccbd1c`. Both the moving and stopped trials retain all 128 first openings. Cyan arrived first 62 times and Amber 66 times. There are 103 assignments with separate windows and four single-tick openings.

| Players and destinations | First clear shot | What happens next |
|---|---|---|
| Cyan 8 → A, Amber 6 → B | Ticks 156–159 | The pipe blocks the shot at 160. It reopens at the herbarium at 500. |
| Cyan 8 → B, Amber 6 → A | Tick 442 | The centre line clears the herbarium corner by 64.82 mm. |
| Cyan 7 and Amber 6, either way | Tick 348 only | The shot clears the console by 0.52 mm. The crate blocks it on the next tick. |

Holding the first arrival changes later windows in seven assignments on both builds. For example, when Amber 1 stops at B, Cyan 1 has an extra opening at ticks 612–640 that does not occur while both keep moving. A clear centre shot measures one line through the scene. A player can still see part of a rival when this line is blocked.

- [Returns](after-reedline-returns.json) include both stances, 288 doorway returns, 96 shelter returns and 53 patrol legs per team. [Moving sight](sight.json) matched over 92,160 samples. [Four local rooms](reedline-rooms.json) recorded 2,456 states and 56 bot-to-bot impacts. Every bot travelled at least 95.65 m.
- [13,020 body masks](motion/wildleaf-sight.json) matched, including 2,130 samples outside the frame. All 6,544 floor checks matched. Suppressing the new artwork reversed 863 colour differences. In 107 smoothed small-frame samples the count of contrasting body pixels changed. No visible actor disappeared.
- [All 24 maps](routes.json) retain their [first arrivals](first-arrivals.json) across 3,456 comparisons. [286 paths](paths.json) match over 196,788 frames. [20 walks](walks.json) retain 68 stops and 8,338 camera frames. [32 story checks](story-checks.json) cover 15 maps. Both [desktop](tour-1120.json) and [portrait](tour-320.json) tours include 72 detour returns. [Audio](audio.json) retains silent defaults, saved preferences and waiting-room behaviour.

## Rendering cost

Across five [fixed views](views.json), draw calls stayed at 175. Submitted ranges rose from 353 to 360 and submitted vertices rose from 838,275 to 857,259. Each run below sampled 288 frames per build at six viewpoints and two zoom levels. Times include WebGL finish and a one-pixel readback at 800 × 450. The last run loaded Wildleaf first.

| Pass | Tideprint median / p95 in ms | Wildleaf median / p95 in ms |
|---|---|---|
| [First](inspection-first.json) | 3.3 / 7.4 | 3.8 / 7.9 |
| [Repeat](inspection-quiet.json) | 2.5 / 6.7 | 2.9 / 6.5 |
| [Reversed](inspection-reverse.json) | 3.6 / 6.2 | 4.2 / 6.3 |

Median frame time rose by 0.4–0.6 ms on this desktop while other checks were running. The [16-seat replay](performance.json) uses the [143-frame recording](../dewpoint/reedline-conservatory.json.gz) to compare single and multi-draw on Wildleaf. The fixed-view audit matched cameras, pixels and frustum candidate counts. Physical handset performance and internet play remain untested.

[Reproduce the checks](../../../../context/TECHNICAL.md#wildleaf-checks) · [Next crossing at Cinder Library](cinder-seed.json)

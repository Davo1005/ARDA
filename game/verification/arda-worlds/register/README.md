# Register · Ink Junction

[Open the offline comparison](index.html) to move the divider across the earlier and current editions. See the cabinet from both streets, try the [story preview](index.html#story), or follow the two runners in [the corner test](index.html#sight). In the [local game](http://127.0.0.1:5081/?world=melbourne) skip the trailer and choose **Explore world → Find the bird**. No account is required for Explore.

## Find the bird

The AI has taken the radio. The printers send their warning on a sheet with a white sunbird. The eye is a decoy. Choose **South face → Left sheet** or **North face → Right sheet**. Follow the four colours under the print to the latch on the east end. Count the arrows and choose **Three → On air**. Both wrong choices allow a retry. **Return to start** restores the original view and zoom.

The [two playthroughs](story/register.json) cover both approaches, both retries, the side switch, manual zoom, reduced motion, broadcast, replay and return. The [book walk](walk/walk.json), [delivery lane](panels/delivery-lane.json) and [broadcast detour](panels/on-air.json) keep their original controls. The saved house draft is unchanged. Its release reference follows the updated scene.

## A corner measured in millimetres

At 60 Hz the centred shot from Cyan 1 to Amber 6 clears the northeast corner for just three ticks on their first approach. A visible shoulder can extend beyond cover while the centre is still blocked.

| Destination | Moving runners | First runner held at the deck |
|---|---|---|
| Cyan 1 to A, Amber 6 to B | 410–412, again from 453 | 410–412, again from 454 |
| Cyan 1 to B, Amber 6 to A | 409–413, again from 451 | 409–412, again from 454 |

On the first route the line clips by 0.3469 mm at 409, clears by 3.3726, 4.526 and 3.012 mm, then clips by 1.2851 mm at 413. The [native measurements](comparison.json) matched Slipmark across 26,724 samples, 32 paths and both trials of all 128 assignments. In 72 assignments the line opens more than once. Ten first open after a player reaches the deck. Cyan 5 to B arrives at 349, sees Amber 4 at 495 and the latter arrives at 783.

The [88 paired views](art/register.json) include twelve close comparisons and 76 moving or held comparisons in WebGL and Canvas. Cyan 1 sees both sheets and the east end. Amber 6 sees the striped edge and the mark under the eye. At the reopening, part of the bird is outside Amber’s view. The east end is hidden from that side. The source frames are 1280 × 720, reduced for the comparison page.

## A one-pixel regression caught before release

The first version of the east plate changed 170 body masks. In eight small-frame readings at tick 504 the last visible pixel disappeared when Amber 4 looked toward Cyan 6. Removing the 19 end faces restored it. Removing the top stripe alone had no effect. The final art uses a quarter of the initial layer spacing on the end. Its three arrowheads and register remain inside the cabinet.

- The [motion test](motion/register-sight.json) covers selected contact windows and 48 local walks. All 20,088 body masks matched. The views comprise 3,051 clear, 9,201 partial, 6,144 covered and 1,692 outside the frame. No player disappeared. All 10,644 ground height and material checks matched.
- Hiding the 221 decorative faces explained all 1,052 contrast differences. On-body colour counts changed in 140 readings with smoothing at the smaller size, ranging from −4 to +3 pixels.
- [Both patrols](after-ink-returns.json) retain 31 legs each. All 256 directed spawn checks were protected, and the 320 door returns stayed within 2 mm. [Moving sight](sight.json) matched over 92,160 samples.
- [Four local rooms](ink-rooms.json) supplied 5,783 playing snapshots. The twelve bots all used devices and travelled at least 212.539 m each. The log records 57 bot-to-bot impacts and 13 impacts on the stationary host during play.

## Across the game

Only Ink Junction changed map revision. The [24-map table](index.html#worlds) covers 3,072 distinct starting assignments. Overlapping suites ran 3,456 comparisons. The [286 paths](paths.json) matched over 196,788 camera frames. [Twenty walks](walks.json) retained 68 stops and 8,338 frames. All [thirteen story maps](story-checks.json) passed on keyboard and emulated touch. [Desktop](tour-1120.json) and [portrait](tour-320.json) tours include both approaches and [cover](retained/cover.json). The [audio check](audio.json) verified silent defaults, saved preferences, independent footsteps, mute and return to the waiting room.

## Rendering costs and limits

The [five fixed views](views.json) retain 461 draw calls in aggregate. Submitted ranges rose from 1,288 to 1,303 and submitted vertices from 1,369,350 to 1,388,358. Each pass below sampled 288 frames per build at six views and two zoom levels with WebGL finish and one-pixel readback. Other browser checks ran alongside the first three passes. We repeated the comparison in both orders as the last checks finished. Reversed passes loaded Register first.

| Pass | Slipmark median / p95, ms | Register median / p95, ms |
|---|---|---|
| [First](inspection-first.json) | 3.4 / 4.9 | 3.6 / 5.4 |
| [Repeat](inspection-quiet.json) | 5.1 / 7.7 | 5.2 / 8.4 |
| [Reversed](inspection-reverse.json) | 4.6 / 7.2 | 4.6 / 7.8 |
| [Final forward](solo-forward.json) | 6.4 / 8.6 | 6.7 / 8.6 |
| [Final reversed](solo-reverse.json) | 5.5 / 8.2 | 5.9 / 8.4 |

Register cost an additional 0.0 to 0.4 ms at the median and 0.0 to 0.7 ms at p95 in these local runs. The spread between runs was larger than the within-run change.

The [16-seat replay](performance.json) uses a [143-frame recording](../newsprint/melbourne.json.gz) to compare single and multi-draw submission on Register at three detail levels. Each tier checks 16 sampled frames, ten with visible actor pixels and twelve with occluded pixels. The fixed-view audit matched camera, pixels and frustum candidate counts. Measurements are local Chrome results. Physical handset performance and internet play remain untested.

[Reproduce the checks](../../../../context/TECHNICAL.md#register-checks) · [Next corner at Saffron Tideworks](saffron-seed.json)

# Highbeam · Kestrel Cableway

[Read the lamp](index.html) · [Try a message offline](index.html#transmit) · [Inspect the first visible pixel](ramps.html#flash) · [Run the checks](../../../../context/TECHNICAL.md#highbeam-checks)

Open [Kestrel Cableway](http://127.0.0.1:5081/?world=kestrel-cableway) and choose **Skip trailer → Explore world → Signal car**. A passenger in a stranded car is signalling across the yard. The survey lens has recorded the message and is sending a second pattern of its own.

| Stop | What to try |
| --- | --- |
| [Rescue gondola](story/highbeam-1120-radio.jpg) | Find two brass peaks framing a star on the radio. |
| [Rescue watch](story/highbeam-320-watch.jpg) | Read the marks below the hand lamp. Choose **Watch again** for another look. |
| [Rescue cases](art/webgl-cases-2.jpg) | Find the same badge on the case with blue bars. |
| [Stalled car](art/webgl-lens-2.jpg) | Compare the three identical cyan beats with the amber message above them. |
| [Return flash](story/highbeam-320-sl.jpg) | Enter three notes. Try a wrong answer and compare it with the marks under the window. |
| [Passenger](story/highbeam-1120-safe.jpg) | The crew’s short, long, short reply earns a steady green light. |

All [eight replies](story/highbeam.json) were exercised with keyboard and touch emulation. The repeated signal plays only on request. Reduced motion holds the lamp steady, with the marks visible. No sound is required. Only Explore draws the reply. The [Carrier walk](walk/walk.json), the [ordinary stops](panels/rescue-watch.json) and the [return viewpoint](panels/return-flash.json) retain their original cameras.

## Seeing the other runner

[Select Cyan 7 and Amber 6](ramps.html#76). Both run at 60 ticks per second. With their views aimed at each other the server has a clear torso line from tick 7 through tick 39. At 800 × 450 the display can show a sliver of a player earlier. [The magnifier](ramps.html#flash) separates the two tests.

- At tick 3, Cyan 7 sees one coloured pixel of Amber 6 at (403, 226). Substituting the server position for the position drawn from the 20 Hz updates removes it.
- When Cyan 7 stays at the start and only Amber 6 moves, a different pixel appears at (407, 226) on tick 45. Substituting the server facing alone removes it. Substituting only the position leaves it visible.
- Both effects occurred in both releases. [6,708 paired observations](motion/highbeam-sight.json) include 1,444 outside the frame and 5,264 matching on-screen masks. All six contrast changes occurred with the rescue cases behind the player. Masking the 54 new case faces restored the previous values. No visible body pixel was gained or lost.

[Native routes](comparison.json) matched over 18,472 positions. Both mark assignments yielded 28 Cyan and 36 Amber first entries. The totals hide two reversals, [Cyan 4 / Amber 5](ramps.html#45) and [Cyan 2 / Amber 3](ramps.html#23). These are races to the deck without damage.

[Both teams and stances](after-kestrel-returns.json) passed four circuits, 192 doorway round trips and two 25-leg patrols. The [four 90-second rooms](kestrel-rooms.json) recorded 71 bot-to-bot impacts across classic and gun-game. [92,160 moving sightlines](sight.json) matched.

## Rendering and regression tests

[56 comparison photos](art/highbeam.json) cover the radio, machine, rescue cases and car. The art preserves 3,479 original fixture faces and adds 178 faces with 372 triangles. All 168 feature views and 108 fixed actor masks passed. [The older fixtures](fixtures/windbreak.json) passed 204 feature views. [The lamp](lamp/lamp.json) adds 22 faces with 80 triangles when fully lit. Tests cover both sides of the cabin, two magnifications, WebGL and Canvas. Leaving the signal restores the same pixels.

[Twenty poses](views.json) retained 217 multi-draw calls. Submitted ranges fell from 570 to 569 and submitted vertices rose from 890,526 to 897,054. Each run measured 288 frames per release. The table shows local milliseconds in release order.

| Run | Ferryman median / p95 | Highbeam median / p95 |
| --- | ---: | ---: |
| [Initial](inspection-first.json) | 2.8 / 5.8 | 2.8 / 5.3 |
| [Repeat](inspection-quiet.json) | 4.3 / 7.8 | 4.5 / 7.5 |
| [Reverse](inspection-reverse.json) | 5.3 / 8.1 | 5.15 / 8 |

[The 16-seat replay](performance.json) compares drawing modes within Highbeam. These measurements come from this desktop. A physical phone and external network remain untested.

[24 maps](first-arrivals.json) matched 3,456 opening comparisons including repeats. [286 routes](paths.json) matched over 196,788 frames and [20 walks](walks.json) over 8,338 frames. [Audio](audio.json) starts with the background and footsteps muted and retains saved preferences. [The gallery checks](gallery-checks.json) cover both screen widths.

## Next inspection

[Parallax](index.html#observatory) accounts for 60 of the [186 openings](late-sight.json) in which first contact falls after the first deck entry. For Cyan 7 to B and Amber 4 to A, Amber arrives at tick 125, contact opens at 594 and Cyan arrives at 663. The [two patrols](parallax-return.json) and [moving sightlines](parallax-sight.json) are ready for comparison.

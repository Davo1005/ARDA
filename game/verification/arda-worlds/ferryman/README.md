# Ferryman · Tideglass Works

[Explore the crossing](index.html) · [Compare the two routes](ramps.html#53) · [Reproduce the checks](../../../../context/TECHNICAL.md#ferryman-checks)

Open the local [Tideglass Works map](http://127.0.0.1:5081/?world=tideglass-works). Choose **Skip trailer → Explore world → Send water**. Three flasks have to reach the far bank. The AI gripper has caught the crew’s brass tag. One flask is already on the float.

| Stop | Look for |
| --- | --- |
| [Half gate](story/ferryman-320-pump.jpg) | Follow the loop of pale cord on the middle flask. |
| [Sluice wheel](art/webgl-cover-2.jpg) | Three brass drops mark the water crew’s passage. |
| [Gate fault](art/webgl-machine-2.jpg) | A cut lead shows why the drive arm has stopped. Pick the tow line. |
| [Half-raised gate](art/webgl-gates-2.jpg) | Match the drops above the stripes. Mint bars lead to a closed gate. |
| [Water carriers](story/ferryman-1120-safe.jpg) | Send the two carriers and count the three gold seals. Replay to watch the wakes again. |

**Check seals** goes straight to the end of the crossing. Reduced motion also skips travel. The [story checks](story/ferryman.json) cover both wrong choices, retries, manual zoom, return, rewind and restart with keyboard input and touch emulation. The [Gauge walk](walk/walk.json) stays independent. Only Explore draws the carriers. Closing the story restores the original scene.

## The wheel and the raised crossing

[Compare Cyan 5 against Amber 3](ramps.html#53). On the route to B, Cyan covers 0.39 m more ground and still arrives at tick 676 instead of 803. The controller makes ten fewer waypoint changes. Amber reaches the deck at tick 790 in both runs. First contact moves from tick 254 to 115. Swapping marks reverses four of 64 results. [One other pair](ramps.html#54) reaches the deck just one tick apart.

- [Native routes](comparison.json) matched over 27,054 positions on 32 paths. Cyan reached the raised deck first in 56 of 128 trials and Amber in 72. These trials measure arrival times without damage.
- [Four circuits and both 41-leg patrols](after-tideglass-returns.json) passed. [Four 90-second rooms](tideglass-rooms.json) recorded 55 bot-to-bot impacts across classic and gun-game. [Moving sight](sight.json) matched on all 92,160 samples.
- [Wheel frames](index.html#wheel) show 3,130 visible body pixels at tick 8, then 1,604, 256 and zero at ticks 11, 14 and 17. At tick 11 the line to the torso centre is already blocked. The visible edge and the centre line answer different questions.
- [Paired observations](motion/ferryman-sight.json) cover 64 walks and two opening assignments. Of 8,112 comparisons, 522 were outside the frame in both builds. All 7,590 on-screen masks matched. Natural colour changed in 311 samples. Only 29 smoothed 360 px samples changed the count of coloured body pixels, by one or two.

## Rendering and regression checks

[The art pass](art/ferryman.json) preserves 417 original fixture faces. It adds 136 faces and 428 triangles around the wheel, gripper and gate. All 108 fixed actor masks matched. [Original seals and gauges](fixtures/tideglass.json) passed 168 feature views. [Tow geometry](passage/passage.json) contributes 112 faces and 218 triangles during the crossing. The check sampled 121 positions and compared the empty pool, launch, halfway point, arrival and reset at 1× and 2× in WebGL and Canvas.

[Twenty poses](views.json) kept 175 multi-draw calls. Submitted ranges increased from 269 to 283 and submitted vertices changed from 475,500 to 475,356. Each inspection run measured 288 frames per release. Times below are local milliseconds, in release order even when the command ran in reverse.

| Run | Rekindle median / p95 | Ferryman median / p95 |
| --- | ---: | ---: |
| [Initial](inspection-first.json) | 3.2 / 4.6 | 3.2 / 4.4 |
| [Repeat](inspection-quiet.json) | 3.1 / 4.9 | 3.2 / 4.6 |
| [Reverse](inspection-reverse.json) | 4.1 / 6.6 | 4.1 / 6.2 |

[The 16-seat replay](performance.json) compares drawing modes within Ferryman. The results do not establish speed on a physical phone or over an external network. Those remain untested.

[All 24 maps](first-arrivals.json) matched in 3,456 comparisons including repeats. [286 routes](paths.json) matched over 196,788 frames and [20 walks](walks.json) over 8,338 frames. [Audio](audio.json) starts with background and footsteps muted and respects saved settings. [Kestrel routes](kestrel-return.json) and [sightlines](kestrel-sight.json) are ready for the next pass.

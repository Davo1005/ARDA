# Rivetline · Opal Viaduct

[Compare the two cabinet faces](index.html) · [Watch the one-tick crossing](index.html#inspect) · [All 24 worlds](index.html#routes)

The scanner on the north side claims the track is intact. The crew marked the failed scan on the south side and painted the rescue cradle under the car. Six pieces of cover now carry amber measuring lamps. The readings show the ends of the survey van, the cabinets and the punched posts.

## Walk to the cabinet

Open [Opal Viaduct](http://127.0.0.1:5081/?world=opal-viaduct) and choose **Skip trailer → Explore world → Find the kite → Gate**. Switch back to 1× with **Z**. Step right with **D** past the wall, then walk straight toward the cabinet with **W**. Press **F** to enlarge the view. Walk around it to compare the two versions of the crossing. Use **Return to start** to restore your original view.

![The crew's account of the damaged rail, reached from the south gate](cabinet.jpg)

## Reading cover

Thick corner plates obscured part of the rival during the first trial. The release uses flat enamel signs and translucent measuring lines. The lamps follow the existing server dimensions. They use depth testing, and the projected light writes no depth. A player can see past the lit edge even where a pulse stops.

[The native audit](native/rivetline-navigation.json) repeats 141,594 torso segments with both players moving and again with arrivals held on the deck. In each run all 86,116 clear segments remain clear. Of 55,478 blocked segments, 135 still cross no opaque triangle. All 135 cross a projected marker on the responsible object. A light can meet a glancing line after the server’s first stop. See [the recorded contacts](native/rivetline-edges.json) for distances from both ends.

| Cover | Previously unmarked lines | Lines crossing light | Furthest contact from either end |
| --- | ---: | ---: | ---: |
| Survey van 23 | 40 | 40 | 0 mm |
| Gate 25 | 16 | 16 | 192 mm |
| Lockers 26 | 2 | 2 | 80 mm |
| Cabinet 27 | 69 | 69 | 197 mm |
| Teal post 28 | 2 | 2 | 0 mm |
| Gold post 30 | 6 | 6 | 519 mm |

The east end of post 29 remains bare. In the [photographic checks](art/rivetline.json), each renderer showed a change of at least 32 levels in one colour channel at the target in all 40 action views. Suppressing only the lamp showed its contribution in 40 WebGL and 38 Canvas views. The Canvas exceptions were A8 at tick 180 opposite C6 and C8 at tick 8 opposite A8. The painted mark is thin in both. A pixel difference alone does not establish recognition by a player.

## The open tick

The pulse between C6 and A7 reaches cover 26 at 388, crosses at 389 and reaches cover 30 at 390. These outcomes match the original on both team assignments. [Main comparisons](motion/rivetline-sight.json) and [edge controls](motion/rivetline-edges.json) preserve all 17,712 + 2,436 actor masks and 9,728 floor readings. The lights and paint can affect contrast.

[Active rendering checks](motion/rivetline-lights.json) cover 208 frames with weapons visible. The WebGL tests checked 312 blended light draws and the Canvas checks compared 52 depth arrays. No previously contributing actor disappeared. Nine individual pixels rounded to zero over the 52 smoothed 360-wide samples. At 389 the 640 × 360 WebGL contributions remained 31 and 47 pixels. The light tinted six and nineteen of those pixels respectively.

**Open issue** — The 640 × 360 Canvas view from C6 gives zero rival pixels at 389 on both builds, while A7 sees 31. Investigate this difference against WebGL before changing the geometry. Keep the single open tick and compare both directions with and without equipment. Desktop Chrome supplied the phone-sized tests. A physical handset remains untested.

## Movement, timing and replay

- The [movement report](native/rivetline-navigation.json) covers 112 directed routes, 24 crossings, 192 door returns, 96 shelter returns and 256 protected pairings. Both teams retain 45 patrol legs each. All 828 original recipient checks and 1,196 extra edge probes agree between builds. Four 90-second candidate rooms recorded 59 bot hits.
- All 3,456 races across ten suites matched. [286 walks](paths.json) matched across 196,788 frames. [22 guided walks](walks.json) retained 9,002 camera frames. [The kite story](sky/kitewire.json) and [original route](story/waypost.json) passed touch and keyboard checks. [Audio](audio.json) starts with background and footsteps off and respects saved choices.
- The 129-frame High replay p95 changed from [1.30 to 1.40 ms](art-replay.json), then [1.57 to 1.50 ms](art-late.json). A [five-round run](quiet.json) while other checks were active gave 2.08 to 2.58 ms. A [separate five-round run](isolated.json) gave 2.4 to 2.46 ms. These figures are variable across runs. Actor IDs, actor masks and static alpha matched throughout. [Batching](performance.json) also covers Balanced and Low.
- Seven views at 1× and 2× yielded 336 timings per release in each run. The first [forward inspection](inspection.json) gave 6.4 to 6.9 ms p95, the [reverse order](reverse-inspection.json) gave 6.4 to 5.3 ms. A repeat yielded [10.6 to 10.0 ms](quieter-inspection.json) and [7.2 to 6.8 ms](quieter-reverse.json) in reverse. These local measurements vary with system load.

[Repeat the checks](../../../../context/TECHNICAL.md#rivetline-checks) · [New machine guide](../../../../context/START-HERE.md) · [Offline controls](gallery.json)

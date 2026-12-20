# Breakline · A tug for the water crew

[Play the photographic story](index.html) · [Follow the search beam](index.html#reply) · [Compare the receiver](index.html#inspect) · [All destinations](index.html#routes)

In [Spindle Quay](http://127.0.0.1:5081/?world=cape-town), select **Skip trailer → Explore world → Guide tug**. The watch drone has found the boat that carries fresh water to the loft. Read the port’s radio code and decide which light should draw the patrol away. Guide tug also opens at the end of [Pass the scan](../tidemark/index.html).

<details>
<summary>Clues and controls</summary>

Try **Radio → Four → Blue → Buoy → Two**. Count the four cream patches on the life ring and trace the blue cable behind the latch. Watch the pennant as the pilot pulls away. **Signal** points the beam at the cabin. **Hook** gives a second view of the receiver and **Replay** runs the manoeuvre again. **Return to start** restores the visitor’s camera. The ship is beyond the sea wall. The story never grants access to the water.

</details>

## At the west quay

The tug carries a pair of water barrels. It pitches and rolls with the swell as the crew raises a two-sail pennant. The scanner, mooring buoy and launch move independently in three dimensions. The animation runs for five seconds in Explore. Reduced motion shows each settled pose. Leaving the story restores the usual view and the scene stays quiet in a match.

- [Scene and controls](geometry.json) compare both published layouts, material settings and all earlier meshes. All 20 choices lead to a valid view and can return to the start. Five stages were checked at all 121 animation ticks, including replay, two independent canvases and the match guard.
- [Recorded frames](film/rescue.json) include 41 views of the rescue per renderer, plus the empty quay, failed signal and settled outcomes. The [tour](trail/breakline.json) checks 42 visits at each width and both ways into the story. Desktop Chrome emulated the 320 × 568 touch screen. No physical phone was available.
- [Water crew](story/tidemark.json), [station](rosevault/waymark.json), [all 24 departures](departures.json), [walks](walks.json) and [audio preferences](audio.json) cover the retained routes and controls. Background sound and footsteps start muted.

## Where the receiver stops a shot

The [native sweep](native/breakline-navigation.json) compares [Waymark](https://github.com/Davo1005/ARDA/commit/ff6c1ddaa5c4833718fa8f12ecf332ade18e2c6e) with this release. It tests each team assignment with both players moving and again with the first arrival held. The counts below apply to each policy.

| Receiver 84 | Before | After |
| --- | ---: | ---: |
| Torso segments | 68,013 | 68,013 |
| Unobstructed shots hitting visible cover | 0 of 59,676 | 0 of 59,676 |
| Stopped shots missing the case and its fittings | 2,455 of 8,337 | 0 of 8,337 |
| Previously missing elevated crossings covered | 0 of 66 | 66 of 66 |
| Of those, crossings through the top | 0 of 12 | 12 of 12 |

The sweep first counts the older casing and post. See `torsoSweep.moving.shoulder` and `torsoSweep.held.shoulder` for the new contribution. The original 2,455 remain in the parent field for comparison. Large native recordings are compressed individually. Decompress them to their original filenames before feeding them back into a checker.

For C2/A8, the new rim covers ticks 399–448 and 537–540. At [540](art/webgl-ba-c2a8-a8-aim-540.jpg) the shot still reaches metal. At [541](art/webgl-ba-c2a8-a8-aim-541.jpg) the line is clear. The earlier five C1/A6 impacts at ticks 561–565 still meet the old post. C6/A3 first opens at 549 with just 0.8353 mm of clearance. The [descending shot at 627](art/crop-webgl-ab-c1a7-c1-aim-627.jpg) enters through the top.

The [402 paired photographs](art/breakline.json) include 165 views and 36 enlargements in each renderer. Of 94 sampled impacts on block 84 per renderer, 72 meet the new skin, 20 meet the original fender exactly and two at tick 398 enter the rubber 9.046 mm behind the plane. Four blocked views already hid the rival. All 46 clear views retained a visible rival, although some lower legs lost pixels. Disabling the new mesh restored all 148 timed reference masks per renderer.

## Routes, visibility and cost

[Movement](native/breakline-navigation.json) covered 136 routes, 224 doorway returns, 256 protected pairs, 92,160 sight samples and 832 story placements per build. An early baseline run had two moving bots without shots under load. The archived baseline and final runs each used four 90-second rooms and had all twelve bot participants active. Bot impacts were 61 and 59. Live bot counts can vary between runs. The 3,456 matched opening races and [286 paths](paths.json) agreed.

[Visibility](motion/breakline-sight.json) covers 25,974 paired readings, including 192 native walks. There were 6,368 mask changes, 4,826 partial reductions and no newly hidden or revealed actors. In 599 cases some pixels disappeared even though the pulse still reached the rival. At 640 pixels across, Amber 3 saw 470 rather than 477 rival pixels on the aimed view at tick 549. The original walks include both postures. Extra crouched views reuse recorded positions. All [318 checks without held items](motion/prop.json) retained the previously visible bodies.

| Local test | Before | After |
| --- | ---: | ---: |
| [High replay](art-replay.json), median / p95 | 0.90 / 1.85 ms | 0.90 / 2.40 ms |
| [Later replay](art-late.json), median / p95 | 0.90 / 1.60 ms | 0.90 / 1.70 ms |
| [Six inspection views](inspection.json), median / p95 | 2.80 / 4.20 ms | 2.90 / 4.00 ms |
| [Reverse order](reverse-inspection.json), median / p95 | 3.20 / 4.90 ms | 3.00 / 5.20 ms |

Both replays use the same 131 timestamps from a 16-player recording. The twelve sampled pixel checks retained actor IDs and masks. [Batching](performance.json) was checked separately on High, Balanced and Low. Timings varied with background work. The later p95 still increased by 0.10 ms.

The [rescue scene](film/rescue.json) uses 48 alternating pairs per renderer after six warmups at 1280 × 720. With the tug present the local median went from 6.65 to 7.95 ms with WebGL and from 1.10 to 6.65 ms with Canvas. Both had a 10.5 ms p95 in the rescue. WebGL includes synchronisation and a one-pixel read. Canvas measures software rendering and submission. Comparing the two renderers directly would mix different timing methods. An earlier [forced display readback](film/readback.json) in a tight loop caused large stalls even on the empty scene, with individual frames over half a second in both Canvas runs. The final check captures photographs before measuring either renderer and yields to the browser between pairs. All 94 frame records matched the original capture.

The next check is at the hall. For Amber 5 aiming at Cyan 5 at ticks 97 and 98, 640-off and 360-on still show 12 and 16 body pixels. Track the eight surface triangles in `shotProfiles.otherFacesAt97` independently of the harbour receiver.

## Verification

[Repeat the checks](../../../../context/TECHNICAL.md#breakline-checks) · [Continue on another computer](../../../../context/START-HERE.md)

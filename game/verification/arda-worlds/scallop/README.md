# Scallop · Light the lower span

Open [Opal Viaduct](http://127.0.0.1:5081/?world=opal-viaduct) and choose **Explore world → Light span**. The scanner shows an intact track. Walk around the cabinet to see what the crew actually drew. Choose **Turn → Cradle → Right → Three** to light a path under the stalled train. You can also begin at the end of **Fly signal**.

| [Afterrain](story/lanterns-before.webp) | [Scallop](story/lanterns-after.webp) |
|---|---|
| ![South arcade with a stranded carriage](story/lanterns-before.webp) | ![Mechanical swallow and three lamps](story/lanterns-after.webp) |

The crew’s [swallow](story/wire-after.webp) runs on a bowed cable. The wheels follow its slope. The wings fold and the three pairs of shutters slide open in order. A wrong pull engages the brake. **Retry** and **Replay** keep the visitor on the wire route. Reduced motion goes straight to the settled pose. The sequence runs in Explore only.

[Five browser runs](story/tour.json) tested all 16 choices on WebGL and Canvas, including arrival from the kite and both returns. Chrome used keyboard input at 1120 × 790 and simulated touch at 320 × 568. The initial invitation left only [90 px of scene height](kite/small-layout-before.jpg) at the end of the kite story. Wrapping the label within its button [restored 132 px](kite/safe-320.jpg). The [kite choices](kite/kitewire.json), [old walk](post/waypost.json) and [nursery pump](rain-return.json) passed. Physical phone timing and readability are still open.

## What the survey lights mark

The [interactive gallery](art/index.html) uses 56 photographs of Afterrain. Step sideways at the same angle, then compare equipment, body pixels and shadows. The original 22 samples represent rays touching visible equipment inside simplified cover volumes. Of these, 18 crossed panel 29, two crossed panel 27 and two crossed panel 30.

Each of 13 archived viewpoints was replayed at the origin and 5, 15 and 30 cm to either side, tracking the same target. The avatar animation stayed fixed during these samples. The [earlier](native/before/room.json) and [current](native/after/room.json) native rooms agree on 80 blocked shots and 11 hits. At zero offset all eleven blocked controls and both visible controls retain their original outcomes.

| Render size | Blocked centre, some body visible | Equipment alone | Neither | Clear shot with body visible |
|---|---:|---:|---:|---:|
| WebGL 360 | 21 | 16 | 43 | 11 |
| WebGL 640 | 21 | 27 | 32 | 11 |
| WebGL 1280 | 25 | 27 | 28 | 11 |
| Canvas 360 | 20 | 23 | 37 | 11 |
| Canvas 640 | 22 | 14 | 44 | 11 |

[1,365 comparisons](motion/scallop-after-sight.json) preserved all actor masks and colour samples. Panel 29 at +30 cm exposes only a boot shadow in four 640 px WebGL controls. The [geometric trace](native/after/trace.json) differs from hardware by four subsamples in three shifted views. The table uses the browser’s raster.

**Three grazing angles remain.** At C6 to A7 shifted −5 cm and A6 to C3 shifted −5 and −15 cm, the centre ray stops on a collision box with only the amber projection marking its boundary. The [3 mm trial](trial.json) filled the two gaps at panel 27 while preserving [the 91 shot outcomes](trial/room.json). During movement it changed 30 silhouette comparisons across three render settings. We removed it and retained the survey lights. Panel 26 also retains its original edge. No collision, damage or avatar adjustments shipped.

The [final moving replay](corners/rivetline-edges.json) matched all 2,436 views. It includes both cameras around 135 edge cases, other potential recipients and the signal bench. [Native guide checks](native/after-opal-story.json) retained 288 visits, 32 returns and 828 accepted room shots. [92,160 directional samples](sight.json) preserved exposure and positions. Four [90-second bot rooms](rooms.json) recorded 67 bot-on-bot hits.

## All 24 sectors

[Both teams’ paths](routes.json), [cover](retained/cover.json), [286 directed walks](paths.json) with 196,788 matching frames and [2,368 bot visits](nav.json) passed. Ten opening suites repeated 3,456 races. All [22 guided walks](walks.json) retained 76 stops. [24 local stories](departures.json) returned to the original camera. [Ambience and footsteps](audio.json) start silent and follow the saved choices.

The [atlas](atlas.json) retains its 144 photographs at 72 poses. Opal Viaduct was the only revision change. The three recaptured images were byte-identical. [Atlas checks](atlas/checks.json) covered both widths. [Static rendering](static.json) matched across all 24 sectors.

The [16-seat replay](art-replay.json) at 800 × 450 on High matched actor IDs, depth masks and 4,320,000 compared pixels. Across three rounds the pooled median changed from 0.70 to 0.80 ms, and the 95th percentile from 2.04 to 2.00 ms. Using the median at each identical camera time gave 0.70 ms on both builds. Variation between rounds exceeds the change. This measures match rendering and excludes the Explore animation.

[Release manifest](release.json) · [Reproduction commands](../../../../context/TECHNICAL.md#scallop-checks) · [Previous release](../afterrain/README.md)

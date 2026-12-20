# Pinion · The clockmaker’s bird

[Try the key and compare the route offline](index.html) · [Watch the flight](film/pinion.webp) · [Play Rosevault locally](http://127.0.0.1:5081/?world=yerevan)

The AI locked the clockmaker’s bird. The shelter star fits the key. Turn it three times and look for the two white stripes from the mother’s scarf. In the mirror, the bird points to four blue tiles. At the lane the same tiles carry a jug. Turn around for the clock that points back to the station.

| At the bench | At the market corner |
| --- | --- |
| [![The bird and its reflection](film/bird.webp)](story/webgl-1120-motion-portrait.png) | [![Looking back from the lane](film/after-return.webp)](story/webgl-1120-motion-sign.png) |

## Play

Choose **Skip trailer → Explore world → Follow thread → Gold → Two → Train → Two → Star → Clock**. Tap the key three times and once more to release the bird. The first button does the same work with **Wind** and **Fly**. You can also press **1** four times. **Reset** unwinds the mechanism. **Replay** repeats the flight. With reduced motion the shutters and bird go straight to the chosen pose.

Save **Clockwork bird**, then tap the blue tiles below the mirror or choose **Tiles**. Choose **Look back** and save **Way home**. **Arch** takes you back to the family. **Station walk** resumes the existing walk. The return board stays in the world during matches. The moving clock is a close inspection only.

## What changed along the walk

| View | Homewake | Pinion |
| --- | --- | --- |
| Unwound bench outside the new story | [Before](film/before-bench.webp) | [After](film/after-bench.webp) |
| Outbound jug | [Before](film/before-jug.webp) | [After](film/after-jug.webp) |
| Return face | [Before](film/before-return.webp) | [After](film/after-return.webp) |

The original bench and jug match pixel for pixel in these fixed views. On the first standing return view, the old jug covers two columns. The added clock board changes 353 pixels at 1× and 1,454 at 2×. The post masks part of the dial. Look for the arrow first. The [48 pairs](tiles/README.md) use normal standing and crouched heights. The story raises the lens 93 cm for the return portrait. The [gallery](index.html) compares the two photographs and reports separate counts from removing either sign. A four-pixel signal does not establish that someone can read the sign.

[The eight movement tracks](routes/README.md) cover both teams and stances in both directions. All 18,959 ticks match, with no accidental contacts. The side jamb rejected the initial camera placement by 25 mm. Moving it 20 cm leaves 175 mm. All 58 bot goals were reached. The original bench still intercepts a standing torso shot above the bench top. The bird stays away from the inspection camera. Forcing that model into free movement could put the tip above part of a player touching the bench.

## Playback and cost

- [Existing family choices](waymark/waymark.json) cover 20 edges at each width. [The six new runs](story/tour.json) include 32 stops each across WebGL and Canvas, normal and reduced motion, 320 and 1120 CSS pixels. Six WebGL downloads match the rendered frames. [Both player ports](live.json) also reproduce both postcards.
- [The film](film/film.json) samples 159 frames at 40 ms intervals with pauses at the detents. All 152 distinct images survive lossless WebP decoding. The renderer also passes 171 geometry samples. Each settled pose agrees with its reduced-motion version.
- [Clock timing](film/cost.json) uses three passes at 800 × 450, High, 2× in Chrome. With readback, the median and 95th percentile were 7.8 and 12.1 ms at the idle bench, 15.1 and 18.9 ms during flight, and 12.75 and 16.9 ms at rest after the flight. No flight frame exceeded 40 ms in 357 samples. These figures describe this computer. Touch checks used browser emulation.
- [Match and world checks](checks/README.md) cover movement, cover, bots, audio, camera returns, market depth and a recorded match. The strict centre check still flags 456 shots aimed at A7 that reach A3. All 32,976 stationary shots match the previous results. [The atlas](atlas.json) retains the 144 standard views. [The release](release.json) lists the five changed assets and all 24 map revisions. [Reproduction commands](../../../../context/TECHNICAL.md#pinion-checks) start with the archived checks.

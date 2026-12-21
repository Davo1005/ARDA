# Frostwheel · The arrow on the coat

Choose **Find the medics** in [Frostwheel](http://127.0.0.1:5081/?world=montreal). The bakery mural shows two workers carrying a stretcher. Look for the white arrow under the scarf on the right. Choose **Blue**. At 320 px wide the arrow is small at 1×. Switch to [2×](after-crewLast-320.jpg) to inspect the stitching.

- To see the [bakery first](after-carry-320.jpg), choose **Crew**. Try **Red**, then **Retry**. Choose **Blue** to see the [brass clasp](after-bundle-320.jpg). Take **Die → Four → Signs → Cross** to reach the [medics’ chest](after-chest-320.jpg).
- To see the [jammed press first](after-die-320.jpg), choose **Die → Four → Crew**. Choosing **Red** shows the [rear pole](after-wrongRear-320.jpg). Retry goes back to the full mural. Choose **Blue → Signs → Cross**, then **Again** for the other route.

## Public views and saved cards

The camera position, bearing, zoom and stance match Presswell for every stop. The question now occupies three lines on the 320 × 568 screen. The 2× image on the die-first route changes from 288 × 149 to 288 × 136 rendered pixels. The crew-first 1× image stays at 288 × 136. The 1120 × 790 keyboard views stay at 1044 × 571. At the rear pole, part of the blue coat can fall behind Expand or outside the 2× view. Both retries return to the mural.

The table compares the lightest and darkest grayscale values around the projected centre of the coat patch. Each value is their difference on an 8-bit scale. The test reads the in-game PNG at its native size, using the same patch location in each build. The nearby scarf, coat and shadow can contribute to the range. It measures local contrast. It cannot establish how often a player will recognise the arrow.

| Renderer and width | Crew first at 1× | Die first at 2× |
| --- | --- | --- |
| WebGL 320 | [60](before-webgl-carry-320.png) → [111](after-webgl-carry-320.png) | [38](before-webgl-crewLast-320.png) → [112](after-webgl-crewLast-320.png) |
| Canvas 320 | [82](before-canvas-carry-320.png) → [155](after-canvas-carry-320.png) | [82](before-canvas-crewLast-320.png) → [155](after-canvas-crewLast-320.png) |
| WebGL 1120 | [60](before-webgl-carry-1120.png) → [112](after-webgl-carry-1120.png) | [60](before-webgl-crewLast-1120.png) → [112](after-webgl-crewLast-1120.png) |

## Checks

[The tour records](tour.json) contain 240 paired stops. Each build ran the [Spokeline tour](../../../../qa/spokeline_tour_check.py) at both sizes in WebGL and Canvas. Each of the four runs covered 60 stops with both rescue orders, all three wrong answers, retries, repeats, manual zoom, reduced motion, three exact camera returns, a survey detour and exit. The mural itself is static. Both answer controls remained reachable, with at least 44 px on each axis on touch. Each clue line was on screen. The six postcards per build matched the captured scene pixels and included the Bakery caption.

The camera simulation moved a metre at each of the 16 named stops. The smallest measured clearance from the centre to a map block was 1.07 m. Eight additional walks per build used W or a held forward touch from the two bakery poses. Each went at least one metre along the intended bearing. After release the pose settled, and Return to start restored the original location and zoom. The exact end distance varies with input timing. These checks used Chrome with touch emulation and an actual keyboard event stream. They do not cover a physical handset.

## Repeat

Run `python -B game/qa/waystitch_story.py verify` with Python and Pillow from the repository root. The offline check replays the recorded assertions and validates all 24 screenshot pairs, twelve PNG files and their contrast measurements. The extra gallery views are controls for unchanged camera stops.

For fresh captures use Python Playwright with Chrome, an isolated Presswell build and a Waystitch build. Sealing updates this archive. The live command checks both input methods against the recorded Waystitch tour.

```powershell
python -B game/qa/waystitch_story.py before --url http://127.0.0.1:5081
python -B game/qa/waystitch_story.py after --url http://127.0.0.1:7286
python -B game/qa/waystitch_story.py seal
python -B game/qa/waystitch_story.py live --url http://127.0.0.1:7286
```

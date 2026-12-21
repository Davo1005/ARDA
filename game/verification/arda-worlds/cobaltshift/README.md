# Cobaltshift · The clinic run

In Kiln Arcade, the AI has stopped the last wrist splint at the gates. The potters copy the three door marks onto the clinic case. Count the diamonds from left to right on either side. Each group identifies a gate. The pictograms on the blue tiles tell you how to open it.

| [Brineglass](../brineglass/README.md) | Cobaltshift |
|---|---|
| ![The old low opening view](story/before-night-1120.jpg) | ![Brace and gate marks in the new opening view](story/after-night-1120.jpg) |
| ![Approach before the enamel](views/before-webgl-front-s-1.webp) | ![Same camera with the three enamel tags](views/after-webgl-front-s-1.webp) |
| ![Reverse side before](views/before-webgl-return-s-1.webp) | ![Reading the marks on the return trip](views/after-webgl-return-s-1.webp) |

## Starting elsewhere

Use the [Armenian handoff](../../../../context/START-HERE.md) and run these from the project root with Python 3.10+ and .NET 10 SDK.

```text
python -B game/qa/cobaltshift_smoke.py
python tools/run_local.py --port 5081
```

The first command verifies the archived checks, game files, images and routes with the Python standard library. In another terminal run `python -B game/qa/cobaltshift_smoke.py --url http://127.0.0.1:5081` for a running copy. See the [clean startup](portable.json), [asset checks](release.json) and [live route](live.json).

1. Open [Kiln Arcade](http://127.0.0.1:5081/?world=kiln-arcade) and choose **Explore Kiln Arcade → Pass the splint**. The 2× opening frames the three enamel marks, wrist splint and both ties. Use the lit 2× button to compare [the wider view](story/after-wide-1120.jpg).
2. Visit the first door, the next and the last. Match the blue tiles. A red cross gives you another look with **Read tile**. The three green seals release the trolley.
3. Choose **See trolley → See signal**. Find the two ties on the trolley and the spark between the stacks. **Replay** keeps your zoom. **Return to start** takes you back to your own camera.
4. In the local checkout open [the Armenian comparison viewer](index.html). Select **Արկղը → Մոտիկից** and **Երկուսը**. Drag the divider, then try **Մյուս կողմից**. **Դարպասները** includes every mistake and the departure. The [gallery check](viewer.json) loaded all 222 pairs on four screen widths.

## What changed

* [Both faces](fit.json) use the gate tile materials. A blue field on each pale strip carries one, two or three gold diamonds with 10 mm between adjacent points. The tags add 18 faces and 96 vertices in total. Removing them recovers the original equipment mesh. The original straps, gate tiles and signal are intact.
* [Night furnaces](plates.json) changed by 2,764 pixels before WebP encoding. The remaining 143 [atlas pictures](atlas.json) keep their original hashes. [Twelve fixed views](views/comparison.json) pair two stances and two zoom settings at four renderer settings. There are 108 changed pairs and 84 identical ones. These use the original inspection poses, independent of the story lens.
* [The opening shot](story/README.md) raises only the 2× story view. Its eye is 1.64 m high. The camera’s ground position and heading stay fixed. Both manual zooms, Start over, three retries, the trolley, spark, replay and exit passed with keyboard and emulated touch. Each input has 28 recorded choices and seven camera checks.
* [Eight browser layouts](lens/comparison.json) test the initial shot, expanded view, manual 1× and return to 2×. All 32 poses keep the marks, ties and brace inside the canvas and clear of the expand button. The smallest opening margin is 21.67 CSS px. At [844 × 390](lens/844-start.jpg) the canvas is just 72 px high. At 1× some neighbouring diamonds are only two pixels apart. [Expand](lens/844-expanded.jpg) for a clearer view. Physical phone readability remains open.

## Matches and movement

[Team checks](checks/README.md) cover 136 routes, 160 door returns, 82 bot legs, 16 pursuits, 96 fixed arrivals and 92,160 moving sight samples. All six Kiln cover positions remain reachable. The new colours touch 16 WebGL pixels on one silhouette edge. The actor masks and visibility stayed unchanged.

The occupied opening test found the same one-sided exposure in both builds. All 256 centre checks are blocked. Across 137,776 sampled shots per build, 760 angled shots from Amber to Cyan hit. The widest gap is A6 to C7. A follow-up needs to test cover without blocking either route. This release keeps all starting positions, hit rules and cover shapes.

Across 24 worlds the team checked 384 starts, 150 cover positions, 22 walks, 98 saved progress checks and 2,368 fixed visits without wall contact. The six existing pursuit contacts remain outside Kiln Arcade. Ambience and footsteps start silent. The saved controls returned after reload.

## Drawing time

[Desktop timing](timing.json) includes readback at the front tags, Night furnaces and the reverse approach. Each of the two versions and an unchanged control takes a turn in all six orders. Each page draws 864 frames per renderer in 144 blocks. Values are milliseconds.

| Renderer | Old median / p95 | New median / p95 | Median paired change | Control change |
|---|---:|---:|---:|---:|
| WebGL 800 × 450 | 3.30 / 5.20 | 3.40 / 5.30 | 0.00 | +0.05 |
| WebGL 360 × 204 | 1.40 / 2.80 | 1.50 / 2.50 | 0.00 | 0.00 |
| Canvas 640 × 360 | 13.70 / 15.70 | 13.70 / 15.70 | 0.00 | −0.05 |

The benchmark isolates the equipment at fixed poses. It does not include the animated gate readers or establish phone frame rates.

## Separate study

The [Breakwater close-up](framing/README.md) tests a browser-only change against Brineglass. It keeps the dial, both hourglasses and the fish inside the frame at eight sizes. Check turning, walking away and postcards before putting it into the public story. The shipped Breakwater camera remains unchanged.

## Reproduce

Use Node 22+, Chrome, Playwright, Pillow and the [two published builds](checks/README.md#repeat). Use a disposable checkout for recording. Replace OLD_URL and NEW_URL with the addresses of the respective builds. See [the story instructions](story/README.md) for capture.

```text
node game/qa/cobaltshift_fit.mjs .local-check/brineglass-live .local-check/cobaltshift-player
python -B game/qa/cobaltshift_tour.py verify
python -B game/qa/cobaltshift_views.py capture --before OLD_URL --after NEW_URL
python -B game/qa/cobaltshift_viewer.py
python -B game/qa/cobaltshift_lens.py --url NEW_URL
python -B game/qa/cobaltshift_cost.py capture --before OLD_URL --after NEW_URL
python -B game/qa/cobaltshift_frames.py
```

Use `verify` in place of the capture arguments to check existing views and timings. Run the lens check without a URL for its offline version.

# Drawell · First harvest

[Open the Armenian viewer](index.html) · [Play Salt Archive](http://127.0.0.1:5081/?world=salt-archive) · [Watch the orchard grow](film/orchard.webp) · [Save the postcard](story/webgl-1120-motion-harvest.png)

## A well, a key and a wheel

The village has water again. Its seed packets are still locked behind an AI shutter. The folded fox carries a two-pin key. Match it to a packet, plant the stones and turn the wheel. The irrigation channel fills, branches rise from the bank, flowers open and the first cherries ripen.

| Earlier ending | The fox’s key | New ending |
|---|---|---|
| [![Well restored](film/before-well.webp)](film/before-well.webp) | [![Three seed packets](film/packets.webp)](film/packets.webp) | [![First harvest](film/harvest.webp)](film/harvest.webp) |

1. Choose **Skip trailer → Explore world → Mark well → Right → Seeds**. The old **Find the well** path still leads to the survey. **Replay** and **Again** at the well have their old meanings.
2. Choose **Cherry**, tap the packet with two gold dots or press **2**. Pear and Plum show the rejected packet. **Retry** reopens the vault.
3. Tap the [wheel](film/wheel.webp), press **1** or choose **Draw water**. At the harvest, **Replay** runs the growth again, **Again** returns to the packets and **Map** returns to the dry survey. **Return to start** restores the previous camera and zoom.

The [new relief](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/salt-archive/drawell.js) uses the same sloped stand and folded fox as the survey. The renderer draws it only during the Explore story. The [recording](film/film.json) contains 121 sampled RGB digests from the actual renderer over 4.8 seconds. Its decoded WebP sequence matches those frames. The recording pauses on the first and last images. Reduced motion in the game goes straight to the final state. The previous room, map, two dry sites and six views of the well matched across builds.

The [control runs](story/runs.json) cover 40 states in each of six configurations at 320 and 1120 CSS pixels. WebGL runs with and without motion. Canvas uses reduced motion. The runs include touch, keyboard, number pad, mouse, both zooms, retries, the older entry path and six exact postcard downloads. Compare the [small vault](story/webgl-320-still-packets.jpg) and [small harvest](story/webgl-320-still-harvest.jpg).

## Why the farther character receives the hit

Open **Դարակի մոտ** in the [viewer](index.html). Choose A2, release movement and compare ticks 312 and 313. C5 and C7 are visible in both pictures. C7 stands farther back. The room checks a separate line to each torso. At 312 the shelf blocks C5’s line and the line toward C7 clears the top. At 313 C5 becomes the nearest eligible recipient. Freezing A2’s deck pose removes 30 cm of travel and delays this change to tick 314.

The [room tests](rooms/README.md) cover 944 accepted shots and 204 additional checks with different roster entries removed. The [measurements](sight/README.md) compare both views with a full roster. The actual frames include the local weapon. The inset shows the same pixels enlarged, with optional colour overlays for body alone or body and held weapon. Pale yellow marks the pixels that contain samples of both actors. All 20 before and after pairs match. The four-pixel minimum in one Canvas case establishes a small visible edge. Its recognisability on a phone is still unknown.

The [viewer check](viewer.json) loads from disk, compares all 40 match images and exercises three overlay settings at both widths. Keep the entire Drawell folder together. The linked earlier well recording lives in the adjacent Wellmark archive.

## Release and checks

[Movement and regression](checks/README.md) cover all 24 worlds, both teams, 150 cover positions, 2,368 identical navigation visits, 22 guided walks and the independent sound settings. Ambient sound and footsteps start silent. The [atlas](atlas.json) retains all 144 pictures. The [build receipt](release.json) verifies 1,200 packaged files, 1,108 served assets on each port and one changed world revision. [Live runs](live.json) completed 40 states and two postcard saves each on ports 5081 and 5080.

The [orchard timing](film/cost.json) measures 800 × 450 High WebGL at 2× in desktop Chrome, including synchronous completion and a one-pixel readback. Across three passes the animated harvest took a median of 9.1 ms and p95 of 12.2 ms. The older water sequence measured 7.5 and 9.4 ms respectively. No measured harvest draw exceeded its 40 ms animation interval. This is an isolated renderer measurement. Browser scheduling, display latency and heat on a physical handset require separate testing.

See the [replay order controls](timing/README.md) for both Salt Archive and Cloudbell. The [reproduction commands](../../../../context/TECHNICAL.md#drawell-checks) include the six story cases, viewer checks and film capture. [Set up a clean checkout](../../../../context/START-HERE.md) before running the game elsewhere.

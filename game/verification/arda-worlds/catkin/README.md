# Catkin · Rime Ferry

19 December 2026 · [Seedling](../seedling/README.md) at `21858abf` is the control. Rime Ferry is the only map with a changed revision, from `57e44b3b` to `de09ecdb`.

[Open the local comparison album](index.html) after cloning, or compare the bow from Frozen gate below. The album includes 12 pairs from Rime Ferry and both approaches to the 24 crossings.

| Before | After |
| --- | --- |
| ![The bow behind the locked shutters](webgl-before-gate-2.jpg) | ![The two green loading frames on either side of the ring buoy](webgl-after-gate-2.jpg) |

## Match the load to the boat

Start [Rime Ferry](http://127.0.0.1:5081/?world=stockholm) using the [launch guide](../../../../context/START-HERE.md). Choose **Skip → Explore world → Visit front line**. Use **2×** for the small labels.

1. At **Crew mark**, compare the [bottom tray](webgl-after-trays-2.jpg) with the top one. Their new seals repeat the white counts beside the handles. **Both banks** looks across the channel.
2. At the machine choose **Machine log → Hand release**. The crew pinned a [tag](webgl-after-tag-2.jpg) beside the brass lever. The three amber bars still carry the signal and the bolt still holds both shutters.
3. From the crossing choose **Cover view → Trace signal → Quay view**. Find the [empty frames](webgl-after-ship-2.jpg) behind the rail. The lower tray goes on the left and the upper one on the right. The marks sit above the leaves so the ring buoy clears them. **Back to route** restores the previous camera.

The boat stays outside the playable boundary. This is a visual route through the existing stops. Loading the trays and opening the lock remain part of the story.

## Visibility and access

An early version added shoots over the shelf. Three near-cover views lost visible parts of the standing target. The final version stamps the original tray faces and keeps the old foliage. [3,072 occupied starting views](rime-depth.json) remained screened with visible unobstructed controls. [576 nearby checks](rime-local.json) matched pixel for pixel, including partial silhouettes at the nursery and the receiver. [The summary](rime-sight.json) covers all three levels at 360 × 204 and 800 × 450.

The older receiver test expected a clear view from deck centre. Running it on Seedling alone showed the [yellow pontoon post](signal/deckReceiver-2.jpg) in the way. The [updated check](signal/ferry-signal.json) keeps the centre as a blocked control and measures the [open view 51 cm along the deck](signal/deckLane-2.jpg). Both shutters, three bars and the latch are visible there. The [labels](catkin.json), [hand lever](equipment/rime.json), [pontoon](pontoon/boom.json) and [gate and ship](lock/ferry-lock.json) also passed at both zooms in WebGL and Canvas.

[Both teams](rime-return.json) completed the same standing and crouched trips as in [Seedling](rime-earlier.json). These include eight raised crossings, eight ground returns and eight directed dock walks. [All 128 contact times](timing.json) and [92,160 moving sight samples](sight.json) matched. [The older Winch comparison](winch-sight.json) includes the original relocation of two starts and is a historical control.

[All 167,424 stationary shots](rime-opening-damage.json) per build missed. In [12 paired rooms](rime-bot-rooms.json), all 36 bot instances moved and fired. Their paths and all 177 impacts matched, including 63 impacts on the host. [Four independent rooms](encounters.json) checked ordinary play. Results describe the sampled positions and room schedules.

## Rendering and controls

The [five fixed views](views.json) kept 534 draw calls in total. Submitted ranges fell from 966 to 957 and submitted vertices rose from 1,250,055 to 1,260,663. [Empty scene timings](tour-times.json) used six matched cameras with 288 measurements per tier per build. The [143-frame replay](performance.json) compared two drawing paths on Catkin. It includes frames 93, 96 and 99 from the [archived recording](../boom/stockholm.json.gz) to catch visible actors. At High, the two multi-draw rounds measured 1.70 and 1.80 ms at the 95th percentile on this desktop.

[The gate and quay](ferry-tour.json), [Both banks](ferry-banks.json) and [Hand release](hand-release.json) passed on desktop and emulated touch. [Sound](audio.json) starts with the background and footsteps off and keeps the player’s choices. The [24 crossings](crossings.json), [286 walks](paths.json) and 3,456 opening races across ten suites passed. A fresh checkout launched all 24 maps. No physical handset or live network latency test was performed.

[Reproduction commands](../../../../context/TECHNICAL.md#catkin-checks) · [Next assignment](../../../../tasks/engineering/city-exploration.md#next-in-line)

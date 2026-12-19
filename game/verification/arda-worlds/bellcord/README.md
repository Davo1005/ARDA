# Bellcord · Switchyard

[Try the cord and compare photographs](index.html) · [Compare the two approaches](ramps.html#72) · [Reproduce these checks](../../../../context/TECHNICAL.md#bellcord-checks)

In [Switchyard](http://127.0.0.1:5081/?world=depot), choose **Skip trailer → Explore world → Call the tram**. Follow the torn ticket to the taped lens and join the halves at the interlock. Choose the twin rails and look up from the lock. A gold tip points to the cab. Pull the ring twice and check the signal for two travelling lights. Return to the cab for the punched transfer.

One pull calls the yard crew. After checking the signal you can give the missing second pull. Three pulls give a stop sign and a reset. The press line also has a way back. **Return to start** restores the original view and zoom. This is a silent Explore story. The cab remains in place. The cord, ticket and signal have no effect on live switches, collision, scoring or ammunition.

## Tickets and signals

[Fourteen recorded stops](story/bellcord.json) cover both lines, three pull counts, retries, replay, zoom and return on keyboard and emulated touch. [Both renderers](cord/cord.json) show the released ring and the running lights at 1× and 2×. The spring return and swing settle into a fixed pose. Reduced motion shows the resting position immediately. Removing the story state restores each original image exactly.

The [cab, interlock, lock and signal](art/bellcord.json) retain 1,980 existing faces and add 200 faces comprising 716 triangles. The ticket has two gold stripes and two punched holes. At the distant signal use 2× to separate the holes. The original rear close-up crops the ticket, so the gallery also includes a wider shot from behind the cab. The interlock and the ticket icon repeat the clue on narrow screens. All 108 static body masks agreed across 180 feature checks and 60 paired pictures.

[Earlier fittings](fixtures/bellcrank.json) passed 92 paired views, 276 feature checks and 108 actor masks. The original fixture check expected the east reader from before Turnback. The new option checks its already extended 3.1 m footprint on both builds. The historical options retain their original dimensions.

## How the destination changes the first sightline

The [128 starts](after-switchyard-openings.json) split first entries 64 to 64. Each pair kept its first arrival when destinations swapped. In 36 starts both runners had a clear torso line only after someone reached the deck. Stopping the first arrival delayed contact in 22 cases. These are separate measurements.

| Cyan 7 / Amber 2 | Cyan entry | Amber entry | First contact moving | First contact with Amber stopped |
|---|---:|---:|---:|---:|
| A / B | 572 | 110 | 514 | 514 |
| B / A | 572 | 109 | 121 | 515 |

The clock runs at 60 ticks per second. On the second route a gap opens beside the barrier at tick 121. The torso line passes 0.897 mm above the cabinet on tick 173, then 0.122 mm below on tick 174. It opens again at 511. [Compare the two frames](ramps.html#lip). Cyan still sees 267 coloured pixels of Amber in each. The simulation checks a clear torso line and an aimed pulse without firing. A visible edge alone cannot predict a hit.

[Sunletter](../sunletter/README.md) and Bellcord match at [17,671 positions](comparison.json), across [68 rail returns and both 13-leg patrols](after-switchyard-returns.json), [32 motion pairs and 32 shelter walks](cover-approaches.json) and [92,160 moving sight samples](sight.json). [Four rooms](switchyard-rooms.json) recorded 45 bot-to-bot impacts and three bots using devices in each.

[Player visibility](motion/bellcord-sight.json) matched in all 20,292 in-frame observations and 1,740 offscreen controls. Hiding individual new details traced 40 contrast changes to the ticket behind the lock and three to the cab mark. The [photographs](index.html#sight) show why the latter only changes the reference with the player hidden.

## Across 24 maps

[Team routes](routes.json), [bot navigation](nav.json), [both approaches](crossings.json), [3,456 races covering 3,072 distinct assignments](first-arrivals.json), [286 routes with 196,788 matching camera frames](paths.json) and [20 guided walks with 8,338 matching frames](walks.json) all passed. The other 23 map revisions are unchanged. All nine earlier story maps, the journal, the outpost panels, [lighting](lighting.json), [Canvas](fallback.json) and [audio](audio.json) passed. Ambience and steps default to silence. Saved choices remain independent.

[Fixed tour cameras](views.json) kept 242 draws. Submitted ranges went from 562 to 553 and submitted vertices from 1,187,703 to 1,211,427. The [replay](performance.json) compares multi-draw on and off within Bellcord and preserves fixed camera, pixels and frustum candidate counts.

Each run below measured 192 inspection frames per build in Chrome on this PC at 800 × 450. Values are elapsed milliseconds through WebGL completion and readback. Other checks shared the desktop during the first run.

| Order | Sunletter median / p95 | Bellcord median / p95 |
|---|---:|---:|
| [First](inspection-first.json) | 5.4 / 15.3 | 5.4 / 14.9 |
| [Repeat](inspection-quiet.json) | 4.3 / 7.6 | 4.2 / 7.2 |
| [Reverse](inspection-reverse.json) | 5.0 / 7.1 | 5.0 / 6.7 |

Load and measurement order affect these figures. Tests used local servers and Chrome, including a 320 × 568 emulated phone. Physical phones, WAN latency and human match balance remain untested.

## Next visit

[Rime Ferry](index.html#stockholm) has 26 late contacts in 128 starts. Follow the one- and two-notch nursery trays past the locked sluice. Preserve [both banks and the hand release](rime-return.json) and [the moving approach](rime-sight.json).

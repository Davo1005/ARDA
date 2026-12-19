# Waypost · Opal Viaduct

Open the [offline comparison](index.html) in a browser. The slider separates matched views. Select **Sight** for runner cameras, **Story** for ten story views, or **24 maps** for the first clear shot from each starting pair.

## What changed

The AI marks a broken rail as safe. The inspectors fly a red kite over the route on foot. Their ticket has two holes, which match the hall post. A gold arrow on the opposite wall runs below the break. The white rail car stays on the span.

- Open **Explore world → Find the kite**. Follow **Map → Gate → Kite → Two → Under → Car**. Try **Eye**, **One** or **Over** for a second look at a clue.
- Return to the start and choose **Detour walk**. Walk from the chart to the hall post, then between the ticket and the west wall. The four stops have their own progress key. The two longer destination names can wrap on touch screens.
- The [artwork](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/opal-viaduct/waypost.js) adds 323 decorative faces. All collision boxes, movement rules, ramps and starting seats remain in place. [WebGL and Canvas](art/waypost.json) cover 13 direct views and 48 moving views per renderer. At 37 m the two punches on the hall post are tiny from A8. Compare the nearer single punch and both gateway murals.

[![The return to the south gate, before and after](art/webgl-south-return.jpg)](index.html#mural)

## Clear shots at 60 Hz

[Both assignments](comparison.json) retain 46,126 compared positions, 64 split lines of sight, six single-tick openings and two single-tick first openings. All 128 first clear shots precede the first deck arrival. Each team reaches the deck first in 64 races. Waiting on the deck changes none of the recorded windows.

| Seats | Ticks | What to check |
| --- | --- | --- |
| C8 / A3 | 104–106 | First the lockers block the line. At 105 the line clears the post’s west edge by 32.4371 mm. The post blocks it at 106. |
| C8 / A3 | 111–113 | The shot clears the east edge by 0.7527 mm at 112 before the south wall cuts it off. |
| C8 / A8 | 42–44 | At 43 the shot clears the west edge by 0.0916 mm. It hits the post at 44. |
| C6 / A7 | 388–390 | The opening at 389 has 3.0957 mm at the lockers and 3.4564 mm at the post. |

A sliver of a character can show while a centre shot remains blocked. The first east print on post 29 changed 18 partial masks. Thinner ink moved the discrepancies to other ticks. The final print faces west only. [Character comparisons](motion/waypost-sight.json) check 17,712 pairs in three modes, 144 local walks and 9,728 floor samples. The [moving sight check](sight.json) repeats 92,160 tests. All final masks, floor heights, surface types and sight results agree. Of 14,094 visible masks, 8,576 show only part of a character. Changing the background changed the smoothed colour count in 268 comparisons by −3 to +5 pixels. The isolated silhouettes still match. Compare [C8 at 112](motion/photos/after-c8-a3-ab-c8-aim-112.png), [A3 at 105](motion/photos/after-c8-a3-ab-a3-aim-105.png) and [the south post](motion/photos/after-cross-south-CC-out-35.png).

[Native returns](after-opal-returns.json) include 192 doorway returns, 96 shelter returns, four circuits and 45 bot legs on each side. [Four local rooms](opal-rooms.json) supplied 4,537 playing snapshots, 70 bot-to-bot hits and 8 hits on the stationary host. [Routes](routes.json), [protection](balance.json), [navigation](nav.json) and [fixed paths](paths.json) cover all 24 worlds. The [opening matrices](first-arrivals.json) combine 3,072 distinct assignments. [186](gallery.json) first open after the earlier arrival.

## Controls and performance

The [story](story/waypost.json) includes retries, keyboard and touch, zoom changes, reduced motion and return. At 320 × 568 the smallest story view grew from 90 to 138 pixels high after the buttons wrapped. The [chart](panels/footpath-chart.json) and [car](panels/stranded-car.json) remain reachable independently. [Keyboard](walk/walk.json) and [portrait](walk/portrait/walk.json) walks cover resume and restart. The [journal](journal/receipt.json) exposes [22 walks and 76 stops](walks.json). [Story tests](story-checks.json) cover 18 maps. Both [desktop](tour-1120.json) and [touch](tour-320.json) retain the crossing and return views. The [audio test](audio.json) checks silent defaults, independent saved switches, mute and the waiting room.

At the [five fixed views](views.json), draw calls went from 136 to 136, ranges from 377 to 402 and vertices from 933,024 to 954,204. The [High replay](art-replay.json) uses one [16-seat recording](opal-viaduct.json.gz) with 141 frames at 800 × 450. CPU submission p95 in three paired runs was 1.46, 1.62, 2.46 ms for Brinefold and 1.4, 2.02, 1.66 ms for Waypost. The [three-tier comparison](performance.json) switches multi-draw off and on within Waypost.

Six cameras cover both gates, both post stamps, the ticket and the arrow. Each row includes 288 readback samples per build.

| Run | Brinefold median / p95 (ms) | Waypost median / p95 (ms) |
| --- | --- | --- |
| [First pass](inspection-first.json) | 3.9 / 9.8 | 3.9 / 8.9 |
| [Repeat](inspection-quiet.json) | 3.6 / 7.1 | 3.8 / 8.4 |
| [Swapped order](inspection-reverse.json) | 3.0 / 4.6 | 3.2 / 5.2 |
| [Later repeat](inspection-late-quiet.json) | 3.85 / 5 | 4.2 / 5.6 |
| [Later swapped order](inspection-late-reverse.json) | 3.8 / 5.4 | 4.1 / 5.8 |

Both later runs had a higher p95 for Waypost. Across all five runs the p95 change ranged from -0.90 to +1.30 ms on this machine. The replay and the six views measure different workloads. The 320-pixel browser uses emulated touch. Recognition on a physical handset, competitive play with people and network latency remain untested.

[Reproduction commands](../../../../context/TECHNICAL.md#waypost-checks) · [Native checks](../../../qa/ParallaxArrivals/README.md#opal-viaduct) · [Rain Gardens reference](rain-seed.json)

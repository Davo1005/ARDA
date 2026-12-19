# Brinefold · Salt Archive

Open the [comparison](index.html) from the local checkout. Drag the divider to see the new print on the east wall. Change the camera in [Waiting on the deck](index.html#sight) to examine the same tick from the other side. The [story](index.html#story) uses captured views. The [24-map table](index.html#worlds) lets you pick a pair of starting positions and see when their first clear shot occurs.

In the game, choose **Explore world → Find the well**. An AI survey has lost the village well. Follow the crystal through the mural to the folded page, then match the stripe under the fox to the middle salt core. The three wrong answers lead back to the relevant clue. **Return to start** restores the camera. **Register walk** visits the original five stops on foot.

![Salt Archive’s east wall before and after the new print](art/webgl-wall.jpg)

## What changed

Vellum at `25181197` is the baseline. Only Salt Archive’s map revision changed, from `29e32aaa48cd` to `08d927c7dc1e`. The new relief, cabinet prints and deck marks add 433 decorative faces. The [art survey](art/brinefold.json) checks seven regions. Its 104 pairs include 24 fixed shots, 48 frames of Cyan 5 and Amber 3, and 32 comparing a moving and a stationary Amber 2. All 168 required cue checks passed in WebGL and Canvas combined.

The first end stamps changed the outline of a player at grazing angles in 746 comparisons. On the steel cabinets, the print now fits below the end ribs. Two red bindings carry a 5.5 mm recess. Their outer rims retain the original plane. The [motion check](motion/brinefold-sight.json) found identical masks in 22,500 comparisons, including 1,243 outside the frame. Floor material and height matched in 13,108 lookups. Of 1,823 colour differences, 912 disappeared when the decorative faces were hidden and the remaining 911 when the original bindings were restored too. Contrast counts shifted by −3 to +6 pixels in 96 samples. A matching outline cannot establish human recognition.

## Clear shots at 60 Hz

The [native trials](comparison.json) use inclusive tick intervals. Swapping the marks delays the first opening for Cyan 5 and Amber 3 by 177 ticks, or 2.95 seconds. The delay for the held runner occurs at the second opening.

| Starting seats and destinations | First opening | Second opening | Third opening |
| --- | --- | --- | --- |
| Cyan 5 → A, Amber 3 → B | 236–263 | 376–488 | 502–725 |
| Cyan 5 → B, Amber 3 → A | 413–517 | 555–690 | — |
| Cyan 5 → B, Amber 2 → A running | 12–64 | 268–690 | — |
| Cyan 5 → B, Amber 2 waiting at A | 12–64 | 314–690 | — |

Compare tick 268 with [Amber 2 running](motion/photos/after-c5-a2-ba-c5-aim-268.png) and [Amber 2 waiting](motion/photos/after-c5-a2-ba-c5-parked-268.png). Holding Amber on the deck at tick 239 delays the reopening by 46 ticks. At tick 268 the moving line clears the drawer by 18.608 mm while the held line falls short by 619.6783 mm.

- All 128 assignments opened before the earlier arrival. Cyan arrived first 59 times, Amber 68 times and one pair tied. Of the 109 assignments with separate openings, four change on a hold. Six first openings last one tick.
- [Sight and position](sight.json) matched at 92,160 samples including 34,860 visible. The [return trials](after-salt-returns.json) cover 160 door returns, 96 shelter returns, four circuits and 49 patrol legs per side.
- In [four local rooms](salt-rooms.json), 908 in-play snapshots captured 41 bot-to-bot impacts and eight hits on a stationary host. Three bots used devices in every room. The [24-map runs](first-arrivals.json) compare 3,072 unique assignments and 384 repeated controls. [Crossings](crossings.json) and [navigation](nav.json) cover both teams.

## Controls and performance

[Desktop](tour-1120.json) and [touch](tour-320.json) runs include the original [drawer](panels/paper-drawer.json) and [dish](panels/dish-reader.json) detours. The new [story](story/brinefold.json) has ten views. [Keyboard](walk/walk.json) and [touch](walk/portrait/walk.json) tests cover Register walk, resume and restart. The [journal](journal/receipt.json) lists 21 walks with 72 stops. [Story checks](story-checks.json) span 17 maps. The [sound check](audio.json) starts with ambience and footsteps off and verifies independent saved settings, mute and the quiet waiting room.

Five [fixed poses](views.json) still submit 137 draws. Ranges rose from 278 to 294 and vertices from 391,890 to 402,258. The [16-seat comparison](art-replay.json) uses one 106-frame tape on High at 800 × 450. Across three paired runs Vellum p95 measured 1.87, 2.44 and 3.73 ms. Brinefold p95 measured 2.90, 2.51 and 2.47 ms. The [multi-draw check](performance.json) compares two renderer settings within Brinefold at three detail levels.

Six cameras face the wall, shutter, fox, drawer, platform and north stamp. Each run measures 288 samples per revision with a readback.

| Run | Vellum median / p95 (ms) | Brinefold median / p95 (ms) |
| --- | --- | --- |
| [First pass](inspection-first.json) | 2.4 / 4.2 | 2.5 / 4.8 |
| [Repeat](inspection-quiet.json) | 5.75 / 7.6 | 5.9 / 8.8 |
| [Swapped order](inspection-reverse.json) | 6.0 / 8 | 6.1 / 9.1 |

The six-view p95 rose by 0.6 to 1.2 ms across these runs. The full replay varied in both directions. Recheck on target hardware before increasing detail in this area. A 320-pixel viewport with emulated touch does not measure a phone’s GPU or physical controls. Human recognition, competitive balance and remote latency still need playtesting.

[Reproduction commands](../../../../context/TECHNICAL.md#brinefold-checks) · [Native checks](../../../qa/ParallaxArrivals/README.md#salt-archive) · [Opal Viaduct reference](opal-seed.json)

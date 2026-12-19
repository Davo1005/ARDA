# Spokeline · Frostwheel

[Slide between editions](index.html) · [See the first shot](index.html#sight) · [Play the clues](index.html#story) · [Compare all 24 maps](index.html#worlds)

Open the gallery from a local checkout. It needs no server or network. For the live version, [start the game](../../../../context/START-HERE.md), open [Frostwheel](http://127.0.0.1:5081/?world=montreal) and choose **Skip trailer → Explore world → Find the medics**.

![Before and after at the bakery](art/webgl-bakery.jpg)

## What the crew left behind

Four moulds sit empty below the tilted die. One worker in blue leads the stretcher, another in red follows. The blanket clasp matches the wheels above the market grilles. Each carries the same white cross. On the far wall, the arrows reverse on screen so they still point west. Both the doorways and the ramp remain open.

| Start with | Route to the medics |
| --- | --- |
| The press | Die → Four → Crew → Blue → Signs → Cross |
| The workers | Crew → Blue → Die → Four → Signs → Cross |

The [story run](story/spokeline.json) exercised all 16 states and both clue orders in 60 recorded visits per viewport. Try a wrong answer to inspect the scarf, plate or arrows. **Again** resets the clues. **Return to start** restores the original camera. The [market](panels/market-stoops.json) and [steps](panels/rescue-steps.json) still support both exits and postcards.

The [keyboard](walk/walk.json) and [touch](walk/portrait/walk.json) walks test the four Bicycle stops, journal resume, replay and reload. The [journal check](journal/receipt.json) covers 22 listings at three widths. Desktop also checks a missing workshop and the [normal launch](journal/1080-bicycle-walk.png) after restoring it. [All walks](walks.json) cover 76 stops and 9,002 matching camera frames. [Older stories and this one](story-checks.json) cover 21 maps in 44 browser runs.

## East lane repair

On Petal, a bot could finish within 75 mm of the cell at (17.2, −14) but fail to plan its next step. Moving back toward the cell centre approached the raised deck. Fifteen of 16 bots exhausted 301 planning attempts. When ordinary anchoring fails, Spokeline checks that the nearest cell is within the same arrival radius, on the same floor, in a navigable component and clear in the outward direction. The bot must occupy a valid spot. It keeps its feet there.

The [old](lane/before.json) and [new](lane/after.json) trials start each exit at matching positions. All 16 now leave on one plan, taking 94 or 95 ticks. This changes route planning. It leaves collision, speed, stance, the deck and direct movement input intact. A scripted waypoint too close to the raised side can still be rejected. [Reproduce the exit test](../../../qa/ParallaxArrivals/README.md#testing-the-east-lane-exit).

## Where the line opens

The same [32 tracks and 20,441 poses](comparison.json) give 62 first entries for Cyan and 66 for Amber. All 128 first shots precede entry. Of those, 109 lines close and reopen before entry. None opens for only one tick. Holding the first arrival preserves first contact. One tick is 1/60 second.

| Cyan 7 and Amber 2 | First clear | Deck blocks | Clear again | First entry |
| --- | ---: | ---: | ---: | ---: |
| Cyan to A | 511 | 536 | 605 | 624 |
| Cyan to B | 342 | 382 | 436 | 455 |

Swapping destinations advances first contact by 169 ticks. In each direction, the first opening comes 113 ticks before entry and the second comes 19 ticks before entry. At 341 the centre line misses wall 29 by 0.404 mm but intersects wall 27 by 12.0425 mm. One tick later it clears wall 27 by 6.6644 mm. In the reverse direction, the last obstacle is wall 29. Its clearance changes from −16.0522 to +2.2523 mm. [Compare both viewpoints](index.html#offset).

**Open issue for the east door.** A clear centre shot does not guarantee a visible target. In [both editions](motion/door-proof.json), Amber 2 sees the first 14 pixels of Cyan 7 at tick 350, eight ticks after the shot opens. Omitting the new signs leaves the same silhouette. Omitting the 168 stone faces at the door as well reveals 78 pixels at tick 342. This is a diagnostic render. The live doorway still has its trim. Preserve these timings and compare the visible target again when fitting the trim.

The [seat tests](after-frostwheel-seats.json) cover both teams in both stances, 256 directed protection checks, 256 door returns, 96 shelter returns and both directions of the east lane. The [routes](after-frostwheel-returns.json) include four circuits of 28 legs and two 11-leg patrols. [Moving sight](sight.json) preserves 7,300 visible samples out of 92,160. Across [four local rooms](frostwheel-rooms.json) the twelve bots used devices and registered 66 hits on other bots and 0 on the stationary host in 2,266 snapshots.

## Controls and performance

Petal at `85ab7845` supplies the baseline. Only Frostwheel changed map revision. The legacy key is `montreal`. Its revision is `f30fe7b57c9eaf7128a800e9d42a75643785c03be7e88009f1d70228390f09e1`.

- [96 photographic pairs](art/spokeline.json) cover 12 fixed angles and 36 timed views in each of WebGL and Canvas. [Gallery tests](gallery.json) decode both editions and check controls at 320 and 1,120 pixels.
- The [moving player checks](motion/spokeline-sight.json) compare 19,086 renders, including equipment. The builds lost no actor pixels. Background changes explain the 1,601 colour differences. Across 176 walks and 11,044 floor readings, surface and height match. The independent east lane grid adds 6,171 locations.
- [Navigation](nav.json), [routes](routes.json), [286 walking paths](paths.json) and [cover](retained/cover.json) pass. Ten race suites repeat some maps, giving 3,456 comparisons for [3,072 distinct starts](first-arrivals.json). The two [crossing pictures](crossings.json) per map match exactly on all 23 other maps.
- [Sound](audio.json) starts with ambience and footsteps muted. Player choices persist. The checks include stereo, indoor transitions and stopping the mix when muted. [Lighting](lighting.json), [static views](static.json) and [fallback rendering](fallback.json) cover all 24 worlds.

Across the [fixed cameras](views.json), Frostwheel kept 308 draws. Ranges rose from 732 to 739 and vertices from 845,145 to 886,533. The [paired High replay](art-replay.json) uses a [16-seat recording](montreal.json.gz) at 800 × 450. After warmup each round measures 130 frames. Whole-frame p95 through WebGL finish was 1.66, 2.1, 1.8 ms on Petal and 1.8, 2.35, 1.9 ms on Spokeline. Spokeline took longer in all three rounds. The [second replay](performance.json) compares multi-draw off and on within Spokeline on three quality settings.

Each inspection below includes 288 samples per build with a one-pixel readback. The columns stay in release order even when the test order changes.

| Run | Petal median / p95 (ms) | Spokeline median / p95 (ms) |
| --- | ---: | ---: |
| [First pass](inspection-first.json) | 3.5 / 5.2 | 3.5 / 5.2 |
| [Repeat](inspection-quiet.json) | 3.3 / 7 | 3.5 / 6.2 |
| [Swapped order](inspection-reverse.json) | 3.8 / 6.1 | 4.0 / 6.5 |
| [Later repeat](inspection-late-quiet.json) | 5.1 / 8.2 | 5.0 / 8.5 |
| [Later swapped order](inspection-late-reverse.json) | 3.4 / 5.7 | 3.6 / 5.7 |

The change in inspection p95 ranged from -0.80 to +0.40 ms. Concurrent checks on this computer affect timing. Chrome emulated touch. Physical handsets, human matches and network latency remain untested. [Repeat the checks](../../../../context/TECHNICAL.md#spokeline-checks).

After the door review, use [Spindle Quay’s 106 split lines](spindle-seed.json), [return paths](spindle-return.json) and [moving sight](spindle-sight.json) to check the dock crew’s water diversion.

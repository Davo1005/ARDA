# Downbeat · Resonance

[Compare the photographs](index.html) · [Replay the first second](step.html) · [Run the checks](../../../../context/TECHNICAL.md#downbeat-checks)

In **Explore world**, choose **Beat the loop**. Read the five pins from left to right, ending at the crank. Visit Radio lane, Speaker bank, Carrier loop and Centre strip, then choose **Send call**. The brass drum rises and falls twice. The relay repeats just four level teeth. A fifth socket stands empty on both the receiver and the speaker bank.

<details><summary>Solution and controls</summary>

Choose **Higher → Lower → Higher → Lower**. Choose **Retry pin** to keep earlier notes or **Read pins** to start over. **Play again** skips the tour. **See relay** repeats the comparison. **Return to start** restores the previous camera and zoom. The story uses visual cues throughout and never requests sound.

[Keyboard](story/downbeat-1120-crew.jpg) · [Touch](story/downbeat-320-pin5.jpg) · [Successful call](story/downbeat-1120-sent.jpg) · [Both playthroughs](story/downbeat.json)

</details>

## What the screen hides

The same solid screen near the radio ends at x = −1.1 m. The centred rays clear its east edge one simulation tick apart on either destination. [Replay the geometry](step.html) or inspect the [contact samples](after-resonance-contact.json).

| Opponents | A1 sees Cyan | Cyan sees A1 | Reciprocal hit | Clearance one tick earlier → at hit |
| --- | ---: | ---: | ---: | ---: |
| C6 and A1 | 5 | 11 | 13 | −5.75 → +22.37 mm |
| C2 and A1 | 9 | 13 | 14 | −28.53 → +59.43 mm |

First colour here means at least four natural-colour pixels with aim centred on the rival, on the smoothed 360 view with a 20 Hz rival feed. Native feet move A1’s first glimpse to ticks 1 and 5 respectively. Looking where they walk, C6 and C2 first see A1 at ticks 26 and 35. A1 sees them at tick 14. Camera direction, interpolation and cover have different effects.

The [native comparison](comparison.json) covers 7,808 accepted shots per build. It includes a duel, a full room and 14 single removals at ticks 0 through 60 in both directions on both marks. All 6,080 hits reached the intended rival. The [spawn sweep](damage.json) separately recorded 129,056 accepted shots per build across 109 aim samples and four stance combinations. The same 792 shots caused damage in each build, with zero interceptions.

## Access and movement

The [32 approaches](after-resonance.json) contain 15,594 positions. The same routes, stops and positions survived the art change. Cyan won 63 of 128 races, Amber 65. The middle Cyan trips cover 0.202 m less ground but arrive 25 ticks later. Reduced input near waypoints accounts for about 0.403 s of the 0.417 s difference. This is an observation about travel to the deck. Match outcomes depend on combat and decisions.

[Team and stance circuits](resonance-return.json) include 32 door traversals, 26 directed routes per circuit and 11 patrol legs per side. [Classic and gun-game rooms](resonance-rooms.json) are separate live samples. Damage comparisons use repeatable fixtures.

## Visibility

[Depth masks](downbeat-sight.json) matched across 12,060 paired views. All 1,140 occupied damaging samples showed the intended opponent. In 15 smoothed phone comparisons the natural body colour count moved by one or two pixels. First visible ticks held. The [photo index](photos.json) includes both actors and the radio equipment. [Equipment checks](art/downbeat.json) cover the five separate pins, red crank, four teeth and empty socket from both sides. [Story comparisons](downbeat-views.json) use the exact five story cameras at 1× and 2×.

## Rendering cost

[Twenty matched views](cost.json) held at 480 multi-draw calls and 978 single-draw calls. Submissions increased from 1,908,420 to 1,923,780 vertices with multi-draw (+0.80%) and by 8,832 with single-draw (+0.42%). The [individual contact check](art/individual.json) resolves all five separate pins at both zooms, with a minimum of 72 tagged pixels per pin in the story close-up. The [art summary](art/art-check.json) covers all 252 historical controls.

| Paired inspection | Quill median / p95 in ms | Downbeat median / p95 in ms |
| --- | ---: | ---: |
| [First](inspection-first.json) | 5.6 / 9.9 | 5.5 / 8.6 |
| [Second](inspection-second.json) | 5.7 / 11.6 | 5.8 / 12.1 |
| [Third](inspection-third.json) | 5.4 / 9.0 | 5.6 / 8.5 |

Each run sampled 240 frames per edition. On the [16-seat replay](performance.json), Downbeat’s two 800 × 450 rounds reached p95 of 4.45 and 4.25 ms on High, 5.20 and 4.50 ms on Balanced, and 4.65 and 5.05 ms on Low. These are measurements on one development machine with other checks running. The toggle diagnostic compares drawing modes within Downbeat. It cannot establish an improvement over Quill.

## Scope and handoff

- Only Resonance changed its world revision. Both sides kept their [spawn and cover access](routes.json). [286 directed paths](paths.json) matched across 196,788 frames. [24 maps](first-arrivals.json) account for 3,072 distinct races and 3,456 comparisons including overlapping suites.
- [20 walks and 68 stops](walks.json) retained all 8,338 camera frames. The [three-stop Rehearsal walk](walk/walk.json) and its [portrait run](walk/portrait/walk.json) still support replay and saved progress. [Breakwater](harbor/sand.json), [Dyer’s Cut](quill-story/quill.json) and [journal navigation](journal/receipt.json) passed independently.
- [Audio](audio.json) starts silent and preserves the player’s choices. [Replay controls](step-checks.json) passed at 320 and 1120 px, covering all 144 photo selections, 256 route choices and 3,904 room selections per display. Touch used Chrome emulation. Physical phone and wide-area network play remain unmeasured.
- Start from the [checkout instructions](../../../../context/START-HERE.md). The [next investigation](../../../../tasks/engineering/city-exploration.md#next-in-line) compares Glaze Circuit’s two earliest sightlines.

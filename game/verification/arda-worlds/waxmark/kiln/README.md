# Kiln Arcade · Can C7 return fire?

**Keep the shallow return private.** The piece protects both players at 32 of 81 sampled positions. At the other 49 positions only A6 can land a hit. That includes every position where C7 previously had a reply.

We repeated [Copperband’s experiment](../../copperband/kiln/README.md) against its published server. The candidate adds one 327 × 80 mm piece to the front of the fourth screen. Its exposed tip is at x = 12.349 m, z = −17.795 m. The piece and its matching 1.85 m high mesh exist only in a separate package. The original screen, seats, collision rules and movement code are unchanged.

## Lateral exposure

Both A6 and C7 moved independently between −200 and +200 mm along the world x axis in 50 mm steps. Positive means increasing x for both teams. The [results](comparison.json) count a direction as open when at least one tested aim damages the intended player. Both uniform 16-player rosters and all four shooter and target stance combinations agreed at every grid position.

| Outcome among 81 position pairs | Original | Shallow return |
|---|---:|---:|
| Both can hit | 26 | 0 |
| Only A6 can hit | 55 | 49 |
| Only C7 can hit | 0 | 0 |
| Neither can hit | 0 | 32 |

The net count of one-way positions drops by six. The individual changes explain why that number is misleading. The screen closes 32 formerly one-way openings and turns all 26 reciprocal openings into one-way shots from A6.

Read down for A6 and across for C7. Each column advances 50 mm from −200 to +200 mm. **B** means both have a hit, **A** means A6 only and a dot means neither.

```text
A6 mm    Original      Return
 −200    AAAAAAABB     ....AAAAA
 −150    AAAAAABBB     ....AAAAA
 −100    AAAAAABBB     ....AAAAA
  −50    AAAAAABBB     ....AAAAA
    0    AAAAAABBB     ....AAAAA
  +50    AAAAAABBB     ...AAAAAA
 +100    AAAAAABBB     ...AAAAAA
 +150    AAAAAABBB     ...AAAAAA
 +200    AAAAAABBB     ...AAAAAA
```

We also held one player at the starting mark and moved the other in 1 mm steps. With A6 fixed and C7 moving towards positive x, the first successful C7 reply on the original map occurred at +81 mm. Both could hit the centre at +143 mm. The return removed all C7 replies over the tested range. A6 could still hit C7 from −42 through +200 mm of C7 displacement. With C7 fixed, A6 could land a hit from every tested A6 displacement on both maps. These extra 43,308 shots per map used standing Fitter rosters and 27 aims.

## Grazing hits

Aim offset here means the signed distance of the target centre from the shot line. Each map received 1,753,488 occupied shots on the 81-position grid. A 1 mm scan from −450 to +450 mm was supplemented by 0.1 mm spacing on the exposed outer 50 mm and two near-tangent offsets. To compare directions without over-weighting that edge, the counts below use only the 899 evenly spaced offsets strictly inside the radius. Each direction has 582,552 samples per map. The exact tangent can round to either side of the cylinder.

| Damaging shots | Original | Shallow return |
|---|---:|---:|
| A6 → C7 | 199,008 | 51,448 |
| C7 → A6 | 88,616 | 0 |

For A6 → C7 we projected the limiting corner of the screen and checked both sides of that angle at 1 µm spacing in the room. The geometric span is the interval between the target tangent and the limit imposed by the corner. The values are estimates supported by 9,720 additional shots per map.

| Both players shifted by | Original span | Shallow return span |
|---|---:|---:|
| −200 mm | 74.500 mm | 0 mm |
| 0 mm | 307.727 mm | 42.256 mm |
| +200 mm | 539.398 mm | 275.915 mm |

At the original positions the candidate’s last successful offset is −407.745 mm and the next miss is −407.744 mm. The earlier whole-millimetre scan counted hits from −449 through −408 mm. This explains why that 41 mm difference between sampled endpoints slightly understates the opening. Even the narrow interval measured at the starts grows substantially when both players move in the same direction.

## In motion

A normal lateral input ran for 12 ticks at 60 Hz, followed by four ticks with the input released. The driver solved for the input needed to stop at each requested position using the server acceleration, braking, stance and equipment speed. It verified velocity, ground contact and the final position. No movement crossed a wall.

Separate samples at ticks 0–16 covered all nine combinations of −200, 0 and +200 mm goals, 35 aims, both stances per player and both rosters. Of the 85,680 shots per edition, A6 hits fell from 18,000 to 8,304 and C7 hits from 3,752 to zero. With stationary A6 and standing C7 moving +200 mm, the original C7 could hit on tick 6 and both could hit the centre on tick 10. The return allowed A6 an edge hit at the start and left C7 without a successful aim during the movement.

## C7 and A4 on the way to the deck

A separate test moved all 16 players along their normal routes in fresh rooms at each observation. For both deck assignments and both uniform rosters, sight and actual centre hits in both directions began on tick 37 in the original and tick 65 with the return. The delay is 28 ticks, about 467 ms. Both lines stayed open through tick 90. This used 728 shots per map without an intervening player taking damage.

All 32 seat and mark tracks retained identical hashes of horizontal and vertical position, walking velocity and wall contact count through deck entry. C5 reached the deck in 577 ticks and C8 in 1,085 for both marks. All 128 race results and entry times matched, with 62 Cyan wins and 66 Amber wins. All 160 extra visits retained arrival times, plan counts and endpoint errors without wall touches. The original route checks, 82 bot legs, 256 directed centre checks, 181,376 opening shots and 14,416 dense shots per edition were repeated. The six-second movement test recorded 164 newly screened directions, no new exposure and no changed positions across 92,160 checks.

These are independent full-room shot samples. The other 14 players stand at their starts during the lateral tests. The clock advances between samples for shot acceptance while the selected movement frame is held fixed. The counts describe geometry and visibility. They do not estimate sustained fire, human reaction or match outcomes.

Next extend the C7-only sweep from +200 to +400 mm with A6 fixed. Measure where replies first return, then compare shorter tips against the original 26 reciprocal positions. Keep the two-way C7/A4 check, 32 tracks, 128 races and 160 extra visits as controls.

## Reproduction

From the repository root, the last command checks the [compressed trials](trials.json.gz) offline with Python alone. Capture uses .NET 10, Node 22+ and a separate scratch directory. The [driver](../../../../qa/waxmark_kiln.py) reuses the Dewlace and Copperband checks. [Strafe sampling](../../../../qa/waxmark_kiln.cs) and [moving room checks](../../../../qa/waxmark_kiln_sight.cs) load the published assembly without opening a port.

```text
python -B game/qa/waxmark_kiln.py capture .local-check/copperband-final-live .local-check/waxmark-kiln
python -B game/qa/waxmark_kiln.py verify
```

The lists named `slide-*`, `edge-*` and `solo-*` start with a header. In each trial `a` and `c` are movement goals in millimetres, `reverse` selects C7 as shooter, and the two pose arrays store x and horizontal velocity. A hit band is an inclusive index range in the ordered aim list. Slide rows with 35 shots use the walking list. The 1,353-shot rows use the sorted coarse and rim lists, negating the rim values when A6 fires. All stored aim offsets are in micrometres.

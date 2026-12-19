# Errata · Cinder Library

[Open the comparison album](index.html) from a checkout. Move the divider with the arrow keys to compare the same camera before and after. The album contains 22 views at two zoom levels in WebGL and Canvas.

The binders have folded a [paper moth](webgl-moth-1.jpg) from a missing book’s endpaper. Their wax seals repeat the shape on [two crossed linen ties](webgl-cord-1.jpg). On the reverse of the narrow cabinet, a [six-blade reader](canvas-reader-1.jpg) accepts four entries and crosses out the fifth. The empty slot still lines up with the gap in the existing shelf.

To see the shelf in the player, choose **Explore world → Visit front line → Visit crossing → Visit outpost → Crew mark → Empty shelf**. Return with **Binders’ stamp**. Walk to the shorter cabinet on the right to see the moth. Its scanner faces the hall.

## What changed

Two framed guards extend existing cover toward the south. The [large case](webgl-shelf-1.jpg) gains 145 mm and the narrow cabinet gains 164 mm. The books, rear faces, turn points and camera target stay in place. Weapons, player movement and bot logic are unchanged. The starting point is Counterfoil at `d5bae15c`.

[Placement trials](placement.json) rejected east extensions that displaced 1,334 moving samples and introduced 738 new exposures. Removing one millimetre from each selected guard brought back 36 contacts across three uniform rosters. With the selected dimensions the [moving check](sight.json) newly screened 380 of 92,160 samples with no new exposures or changed positions.

## Who can still be hit

| Evidence | Measured result |
|---|---|
| [Damage in occupied rooms and duels](damage.json) | 129,056 accepted shots per build. The two uniform rosters each fell from 560 to 380 hits. Amber 6 against Cyan 7 and Cyan 8, in both directions, fell from 1,620 to zero hits in 15,696 mixed-model trials and from 180 to zero in 1,744 duels. No new damage or interceptions. |
| [Visibility cost](visibility-cost.json) | Of 180 removed Wayfinder hits, 174 showed no recipient pixels at either width, five showed a recipient only at 800 and one was visible at both widths. |
| [Actual recipients](index.json) and [masks](edges.json) | All 380 surviving masks match at 360 and 800 across all three tiers. All 380 show a recipient at 800. At 360, 348 show a recipient and 32 remain hidden. [Restoring only the old dimensions](rollback.json) replays all 55,808 earlier outcomes. |
| [24-world sample](survey.json) | The 17-heading survey accepted 208,896 shots per version. Cinder Library alone changed, losing 32 hits including all 30 that were invisible at both sizes. Other maps still have exposed angles and 100 sampled interceptions. |

**Open phone issue.** In [this standing A7 to C5 example](after-phone-witness.jpg), a +324 mm shot deals 50 damage. The recipient occupies five pixels at 800 and zero at 360, exactly as [before](before-phone-witness.jpg). [Removing the original shelf for diagnosis](phone-followup.json) restores visibility in all 32 cases. These camera samples measure pixels, not how quickly someone recognises a target in motion.

## Movement and rooms

- [Both teams](cinder-return.json) kept the same 17-leg patrols, 128 door passages and travel times on four signed circuits. Compared with [Counterfoil](earlier-return.json), each long circuit gained about 5 mm. The bookcase inspection hits the surface about 21 mm sooner.
- [Close approaches](aisle.json) crossed five lines between the cabinets and two outside, in both directions and stances for both teams. All 56 traversals took the same 55 standing or 100 crouched ticks. The space between the two south and north edges is now 1.02 m. The 0.9 m player diameter leaves a narrow 12 cm range for the centre line.
- [Deck and cover](routes.json) passed on all 24 maps. All 32 Cinder deck traces and all 196,788 frames of [286 archived walks](paths.json) match. The separate [grid search](balance.json) to deck centre adds one metre for Cyan seats 2 and 3, from 35 and 29 m to 36 and 30 m. No seat lost access.
- Ten suites ran 3,456 opening races per build, including overlapping controls. [Cinder Library](folio-races.json) retained 65 Cyan and 62 Amber first entries in 128 races. Median first contact moved from 1.800 to 1.808 seconds. [Four 90-second rooms](cinder-rooms.json) saw three device users and seven or eight bot impacts each.
- Both [320](tour-320.json) and [1120](tour-1120.json) widths passed. The [audio check](audio.json) verified a silent ambient bed and footsteps by default and restored opt-in choices.

## Rendering and transfer

[Matched cameras](views.json) show draws increasing from 151 to 155, ranges from 287 to 296 and submitted vertices from 1,217,610 to 1,218,234 at the Cinder pose. All 20 [reference frames](static.json) matched for each of 24 worlds. The [16-seat replay](performance.json) compares multi-draw on and off within Errata on the [same tape](cinder-library.json.gz). At 800 × 450 the local multi-draw 95th percentiles were 1.7, 1.5 and 2.2 ms for High, Balanced and Low.

[Canvas trials](errata-repeat.json) showed a long timing spike. An [isolated repeat](isolated-canvas.json) recorded one-pixel readbacks of 506.9 ms on Counterfoil and 513.1 ms on Errata. The corresponding render portions were 21.9 and 40.1 ms. These short tests include scheduling noise and do not establish a frame-rate guarantee.

A clean export of the Git index launched through the normal runner with a fresh profile. It verified 43 draft files, all 24 arena revisions and 48 scenic returns on this host. See [the other-computer guide](../../../../context/START-HERE.md) and [technical reproduction steps](../../../../context/TECHNICAL.md). The [previous release index](../counterfoil/summary.json) now also includes the [geometry-only trial](../counterfoil/geometry212.json).

## Next work

- [Reedline Conservatory](next.json) has 16 hidden hits. The mist gallery and the screen near the garden walk affect separate angles.
- [Breakwater](breakwater.json) keeps its original layout. A [seated trial fin](quay.jpg) caused a 0.66 m early stop on the loft approach and [seven newly hidden shots](reciprocal.jpg) on the reverse line. Both conditions have to be checked again before any change ships.

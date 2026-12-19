# Lastpost · Rosevault

[Before and after album](index.html) · [Compare the three update schedules](step.html) · [Run the checks](../../../../context/TECHNICAL.md#lastpost-checks)

On December 19, 2026 we compared [Flagman](../flagman/README.md) (commit `7f8f14e0`, Rosevault revision `5ce8aa02`) with Lastpost (`7b4a266a`). Only the map with the saved key `yerevan` changed revision. Both HTML pages work directly from a local checkout.

## Follow the letter

Open [Rosevault](http://127.0.0.1:5081/?world=yerevan). Choose **Skip trailer → Explore world → Visit front line → Visit crossing → Cover view**. Press **Next sign** three times and magnify the points. The porters connected the brass collars to amber terminals. Look for twin peaks on the keys. Advance twice past Left luggage to Platform 02. The letter covers the top of a punched ticket, and the wax carries the same crest.

Choose **Back to route → Other side → Cover view**. Repeat the walk. The machine locks the handles with striped clamps. It reads a barcode through the envelope.

| Station detail | Paired renders at 2× | Touch layout |
|---|---|---|
| Lever keys | [WebGL](webgl-lever-2.jpg) · [Canvas](canvas-lever-2.jpg) | [Terminals](points-zoom-first-320.jpg) |
| Locked points | [WebGL](webgl-lock-2.jpg) · [Canvas](canvas-lock-2.jpg) | [Clamps](points-zoom-return-320.jpg) |
| Platform 02 | [WebGL](webgl-letter-2.jpg) · [Canvas](canvas-letter-2.jpg) | [Seal](letter-zoom-first-320.jpg) |
| Sorter | [WebGL](webgl-sort-2.jpg) · [Canvas](canvas-sort-2.jpg) | [Barcode](letter-zoom-return-320.jpg) |

The [panels](lastpost.json) add 855 triangles within the existing cases. All 48 feature views passed at both zooms, in both renderers and at three detail levels. Both keys and four perforations remain distinguishable. All 72 WebGL actor masks matched in front, at the edge and behind. The return camera uses the free west edge because the relay occupies the other side. The [ticket and gate](gates/sidelight.json) and [bound boards](boards/bobbin.json) retain their earlier checks.

## One late position update

Cyan 5 holds still and aims at Amber 7. Amber 3 stands closer on the same line. Cyan 1 briefly blocks the view, then steps 1.5 metres left or right. A fresh copy of the room probes the shot at each tick. **All 248 occupied centre shots hit A3 for 50 damage, including tick 0.** The 1,400 native trials include separate controls and match the [prior fixture](../sidelight/README.md).

The [delivery fixture](../../../qa/RosevaultDelivery/README.md) runs the published client with ideal 20 Hz snapshots, then delays one C1 update by two ticks or omits it. All other updates stay on time. The selected source tick is 9 while C5 stands, 6 while crouched watching a left step, and 3 while crouched watching a right step. Each render tick lasts 16.67 ms.

| C5 posture and C1 movement | On time | 33 ms late | One update missing |
|---|---:|---:|---:|
| Standing, left | 12 | 13 | 13 |
| Standing, right | 12 | 13 | 14 |
| Crouched, left | 9 | 10 | 10 |
| Crouched, right | 10 | 10 | 10 |

These are the first ticks of **continuous colour on A3 through tick 30**. On the last row, the first glimpse occurs at ticks 5, 10 and 7. A missing update delays continuous colour by up to two ticks (33 ms) in this experiment. Both display sizes and both A7 postures agree. The [client position](after-c1-delivery.json) of C1 rejoins the ideal run six ticks after the affected snapshot, and the gait rejoins after nine.

Across releases, [1,488 paired samples](rosevault-step.json) matched at 360 × 204 with smoothing on and 800 × 450 with smoothing off. [Body masks and natural colour](rosevault-frames.json) exclude [shadow-only changes](rosevault-rgb-controls.json). The [56 photograph pairs](rosevault-photos.json) show the views around the transitions. One changed pixel can be too faint for a player to notice. We simulated a single teammate update in a desktop browser. Whole-room packet loss, physical phones and real network jitter remain untested.

## Routes and cost

- [All 32 deck approaches](after-c1-delivery.json) matched over 12,354 positions. [Station returns](rosevault-return.json) retained four team and stance circuits, 32 door returns, eight station walks and both 53-turn patrols. [Four room sessions](encounters.json) exercised both modes with three device users and bot impacts in every session.
- [The retained barriers](waybill-damage.json) matched on 202,016 shots. [The west approach](west.json) retained 456 centre hits in 32,976 accepted shots with no new or redirected damage. [Moving sight](sight.json) matched over 92,160 samples.
- Across 24 maps, [both teams](routes.json) reached the cover and bypass. All 3,456 bot opening comparisons and [196,788 frames on 286 walks](paths.json) matched. [Station controls](panels.json), [keyboard](tour-1120.json), [emulated touch](tour-320.json), [lighting](lighting.json), [static views](static.json) and [Canvas fallback](fallback.json) passed. [Audio](audio.json) starts with ambience and footsteps off and keeps the player’s settings.
- [Five fixed views](views.json) kept 645 submissions. Submitted vertices rose from 2,781,870 to 2,803,392. [Inspection timing](inspection-times.json) alternated 192 High frames per build at 800 × 450 with one-pixel readback. Median time changed from 9.65 to 9.25 ms and p95 from 14.1 to 14.8 ms. This desktop sample includes scheduling delays.
- The [16-seat replay](performance.json) compares multi-draw off and on in Lastpost. Fixed cameras and pixels matched. With multi-draw enabled the two High medians were both 2.3 ms. This separate replay omits the inspection readback.

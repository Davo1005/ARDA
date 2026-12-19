# Foldline · Coil Market

19 December 2026 · [Compare the drawers](index.html) · [Moving sight](step.html) · [Repeat the checks](../../../../context/TECHNICAL.md#foldline-checks) · [Native fixture](../../../qa/CoilFoot/README.md)

A paper kite spans six locker doors. Two bows tie it to red spools. Follow the [ribbon](visit-ribbon-320.jpg) around the brass wheels to the gold seal on a letter. On the opposite face, blue lenses inspect the divided diamond and [clamps](visit-teeth-320.jpg) hold the mail beside two rejected barcodes.

In **Explore world**, choose **Visit front line → Visit crossing → Cover view → Paper crane → Pinwheel → Kite doors**. Try **2×**, then **Red ribbon → Mail clamp → Kite scan**. **Back to route → Other side → Cover view** visits the displays in reverse. The saved world key is `tokyo`. The [crossing comparison](crossings.json) starts at Lastpost (`074f324b`, map `d1ab023f`). Only Coil Market changed revision, to `1d16bafe`.

## What the player can see

| Station | WebGL at 2× | Canvas at 2× |
| --- | --- | --- |
| Kite doors | [Paper and thread](webgl-kites-2.jpg) | [Paper and thread](canvas-kites-2.jpg) |
| Red ribbon | [Wheels and seal](webgl-ribbon-2.jpg) | [Wheels and seal](canvas-ribbon-2.jpg) |
| Mail clamp | [Letter](webgl-cut-2.jpg) | [Letter](canvas-cut-2.jpg) |
| Kite scan | [Scanner](webgl-teeth-2.jpg) | [Scanner](canvas-teeth-2.jpg) |

The [panel checks](foldline.json) cover 16 image pairs, 48 feature views and 72 unchanged actor masks. Both models fit the existing steel trim. The first locker bank grew from 728 to 1,116 triangles and the third from 578 to 1,058, adding 868 in total. The [earlier equipment](equipment/coil.json) retained its 56 comparisons, 168 views and 108 actor masks.

The [tour checks](panels.json) recorded 36 camera visits, eight postcards, eight returns from scenic views and four returns to saved views. We used a keyboard at 1120 × 790 and emulated touch at 320 × 568. Physical handset performance remains unverified.

## Can C8 be hit before coming into view?

Yes. A8 can already damage C8 from some starting angles with no visible target colour. The new art leaves that discrepancy unchanged. The [stationary check](corner.json) repeats 54 duels across five display configurations. At +410 mm, standing against crouched, the smoothed small view retains four body samples and two pixels of actual target colour. The desktop view has none.

[Native commands](after-coil-foot.json) include 9,216 movement probes and 204 controls across three models. The [east extension](after-east-coil-foot.json) adds 1,152 probes for a total of 10,572 per build. Traces, damage and recipients match. Each probe starts independently. The fixture preserves the 31 signed angles, the +410 mm check, 28 A1 → C8 controls and four +440 mm A2 → C2 controls.

The [Wayfinder replay](coil-step.json) compares 4,160 paired samples. The [east extension](coil-east.json) adds 512. Body coverage and actual on-body colour match across all 4,672 pairs, excluding shadows under boots. See [35 photo pairs](coil-photos.json) in the [frame viewer](step.html).

| Westward movement | First visible tick in a full room | First visible tick in a duel | Visible through tick 15 after first appearance |
| --- | --- | --- | --- |
| 360 × 204, smoothing on | 6–15 | 3–15 | 30 of 31 |
| 800 × 450, smoothing off | 6–10 | 3–9 | 31 of 31 |

At +380 mm with both players crouched, C8 appears only on tick 14 in the small view. Test this angle with smoothing off at the same resolution before changing settings. Eastward, all 31 angles remain dark through tick 15. At +432 mm the two extended runs reach x = 3.9 m on ticks 45 and 81 with no target colour. The last shot stops at the middle cabinet at 17.195 m. The target cylinder starts at 48.030 m.

The [solid profile check](coil-solid.json) tested nine locker solids separately. Filling the actual metal, lid and rubber foot removed no target pixels. The collision box projects past the recessed visual edge. Filling that whole box removed 468 colour observations across 93 small-screen samples and 229 across 160 desktop samples in both builds. We found no damaging shot through a solid. Keep the 44 mm rack guard, low west lip, rubber base and 30% west relief while investigating the edge.

## Routes, sound and rendering cost

- [Return circuit](coil-return.json) covers both teams in both stances and two 13-turn patrols. [Approaches](cover-approaches.json) retain 16 movement and 16 shelter walks. [Four encounter modes](encounters.json) exercise bot impacts and device use. [Moving sight](sight.json) retains all 92,160 samples.
- Across [24 worlds](routes.json), 3,456 opening comparisons and [286 earlier walks](paths.json) preserved their results, including 196,788 matching walk frames. The [narrow](tour-320.json) and [wide](tour-1120.json) tours each returned to the original camera and zoom 72 times. [Audio](audio.json) starts with ambience and footsteps silent and keeps the player's choices.
- The [fixed view](views.json) retained 761 draw calls. Submitted vertices rose from 2,213,769 to 2,233,665. The High preset at 800 × 450 used 192 yaw frames per build and a one-pixel readback. The [first run](inspection-times.json) went from 10.1 to 10.6 ms median and 16.5 to 16.9 ms at p95. The [repeat](inspection-quiet.json) went from 10.85 to 12.2 ms median and 16.4 to 16.5 ms at p95.
- A separate [16-seat replay](performance.json) compares multi-draw off and on **within Foldline**. Both produced the same pixels at the fixed view. High medians with multi-draw enabled were 0.8 and 1.0 ms. These timings use a different workload from the inspection runs.

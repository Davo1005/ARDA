# Opal Viaduct · which surface is behind C3?

In the [offline replay](../index.html) open **C3-ի դիրքը**. Start at 112 with the unsmoothed view and a −7/16 pixel camera adjustment. Try the control without C8, then move between steps 109 and 114. The two panels are the original wall and an experimental light wall. You can change the camera, the smoothing setting and the mark assignment independently.

The standing A3 lines up with C8 twice. The [server trace](../routes/README.md) shows C8 taking the first shot on step 105. C3 takes the second at step 112. The first contact with C3 lies at 44.044 m, ahead of C8 at 51.720 m. Cover stops the shot one step earlier and one step later. At exact aim, the unsmoothed view gives C3 just one pixel on step 112. Its strongest channel differs by 45 levels. The smaller value below comes from turning only the camera. The hit indicator always reports the original shot.

## A one-pixel control

The [previous test](../../twinfoil/edge/README.md) found a one-level difference at image coordinate (180, 102) on the shifted camera. Removing the characters one at a time finds the surface contributing the next colour. Each cell shows red, green and blue on the same 0–255 scale. Both assignments gave these values.

| Standing pair at tick 112 | Both characters | C8 only | C3 only | Neither |
|---|---|---|---|---|
| Shipped wall | 39, 54, 67 | 40, 55, 68 | 61, 71, 78 | 84, 88, 90 |
| Private light wall | 39, 54, 67 | 40, 55, 68 | 70, 79, 87 | 100, 104, 108 |

C8 is immediately behind C3. Changing just the concrete on face 9 of `outer-works-S` changes the empty pixel. Without C8 it raises C3's strongest difference from 23 to 30. With both in the room it stays **1**. The light wall improves some neighbouring samples but leaves the weakest sample unchanged. Keep the original material. Enlarging or moving a player, changing hit detection or forcing smoothing would affect play.

## Reproduction

[The paired sequences](comparison.json) use both assignments, both WebGL smoothing modes and two horizontal camera positions. Each series follows steps 102–122 at 360 × 204. Each PNG packs 21 columns and four rows of 32 × 24 native pixels. Rows show the occupied view, C3 removed, C8 removed and both removed. The sample is centred on the aim point. Pixel counts here describe the change inside that box when C3 is removed. The [body-mask checks](../routes/comparison.json) separately cover the entire model.

For every one of the 672 views, Twinfoil and Loomshade produce identical pixels. The archive keeps one identical copy of each strip plus the private wall controls. [The raw records](records.json.gz) include coordinates and channel deltas. This measures the image on desktop Chrome. It does not establish when a person can recognise the character. Any future review should track the same sightline across actual client updates before proposing a contrast change.

Run `python -B game/qa/loomshade_edge.py` from the root with Python Playwright installed. To capture again, set up both matching game publications, retain the [42 native cases](../routes/before-edge.json.gz) and pass `--before OLD_URL --after NEW_URL`. The experimental material is confined to one browser page.

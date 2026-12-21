# Bowline · Why the last Kestrel captures changed

**Replaying the full order reproduced every original frame twice.** The first difference from the short repeats is colour capture 102 of 128, the occupied WebGL frame at crouched Rescue gondola 2×. All 27 frames from there onward match Shutter’s original captures byte for byte. Repeating the full order twice with an explicit `willReadFrequently: false` on the output 2D context instead reproduces all 128 reference colours both times.

This is a private capture experiment against Shutter on port 5081. It changes no player files. On this machine both WebGL and software rendering composite onto the same output canvas. We can trigger the difference through the history of drawing and reading that canvas. We have no direct trace of a browser backend transition. The observed boundary is specific to these tests on Chrome 159.0.8154.107, Windows, Intel UHD Graphics 770 with ANGLE D3D11.

## Isolation

The last seven views give 28 RGBA frames. The order per view is WebGL empty, WebGL occupied, Canvas empty, Canvas occupied. Every comparison uses the entire 480 × 270 readback. The one unchanged frame in those seven is counted with the reference. “Original only” requires a complete match to the differing first-run image.

| Fresh Chrome run | Reference | Original only | Other |
|---|---:|---:|---:|
| Seven alone, reversed views, or actor first, each | 28 | 0 | 0 |
| Full 32-view order, last seven, twice | 1 | 27 | 0 |
| 99 empty renders of the same view with readback, then seven | 2 | 26 | 0 |
| 100 empty renders with readback, then seven | 1 | 27 | 0 |
| 102 empty renders with readback, then seven | 0 | 27 | 1 |
| 100 renders without readback | 28 | 0 | 0 |
| 100 plain fills with readback, or reads alone | 28 | 0 | 0 |
| Full order, explicit false on the destination, twice | 28 | 0 | 0 |
| One read of the source panorama | 28 | 0 | 0 |
| Two reads of the source panorama, twice | 2 | 4 | 22 |
| Two source reads, explicit false on destination, twice | 28 | 0 | 0 |
| Smoothing off, medium or high on panorama draw only, each | 4 | 0 | 24 |
| Disable accelerated 2D Canvas | 0 | 2 | 26 |
| Same switch, supply identical panorama pixels from default run | 0 | 4 | 24 |

The prefix uses the same empty, magnified gondola camera. With 99 preceding draw/read pairs, the first two measured frames stay on the reference. With 100, only the first stays there. Plain fills, reads alone and draws alone did not trigger that pattern. The 102-prefix run produces an unclassified first frame. The original and repeat hashes of that particular frame were identical, so we have no alternate historical value for it.

The [earlier held-image test](../../shutter/checks/sky.json) ruled out a missing panorama alone. Here the 4096 × 512 source bytes match after the two complete ordered runs and the two explicit-false controls. Reading the source twice before measuring can itself change the result, even when its bytes stay identical. Disabling accelerated 2D also changed the source digest, so a separate test copied the default panorama through a lossless PNG before sampling. Neither that intervention nor changing filtering recreated the complete sequence.

**Next check.** Run the default and explicit-false full sequences side by side on a second GPU and Chrome build. Keep the unmodified player as a control. Both variants report false from `getContextAttributes()` here. The distinction is whether the option was passed at context creation. If the result holds, test a dedicated capture context with the explicit option in the QA driver. Keep the exact hashes and both recorded histories.

## Evidence

- [Report](report.json) and [32 recorded runs](runs.json.gz) cover 1,296 colour hashes and 1,944 visible/full-depth mask pairs. Every set of six actor masks per view matches the [Shutter record](../../shutter/checks/regression.json), including both stances and all three detail levels. The two complete orders also check the first 100 colour frames. The report uses **R** for reference, **I** for original only and **-** for another full-frame digest.
- The original raw files and the two independent repeat folders were checked against their archived hashes. In six views the largest channel change is at most two units. In Rescue watch 1×, 220–222 pixels per frame exceed two units, with a peak of 27. Alpha is identical throughout. No tolerance is applied.
- [Pixel differences](differences.rgba.gz) contain 28 consecutive raw RGBA buffers in the report’s view order. Within each view the four frames follow the order above. Each byte stores original minus reference modulo 256. Sealing reconstructs and hashes the original from each reference and difference. Offline verification recomputes the signed difference counts and checks the archived hash comparisons. The full source frames remain in scratch.

## Repeat

From the repository root with Python 3.10+ and Pillow, run the offline verifier.

```sh
python -B game/qa/bowline_colour.py verify
```

To capture again, serve **Shutter** revision `269c8df579a0` on an isolated port and install Python Playwright and Chrome. The driver reuses completed trials, so choose a new scratch folder. Run the default trial first as the source for the copy controls. The second command replaces this archive only after all checks succeed.

```sh
python -B game/qa/bowline_colour.py capture --url http://127.0.0.1:7276 --scratch .local-check/bowline-repeat
python -B game/qa/bowline_colour.py seal --scratch .local-check/bowline-repeat --original .local-check/shutter-checks
```

The optional original folder contains the earlier `after-*.json` captures and the corresponding `rep1` and `rep2` files. Without it, the verifier still requires Shutter’s exact original and reference digests. A different renderer can yield a different signature. Retain those raw trials for investigation if sealing fails.

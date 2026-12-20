# Cloudbell inlay and actor visibility

**All 17,712 Frond masks matched Fernspring.** Frond restored the 21 masks that differed in Haulback, including the west-north return at tick 58. No visible rival lost all on-body colour. Restoring the older meshes reproduced all 1,240 changed Haulback measurements, and reinstating the new meshes recovered the Frond results.

| Reference | Changed masks | Changed RGB observations | Largest decrease in on-body RGB pixels |
| --- | ---: | ---: | ---: |
| Fernspring | 0 | 820 | 5 |
| Haulback | 21 | 1,240 | 10 |

Both largest decreases occurred with smoothing at 360 × 204. All 9,832 paired camera and rival floor lookups and 15,953 additional grid positions retained their material and height.

## Why the eastern leaf is shorter

The first brass sprig ended at x = 10.84765 m. The western cabinet walk crosses that tip. Three camera positions changed at all three render settings, including a loss of 13 visible pixels out of 16,719 on outward tick 51 at 640 × 360 with both actors crouched. The earlier 21-mask test covered only previous mismatches and missed all three new poses.

[The sprig test](trim.json) exchanges just the x-coordinate expression for the eastern sprig in the published hall. It leaves the terminal label and seed in place. Projecting the affected unsmoothed pixel corners onto the inlay at y = −0.020 m gives x = 10.7782–10.8469 m and z = 2.9080–3.0739 m. The new stem and brass outline end at x = 10.48865 m. The threshold label begins at x = 11.133 m. Both leave room for the measured footprints.

[The comparison](comparison.json) tracks the original 21 masks and the complete test set. Every setting uses 2,208 equipment views, 2,964 moving approaches and 732 held approaches from [Petal](../../petal/motion/). The 144 local walks cover nine sites from both sides, in both directions and with both actors standing or crouching. Approach views reuse the production interpolation history, exact-position controls and travel headings. The [compressed differences](differences.json.gz) store changed keys as Haulback and Frond records in that order. Other keys use the archived Petal after-values. For all 17,712 views the prior Fernspring observations matched Petal and the fresh Haulback observations matched Wayfern.

## Reading the results

The WebGL mask counts every nonzero alpha pixel without boot shadows. Natural colour measures the RGB difference between frames with and without the rival, including shadow contribution. A colour difference can come from the surface behind a partially covered edge. These readings establish sample coverage and colour support on the measured machine.

## Replay

From the repository root use Python, Playwright with Chrome and .NET. Check the saved signatures and reconstructed observations without rendering.

```powershell
python -B game/qa/frond_masks.py verify game/verification/arda-worlds/frond/masks
```

For a fresh run, first run [ParallaxArrivals](../../../../qa/ParallaxArrivals/run.py) with `--world cloudbell` for each publication. Set `$traces` to the sealed folder containing both contact and parked ledgers. Use the actual URLs of the published servers.

```powershell
$work = '.local-check/frond-masks/replay'
$traces = '.local-check/frond-regression/native/sealed'
python -B game/qa/frond_masks.py before http://127.0.0.1:5081 .local-check/haulback-landing $traces $work
python -B game/qa/frond_masks.py after http://127.0.0.1:6922 .local-check/frond-brass $traces $work
python -B game/qa/frond_masks.py trim http://127.0.0.1:6922 .local-check/frond-brass $work
python -B game/qa/frond_masks.py seal $work
```

The fresh run checks saved historical signatures. To rebuild those signatures from [the two Wayfern captures](../../wayfern/checks/README.md), run `python -B game/qa/frond_masks.py baseline $work .local-check/wayfern-regression/motion` before sealing. The optional `preview` command accepts a baseline URL, a modified Wayfern script and a scratch folder. It checks the 21 original masks and all nine additional cases. `preview-full` adds every measured cabinet and east doorway view.

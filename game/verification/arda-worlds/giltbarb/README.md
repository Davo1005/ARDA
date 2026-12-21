# Giltbarb · The dyers’ signature

[Find the filled feather offline](notch/index.html) · [Compare 292 pairs](index.html) · [Start on another computer](#starting-elsewhere)

The dyers in [Dyer’s Cut](http://127.0.0.1:5081/?world=marrakesh) left a gap in the left edge of a feather. The AI copied the outline and filled the gap. A pair of gold bands now runs down to the stem on either side of the cut. Fine copper lines pick out the opposite edge of the carving.

Choose **Explore Dyer’s Cut → Find the forgery → Hidden jars → Dyed screens → Water census → Census lens**. Choose **Notched** to study the real jar. **Try again → Smooth** identifies the machine copy. Use **See original** and **Compare copy** to switch between them. Both paths keep the starting position and magnification.

| View | Slingpost | Giltbarb |
| --- | --- | --- |
| Hidden jars on a small screen | [Before](story/before-jars-320.png) | [After](story/after-jars-320.png) |
| Actual jar at 2× | [Before](story/before-original-320.png) | [After](story/after-original-320.png) |
| Expanded jar | [Before](story/before-originalExpanded-320.png) | [After](story/after-originalExpanded-320.png) |
| Machine copy | [Before](story/before-copy-320.png) | [After](story/after-copy-320.png) |

In the [320 px postcard](story/README.md), mean peak gray on the two rims went from 106 and 109.5 to 226 each. Eleven of twelve dark opening samples stayed at 20. The [browser-only fill](notch/README.md) tests whether the missing vane still shows through at both magnifications. At 1× the 320 px window still cuts off the tail. Use the default 2× view or Expand for the whole carving.

The [fixed views](views/comparison.json) compare 14 cameras at 16 settings. Of 224 pairs, 140 changed. The seal, cloth, census lens, meter and machine copy matched at all 80 settings. Four further standing 2× views at ground height look above the carving. The [story checks](story/tour.json) include 18 visits, five walking probes, 13 choices and 11 survey stops on each input. Both inputs kept their camera and return path.

## Cargo on small landscape screens

In [Saffron Tideworks](http://127.0.0.1:5081/?world=saffron-tideworks), open **Deliver case**. Tap the case with two stripes. At 512 and 520 px an extra 72 px of scrolling is gone in the clear view with 44 px side insets. The [final layout](skiff/README.md) also handles 47 px on each side at 512 and 521 px. Eighty taps 21 px either side of the middle target found it 80 times, up from 32. Both renderers and 168 journal views per build are covered.

The page crops some scenery and part of the outer hit area to keep the central 44 px reachable. Expand restores the full view. Under 512 px in landscape or 416 px of available width the stacked fallback can still scroll. Portrait at 320 × 568 still has a 43.928 px middle choice at 1×. These are Chrome touch simulations. Physical-device checks are open.

## Across the 24 worlds

The [regression report](checks/README.md) covers 384 starts, 150 cover positions, 2,368 fixed bot visits, 384 pursuits, 22 walks and 24 story returns. The six existing pursuit contacts include one in Dyer’s Cut. There were no new contacts in the paired results. Both teams retained their paths and sightlines across 28,402 local movement samples, 124,696 stationary opening shots and 7,808 moving shots. All [144 atlas photos](atlas.json) and 720 actor masks matched. Ambience and footsteps start off and honour separate player settings.

## Rendering cost

Each build column shows median and 95th percentile completion time in milliseconds across 864 frames per mode. The camera sweep alternated the jar carving, hidden jars and cloth at two zooms and two detail levels. The last columns show paired changes in block medians. The control repeats Slingpost.

| Mode | Slingpost | Giltbarb | Change | Control |
| --- | ---: | ---: | ---: | ---: |
| WebGL 800 × 450 | 2.75 / 3.90 | 2.70 / 3.80 | 0.000 | 0.000 |
| WebGL 360 × 204 | 1.30 / 1.90 | 1.30 / 1.90 | 0.000 | 0.000 |
| Canvas 640 × 360 | 9.30 / 21.00 | 9.30 / 20.80 | 0.000 | −0.050 |

[Timing summary](timing.json) · [Raw blocks](timing.json.gz). Canvas p95 remains above 16.7 ms here. These local measurements cover the world renderer. The final CSS change narrows the skiff gutter when the available width falls below 422 px. The [package comparison](checks/regression.json) confirmed that only the stylesheet, its compressed files and the endpoints manifest changed in that adjustment. We repeated skiff tests, local startup, atlas capture and both public routes on the final build.

## Starting elsewhere

Follow [START-HERE](../../../../context/START-HERE.md). Install Git, the .NET 10 SDK and Python 3.10 or later. From the checkout root run

```powershell
python tools/run_local.py --port 5081
```

From a second terminal in the same folder run the standard library check. Omit the URL to check the archive offline.

```powershell
python -B game/qa/giltbarb_smoke.py --url http://127.0.0.1:5081
```

[Release](release.json) · [Clean startup](portable.json) · [Dyer’s Cut replay](live.json) · [Skiff replay](skiff/live.json) · [Gallery checks](viewer.json). The clean build used 1,319 staged inputs and matched 1,237 packaged assets. Each local port served 1,145 checked HTTP assets. Only one port is needed elsewhere. The gallery includes 224 fixed comparisons, 38 story pairs and 30 skiff pairs. To check images and timings with Pillow and Python Playwright run `python -B game/qa/giltbarb_views.py verify` and `python -B game/qa/giltbarb_cost.py verify`.

## Next inspection

[Ink Junction’s hand press](ink/README.md) also has three closely spaced targets. We tested the centre well from both cabinet entrances with normal and expanded views.

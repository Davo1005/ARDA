# Quillmark · The potters’ key

[Compare before and after](index.html) · [Play Coalclay](http://127.0.0.1:5081/?world=gyumri) · [Play Saffron Tideworks](http://127.0.0.1:5081/?world=saffron-tideworks)

The AI diverted the potters’ power into five blue cells. Find the three copper feathers on the van, the turquoise jar and the drying rack. Follow the reel to the only kiln that still takes the key.

Choose **Explore Coalclay → Light a kiln** and expand the view. For the quiet survey choose **Visit front line → Crew mark**. Compare the [old door](views/before-webgl-jar-s-1.webp), [new stamp](views/after-webgl-jar-s-1.webp), [opposite side at 1× crouched](views/after-webgl-rear-c-1.webp) and [opposite side standing at 2×](views/after-webgl-rear-s-2.webp). The last camera crops the lower part of the van. Use the [story guide](story/README.md) for the kiln, rescue tile, retries and postcards.

## What changed

The black placard hid the hinge and the roots of the feathers. The [Bowline trial](../bowline/van/README.md) moved the stamp onto each rear quarter panel. The released [mesh comparison](fit.json) verifies every face and material. Thirty faces use 164 repositioned vertices. The other 1,202 faces, the placard, both vessels, the wheel and all depths match. Measured in each side plane, the nearest edge distances are 12.738 mm to the rivet, 66.06 mm to the wheel and 120.93 mm to the placard. Run the [geometry test](../../../qa/quillmark_fit.mjs) with Node and the two published directories as arguments followed by `verify`.

* [Fixed cameras](views/comparison.json) show differences in 180 of 224 pairs. Both machine views are exact. [Atlas changes](plates.json) cover 1,506 raw pixels at Evacuation van and 4,587 at Mended jar. Power diversion and 142 of 144 [saved pictures](atlas.json) stayed identical.
* At 320 px in the kiln story, a percentage width meant for the whole toolbar was applied inside a half-width cell. Both navigation buttons now occupy 143 × 44 CSS px. The six compact stages gain 5.39 px of height. Every saved camera, all 32 choices, both inputs, eight postcards and the 12 survey stops passed.
* [Deliver case](skiff/README.md) uses the space beside the skiff at 700 × 320 and 915 × 441. At 700 × 320 the middle cargo target grew from 15.74 to 44 CSS px. The expanded view with a postcard notification accepted 10 of 10 offset taps across five heights and both renderers, up from two. At 699 × 320 and with some larger safe areas the old fallback still scrolls. Tablet targets got smaller but stayed above 44 px. Touch tests ran in Chrome emulation.
* [Kestrel](colour/README.md) repeats the long colour comparison on Intel and NVIDIA under Chrome and Edge. The same-history replays matched. [Cerulean Lift](lift/README.md) is the next environment study.

## Game checks

The [paired suite](checks/README.md) checked all 24 layouts, 384 starts, 150 cover points, 2,368 visits, 384 pursuits and 22 guided walks. Both teams reached the van and the raised deck. Coalclay kept the previous 49 Cyan first entries, 78 Amber and one tie across 128 races. All 669,696 sampled opening shots caused zero damage. All 28 close opponent masks matched in WebGL and Canvas. Independent room clocks produced different impact totals. Replaying the same clocks matched in all 64 comparisons. The first footsteps-only switch timed out and passed in isolation. A low-angle colour difference also cleared in four fresh passes. Both issues are recorded in [the report](checks/regression.json). First launch keeps ambient sound and footsteps off. Saved choices remain independent.

Each build column gives the median and p95 finished render in ms. Each mode covers 864 frames per build across the van, Mended jar and the opposite side. The control repeats Bowline on the same computer.

| Mode | Bowline | Quillmark | Paired change | Control |
| --- | ---: | ---: | ---: | ---: |
| WebGL 800 × 450 | 3.30 / 5.60 | 3.30 / 5.60 | −0.05 | −0.05 |
| WebGL 360 × 204 | 1.60 / 3.30 | 1.60 / 3.40 | 0.00 | 0.00 |
| Canvas 640 × 360 | 19.40 / 28.90 | 19.10 / 28.90 | −0.20 | −0.05 |

[Summary](timing.json) · [Measured blocks](timing.json.gz). The smaller WebGL p95 rose 0.10 ms and Canvas still exceeds 16.7 ms here. These are local renderer measurements.

## Starting elsewhere

See [START-HERE](../../../../context/START-HERE.md). Use Git, Python 3.10+ and the .NET 10 SDK. Start the game in the repository root.

```powershell
python tools/run_local.py --port 5081
```

In another terminal at the same root run the standard library check. Omit the URL to verify the saved files offline.

```powershell
python -B game/qa/quillmark_smoke.py --url http://127.0.0.1:5081
```

[Release manifest](release.json) · [Clean build](portable.json) · [Two player ports](live.json) · [Skiff replay](skiff/live.json) · [Offline gallery](viewer.json). The clean build used 1,319 staged files and matched 1,237 packaged assets. Each local port served all 1,145 checked HTTP assets. Only one port is needed elsewhere. The offline gallery includes 224 fixed pairs, 40 story pairs and 12 skiff pairs. The detailed comparisons use Chrome, Python Playwright and Pillow. Recheck the archived views and timings with `python -B game/qa/quillmark_views.py verify` and `python -B game/qa/quillmark_cost.py verify`.

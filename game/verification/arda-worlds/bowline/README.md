# Bowline · Two sails for fresh water

[Compare the views](index.html) · [Play Spindle Quay](http://127.0.0.1:5081/?world=cape-town) · [Play Saffron Tideworks](http://127.0.0.1:5081/?world=saffron-tideworks)

The machine counts water. The sailmakers have disguised three sacks as spare canvas. Choose **Explore world → Pass the scan**. The taller sail is on the left. Find the same uneven pair on the load above the quay. Follow [the scanner and rescue paths](story/README.md) or take three steps through the front line and choose **Crew mark**.

[Shutter](views/before-webgl-sails-s-1.webp) · [Bowline](views/after-webgl-sails-s-1.webp) · [Reverse side](views/after-webgl-back-s-1.webp)

The diagonal steel showed through the triangles. Earlier [strap positions](../shutter/sails/README.md) cut into the thread or cloth. A folded canvas sleeve now lifts the painting 15 mm on both faces of each sack. Six brass pairs fasten the corners. The steel and collision shapes stay in place. The painted face clears the stay by 6.3 mm. Only the water crew mesh grew, by 72 faces and 408 vertices. [Fixed views](views/comparison.json) changed in 184 of 224 comparisons. The relay and carrier controls were exact. The [atlas](atlas.json) replaces just one of 144 pictures, with [13,330 changed source pixels](plates.json) in Twin sails.

A [first preview](story/trial-load-320.jpg) showed the marks but cropped their peaks. Automatic 2× inspection now keeps the crew at standing height. The first scanner question shares that camera. [All five screens](watch/README.md) fit the six tips. Manual crouch, normal framing, position and heading remain available.

## Other findings

* [Deliver case](skiff/README.md) now keeps the controls beside the cargo when a short landscape touchscreen has enough space. At 740 × 360 the centre target grew from 22.5 to 44 CSS px. All 12 offset taps found it. The full before and after matrix used the first preview. The final package differs only in the Spindle tour camera and generated files. [Both player ports](skiff/live.json) repeated the journal entry, three taps and return. The 700 × 320 inset scroll and 915 × 441 boundary remain open. Touch checks used Chrome emulation.
* [Kestrel readbacks](colour/README.md) reproduced the earlier colour shift on capture 102. A fresh canvas with an explicit readback preference matched all 128 repeat fingerprints twice. The player renderer did not change. Test another GPU before choosing a capture default.
* [Coalclay](van/README.md) has a related problem on a potter's van. The alternative stamp position is a browser experiment only.

## Verification

[Paired game checks](checks/README.md) include 24 layouts, 384 starts, 150 cover points, 2,368 route visits and 384 pursuits. Six pursuit contacts remain in the baseline. In Spindle, all 128 water legs completed. Across 128 races each team arrived first 64 times. The 669,696 opening shots caused no damage. All 28 fixed opponent silhouettes held in both renderers. Two partial edge pixels changed colour outside the empty-frame difference. The [report](checks/regression.json) preserves those samples and the variable room impacts. Background and step sounds start off and saved choices still apply.

Each column for a build gives median and p95 finished-render times in milliseconds over 864 frames, across the seam, water sacks and patch table. The control pairs Shutter with itself.

| Mode | Shutter | Bowline | Paired change | Control |
| --- | ---: | ---: | ---: | ---: |
| WebGL 800 × 450 | 3.80 / 6.40 | 3.80 / 6.30 | −0.050 | −0.050 |
| WebGL 360 × 204 | 1.70 / 2.70 | 1.70 / 2.90 | +0.050 | 0.000 |
| Canvas 640 × 360 | 25.75 / 31.40 | 24.80 / 30.90 | −0.450 | −0.200 |

[Summary](timing.json) · [Samples](timing.json.gz). Narrow WebGL p95 rose 0.20 ms. Canvas still exceeds a 16.7 ms frame on this desktop. These are local timings. For the detailed captures use Chrome, Playwright for Python and Pillow. Run `python -B game/qa/bowline_views.py verify` and `python -B game/qa/bowline_cost.py verify` to repeat the saved comparisons.

## Starting elsewhere

Use [the repository handoff](../../../../context/START-HERE.md) with Git, Python 3.10+ and .NET 10 SDK. From the repository root, start the game and leave the terminal open.

```powershell
python tools/run_local.py --port 5081
```

Use a second terminal in the same directory. The smoke test uses the standard library. Omit the URL for an offline check.

```powershell
python -B game/qa/bowline_smoke.py --url http://127.0.0.1:5081
```

[Release](release.json) · [Clean build](portable.json) · [Port checks](live.json) · [Viewer](viewer.json). The clean build used 1,319 staged inputs. All 1,237 web files matched and 1,145 HTTP assets were checked per port. The saved local addresses share one process. Launching elsewhere only needs one port. The [offline viewer](index.html) includes 224 fixed pairs, 52 story pairs and 29 screen pairs. Open the downloaded file in a browser.

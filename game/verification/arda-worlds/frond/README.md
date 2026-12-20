# Frond · Cloudbell Conservatory

[Compare all three paths](index.html) · [Open the greenhouse](http://127.0.0.1:5081/?world=cloudbell-conservatory) · [Set up another computer](../../../../context/START-HERE.md)

## Follow the growers’ marks

The AI relay has clamped the vents shut. The growers have laid a brass seed husk under the east arch. Follow the little green sprig past the gauge cabinet. At the gold diamond turn toward the bell. The second sprig leads toward the centre. The [steering diagram](../fernspring/route.html) shows where the corner of the cabinet can catch you if you cut across the turn.

| East arch before | Short trial | Inlay at the threshold |
|---|---|---|
| [![Long branch](photos/before/arch-1x-webgl-360.webp)](photos/before/arch-1x-webgl-960.webp) | [![Small centred leaf](photos/short/arch-1x-webgl-360.webp)](photos/short/arch-1x-webgl-640.webp) | [![Seed and inward sprig](photos/after/arch-1x-webgl-360.webp)](photos/after/arch-1x-webgl-960.webp) |

Open the Armenian comparison page from a checkout. Drag the divider or use the arrow keys on it. Compare the [distant approach at 2×](photos/after/far-2x-webgl-360.webp) and [return at 1×](photos/after/return-1x-webgl-360.webp). From this return pose at 2× the near floor falls below the view. The [overhead cutaway](photos/after/overhead-1x-webgl-960.webp) is available only in the comparison.

The [photo log](photos/README.md) covers seven standing positions and one overhead inspection. The [viewer test](gallery.json) opened all 96 pairs at 320 and 1120 CSS pixels and checked the 160 lossless images. These are desktop captures. Recognition and frame times on a physical phone remain unmeasured.

## Floor and movement

The [inlay](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/cloudbell-conservatory/wayfern.js) sits 3 mm above the uncut floor and below the grout. It preserves the tile triangles used for floor queries. The cabinet retains its original paint and footprint. The [mask replay](masks/README.md) explains why we moved the sprig back by 36 cm after the first pass. All 17,712 sampled silhouettes match Fernspring, including the 21 that changed in Haulback. The new floor colours affect 820 RGB measurements against Fernspring. No sampled rival lost all colour contrast against the scene.

The [route and replay checks](checks/README.md) include both teams, saved audio choices, all 24 worlds, 22 walks and 2,368 bot visits. The route through (8, 3) clears the cabinet in all 2,160 steering trials. Heading straight for the centre at a fixed yaw still catches cabinet 19 in 100 trials. The floor marks leave steering to the player. Background audio and steps start silent and follow saved choices.

The [desktop replay](checks/replay.json) kept the same actor identities in all 142 frames. The timed frame p95 went from 1.75 to 1.60 ms. A separate measurement of the static GPU pass rose from 2.23 to 2.64 ms at p95. Repeat that measurement in reverse order before attributing the change to the inlay.

## Try the pump

Choose **Skip trailer → Explore world → Pump air**. Pump three times until the gauge reaches [gold](pump/webgl-320-still-gold.jpg). Use **Bleed** if you overshoot. Choose **Lock** to [open the vent](pump/webgl-1120-motion-bloom.jpg). Save the [Fresh air postcard](pump/webgl-1120-motion-postcard.png).

The [six runs](pump/runs.json) each exercise 25 interface states. WebGL covers motion and reduced motion at both widths. Canvas covers reduced motion at both widths. The archive keeps the gold and bloom frames from every run and three original postcards. The remaining frame digests refer to the scratch output. To repeat the controls against a running Frond build, use the [test environment](../../../../context/TECHNICAL.md#frond-checks) and run this from the checkout root.

```powershell
@'
import json, sys
from pathlib import Path
sys.path.insert(0, 'game/qa')
from fernspring_tour_check import run, sync_playwright
out = Path('.local-check/frond-review/pump')
out.mkdir(parents=True, exist_ok=True)
cases = [(320,), (1120,False,True), (320,True), (1120,True), (1120,), (320,False,True)]
with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
    runs = [run(browser,'http://127.0.0.1:5081',out,*case) for case in cases]
assert all(len(r['visits']) == 25 and not r['errors'] for r in runs)
assert sum(r.get('postcard',{}).get('exactFrame',False) for r in runs) == 3
(out/'runs.json').write_text(json.dumps(runs,indent=2),encoding='utf-8')
'@ | python -B -X utf8 -
```

## Local release

Only Cloudbell changed revision. The [atlas](atlas.json) covers 144 plates. The current front and machine images changed. The crew plate stayed identical. The [release record](release.json) compares 1,199 packaged files and 1,107 HTTP assets per port. The [live controls](live.json) repeat the pump and exact postcard check on 5081 at 320 and 5080 at 1120.

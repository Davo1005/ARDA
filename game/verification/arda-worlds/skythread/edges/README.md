# Rosevault · a camera turn across the joined sky

The horizontal wrap passes the middle of the screen at yaw −1086 × 2π / 1911 radians. In the earlier draw, one 8 px projection strip could be split at a fractional destination x. Adjacent antialiased edges then showed the underlying sky. The new draw samples the padded ring once per image strip. It also overlaps the upper fill by one pixel in portrait.

## Test

* The bare draw uses a transparent destination. Every complete row above the horizon must reach alpha 255. Across six sizes, 1×, Explore 2× and the 3× focal length, the camera turns through 13 signed offsets from −0.01 to +0.01 radians. The tests include 320×568 portrait and 640×360 landscape, plus widths 361, 639, 641 and 801. Each configuration covers 234 views.
* The room uses the station clock pose at x −3.386, z −15.263, standing. The camera turns through five offsets at 641×361 and 801×451 in ordinary and magnified Explore. The game draws each frame with its usual background first. Two repeat draws place solid black or white immediately under the panorama. A pixel responds only where something underneath reaches the completed scene. We count these pixels within one column of the projected wrap and across the rest of the upper half. Each draw uses the same yaw and time as its two repeats.
* Normal and permanent software 2D paths read a separate copy. The latter requests `willReadFrequently` before the game obtains its context and checks the context attributes. The direct path warms up with 105 pixel reads at each size, then samples the destination itself. Chrome decides how to back each canvas. The WebGL and Canvas labels refer separately to the game's 3D renderer.

## Results

| Normal path | Bare sky at wrap | Complete WebGL room | Complete Canvas room |
|---|---:|---:|---:|
| Intel UHD 770 | 7,901 → 0 | 327 → 0 | 327 → 0 |
| NVIDIA RTX 4070 | 43,636 → 0 | 3,680 → 0 | 3,680 → 0 |

Counts sum affected pixel locations across the turn, so the same location can contribute in successive frames. The ordinary bare sky on the RTX also had 1,456 partial pixels at the upper portrait fill boundary, outside the wrap. Every direct-read and permanent software run on the old bare panorama exposed 8,305 partial pixels. In the finished room, exposure occurred in two of 20 angles on Intel and all 20 on NVIDIA per renderer and sampling mode.

The released change closes both gaps in 1,404 bare sky views and 240 full room views on Chrome 159.0.8154.107 with ANGLE Direct3D 11. The comparison uses two adapters on one Windows computer. A further 1,404 private draws omit only the new illustration, confirming the coverage improvement survives without it. The counter `strong` flags contrast with immediate neighbours. The illustration and architecture have high contrast by design, so coverage is measured separately by alpha and response to the two underlays.

The loader also renders the wrap with bitmap creation absent and with a rejected bitmap promise. Intentionally undecodable data returns no panorama. Supplying a broken image to the real scene restores the distant fallback mesh (54 to 55 instances) and gives exactly matching full-frame hashes on all eight paired decode-failure views.

The [comparison](comparison.json) records both revisions and file hashes. Each raw row gives angular offset `d` in radians, predicted join column `x0`, transparent counts by column `xs`, and `sha` for the unmodified RGBA frame (upper half only for bare sky). These diagnostic passes test exposure while turning and make no claims about frame rate.

## Reproduce

From the checkout with Reedtip on port 5081, Skythread on port 7201, and Chrome, Python, Pillow and Playwright installed, use the following PowerShell commands. The second run requests a high-performance adapter in a new Chrome process. The verifier requires different reported WebGL renderer identities to substantiate the two-device result.

```powershell
if (Test-Path ../browser-tools) { $env:PYTHONPATH=(Resolve-Path ../browser-tools).Path }
$out = "game/verification/arda-worlds/skythread/edges"
$probe = "game/qa/skythread_edges.py"
python -B $probe http://127.0.0.1:5081 "$out/before.json"
python -B $probe http://127.0.0.1:5081 "$out/before-high.json" --high
python -B $probe http://127.0.0.1:7201 "$out/after.json"
python -B $probe http://127.0.0.1:7201 "$out/after-high.json" --high
python -B $probe http://127.0.0.1:7201 "$out/plain.json" --plain
python -B $probe http://127.0.0.1:7201 "$out/plain-high.json" --plain --high
python -B game/qa/skythread_edges_compare.py $out
```

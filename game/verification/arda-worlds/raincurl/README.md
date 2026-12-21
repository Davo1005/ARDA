# Raincurl · The makers’ receipt

In [Coil Market](http://127.0.0.1:5081/?world=tokyo), choose **Carry mail → 07 → Down → Left → Wings → Post**. Wait for the seal to drop through the slot. Three umbrellas appear below 07. Choose **Umbrellas**, or try **Kites → Receipt** to look again. The [offline Armenian album](index.html) has a short delivery puzzle and a slider for 52 pairs of pictures. Open the local HTML file after checkout.

| Near the slot | Quaymark | Raincurl |
| --- | --- | --- |
| Print at 1×, Canvas | [Before](marks/before-320-canvas-receipt-1.webp) | [After](marks/after-320-canvas-receipt-1.webp) |
| Print at 2×, WebGL | [Before](marks/before-320-webgl-receipt-2.webp) | [After](marks/after-320-webgl-receipt-2.webp) |
| Delivery at 1× | [Before](story/before-webgl-320-check-1.jpg) | [After](story/after-webgl-320-check-1.jpg) |

The courier can use the [three curled handles](marks/README.md) to tell a market umbrella from a kite. Each bend grew from one strong pixel to five touching pixels on the smallest 1× Canvas receipt. The tips start emerging 21 ms earlier on the same paper feed. The final still arrives at 2,020 ms as before. The [full delivery](story/README.md) includes both routes, wrong answers, immediate saves and three ways back. All 172 paired stops matched the controls.

## Glaze Circuit

Open [Mend the bowl](http://127.0.0.1:5081/?world=seoul). Close during the repair, then enter again. The [last inspection’s lighting](glaze/README.md) saves 12,248 bytes of shade decisions for this scene. Closing releases the inspection meshes. A world or revision change discards the decisions.

* Median repeat opening went from 230 to 76.9 ms in WebGL and 262.3 to 123.4 ms in Canvas. A separate isolated Canvas run found a **12.05 ms increase** on the initial opening. Two larger spikes in the shared run did not recur in that test. Keep measuring the first draw and **Sow seeds**.
* All 152 reference views and recovery checks passed. The [return recordings](returns.json) match Quaymark on 108 bowl stops and 198 Kestrel Cableway visits. The 32 bowl postcards matched byte for byte. The comparison allows rounding below 10⁻¹⁵ radians in the facing direction.

## Local frame measurements

The [driver](../../../qa/raincurl_timing.py) measured offer, feed and receipt at both zooms. It alternated which build ran first, took four warm-up frames and measured 24 per block. The [recording](timing.json) contains 576 frames per build in each mode. Times below are milliseconds in local Chrome. Submission covers the render call. The interval runs to the next animation callback. Neither measures physical display latency.

| Drawing area | Submission median before → after | Submission p95 | Interval median | Interval p95 |
| --- | ---: | ---: | ---: | ---: |
| Smoothed WebGL 360 × 204 | 0.55 → 0.50 | 1.7 → 1.8 | 17.6 → 17.6 | 18.3 → 18.2 |
| WebGL 800 × 450 | 1.0 → 1.0 | 2.8 → 2.8 | 17.7 → 17.7 | 18.2 → 18.3 |
| Canvas 640 × 360 | 8.3 → 8.3 | 12.3 → 12.8 | 17.6 → 17.65 | 18.2 → 18.1 |

## Routes and next work

The [24-world checks](checks/README.md) compared both teams, cover, bots, moving visibility, room damage, lighting and sound. Coil Market retained all 240 routes, 416 door returns and 160 courier legs. With fresh settings the background and footsteps start silent. Saved choices remain independent. Six existing wall contacts occurred in pursuit tests across the 24 worlds. All 384 pursuits arrived. The fixed visits had zero wall contacts.

**Open issue in Rosevault.** The [three-world comparison](openings/README.md) found an existing spawn hit. Before movement, two Cyan seats can hit Amber 3 when aiming at Amber 7. The strict room test returns a failure on both builds. Address that opening first. The [sorter study](rose/README.md) tests a brighter loose petal on a private page. This release leaves the sorter and spawn layout unchanged. Touch emulation and timing data come from desktop Chrome. Physical phone tests and human matches remain open.

## Starting elsewhere

Clone or fast-forward [main](https://github.com/Davo1005/ARDA) and open its root. Use Python 3.10+ and the .NET 10 SDK. The first command needs just Python and the checkout. Leave the second running and issue the third in another terminal.

```powershell
python -I -B game/qa/raincurl_smoke.py
python tools/run_local.py --port 5081
python -I -B game/qa/raincurl_smoke.py --url http://127.0.0.1:5081
```

The [handoff](../../../../context/START-HERE.md) covers setup, local accounts and next tasks. A [fresh launch](portable.json) used 1,319 inputs from the Git index. The [release](release.json) changed three modules. All 24 revision identifiers changed with the renderer. All 144 [atlas photos](atlas.json) and the [three recaptured views](plates.json) stayed identical. Both local player ports matched 1,237 packaged files and 1,145 individual HTTP responses. After the switch, [touch and keyboard](live.json) passed all 86 stops. Both ports repeated the [journal return](glaze/travel.json) and four same-click saves.

For independent checks with Pillow, Playwright and Chrome, use the following commands. They read the saved evidence or open the local album. Port 7292 was temporary for the comparisons.

```powershell
python -B game/qa/raincurl_marks.py verify
python -B game/qa/raincurl_story.py verify
python -B game/qa/raincurl_glaze.py verify
python -B game/qa/raincurl_timing.py verify
python -B game/qa/raincurl_rose.py verify
python -B game/qa/raincurl_viewer.py
```

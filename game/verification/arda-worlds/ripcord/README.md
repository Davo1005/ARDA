# Ripcord · The medics’ delivery

[Compare 251 pairs in Armenian](index.html) · [Play Saffron Tideworks](http://127.0.0.1:5081/?world=saffron-tideworks) · [Previous release](../hemline/README.md)

The AI has stopped the clinic shipment. At **Clinic case** a red tab hangs from a brass buckle. The two white bars identify the parcel the medics took off the line. Find the matching paddle on the wheel, then look back from **Open latch**. The frayed ends still sit on separate parcels. Through the two gaps, a player on the other side remains exactly as visible as before.

**Free the case → Locker → Badge → Two → Middle → Vane → Unlatch** takes you to the other side. Choose **Deliver case → Middle → Shutter → Sail** to bring the medicine to the dock. Choose **Signal → Two → Go dark** for the return.

| View | Hemline | Ripcord |
|---|---|---|
| Torn strap | [Before](views/before-webgl-strap-s-2.webp) | [After](views/after-webgl-strap-s-2.webp) |
| Aid station | [Before](views/before-webgl-aid-s-1.webp) | [After](views/after-webgl-aid-s-1.webp) |
| Load the boat | [Before](passage/before-740-12.jpg) | [After](passage/after-740-12.jpg) |
| Radio and bookmark | [Before](send/before-320.jpg) | [After](send/after-320.jpg) |
| Journal and inset | [Before](layout/before-inset-journal.jpg) | [After](layout/after-inset-journal.jpg) |

## Focus and controls

- In [Cinder Library](http://127.0.0.1:5081/?world=cinder-library), choose **Find book five → Shelf → Four → Ring → Signal → Window → Send**. [The automatic 2× view](send/README.md) shows all nine stitches and the three knobs on five screens. Turning takes over from the visible angle. A first step releases the close-up to the original walking direction. All 50 movement samples matched. The 1× bearing and ordinary Binders’ stamp survey remain unchanged.
- [24-world touch checks](layout/README.md) cover 990 paired observations. All 53 landscape story and cover overflows cleared, and all 876 earlier sign views matched. In the 136 Opal Viaduct and Rime Ferry portrait pairs, 96 top inset conflicts and six journal overflows cleared. The [additional Frostwheel check](layout/README.md#market-wheel-follow-up) found 8–14 px of scrolling with the journal open at 320 × 568 and a 44 px inset. [Another 96 paired actions](passage/README.md) include delivery and the night return. These tests use Chrome touch emulation. They do not measure physical devices.
- [The port story](story/README.md) includes 35 stops and 59 boat states per input. The [viewer](viewer.json) opens 192 controlled scene pairs, 40 story pairs and 19 camera and layout pairs. Its own zoom enlarges saved photographs. In-game zoom changes the view.

## Starting elsewhere

Install Git, .NET 10 SDK and Python 3.10 or newer. Use [the handoff](../../../../context/START-HERE.md) for clone and update instructions. From this release’s repository root run the offline check and start the game.

```sh
python -B game/qa/ripcord_smoke.py
python tools/run_local.py --port 5081
```

With the game open, run this in a second terminal in the same directory.

```sh
python -B game/qa/ripcord_smoke.py --url http://127.0.0.1:5081
```

The standard library check verifies [the build](portable.json), [the release](release.json), the 144 [atlas pictures](atlas.json), viewer and saved results. With a URL it also checks health, 24 revisions and the six changed game files. Local profiles, credentials, databases and background jobs stay on the original computer.

## Verification

The clean build used 1,319 staged inputs and matched all 1,237 web files. Both player ports served the 1,145 checked HTTP assets. [Story](live.json), [Send](send/live.json) and [phone layout](layout/live.json) checks ran on the deployed build. Only Saffron Tideworks changed revision. Compare client.js, frontline-tour.js and yard.css too when diagnosing a stale client.

[The strap](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/saffron-tideworks/vane.js) adds 44 faces and 176 vertices. [Geometry checks](fit.json) retained all original faces and 2.99 mm minimum vertical clearance to a parcel edge, rounded to hundredths. [Only Aid station and Clinic case](plates.json) changed in the atlas. In [192 scene pairs](views/comparison.json) the strap appears in 176. The 16 Hoist hold comparisons match exactly.

[The full checks](checks/README.md) include 384 starts, 150 cover sites, 22 guided walks, 3,987 compiled methods, silent defaults and saved audio choices. Saffron retained 88 routes, 82 bot legs, 128 door returns, 30,438 arrival samples, 92,160 moving sight samples and 2,840 damaging shots out of 163,960. Both approaches kept their standing and crouched silhouettes. The first Parallax colour capture varied. Two complete repeats matched the original. Room impacts vary with independent clocks. See the report for edge samples and the six existing pursuit contacts elsewhere.

## Rendering cost

Times in ms on the local Chrome installation. Each build column gives median and 95th percentile over 864 completed renders. Changes are paired block medians. The control repeats Hemline. The isolated timing run covers the strap, clinic and rear view. A preliminary pass during other work also measured zero median change for WebGL.

| Renderer | Hemline | Ripcord | Paired change | Repeat change |
|---|---:|---:|---:|---:|
| WebGL 800 × 450 | 3.20 / 5.00 | 3.25 / 5.30 | 0.000 | +0.050 |
| WebGL 360 × 204 | 1.40 / 2.00 | 1.40 / 2.10 | 0.000 | 0.000 |
| Canvas 640 × 360 | 19.35 / 22.80 | 19.50 / 22.90 | +0.100 | +0.100 |

[Timing summary](timing.json) · [Raw blocks](timing.json.gz). For the detailed saved tests run `python -B game/qa/ripcord_views.py verify`, `python -B game/qa/ripcord_cost.py verify` and the commands in each guide. Full browser tests use Chrome, Python Playwright and Pillow.

## Next experiment

At [Glass dome](float/README.md) the growers need to compare the real water surface with the relay’s gold limit. The floats are a browser-only comparison. The Cloudbell game and atlas remain unchanged.

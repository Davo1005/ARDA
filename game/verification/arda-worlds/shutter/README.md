# Shutter · The passenger’s lamp

[Compare 275 pairs in Armenian](index.html) · [Explore Kestrel Cableway](http://127.0.0.1:5081/?world=kestrel-cableway) · [Previous release](../plimsoll/README.md)

The AI is listening to the cable crew. A passenger in the stranded car has raised a lamp. The crew has painted the same shutter and orange mitten on both sides of the radio cabinet. The brass star is repeated on the radio dial, rescue cases and lamp.

Choose **Explore world → Visit front line → Crew mark**. Find the new plate between the two straps. With **2×** the view moves in on the transmitter and the plate leaves the frame. Choose **Rescue watch** for the passenger’s window. The [guided views](watch/README.md) keep both positions intact. Try **Signal car** for the [playable rescue](story/README.md).

| View | Plimsoll | Shutter |
|---|---|---|
| Hand-painted plate | [Before](views/before-webgl-badge-s-1.webp) | [After](views/after-webgl-badge-s-1.webp) |
| Opposite walkway | [Before](views/before-narrow-back-s-1.webp) | [After](views/after-narrow-back-s-1.webp) |
| Phone clue | [Before](watch/before-radio-320.jpg) | [After](watch/after-radio-320.jpg) |
| Field journal atlas | [Before](watch/before-album-1120.jpg) | [After](watch/after-album-1120.jpg) |
| 150% clue with a journal alert | [Before](layout/before-wheel-notice.jpg) | [After](layout/after-wheel-notice.jpg) |

The [fixed comparisons](views/comparison.json) isolate the artwork. Of 192 pairs, 152 changed. The Rescue watch and machine lens controls were identical. On the radio camera the badge is at the left edge at 1× and outside the 2× crop. The [viewer](viewer.json) loaded 550 images at four widths. The 275 pairs include 54 signal and winch scenes, 21 visits to the radio and atlas, and eight journal comparisons.

## Starting elsewhere

Install Git, the .NET 10 SDK and Python 3.10 or newer. Use [the handoff](../../../../context/START-HERE.md) to clone or update. From the repository root run

```sh
python -B game/qa/shutter_smoke.py
python tools/run_local.py --port 5081
```

In another terminal at the same location run

```sh
python -B game/qa/shutter_smoke.py --url http://127.0.0.1:5081
```

The standard library check verifies the [build](portable.json), [release](release.json), all 144 [atlas pictures](atlas.json), viewer, key results and photographs. It optionally checks server health, 24 revisions and all six changed game files. Accounts, passwords, local data, running processes and schedules stay on the original computer.

## What changed

The [plates](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/kestrel-cableway/lantern.js) add 72 outward faces and 302 vertices to one mesh. [Measurements](fit.json) put the nearest strap 34.1 mm away and the lid 53 mm above the rim. The [atlas](plates.json) gained new Field radio and Rescue gondola photos, with 4,149 and 12,276 changed raw pixels. Stalled car stayed identical. The radio clue is shared in wording by the tour and atlas.

[The journal](layout/README.md) now uses two rows of actions on short portrait touch screens when a sign and the journal are open together. At 150% clue size, 57 open journals and 208 with an alert used to scroll the outer panel. Both counts fell to zero. The controls stayed at least 44 px tall across the tested set. These are Chrome simulations. Physical devices and system text scaling remain untested.

## Acceptance

A clean build from 1,319 staged files matched the 1,237 packaged web files. Each local player port served 1,145 verified HTTP assets. [Story](live.json), [journal](layout/live.json) and [atlas visits](watch/live.json) passed on both ports. Only Kestrel Cableway changed map revision.

[The 24-world checks](checks/README.md) preserved 384 starts, 150 cover positions, 2,368 visits and 22 guided walks. Kestrel retained 128 routes, 192 door returns, 18,472 arrival samples and 32 occupied view masks. The 245,904 controlled shots per build include a repeated uniform sweep. Live room impacts varied on independent clocks. The game still starts with ambience and footsteps off and respects saved choices.

Seven initial Kestrel colour captures differed. Two fresh runs matched. In a [separate test](checks/sky.json) we held the skyline image until after the first render, released it and captured the same views twice. Both loaded sets matched the stable references. The held frames did not reproduce the 27 differing initial hashes. The cause remains open. Run `python -B game/qa/shutter_sky.py` to check the archive or add `--url http://127.0.0.1:5081` to repeat the experiment.

## Rendering time

Each build column lists median and p95 in milliseconds for 864 finished renders across the cabinet, radio and opposite walkway. The changes compare paired block medians. The control repeats Plimsoll on the same computer.

| Renderer | Plimsoll | Shutter | Paired change | Repeat change |
|---|---:|---:|---:|---:|
| WebGL 800 × 450 | 2.70 / 4.50 | 2.70 / 4.50 | 0.000 | 0.000 |
| WebGL 360 × 204 | 1.20 / 1.80 | 1.20 / 1.80 | −0.050 | 0.000 |
| Canvas 640 × 360 | 17.70 / 19.80 | 17.30 / 19.40 | −0.375 | 0.000 |

[Summary](timing.json) · [Raw blocks](timing.json.gz). Repeat saved checks with `python -B game/qa/shutter_views.py verify`, `python -B game/qa/shutter_cost.py verify` and the commands in each guide. Detailed browser work uses Chrome, Python Playwright and Pillow.

## Next trial

[Saffron Tideworks](skiff/README.md) still has a narrow middle target at 1×. In the separate side-column trial all twelve offset taps selected the right case or signal. With a journal return, the exit needs a four-button footer. Keep the expanded fallback on shorter devices. The game retains the original skiff controls.

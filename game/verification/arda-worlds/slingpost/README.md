# Slingpost · The clinic above Cerulean Lift

[Move the parcel](rope/index.html) · [Compare 273 pairs](index.html) · [Start on another computer](#starting-elsewhere)

The car is locked below the clinic. Someone has rigged a working line to the old pulley. The parcel bears the same three gold steps as the route sign. The brass collars above the eye let you follow the line when the parcel is gone.

Open [Cerulean Lift](http://127.0.0.1:5081/?world=lisbon). Choose **Explore Cerulean Lift → Carry supplies → Take stairs → Follow tiles → Hook sling**. Use **Pull rope** twice, then **Hand over**. Try **Lower** on either landing or reverse direction during a pull. The relief above the door remains fixed.

| At the clinic | Quillmark | Slingpost |
| --- | --- | --- |
| Hook the parcel | [Before](views/before-webgl-low-s-2.webp) | [After](rope/0.webp) |
| Pull once | [Before](views/before-webgl-half-s-2.webp) | [After](rope/20.webp) |
| Reach the landing | [Before](views/before-webgl-top-s-2.webp) | [After](rope/40.webp) |
| Hand over | [Before](views/before-webgl-sent-s-2.webp) | [After](rope/sent.webp) |

The [story check](story/README.md) follows 27 stops and seven walking probes with each input, including a return to the saved camera. At 320 px the top edge of the cross rises 27 pixels with each pull in the downloaded postcards. The [rope study](rope/README.md) checks the intermediate positions. The [fixed views](views/comparison.json) changed in 176 of 224 pairs. The 48 controls at the steps, aid chest and idle clinic stayed identical.

## Small screens

In [Saffron Tideworks](http://127.0.0.1:5081/?world=saffron-tideworks), choose **Deliver case**. At 699 × 320 and 700 × 315 the three cargo keys and hint now fit without scrolling. With two notices and a tap 21 px right of centre the intended case loaded on 16 of 16 attempts, up from four. The [screen report](skiff/README.md) includes limits at 638, 568 and 521 px. Try expanded view there. At 520 × 320 scrolling is still required. All touch checks used Chrome emulation.

## Routes and combat

[Checks across 24 worlds](checks/README.md) cover 384 starts, 150 cover positions, 2,368 fixed bot visits, 384 pursuits, 22 walks, 24 story returns and all [144 atlas images](atlas.json). The six existing pursuit contacts across the catalog remain. Neither team encountered a wall on the 16 local pursuits. The [clinic replay](checks/regression.json) matched 27,519 movement samples, 137,776 stationary opening shots and 7,808 moving shots. The parcel is visible only during inspection. All 42 actor masks and 28 active match images matched. All three [Cerulean Lift atlas views](plates.json) stayed identical. Ambience and footsteps start off and honour independent saved settings.

## Rendering cost

Each cell for a build shows median and 95th percentile completion time in milliseconds over 864 local frames. The blocks alternated idle, hanging and moving parcel views in both run orders. The last two columns give paired block median changes. The control repeats Quillmark.

| Mode | Quillmark | Slingpost | Change | Control |
| --- | ---: | ---: | ---: | ---: |
| WebGL 800 × 450 | 6.80 / 12.30 | 7.00 / 13.30 | +0.250 | 0.000 |
| WebGL 360 × 204 | 3.00 / 5.20 | 3.00 / 5.30 | +0.050 | 0.000 |
| Canvas 640 × 360 | 22.90 / 24.20 | 23.15 / 24.90 | +0.200 | −0.050 |

The [timing summary](timing.json) and [raw blocks](timing.json.gz) show a 1 ms increase in the larger WebGL p95. Canvas still takes more than 16.7 ms on this computer. Mobile GPU performance remains unmeasured.

## Starting elsewhere

Follow [START-HERE](../../../../context/START-HERE.md). Use Git, Python 3.10+ and the .NET 10 SDK. Start the game from the checkout root.

```powershell
python tools/run_local.py --port 5081
```

In a second terminal at the same root run the standard library check. Omit the URL to verify the saved files offline.

```powershell
python -B game/qa/slingpost_smoke.py --url http://127.0.0.1:5081
```

[Release manifest](release.json) · [Clean build](portable.json) · [Two player ports](live.json) · [Skiff replay](skiff/live.json) · [Offline gallery](viewer.json). The clean build used 1,319 staged inputs and matched 1,237 packaged assets. Each port served all 1,145 checked HTTP assets. Only one port is needed elsewhere. The gallery covers 224 fixed scenes, 36 story views and 13 skiff views. To repeat the image and timing checks with Pillow and Python Playwright use `python -B game/qa/slingpost_views.py verify` and `python -B game/qa/slingpost_cost.py verify`.

## Next inspection

[Dyer’s Cut](notch/README.md) has a carved jar and an AI copy. The browser test measures the missing notch without changing the installed map.

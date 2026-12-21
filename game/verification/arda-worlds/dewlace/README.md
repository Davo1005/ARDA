# Dewlace · The growers’ last tray

The AI shut down the pumps at Rain Gardens. The growers kept their seeds alive with rainwater. Look above the blue drop labels on their cart. A pale rib and two branches now run along each of the 13 leaves. The survey lens still counts only eight trays.

| [Cobaltshift](../cobaltshift/README.md) | Dewlace |
|---|---|
| ![Rain leaf before](story/before-leaf-1120.jpg) | ![New veins and existing blue drop labels](story/after-leaf-1120.jpg) |
| ![Back of the chest before](views/before-webgl-back-s-1.webp) | ![Reverse of the leaves](views/after-webgl-back-s-1.webp) |

## Starting elsewhere

Follow [the Armenian handoff](../../../../context/START-HERE.md) and run from the checkout root with Python 3.10+ and .NET 10 SDK.

```text
python -B game/qa/dewlace_smoke.py
python tools/run_local.py --port 5081
```

In a second terminal run `python -B game/qa/dewlace_smoke.py --url http://127.0.0.1:5081`. The offline check uses the Python standard library. With the URL it compares all 24 running map revisions and the three changed assets. See [the clean startup](portable.json), [release](release.json) and [two live routes](live.json).

1. In [Rain Gardens](http://127.0.0.1:5081/?world=rain-gardens) select **Explore Rain Gardens → Find tray nine**. Keep 2× on to see the pale veins. On narrow screens use [the expand button](story/after-expanded-320.jpg). Some blades overlap or sit behind the planter lip.
2. Select **Wall → Low**. Use **Lift cloth** to look under the cover. Follow **Look → Bird → Seal → Three → Pink** to the hidden tray’s flowers. **Two** takes you to the blue bed, where you can retry.
3. From the local checkout open [the Armenian viewer](index.html). In **Սածիլները** choose **Մոտիկից** or **Մյուս կողմից**. Select **Երկուսը** to drag the divider. **Որոնումը** shows the public puzzle. The [gallery check](viewer.json) loaded 222 pairs at each of four widths.

## Keeping the original shapes

[The planter](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/rain-gardens/rill.js) uses the existing nursery greens. The shared equipment, controls and story scripts stay intact. Each triangular face becomes nine patches with a tapered central rib and two smaller veins. No raised surface is needed. The veins occupy 16.73% of each face.

[The geometry test](fit.json) checks all 26 faces in the original triangle planes. It tests winding, area, shared interior edges and the exterior boundary. Both covered and lifted tray states keep the same planter. Its 538 other faces retain their geometry. The change adds 208 faces, 260 vertices and 364 triangles.

[Rain leaf and Seed nursery](plates.json) change by 8,638 and 3,175 pixels respectively before WebP compression. Missing tray is unchanged. The other 142 [atlas photos](atlas.json) keep their hashes. [The 192 fixed pairs](views/comparison.json) cover twelve views, standing and crouched, two zooms and four renderer settings. There are 152 changed pairs and 40 identical pairs. The closest crouched 2× views aim below the blades.

## What passed

* [The public story](story/README.md) covers all 24 choices in 53 visits per input. Both inputs checked two cover cycles, manual zoom, replay, the two beds and return. At 320 px the reduced-motion opening changed 1,772 pixels. Expanding the view shows 3,360 changed pixels. All 48 drop samples retained their colour.
* [The match checks](checks/README.md) cover 112 routes, 160 door returns, 78 patrol legs, both ramps and all six cover positions. Both teams reached the deck first in 64 of 128 races. The 80 Rain Gardens fixed visits and 16 pursuits had no contact. All 92,160 moving sight comparisons matched. Thirty-one WebGL pixels touch the edge of the standing actor at Rain leaf. The footprint and interior were unchanged.
* The two builds retained the same 1,608 angled hits in 116,412 sampled shots per build. All 256 centre checks were blocked. The strongest existing exposure is between A4 and C4.
* Across 24 worlds the team checked 384 starts, 150 cover positions, 22 walks, 98 saved states and 2,368 fixed visits without wall contact. Six existing pursuit contacts remain elsewhere. Ambience and footsteps start silent and the player's saved settings survive reload.

## Drawing time

[Desktop measurements](timing.json) sample the close blade, the crew position and the reverse view. Each of three pages completed 864 draws per setting in 144 blocks covering all six page orders. Values include readback and are in milliseconds.

| Renderer | Old median / p95 | New median / p95 | Median paired change | Control change |
|---|---:|---:|---:|---:|
| WebGL 800 × 450 | 2.60 / 3.90 | 2.60 / 3.90 | 0.00 | 0.00 |
| WebGL 360 × 204 | 1.10 / 1.70 | 1.20 / 1.70 | +0.05 | 0.00 |
| Canvas 640 × 360 | 10.30 / 12.60 | 10.50 / 12.70 | +0.20 | −0.05 |

The largest paired change was +0.25 ms in the closest Canvas view. The figures measure these poses on the test machine. Physical phone performance and readability remain open.

## Private trials

* [Kiln Arcade](kiln/README.md) closes the A6 to C7 gap with a short return on a screen. The selected shape also alters 86 movement samples and the outcome of one race. The shipped cover stays in place.
* [The Water tug](turn/README.md) reproduced a 9.37° first-step turn in the previous private lens. A second copy held the requested heading, checked 18 postcards across the three builds and repeated the two signal entrances. Keep it separate pending the full walk, jump and crouch checks.

## Repeat

Use Node 22+, Chrome, Playwright and Pillow. See [the match checks](checks/README.md) for the two builds and [the story checks](story/README.md) for captures. Replace OLD_URL and NEW_URL with the two addresses. Use a disposable checkout for commands that replace evidence.

```text
node game/qa/dewlace_fit.mjs .local-check/cobaltshift-player .local-check/dewlace-live
python -B game/qa/dewlace_tour.py verify
python -B game/qa/dewlace_views.py capture --before OLD_URL --after NEW_URL
python -B game/qa/dewlace_viewer.py
python -B game/qa/dewlace_cost.py capture --before OLD_URL --after NEW_URL
python -B game/qa/dewlace_kiln.py verify
python -B game/qa/dewlace_turn.py
```

Use `verify` instead of the capture arguments to check saved views or timings.

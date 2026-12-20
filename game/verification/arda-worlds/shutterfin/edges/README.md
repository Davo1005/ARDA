# Shutterfin • Counter protection and the walnut doorway

**Brassline and Shutterfin match on all 23,544 full-room shots and 332 detailed contacts.** Only Coil Market ships a visual change. Rosevault remains a browser experiment.

## Coil Market · service rail

The cap reaches 1.715 m. The rail stops 310 mm before the east end of the counter to leave room for oblique sightlines. Separate checks cover the east lane.

All **9,156** cross-counter shots stay blocked. Nine locations × two directions × four stance pairs × 109 headings give 7,848 shots. The remaining 1,308 cover left and right shifts of 5, 10 and 16 ticks at 60 Hz. Only the shooter moves.

At x 48.75 between z −5.05 and −8.09, counter #90 stops pulses 1.44 m from the north or 0.58 m from the south. Its footprint applies above the old board. The new rail makes that protection visible.

| View, standing | WebGL occupied pixels | Canvas depth samples | 640 × 360 views |
|---|---:|---:|---|
| North looking south | 4,862 → 0 | 12,143 → 0 | [Original](photos/before/counter-north-ss-webgl.webp) · [Rail](photos/after/counter-north-ss-webgl.webp) |
| South looking north | 5,720 → 0 | 12,947 → 0 | [Original](photos/before/counter-south-ss-canvas.webp) · [Rail](photos/after/counter-south-ss-canvas.webp) |

All 20 central poses expose zero body or weapon samples on both renderers. Adding the rival changes zero RGB pixels in all 24 rail photos. With a plain 102 mm deep bar substituted in memory, five of seven north standing poses exposed 1–5 WebGL pixels at 1,691 mm. At 1,692 mm all seven cleared on both renderers. Other poses or models may differ.

## Rosevault · isolated pilot

Playwright overrides only `clockmakers-room.js`. The two 65 mm west jamb boards move to z 31.6535 and 33.4565. Narrowing their x width from 290 to 252 mm leaves 1 mm of walnut above the masonry. The [receipt](receipt.json) records the exact change under `rose.browserOnly`.

| Test | Before | Trial |
|---|---:|---:|
| Body visible on both renderers, 120 accepted offsets | 0 | 36 |
| Static poses showing the isolated weapon on either renderer | 0 | 0 |
| Shot line meets art before entering target radius | 80 | 48 |
| Shot extends through a torso behind trim | 10 | 6 |
| Visible on both renderers after moving, 60 poses | 29 | 30 |
| Shifted hits invisible to both, 32 hits | 3 | 2 |

All 36 relay samples now show 10–147 body pixels on WebGL. No measured coverage decreased. The remaining 84 offsets, including `north/12/cyan` and `fired/7/amber`, retain their original results, including one pottery gate sample on Canvas.

At [relay 5](photos/before/relay-in-webgl.webp) the trial clears the walnut at 1.662 m. A 269.7 mm offset enters the 450 mm target radius at 5.675 m and reaches the torso at 5.934 m. The [recess](photos/pilot/relay-in-webgl.webp) exposes 134 WebGL pixels and 346 Canvas samples. In the [opposite view](photos/pilot/relay-back-webgl.webp), only 11 pixels and 15 samples show. The room accepts the 410 mm offset even though the ray misses the model. These slivers may be hard to recognise.

Before shipping, inspect the shallow trim at oblique angles and all detail levels. Keep the two remaining invisible moving hits as regression controls. At `relay/0/amber/SS/-5/98` the ray misses the model by 30.6 mm laterally.

## Reproduce

Use Chrome, .NET 10, Python, Playwright and Pillow. Serve the matching publications locally. From the repository root, run

```powershell
python -B game/qa/shutterfin_edges.py before .local-check/brassline-live http://127.0.0.1:7101
python -B game/qa/shutterfin_edges.py pilot .local-check/brassline-live http://127.0.0.1:7101
python -B game/qa/shutterfin_edges.py after .local-check/shutterfin-release http://127.0.0.1:7165
python -B game/qa/shutterfin_edges.py seal
```

Output defaults to `.local-check/shutterfin-art/verified`. [Trace archive](traces.json.gz) contains the shared room rays, 200 matched visual pairs and sweeps. [Brassline methods](../../brassline/edges/README.md) describe the key order and ray lengths. Each 480 × 270 measurement isolates the equipped rival, then separately the body and held gear, with the Wayfinder rig, slot 19, at 4,500 ms. WebGL counts occupied pixels. Canvas may take several depth samples within a pixel. The 64 lossless pictures use the first-person weapon with a single rival. The two letters in counter filenames encode shooter and rival stances, standing (s) or crouching (c). Left and right show the 16-tick moves. In the receipt, `rgb` counts pixels changed by the rival and `high` those changing any channel by at least 32.

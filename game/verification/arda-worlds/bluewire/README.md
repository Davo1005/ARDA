# Bluewire · Cerulean Lift

[Compare the lamp](index.html) · [Step through the pottery lane](oblique/index.html) · [Start from a fresh clone](../../../../context/START-HERE.md)

Open either HTML file locally. The galleries need no running server. The lamp page contains 11 matching views in WebGL and Canvas at 960 × 540, including five standing positions and six inspection views. Use the uphill strip to compare ticks 28, 30, 31 and 33. The top row shows the scene. The masks below show the part of the rival still visible. The [second gallery](oblique/README.md) examines a separate problem in unchanged Rosevault.

## What changed in play

From the lower street, look up between the green uprights on the south face of the lamp. A strip of blue enamel now connects them between the gold and green bars. Its 408 × 8 × 6 mm span adds six faces to the existing fanlight. The footprint stays 44 cm wide. In Explore world, follow Light path using Gold → Three → Moon → Clinic → Stars. The fan and the full and partial signals retain their shapes.

- [Paths and actual shots](routes/README.md) show four extra metal contacts per team assignment. The new bar intersects C8/A6 on 30, 31 and 33 and C7/A8 on 124. Of 2,376 blocked samples, 1,046 cross the visible shaft or frame. There are still 1,330 gaps. All 94,668 previously free segments stay clear. These counts include repeat positions with swapped assignments.
- [Visibility](lamp/README.md) covers 11,178 broad masks and 528 focused readings per build. The bar reduces 84 broad silhouettes. None disappear completely. The closest new contact has about 0.107 mm to spare. Keep the original coordinates and verify again after any frame edit.
- [Regression tests](checks/README.md) cover 24 worlds, 22 guided walks and 98 saved states. The default ambience and footsteps remain silent. The game keeps the player’s saved choices. No changes to room code, collision or bot routes.
- [Timing](timing.json) covers 360 paired blocks at five positions, in both load and measurement orders. At 800 × 450, the 2,160 finish readings per build give median 16.5 → 16.2 ms and p95 33.4 → 33.0 ms. Submission median stays 1.5 ms. The paired median shift ranges from −0.45 ms on the street to +0.25 ms on return. Treat this as a desktop regression check. No physical phone was tested.
- [North return study](lamp/trial/README.md) compares three isolated heights. Try the 4 mm bar next in a separate build. Its 82 additional contacts are excluded from the release totals. Follow the thin line through motion in the narrow Canvas view before deciding.

## Publication and reproduction

[Gillmark](../gillmark/README.md) at 31adbfab9bf2 is the baseline. Only the Cerulean Lift revision changed to 4f36591b3c25. The [atlas](atlas.json) preserves the previous poses. The front image 16-front-now.webp was the only one of 144 to change. The [source-only test](portable.json) rebuilt from 1,318 files. Both [local listeners](release.json) matched the 24 revisions and 1,144 HTTP files each. [Bakery walk](live.json) passed on 5081 with desktop touch emulation and 5080 by keyboard through Market street, Bread counter and Delivery lane, including resume and replay. Use the launcher in the handoff to recreate the game on another machine.

Run from the repository root with Python 3, Pillow, Playwright, Chrome, Node and .NET 10 SDK. For live comparisons set $old and $new to distinct running baseline and candidate origins. Use a fresh $scratch directory outside the evidence folders.

    python -B game/qa/bluewire_routes.py verify game/verification/arda-worlds/bluewire/routes
    python -B game/qa/bluewire_viewer.py --output "$scratch/gallery"
    python -B game/qa/bluewire_replay.py --output "$scratch/gallery"
    python -B game/qa/bluewire_views.py $old $new "$scratch/views"
    python -B game/qa/bluewire_cost.py $old $new "$scratch/timing.json"

[Shot records](routes/comparison.json) · [Camera and image hashes](views/comparison.json) · [Browser readings](lamp/comparison.json) · [All-world results](checks/regression.json)

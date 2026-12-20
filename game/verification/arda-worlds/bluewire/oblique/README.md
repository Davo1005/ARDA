# Rosevault · two corners in the potters’ lane

[Open the frame viewer](index.html) · [Measurements](comparison.json) · [Shot records and masks](observations.json.gz) · [Frame counts and hashes](frames.json) · [Bluewire](../README.md)

**The 24 accepted shots at fully hidden targets are still reproducible.** The level camera and the game shot both pass the corner outside the posed body. The shot enters the outer part of the 450 mm target radius. Aiming directly at the centre instead meets the solid wall. Removing thin decorative features would leave the same problem. The experiment changes no game rules, characters or map geometry.

## Stationary checks

The room assembly reproduced the 14,388 Rosevault outcomes in the [previous sweep](../../nutfall/edges/traces.json.gz). Of 120 accepted off-centre shots at the starting positions, 96 show at least part of the rival. The other 24 have zero rival pixels in both WebGL and Canvas with the held item present and with the body alone. They span two corners, three offsets and four stance pairs. The colour in each key identifies the target.

| Target and corner | Closest posed vertex inside cover, standing / crouched | Radius beyond corner |
| --- | ---: | ---: |
| north/12/cyan · potters-lane-end-east | 94.59 / 85.10 mm | 20.26 mm |
| fired/7/amber · potters-lane-workshop-north | 16.28 / 10.91 mm | 89.66 mm |

For each of the 24 samples the shot and level camera rays miss both the posed rival and opaque scene triangles within the tested distance. The centre ray is a separate control. These are local measurements at the two tested corners.

## Moving past the edge

The test fixture accepts an optional list of steps. The original list remains the default. The fine sweep uses −8 through +24 at 60 Hz, two corners and all four stance pairs for 28,776 more room attempts. It re-aims each step at the same sampled offset index (105 north, 101 workshop) and separately at the centre. The first letter denotes the observer stance and the second the target stance. S means standing and C means crouching.

| Corner | First body pixels in both renderers | First centre hit with standing observer | First centre hit with crouched observer |
| --- | --- | --- | --- |
| North gate | Step 3 for both target stances | 7 · 204.167 mm | 7 · 200 mm |
| Workshop | Step 3 standing, 2 crouched | 10 · 416.667 mm | 11 · 400 mm |

The viewer shows the standing pair only. It contains 52 game frames at 480 × 270 across the two corners, both renderers and steps 0–12. Compare each equipped view with an empty scene at the same position. The first RGB differences at step 3 (50 ms, 37.5 mm) cover 14 and 13 pixels at the gate and 9 and 8 at the workshop in WebGL and Canvas respectively. Even a single changed pixel counts. Player recognition and the moving remote pose at 20 Hz require separate tests.

## Reproduce

Use the published package directory as $package and its running HTTP origin as $new. Use a clean temporary $scratch directory. See the [environment notes](../README.md).

    python -B game/qa/bluewire_oblique.py $package $new "$scratch/angles" "$scratch/oblique"
    python -B game/qa/bluewire_steps.py $new "$scratch/oblique"
    python -B game/qa/bluewire_replay.py --output "$scratch/gallery"

The first two commands generate fresh data. The last tests the checked-in viewer at widths 1220 and 320 pixels.

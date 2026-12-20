# Sailcloth · Spindle Quay

[Open the illustrated comparison](index.html) · [Print the three market signs](Spindle-Quay.svg) · [Start from another computer](../../../../context/START-HERE.md)

The scanner accepts the twin sails as spare canvas. Follow the gold stitches up the market ramp from the red eye to the boat and water drop. Turn left at the brass chevrons. The sailmakers have left the same mark on the repair patch, the machine and the cutting pattern. Compare it with [the original water sacks](../../../work/full-game/PrismYard.Server/wwwroot/assets/sector-atlas/14-crew-now.webp).

Open Explore world → Harbour walk. The three stops remain Market ramp, Stitched sail and Quay landing. The offline page contains 56 photos, pairing 14 cameras in WebGL and Canvas. Twelve use standing eye height. Patch and roll are magnified inspection views with adjusted heights. Selecting any of the three prints opens its position on the market wall. The downloadable SVG projects the actual wall faces, with the three prints aligned for paper.

## Acceptance

- [Geometry](views/comparison.json) retains all 30 original meshes. One additional decorative mesh provides 173 faces and 555 triangles. Its [raw vertices](views/print.json) supply the diagrams. The stitches follow the 18 existing triangles of the cloth at 4.0 mm, with the folded hems at 5.6 mm. None overlaps a perimeter stitch.
- [Visibility](sight/README.md) matched 2,208 moving and 48 stationary target masks. In the smoothed mode 67 comparisons have different RGB counts against the changed background, at worst two fewer pixels. No target vanished.
- [Travel](routes/README.md) covered 7,120 frames, 512 local bot legs, 224 entry and return checks, both long patrols and 72 actual shots. All 112 open controls remained clear. Rail 71 on the quay and 79 on the market ramp still stop shots through apparent openings. The 1,022 gaps among 1,248 blocked samples come from a deliberate search near openings. They do not estimate map-wide incidence.
- [Full regression](checks/README.md) covers all 24 worlds, 22 walks, 98 progress states, 2,368 bot visits and 3,072 opening races. The western repair loft has no bot contacts. The eastern sailmakers’ house retains 29 contacts. All 16 bots reached both locations in one plan. Fresh players start with ambience and footsteps off. Saved selections remain independent.
- [Frame times](timing.json) measure 1,728 draws per build at 800 × 450 over six cameras, three tiers, two zooms and both load orders. Median completion changed from 4.7 to 4.9 ms and p95 from 7.8 to 8.1 ms. The paired median changed by +0.15 ms. The largest change, +1.05 ms facing the boat, had the same sign in both orders. Inspect the layered borders for excess drawing. Desktop Chrome simulated touch. A physical phone was unavailable.

## Separate Coalclay return test

[Measurements](kiln.json) use five isolated browser pages. The plain and repeat pages use the earlier badge with the ceramic frieze absent. The remaining pages enable the wall, current badge or both. All pages retain the glaze palette. The order of creation and draw order both reverse. Rotate the five positions equally for every zoom and tier. Each case contributes 360 completion samples.

| Compared with plain | Paired median change | First order | Reverse order |
| --- | ---: | ---: | ---: |
| Identical control | +0.175 ms | +0.125 | +0.200 |
| Ceramic wall | +0.300 ms | +0.325 | +0.275 |
| Current badge | +0.050 ms | +0.100 | −0.125 |
| Both | +0.225 ms | +0.275 | +0.050 |

The wall had the most consistent positive shift. The control also moved, so the exact cost remains uncertain. All nine panels match [Quillfire](../quillfire/README.md). Replaying the shipped build matched its 100 shaft readings and all 20 reference picture hashes. The three shafts at Return 1× retained 20, 23 and 27 Canvas pixels and 26, 26 and 25 WebGL pixels. Cold and lit views remain distinct. The public game uses the full artwork throughout.

## Handoff

[Release](release.json) · [Fresh source launch](portable.json) · [Keyboard and touch replay](live.json) · [Atlas](atlas.json). Only Spindle Quay changed from 68c4a8b2e33c to e3fa6aabbc20. Both player ports matched all 24 map versions, 1,144 HTTP files each and the new loft module. All 144 atlas photographs stayed unchanged.

Use Python 3, Pillow, Chrome, Playwright, Node and the .NET 10 SDK. From the repository root set $old to Northreed at 1b1f2c69a798, $new to Sailcloth and $scratch to an empty folder. The kiln test needs the Git history preceding Quillfire to reconstruct private controls.

    python -B game/qa/sailcloth_views.py $old $new "$scratch/views"
    python -B game/qa/sailcloth_print.py "$scratch"
    python -B game/qa/sailcloth_viewer.py --output "$scratch/gallery"
    python -B game/qa/sailcloth_routes.py verify game/verification/arda-worlds/sailcloth/routes
    python -B game/qa/sailcloth_sight.py verify
    python -B game/qa/sailcloth_cost.py $old $new "$scratch/timing.json"
    python -B game/qa/sailcloth_kiln.py $new "$scratch/coal" "$scratch/kiln.json"

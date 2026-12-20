# Wayfern · Saffron Tideworks

The clinic’s cream bands wrap around two lockers and meet the existing seal. On **north locker 19**, the stripes rise towards the seal above a green edge. On **south locker 20**, they fall towards it above a blue edge. Each band is 64 mm high. The game splits two aluminium faces per locker, preserving their planes, area, winding and bounds.

## What changed

[Normal lane views](surface.json) with no actors, measured at 1×. Each count is the number of pixels that changed by at least six levels in one colour channel. The same cameras run at 2×. These are desktop Chrome measurements. Recognition on a phone remains untested.

| Corner | 360 × 204 | 360 × 204 smooth | 640 × 360 | 960 × 540 |
| --- | ---: | ---: | ---: | ---: |
| North | 1,482 | 1,621 | 4,449 | 9,922 |
| South | 1,374 | 1,506 | 4,111 | 9,170 |

**The existing geometric gaps remain.** The [finite segment check](contacts.json) retained all 6,416 open samples and the same 374 unmarked stops in Saffron and 36 in Cinder. The 1 mm interpolated probes check static triangles. Actual game rooms repeated 598 moving shots and 749 stationary controls, including all 34 C8 hits.

## What players can see

[All 1,306 views](colour.json) retained body and equipment coverage at 360 with smoothing off and on. Colour changed in 263. The [640 C8 comparison](c8-640.json) retained all 34 bodies with identical coverage, including the four cases obscured in the [earlier recessed strip test](../../fernspring/edges/README.md).

The [movement survey](motion.json) screened 34,248 archived views against the complete metal posts with a two-pixel margin around each unobstructed player. Chrome rendered 6,869 unique inputs for the 10,037 possible overlaps. Every silhouette matched. No target disappeared. Colour differences were measurable on 1,909 views, including 211 with different pixel locations contributing colour.

The survey ran on the development host during publication. All 399 client files it loaded matched the published release byte for byte. [The final paired replay](witness.json) directly compared 233 poses affected by earlier trim experiments on both served builds.

## Desktop costs

Desktop Chrome, 800 × 450 High. Across 288 [inspection samples](inspection.json) per build, the median moved from 5.1 to 5.3 ms and p95 from 8.9 to 8.8 ms. The [16-seat match replay](replay.json) kept the same player IDs and masks. Over three rounds the median was 0.8 ms in both builds. The 131 paired timestamps had p95 of 3.60 and 2.35 ms. The median paired change was zero. The sampled match images did not show the new marks, so use the corner views for legibility.

## Reproduce

Use .NET 10, Node, Python with Playwright, NumPy and Pillow, and Chrome. Serve Fernspring on 5081 and Wayfern on 6898. From the repository root run

```powershell
$src = '.local-check/fernspring-release'
$candidate = '.local-check/wayfern-release'
$qa = 'game/qa'
$ref = 'game/verification/arda-worlds'
$base = '.local-check/wayfern-saffron'
$out = "$base/report"
New-Item -ItemType Directory -Force "$out" | Out-Null
python -B "$qa/fernspring_edges.py" $src "$base/before" "$base/before" --job native
python -B "$qa/fernspring_edges.py" $candidate "$base/after" "$base/after" --job native
node "$qa/wayfern_saffron.mjs" $src $candidate $base "$out/contacts.json"
foreach ($job in 'colour','c8','surface','motion','witness') {
    python -B "$qa/wayfern_saffron.py" $job http://127.0.0.1:6898 $base $out
    if ($LASTEXITCODE) { throw $job }
}
python -B -X utf8 "$qa/sidelight_timings.py" http://127.0.0.1:5081 http://127.0.0.1:6898 "$out/inspection.json" --tideprint
python -B -X utf8 "$qa/frontline_replay_check.py" $src --candidate $candidate --compare-artwork --tier high --scratch "$base/match" --world saffron-tideworks --output "$out/replay.json" --rounds 3 --block-frames 12 --check-load --tape "$ref/skiff/saffron-tideworks.json.gz" --capture-proof "$ref/brinefall/performance.json" --focus-frame 62 --focus-frame 64 --focus-frame 66 --focus-frame 76 --focus-frame 77 --focus-frame 78
```

The direct `motion` command runs against the release alone. The archived early run used `preflight` against source and `identity` against the release to verify the client files.

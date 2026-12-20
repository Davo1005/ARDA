# Nutfall • Sightlines through the clockmaker and pottery gates

**96 of 120 previously concealed hits now show part of the rival’s body on both renderers.** All 14,388 Rosevault shots in the 16-seat room, including the sidestep tests, give the same recipients as before. The replays use the published server, existing cover, slot 19 and the original 450 mm target radius.

| Observation | Shutterfin | West trial | Nutfall |
|---|---:|---:|---:|
| Static hits with body visible in both renderers | 0 | 36 | 96 |
| Static hits showing an isolated weapon | 0 | 0 | 0 |
| Static shots meeting visible trim before the target radius | 80 | 48 | 0 |
| Shifted poses with visible body, out of 60 | 29 | 30 | 31 |
| Shifted poses showing the held weapon in both renderers, out of 60 | 18 | 20 | 21 |
| Shifted hits still concealed, out of 32 | 3 | 2 | 1 |

Shutterfin and the west-only trial each retain a single Canvas depth sample at the pottery gate in a case with no WebGL coverage. Nutfall restores 36 west views, 12 south, 24 northern pottery and 24 shelf gate views on both renderers. Body and equipment counts never decreased in either renderer. A separate trial of all four openings without the new clockwork plans gave the same coverage counts as Nutfall in every measured pass.

## Read the photographs

The west-only pilot repeats [Shutterfin’s trim test](../../shutterfin/edges/README.md). Compare [before](photos/before/relay-in-webgl.webp), [west](photos/pilot/relay-in-webgl.webp) and [all openings](photos/after/relay-in-webgl.webp). The changes also reveal the opponent just inside the [south door](photos/after/clock-canvas.webp) and at the [pottery shelf](photos/after/fired-south-webgl.webp). Some edges are faint. In the [west approach](photos/after/north-west-webgl.webp), the rival changes 46 pixels and none by 32 or more in any channel. Coverage alone cannot establish recognition.

The [receipt](receipt.json) identifies each 640 × 360 lossless frame. `bbox` is the smallest rectangle enclosing all RGB differences caused by adding the rival, in top-left pixel coordinates [left, top, width, height]. Null means no change. `high` counts pixels with a channel change of at least 32. These are ordinary first-person captures. The separate 480 × 270 masks count WebGL pixels and Canvas depth samples for the equipped model, body and weapon independently.

## Remaining hits

We projected the corners of the original blocking wall in plan, then measured perpendicular distances from its limiting rays to the nearest point on the equipped model and to the edge of the target disk. The entire model is behind the block in depth. The nearest vertex belongs to the torso in all nine stance and movement controls.

| Direction | Hits still hidden | Standing / crouched rival behind corner | Target radius exposed |
|---|---:|---:|---:|
| [North 12](photos/after/north-control-webgl.webp) | 12 | 94.59 / 85.10 mm | 20.26 mm |
| [Fired 7, amber target](photos/after/fired-control-canvas.webp) | 12 | 16.28 / 10.91 mm | 89.66 mm |
| Relay 0, amber target, −5 ticks | 1 | 0.52 mm standing | 109.03 mm |

The last case is a moving control. Trimming more doorway decoration cannot expose the target through the underlying wall. Keep these cases for a separate review of corner feedback across different models and gait phases.

## Reproduce

Use Chrome, Python with Playwright and Pillow, and .NET 10. Serve the matching published builds at the two URLs. From the repository root run

```powershell
python -B game/qa/nutfall_edges.py before .local-check/shutterfin-release http://127.0.0.1:5081
python -B game/qa/nutfall_edges.py pilot .local-check/shutterfin-release http://127.0.0.1:5081
python -B game/qa/nutfall_edges.py after .local-check/nutfall-live http://127.0.0.1:7173
python -B game/qa/nutfall_edges.py seal
```

Results default to `.local-check/nutfall-art/verified`. The [traces](traces.json.gz) use the [Brassline keys and room method](../../brassline/edges/README.md). The room compares 23,544 shots per build including 9,156 unchanged counter controls. Each pair repeats 109 headings. The 120 offset views sample three accepted headings from each of ten directions and four stance pairs. For the 60 moving controls the shooter steps left or right for 5, 10 or 16 ticks at 60 Hz, then retargets the original rival. Each visual check uses the posed Wayfinder model at 4,500 ms, with stationary stance and slot 19. The west-only masks come from Shutterfin’s archive. All 72 full views are freshly rendered.

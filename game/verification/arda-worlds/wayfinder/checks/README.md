# Wayfinder · landscape release checks

[Results](regression.json) compare Bridgeview and Wayfinder after rotating a touch screen to 568 × 320. At 1×, 3 of 72 stops showed any pixels from the intended object before the change. All 72 show it now. The movement hint fits on screen at all 72 stops, up from zero. None require scrolling.

| Subject | Bridgeview | Wayfinder | Visible pixels after |
| --- | --- | --- | ---: |
| Breakwater near | [Before](before-breakwater-near.jpg) | [After](after-breakwater-near.jpg) | 12,413 |
| Breakwater shelter | [Before](before-breakwater-cover.jpg) | [After](after-breakwater-cover.jpg) | 21,313 |
| Breakwater far | [Before](before-breakwater-far.jpg) | [After](after-breakwater-far.jpg) | 17,214 |
| Cinder Library near | [Before](before-cinder-library-near.jpg) | [After](after-cinder-library-near.jpg) | 12,886 |
| Cinder Library shelter | [Before](before-cinder-library-cover.jpg) | [After](after-cinder-library-cover.jpg) | 25,219 |
| Cinder Library far | [Before](before-cinder-library-far.jpg) | [After](after-cinder-library-far.jpg) | 12,781 |

## What counts as visible

We tapped the primary stop, Cover view and the opposite district’s stop in portrait, then rotated into landscape with the journal closed. For each pose we rendered a second frame with just the chosen scene object removed. The restored frame had to match the original. We counted changed canvas pixels inside the visible panel, excluding Expand. In Breakwater the canvas went from 502 × 62 below the fold to 303 × 243 alongside the controls.

We sampled all 24 worlds at 1× in WebGL. The smallest contribution was 376 pixels at Opal Viaduct’s far stop. Breakwater, Cinder Library, Salt Archive, Rosevault and Cloudbell Conservatory also passed at 2× in WebGL and at both zooms in Canvas. All 117 poses per build kept their block, clue and camera. The measurement covers the named object as a whole. A small detail on its face may still need zoom. Chrome emulated touch and rotation.

## Play and rendering

- Both releases matched all 384 team starts, 150 cover positions, 3,072 opening results, 2,368 fixed bot visits and 384 pursuits with six existing contacts. Both passed 31 live rooms. We matched navigation samples by sector because jobs complete in parallel.
- Both directions of every bridge passed walking, running and crouching. All 20,530 steps across 144 traversals matched the collision and display floors. All 2,211,840 sight samples matched, including 596,772 clear.
- Breakwater matched 120 routes, 128 opening races, 72 actor masks, 120,336 room shots, 7,808 moving shots and 122 focused shots. All 64 controlled clock windows matched. Across 48 room checks, all 37 player fields matched for 53,260 records. Independent real-time room samples may vary.
- We checked 480 static frames, 48 lighting views, 139,152 floor samples and 196,788 frames across 286 directed paths. The 22 guided walks preserved 76 stops, 9,002 frames and 98 saved states.
- Ten atlas trips per build checked postcards, dismissal, delayed responses, a failed request and a changed revision. Ambience and footsteps started silent. All four saved settings, mute, hidden-tab cutoff and silent exit passed.

Only `yard.css`, `field-journal.js` and their compressed copies changed in the web package. Server build labels advanced from eed8fe6a1 to ab4b72049. All 3,994 method bodies and managed resources matched. We repeated the browser tests against the final package and reused the native runs after matching the complete server binary.

Four alternating pairs of fresh native processes replayed all fixed visits. Median wall time went from 1,949.42 to 1,933.03 ms and CPU time from 2,031.25 to 1,984.38 ms. Breakwater took 115.55 and 114.84 ms respectively. These are local simulation timings. They exclude network and client rendering costs.

## Repeat

Serve both packages independently. Run the [driver](../../../../qa/wayfinder_checks.py) with .NET 10 SDK, Node 22+, Python, Playwright, Pillow and Chrome.

```powershell
python -B game/qa/wayfinder_checks.py .local-check/bridgeview-live .local-check/wayfinder-r2 .local-check/wayfinder-repeat --old http://127.0.0.1:5081 --new http://127.0.0.1:7308
```

The `verified` subdirectory of the scratch folder receives the report and twelve photographs.

# Eyelet · Spindle Quay print comparison

The [centre boat in WebGL](boat-webgl.webp) and [the same camera in Canvas](boat-canvas.webp) retain the wave, gold outline, dark corners and rain of the Runout reference. All 14 cameras match pixel for pixel within each renderer. Each compared pair therefore shares one lossless file. Lighting, texture sampling and edge treatment can differ between renderers.

[Comparison](comparison.json) · [Runout print mesh](before.json.gz) · [Eyelet print mesh](after.json.gz) · [Before lighting](before-lighting.json.gz) · [After lighting](after-lighting.json.gz)

## Fourteen Sailcloth cameras

The 960 × 540 photographs use the [Sailcloth cameras](../../sailcloth/views/comparison.json) at 4,500 ms with their original bearings, elevation and magnification. The patch and fabric roll are raised or lowered inspection cameras using Explore 2×. The other twelve use the regular viewpoint. The game is in its published rainy lighting throughout.

| Subject | WebGL | Canvas |
|---|---|---|
| Floor | [View](floor-webgl.webp) | [View](floor-canvas.webp) |
| Loft | [View](loft-webgl.webp) | [View](loft-canvas.webp) |
| Quay approach | [View](quay-webgl.webp) | [View](quay-canvas.webp) |
| Doorway | [View](door-webgl.webp) | [View](door-canvas.webp) |
| Bench | [View](bench-webgl.webp) | [View](bench-canvas.webp) |
| Market approach | [View](market-webgl.webp) | [View](market-canvas.webp) |
| Ramp | [View](ramp-webgl.webp) | [View](ramp-canvas.webp) |
| Landing | [View](landing-webgl.webp) | [View](landing-canvas.webp) |
| Turn | [View](turn-webgl.webp) | [View](turn-canvas.webp) |
| Patch | [View](patch-webgl.webp) | [View](patch-canvas.webp) |
| Fabric roll | [View](roll-webgl.webp) | [View](roll-canvas.webp) |
| Eye | [View](eye-webgl.webp) | [View](eye-canvas.webp) |
| Boat | [View](boat-webgl.webp) | [View](boat-canvas.webp) |
| Drop | [View](drop-webgl.webp) | [View](drop-canvas.webp) |

## What changed under the artwork

Each of three signs has an ink, yarn and deep teal backing layer. Four pentagons now form the outline of each layer around an opening of 0.52542 m². The geometry check cancels paired interior seams and verifies each surviving outer edge against the original octagon. All nine original outlines keep their position and winding. The 164 other print faces retain their materials and ordered vertices, including the waves and eyelets. The other 32 meshes keep identical vertex and face hashes.

| Layer on one sign | Filled area before | Filled area after |
|---|---:|---:|
| Ink | 0.896858 m² | 0.371438 m² |
| Yarn | 0.827998 m² | 0.302578 m² |
| Deep teal | 0.782844 m² | 0.257424 m² |

The complete print mesh goes from 555 to 609 triangles. Surface area measures the polygons in world space. A renderer can spend time on triangle setup as well as shading covered pixels. These figures alone do not establish a frame-time gain.

All ten material colours match. The [lighting checks](after-lighting.json.gz) include the sky image, surface texture, district profile, environment and scene source, sky grading code and renderer inputs. The district keeps its original paint, sky, haze and glow colours. The camera comparisons test the resulting colour output.

## Actor visibility

The [Runout readings](before-actors.json.gz) and [Eyelet readings](after-actors.json.gz) agree on all 480 mask and colour records. The same 160 stationary lines run at 360 × 204 in WebGL with smoothing off, WebGL with smoothing on and Canvas. The [Starboard records](../../starboard/sight/after/data.json.gz) supply an independent mask reference. All 112 open lines show a rival, including the 24 successful room shots. Of 48 blocked room shots, 16 still show part of the target. The room determines whether a shot can land.

The five moving examples use the original client motion samples in both renderers. All ten paired photographs match. The broader moving mask sweep is separate from these photographs.

| Example | WebGL | Canvas |
|---|---|---|
| Quay toward the loft | [View](quay-SS-c1-64-webgl.webp) | [View](quay-SS-c1-64-canvas.webp) |
| Market toward the room | [View](market-SS-c1-48-webgl.webp) | [View](market-SS-c1-48-canvas.webp) |
| Crouching pair | [View](quay-CC-a1-52-webgl.webp) | [View](quay-CC-a1-52-canvas.webp) |
| Gallery | [View](gallery-SS-c1-32-webgl.webp) | [View](gallery-SS-c1-32-canvas.webp) |
| Uphill | [View](uphill-SS-a1-64-webgl.webp) | [View](uphill-SS-a1-64-canvas.webp) |

## Repeat

Use Python, Pillow, Playwright and Chrome from the project root. Serve Runout on port 5081 and Eyelet on 7241 or specify another address with `--url`. Each pass saves both copies in `.local-check/eyelet-views` until the comparison verifies their pixels and writes the shared files. The last command can run offline. It checks both recorded hash sets against the shared images, the mesh and palette data, the lighting inputs and the mask controls.

```powershell
if (Test-Path ../browser-tools) { $env:PYTHONPATH = (Resolve-Path ../browser-tools).Path }
$script = 'game/qa/eyelet_views.py'
python -B $script before
python -B $script after
python -B $script compare
python -B $script verify
```

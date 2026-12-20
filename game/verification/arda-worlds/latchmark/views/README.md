# Rime Ferry · Reading the seal

[Compare all angles](../index.html) · [Measurements](comparison.json) · [Player visibility](../routes/README.md)

The crews can see the canal markings from above. Amber 8 looks along the bank at a much lower angle. Two small clamps on the south rail repeat the lock painted on the stone. The gold pairs still run between them. The sign describes the canal boundary and stays put when a shot clears the corner.

## Approaching the east ramp

Use the AB assignment and step 320. The following three comparisons show Amber 8 facing Cyan 7. The three counts give the number of shackle pixels detected at each resolution. The original only showed the rail bands here.

| Placement | WebGL 800 | WebGL 360 | Canvas 640 | Opposing view |
|---|---:|---:|---:|---|
| Chalkline | [0](before/webgl-ab-a8-aim-320.webp) | [0](before/narrow-ab-a8-aim-320.webp) | [0](before/canvas-ab-a8-aim-320.webp) | [Unchanged rail](before/webgl-ab-c7-aim-320.webp) |
| High, 3.74 m | [312](pilot/webgl-ab-a8-aim-320.webp) | [65](pilot/narrow-ab-a8-aim-320.webp) | [228](pilot/canvas-ab-a8-aim-320.webp) | [Clips the boot](pilot/webgl-ab-c7-aim-320.webp) |
| Low, 3.55 m | [72](under/webgl-ab-a8-aim-320.webp) | [12](under/narrow-ab-a8-aim-320.webp) | [48](under/canvas-ab-a8-aim-320.webp) | [Below the rail](under/webgl-ab-c7-aim-320.webp) |
| Low, 3.36 m | [47](underb/webgl-ab-a8-aim-320.webp) | [8](underb/narrow-ab-a8-aim-320.webp) | [30](underb/canvas-ab-a8-aim-320.webp) | [Lower clamp](underb/webgl-ab-c7-aim-320.webp) |
| High, 1.56 m | [84](bridgeb/webgl-ab-a8-aim-320.webp) | [12](bridgeb/narrow-ab-a8-aim-320.webp) | [61](bridgeb/canvas-ab-a8-aim-320.webp) | [Farther away](bridgeb/webgl-ab-c7-aim-320.webp) |
| High, 2.52 m | [115](after/webgl-ab-a8-aim-320.webp) | [15](after/narrow-ab-a8-aim-320.webp) | [77](after/canvas-ab-a8-aim-320.webp) | [Released](after/webgl-ab-c7-aim-320.webp) |

Distance is measured from the centre of the rail in either direction. The outer trial costs 522 of 3,358 target pixels on one native sample. The two lower placements hide part of the seal behind the rail. The 2.52 m placement preserves player masks and gives the largest exposed shackle of the three placements with no mask changes on this approach.

## Measurement

The 30 [Icewire poses](../../icewire/art/icewire.json) include ten bank and corner views and twenty player cameras. Chrome renders each with WebGL at 800 × 450 and 360 × 204 without small-screen smoothing, and Canvas at 640 × 360. The images omit the local weapon and interface. All stored game frames use lossless WebP. The viewer can enlarge them without interpolation.

For the paint count, recolour the channel materials black and then tag the pale metal blue. A shackle pixel changes by over 48 levels in blue alone. This counts all visible shackles in the image. It measures geometric exposure. The separate strong-pixel counter compares natural before and after images using an absolute difference of at least 32 in one RGB channel. Neither measure establishes that players recognise the symbol on a real phone.

The [driver](../../../../qa/latchmark_views.py) uses the exact pilot modules in [the archive](../routes/trials.json.gz). For a new recording, serve Chalkline and Latchmark on separate ports, then run the following with Chrome, Playwright and Pillow installed.

```powershell
python -B -X utf8 game/qa/latchmark_views.py capture --before http://127.0.0.1:5081 --after http://127.0.0.1:7249 --out .local-check/latchmark-camera-repeat
python -B -X utf8 game/qa/latchmark_views.py verify
```

# Breakwater · water tug preflight

**Raise flag confirms delivery in the controls. The tug looks the same.** The fish and working hourglass are visible before and after pumping. The clue, water badge and button change correctly. In all four comparisons, every pixel inside the game canvas matched the previous visit. This agrees with [Sounding’s original static artwork](../../sounding/README.md). A player looking at the wheelhouse gets no sign that the crew received the water.

## Recorded controls

Open *Explore world → Follow the sand → Signal tug → Fish*. The first *Transfer hose* visit asks which timer to use. Choose *Tug glass → Raise flag* to revisit the same point after delivery. *Lower flag → Return to start* restored the original camera on both devices.

| Viewport | Fish ready | Water delivered | Changed canvas pixels |
|---|---|---|---:|
| Touch 360 × 740, 2× | [Before](360-hoist-2x.webp) | [After](360-water-2x.webp) | 0 |
| Touch 360 × 740, 1× | [Before](360-hoist-1x.webp) | [After](360-water-1x.webp) | 0 |
| Keyboard 1920 × 1200, 2× | [Before](1920-hoist-2x.webp) | [After](1920-water-2x.webp) | 0 |
| Keyboard 1920 × 1200, 1× | [Before](1920-hoist-1x.webp) | [After](1920-water-1x.webp) | 0 |

The [camera and pixel records](photos.json) use standing position (−9.1, 0, −5) and yaw −2.95 radians. The canvas measured 328 × 313 on touch and 1328 × 898 on desktop. The desktop size keeps the same canvas height when the second button disappears. At 1120 × 790 the canvas grows from 552 to 628 pixels, changing the framing. The 2× runs used normal motion. The 1× runs used reduced motion to suppress moving rain. Pixel counts compare the canvas before WebP compression. The full viewport photos include the changing controls.

## Suggested trial

Show a small filled water droplet in the unused pane immediately left of the fish only while the delivery clue is active. Keep the original fish, hourglass and flag choice intact. On the smaller display the window spans roughly 48 × 45 pixels at 2× and 25 × 23 at 1×. A single bright shape should be easier to read than lettering.

The target is `flGlass` face 459 in `frontline-folio`, centred at (−9.962, 2.2185, −16.9765) metres. The glass leans toward the quay by 0.149 m over 0.997 m of height. Keep the mark inside the cream frame and check depth from the reverse side. Verify it disappears on lowering the flag, replay and exit, including reduced motion and postcards. This study leaves the game unchanged.

## Repeat

Run the [capture script](../../../../qa/goldtrace_tug.py) from the repository root with Playwright and Chrome available. It serves the publication on port 7257 with a private database and writes fresh WebPs and the comparison under `photos/` in the scratch folder.

```powershell
python -B game/qa/goldtrace_tug.py .local-check/goldtrace-live .local-check/tug-repeat
```

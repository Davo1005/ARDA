# Eyelet · gameplay and moving targets

The [paired report](regression.json) compares [Runout](../../runout/checks/README.md) and Eyelet. The only changed web files are the workshop module and its Brotli and gzip copies. The Spindle Quay revision changed from `11178f71309a` to `f4ffd444e6bc`. All 24 layouts and 144 atlas images matched. The verifier also checked the module and the three current Quay photos as served by each build.

## Through the workshop

All **2,310 paired target masks** matched. A visible player remained in every sample. The table gives the fewest visible body pixels over each of four [Sailcloth routes](../../sailcloth/sight/README.md) at 360 × 204. Each row covers 23 positions, two viewing directions and four standing or crouching combinations. The game’s own motion sampler supplies the moving opponent between updates.

| Route | WebGL | Smoothed WebGL | Canvas |
|---|---:|---:|---:|
| Market entrance | 879 | 1,058 | 836 |
| Quay entrance | 1,226 | 1,454 | 1,169 |
| Uphill approach | 576 | 700 | 545 |
| Gallery | 699 | 802 | 668 |

The [Starboard climb](../../starboard/sight/README.md) added 17 views at normal zoom and 17 at 2× per mode. At step 11 the magnified crouching player still occupied 1,201 pixels in WebGL, 1,300 in smoothed WebGL and 1,169 in Canvas.

The check compares body-mask hashes and the number of body pixels whose colour changes when the player is drawn. For WebGL it also compares the colour-support and colour-difference hashes. The uphill and gallery samples and both zoom levels of the climb reproduced the archived Starboard measurements. These checks cover the tested routes, stances and viewport.

## Spindle Quay

Both teams reached both workshop ramps and both cover positions. Standing and crouched circuits covered 136 routes, 24 room entries and 360 height samples. The 224 doorway returns stayed within 2 mm of spawn. Two patrols completed 70 legs. Both lofts remained reachable without wall contact across 160 visits at 20, 30, 40, 50 and 60 Hz.

The fixed routes retained all 128 visits and 16 pursuits without contact. First entries split evenly in 128 deck races. All 92,160 moving sight decisions matched, including 15,936 clear samples.

None of the 669,696 [shots at stationary starts](../../../../qa/starboard_checks.cs) dealt damage. The check uses 109 sampled angles and four stance combinations across uniform, mixed and isolated rooms. In live play, Classic and Gun Game each ran twice per build for 90 seconds per room. Every room recorded bots using devices and hitting one another. Counts vary with scheduling.

On keyboard and touch the Harbour walk reached Market ramp, Stitched sail and Quay landing. Returning from Coil Market restored the exact loft position. Guide resume, journal return, reload and restart passed. Each screen size repeated 61 visits in Pass the scan, 42 in Guide tug and 34 in Gull Hall. Both postcard views restored the saved camera.

## All 24 worlds

| Scope | Result per build |
|---|---|
| Access | 384 starting seats, 150 cover positions, 96 deck rays and 31 live rooms |
| Bot movement | 2,368 arrivals over 1,963,292 updates without wall contact |
| Pursuits | All 384 arrived with the same six existing contacts |
| First encounters | 3,072 matching race outcomes |
| Moving sight | 276,480 positions and 2,211,840 decisions, 596,852 clear |
| Guides | 22 walks, 76 stops, 9,002 camera frames and 98 saved states |
| Other routes | 286 paths, 196,788 matching frames and 24 story returns |
| Stations | 720 actor masks, 720 depth controls, 144 background frames and 48 colour frames per renderer |
| Rendering | 480 static views, 139,152 floor samples and 48 lighting headings |

Chrome started with ambience and footsteps off and restored saved preferences. Footsteps alone, turning in place, mute, hiding the tab and closing the waiting-room preview passed.

## Repeat

From the repository root run the [driver](../../../../qa/eyelet_checks.py) with Python 3.10+, Playwright, Pillow, Chrome, Node 22+ and the .NET 10 SDK. Supply the recorded Runout publication, the candidate and a fresh directory. The tests use ports 7260 through 7263, separate databases and local mail.

```powershell
python -B game/qa/eyelet_checks.py .local-check/runout-live .local-check/eyelet-live .local-check/eyelet-repeat
```

The driver writes `verified/regression.json` in the scratch folder. For split runs use `--stage before` then `--stage after`. The `native` suite builds the runner used by `local`. The `shots`, `silhouettes` and `browser` suites run separately. Use `--suite verify` after collecting both sets of results. Historical comparisons require the recorded Runout build and browser.

# Breakwater · when the centre clears

**C2 sees more of A3 just as the centre shot closes.** C2 walks forward while A3 stays at spawn. At 60 Hz a shot aimed at the centre reaches A3 on ticks 10 through 14. On tick 15 the visible area grows from 378 to 382 pixels at 800 × 450, but the shot meets the near barricade. Crouching throughout the approach delays the opening by one tick and keeps it open through tick 19.

Claylight and Wakebend agreed on all 242,090 occupied-room and control shots per build. All 636 WebGL measurements matched. Each of the 26 full views and 26 detail images matched its counterpart byte for byte.

## From each player’s eye

Each fraction gives the visible share of the target’s projected body in pixels at 800 × 450. Open a fraction to compare the normal image on the left of the crop and the visible target mask in white on the right. The 48 × 64 crop is displayed at 4×. The [picture list](cover.json) also includes both full views at the same tick in lossless WebP. Remove `-detail.png` and append `.webp` to open the full view.

| Camera → target | Tick 9 | Tick 12 | Tick 15 |
| --- | --- | --- | --- |
| C2 → A3 · upright | [287/551](after-c2-a3-walk-ss-9-detail.png) | [316/555](after-c2-a3-walk-ss-12-detail.png) | [382/576](after-c2-a3-walk-ss-15-detail.png) |
| A3 → C2 · upright | [304/530](after-a3-c2-walk-ss-9-detail.png) | [412/491](after-a3-c2-walk-ss-12-detail.png) | [287/485](after-a3-c2-walk-ss-15-detail.png) |
| C2 → A3 · crouch at these positions | [177/454](after-c2-a3-walk-cc-9-detail.png) | [185/460](after-c2-a3-walk-cc-12-detail.png) | [113/471](after-c2-a3-walk-cc-15-detail.png) |
| A3 → C2 · crouch at these positions | [252/447](after-a3-c2-walk-cc-9-detail.png) | [278/450](after-a3-c2-walk-cc-12-detail.png) | [183/423](after-a3-c2-walk-cc-15-detail.png) |
| C2 → A3 · crouch throughout | [151/454](after-c2-a3-low-cc-9-detail.png) | [181/457](after-c2-a3-low-cc-12-detail.png) | [185/460](after-c2-a3-low-cc-15-detail.png) |
| A3 → C2 · crouch throughout | [226/443](after-a3-c2-low-cc-9-detail.png) | [264/446](after-a3-c2-low-cc-12-detail.png) | [276/444](after-a3-c2-low-cc-15-detail.png) |

| Full view from C2 | Claylight | Wakebend | First contact of the aimed torso ray |
| --- | --- | --- | --- |
| Tick 9 | [Before](before-c2-a3-walk-ss-9.webp) | [After](after-c2-a3-walk-ss-9.webp) | Cover 6, near A3 |
| Tick 12 | [Before](before-c2-a3-walk-ss-12.webp) | [After](after-c2-a3-walk-ss-12.webp) | A3 takes damage |
| Tick 15 | [Before](before-c2-a3-walk-ss-15.webp) | [After](after-c2-a3-walk-ss-15.webp) | Cover 0, near C2 |
| Tick 19 | [Before](before-c2-a3-walk-ss-19.webp) | [After](after-c2-a3-walk-ss-19.webp) | Cover 0, A3 [completely hidden](after-c2-a3-walk-ss-19-detail.png) |
| Tick 19 · crouch throughout | [Before](before-c2-a3-low-cc-19.webp) | [After](after-c2-a3-low-cc-19.webp) | A3 takes damage, [179 visible pixels](after-c2-a3-low-cc-19-detail.png) |

The cover indices start at zero in [the published layout](../../../../work/full-game/PrismYard.Server/wwwroot/assets/frontlines.json). C2 passes from the sightline of the post at (2.36, 4.6) to the barricade at (−3.5, −5). The shift in timing follows the change in walking speed. At the same horizontal positions, switching stance alone left the sampled recipient unchanged.

At the other opening, [C7 sees 136 pixels of A8](after-c7-a8-walk-ss-12-detail.png) at tick 12. [A8 sees none of C7](after-a8-c7-walk-ss-12-detail.png). Both centre rays meet cover 4. Neither centre deals damage through tick 24. The first collision for upright C7 changes to the corner of the mending room from tick 21.

## What the tests measure

* The [Claylight angle replay](../../claylight/angles/README.md) checks 120,336 shots per build, including 1,104 centre misses and 2,040 hits. It adds 89,990 tightly spaced headings, 1,584 checks around the boundaries and 480 forward-step shots. See [the repeated results](angles.json).
* The [additional room test](../../../../qa/wakebend_cover.cs) checks 29,700 shots per build over ticks 0–24. It uses all nine ordered model combinations, all four stance combinations at the same positions and a separate approach with crouch held. Only the cyan player moves. The amber player and fourteen bystanders stay at their starts. The room records actual damage recipients after each accepted shot. Of the 7,632 hits, A3 received 2,664, A8 received 3,258 and C2 received 1,710. No bystander received damage.
* The [browser replay](../../../../qa/wakebend_cover.py) uses the native Wayfinder positions, eye heights from the published renderer and all fifteen other players. It samples the published gait from 20 Hz observations while keeping the native foot coordinates. It measures 212 cases each at 800 × 450 without smoothing and at 360 × 204 with smoothing off and on. The [WebGL probe](../../postbell/source/probe.js) keeps world and bystander depth for the visible mask. It clears depth for a full-body reference, removes boot shadows in both masks and checks ordinary rendered colour separately.

In each mode, 82 samples had a visible target and recorded damage. Another 98 had a visible target but no damage. All 32 fully hidden targets were safe at the tested headings. At 360 × 204 without smoothing, the body mask and colour contribution matched across the two adjacent headings in each of these pairs at spawn. C2’s [−42.9 mm](after-c2-a3-walk-ss-0-edge429-detail.png) hits A3 while [−42.8 mm](after-c2-a3-walk-ss-0-edge428-detail.png) misses. C7’s [+102.8 mm](after-c7-a8-walk-ss-0-edge1028-detail.png) misses A8 while [+102.9 mm](after-c7-a8-walk-ss-0-edge1029-detail.png) hits. The linked details show the larger 800 px view. These subpixel differences do not establish how accurately people can aim.

The masks use WebGL on Chrome. A pixel with any body alpha counts, including a partially covered pixel. Smoothing changes the count. The test pairs local poses and outcomes at the same tick. A remote player may see a different pose during interpolation. This test does not replay packet delay, a moving spectator camera or a live match.

The `moving.ticks` records in [cover.json](cover.json) group the 25 outcomes by signed chord offset in millimetres. A digit gives the damaged seat and a dot means no damage. In filenames, `walk` uses the upright path and `low` uses the crouched path. The next two letters give the observer’s and target’s stances at the shot, with `s` for standing and `c` for crouching.

## Reproduce

Use Python 3.10 or newer to verify the [paired archive](records.json.gz), [summary and image digests](cover.json) and previous angle results offline.

```powershell
python -B game/qa/wakebend_cover.py verify
```

To capture again, use the .NET 10 SDK, Chrome, Python Playwright and Pillow. Point the first two commands at the respective published folders and matching local servers. The angle replay loads each server DLL in a separate context. Measurements go to `.local-check/wakebend-cover`. The final command replaces this archive.

```powershell
python -B game/qa/wakebend_cover.py before --before .local-check/claylight-live --url http://127.0.0.1:5081
python -B game/qa/wakebend_cover.py after --after .local-check/wakebend-live --url http://127.0.0.1:7299
python -B game/qa/wakebend_cover.py angles
python -B game/qa/wakebend_cover.py seal
```

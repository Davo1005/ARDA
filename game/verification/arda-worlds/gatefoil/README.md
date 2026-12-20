# Gatefoil · Coil Market

[Open the Armenian gallery](index.html) offline. Start crouched to see the paper boat, then stand up and look across the original shutter. Drag the divider or choose either version. The second panel shows 12 opponent positions. Its magnifier follows the upper, middle or lower part of the same region in both pictures. The counts cover the whole 640 × 360 frame. The distance is measured from the observer to the former first piece of trim along the shot.

[Open Coil Market](http://127.0.0.1:5081/?world=tokyo) and choose **Skip trailer → Explore world → Market walk**. Follow the fish stall to the indigo curtains. The courier carp still carries a sealed envelope above the bowls. Below, the letter folds into a boat and slips under the blue scanner. Look for the same little boat under the arrow on the gate sign. Leave by the white lantern to reach the umbrella yard.

## East opening

Set the sign against the inside of the east wall with 0.09 mm between paint layers. The battens stand 1 mm proud of the wall. The counter cap projects 10 mm at the east end and retains 80 mm at the west end. The 31 cm opening beside the shutter, combat rules, map blocks, navigation, weapons, starts and guided route are unchanged.

[The paired combat report](checks/README.md) replays the [Nutfall trial](../nutfall/slot.json) on both published games. Previously 27 accepted shots encountered the sign first, 16 crossed a batten and three crossed the cap. Now all 508 reach the target radius before any opaque scenery. Nobody lost body coverage at the 108 tested offsets. The 400 direct body views stayed equal. [The 48 photographs](edges/README.md) show eight of ten selected affected views gaining visible pixels on both renderers. Two affected views and the two controls retain their counts.

[Route checks](routes/README.md) cover 832 assigned bot goals, both teams and stances, 86 courier visits and the blocked rear pocket. The 16 opening layouts exist in the test harness. One combination preserves all 48 travel times and intercepts ten recorded directions, yet still permits 981 other hits. The ten opening vulnerabilities and 38 earlier invisible doorway hits remain in the game.

[Live checks](live.json) repeat the guided route with keyboard on 5080 and emulated portrait touch on 5081. [The release record](release.json) identifies both modified modules. [The atlas](atlas.json) retains all 144 photos. The [scene comparison](views/comparison.json) matches 71 camera positions per renderer and release to Nutfall, including all 32 original standing viewpoints. The 110,955 prepared triangles outside the three affected meshes and the light transform match exactly.

## Movement and thin paint

[Camera sweeps](motion.json) approach and pass the sign, follow the boat and cross the side opening. Each renderer drew 104 positions across both stances. All 40 repeated in reverse matched byte for byte at the same rain time. In a separate browser page, increase the sign layer spacing fourfold and compare 52 positions. Flag changes of at least 40 RGB levels inside a 5 × 5 reference patch with less than 12 levels of variation per channel.

WebGL had no interior flags. Canvas had two at the closest crouched approach. [Independent projection](ribs.json) places both pixel centres just outside the dark umbrella rib in the live build and just inside with raised paint. The signed edge distances change from −0.027 and −0.005 px to +0.074 and +0.096 px. Both points remain inside red paper. That subpixel shift explains the two colours. These are deterministic samples from one computer. Physical phone depth precision and continuous play remain unmeasured.

## Draw cost

[Timing](timing.json) alternates six-frame blocks across five cameras, reversing page creation order for the second run. Each camera has 96 paired blocks. Times are milliseconds in local Chrome.

| Camera | Median | p95 | Paired median change |
|---|---:|---:|---:|
| Stall approach | 10.55 → 10.7 | 16.6 → 16.5 | -0.1 |
| Front panel | 14.6 → 14.7 | 17.2 → 17.1 | -0.1 |
| Exit sign | 12.2 → 11.6 | 15.4 → 15.4 | -0.125 |
| Post and lip | 13.9 → 13.85 | 16.2 → 16.3 | -0.025 |
| Lane control | 13.85 → 14.6 | 18.8 → 18.9 | 0.2 |
| All 2,880 draws per edition | 13.2 → 13.3 | 17.2 → 17.4 | -0.05 |

### Earlier shutter cost

[Isolated trials](screen.json) keep the complete light bake. Each cell is the full shutter time minus a trial variant in milliseconds, with forward and reversed page creation order separated by a slash. Each order uses 12 paired blocks per camera. The flat variant assigns one material to every face. It changes shading as well as material grouping. Frame removal omits 252 triangles, dining paint 758 and kitchen paint 644. The whole shutter is 1,654 triangles. Only the profile pages apply these changes.

| Camera | Single material | Without frame | Without dining print | Without kitchen print | Without shutter |
|---|---:|---:|---:|---:|---:|
| Counter | +1.35 / +0.175 | +0.8 / +1.075 | +0.25 / +2 | -1.5 / +1.725 | +0.375 / +1.8 |
| Bench | +0.025 / -0.325 | +0.3 / -0.5 | +0.175 / +0.325 | +0.3 / +0.05 | +1.45 / +0.3 |
| West end | +0.65 / -0.25 | -0.075 / +0.725 | -0.7 / +0.45 | +0.05 / +0.425 | +0.45 / +0.7 |
| Opening | +0.375 / +0.55 | +0.6 / +1.3 | +0.175 / +0.575 | -0.875 / +0.25 | +0.55 / +0.775 |

The full shutter took longer in both orders at all four cameras. The frame and dining print each cost time in both orders at the counter and opening. The kitchen print reversed direction at those two cameras. Keep both faces for the cook and customer. Try a cheaper frame on a test page and check the gap and the five remaining partial silhouettes before changing the player build.

## Repeat

Use the .NET 10 SDK, Chrome, Node, Python 3.11+, Playwright, Pillow and NumPy. Publish [Nutfall](https://github.com/Davo1005/ARDA/commit/da18b0042f613bb99a5d640a92fc80a47ff64f64) and Gatefoil in separate directories. Serve them on separate loopback ports. The linked reports give the corresponding actor, world and movement commands. Run these from the Gatefoil repository root.

```powershell
$before = 'http://127.0.0.1:7101'
$after = 'http://127.0.0.1:7184'
$out = '.local-check/gatefoil-review'
python -B game/qa/gatefoil_views.py $before $after "$out/views"
python -B game/qa/gatefoil_motion.py $after "$out/motion.json"
python -B game/qa/gatefoil_ribs.py "$out/motion.json" "$out/ribs.json"
python -B game/qa/gatefoil_cost.py $before $after "$out/timing.json"
python -B game/qa/gatefoil_screen.py $after "$out/screen.json"
python -B game/qa/gatefoil_viewer.py --screens "$out/gallery"
python -B game/qa/gatefoil_routes.py verify game/verification/arda-worlds/gatefoil/routes
python -B game/qa/refresh_sector_atlas.py $after game/verification/arda-worlds/nutfall/atlas.json "$out/plates" tokyo
```

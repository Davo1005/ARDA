# Larkstamp · Rosevault

[Open the Armenian comparison](index.html) in a local browser, with the adjacent folders intact. Move the slider over the gate, switch to a crouched view and follow the lark to the pottery rack. The second section compares the same corner at four moments, with both a stationary opponent and one in motion. Its close-ups use the same crop in both editions.

## Play the route

From the repository root run `python tools/run_local.py --port 5081` with the .NET 10 SDK installed. Open [Rosevault](http://127.0.0.1:5081/?world=yerevan) and select **Skip trailer → Explore world → Station walk**. Follow the three stops from the station to the clockmaker’s bench and the potters’ lane. Turn toward the jars. The new mark under the old ԿԱՐԱՍ sign points around the corner. On the return walk look for the open pomegranate and the lark on the narrow post.

The potters have drawn a line through the machine eye. The clockmaker’s red-scarfed bird carries a seed over the rooftops. Its destination is the cut fruit beside the wheel-thrown pots. Both approaches use the same motif. The eight inlays reuse the solid parts of the two existing walls. The narrow ends have 3.6 mm recesses and the broad faces 14 mm. The original pot signs, vessels, supports, floor and physical corners stay in place.

## Evidence

- [Release](release.json) compares [Threadwell at 7f30d4c1](https://github.com/Davo1005/ARDA/commit/7f30d4c13a4748a82d1015884a90a58c440e6a85) with this build. Only the pottery scene and its new art module changed in the game. The other 23 map revisions and [all 144 atlas images](atlas.json) match.
- [Views](views/comparison.json) cover 61 poses on WebGL and Canvas, before and after. Nineteen base positions include the two unchanged controls. Fourteen also have low, zoomed and low zoomed views. The pottery mesh grew from 2,560 to 4,102 triangles. The other 130,445 triangles and the light projection match.
- [Corners](edges/README.md) cover 224 samples per renderer in each edition. Look at step 3 in the lower gallery. At the north gate, the still and walking rivals expose 24 and 177 body pixels on WebGL. At the shelf those counts are 18 and 85. The walking pair closes the gap before the gait changes. Body bounds and first-visible ticks matched in all 448 pairs. Separate arm and torso measurements can overlap. Fifteen WebGL and ten Canvas comparisons changed by one pixel in a shadow, torso or contrast measurement.
- [Movement](routes/README.md) covers both teams in both directions, 37,741 server steps and 1,088 bot orders. An offset hit can register before the body appears. In [the separate oblique shot test](checks/README.md), 24 of 120 accepted angles still have a hidden rival. Damage rules have not changed.
- The [Salt Archive experiment](routes/retarget.json) stays outside the game. Two rapid changes of destination delayed A1 by 68 updates at 20 Hz and 229 at 60 Hz. The 20 Hz room changed winners. Four initial heading conditions reproduced the fault.
- [Global checks](checks/regression.json) include 24 worlds, 22 walks, 98 saved states, 150 cover locations, 2,368 bot visits, 384 pursuits and 3,072 opening races. Ambience and steps start muted and respect saved preferences.
- [Clean startup](portable.json) used a new directory populated from the Git index and separate account data on the same Windows PC. The launcher served all expected revisions and both changed assets. The [player checks](live.json) then walked the route with keyboard and emulated touch, detoured, resumed, reloaded and replayed on ports 5080 and 5081. Neither test covers a physical phone or a different GPU.

## Render time

[Local Chrome samples](timing.json) at 800 × 450. Values are completion times in milliseconds. Each view has 96 pairs of six-frame blocks, with both page-load orders and both draw orders.

| View | Median before → after | P95 before → after | Median paired change |
| --- | ---: | ---: | ---: |
| North gate | 9.85 → 9.5 | 16 → 16.4 | 0.05 |
| Workshop stamp | 8.7 → 9.15 | 15.3 → 15.5 | 0.05 |
| Narrow end | 5.35 → 5.1 | 11.6 → 11.5 | -0.05 |
| Turn into the lane | 10.9 → 11.1 | 16.1 → 16.2 | -0.25 |
| Clock control | 13.5 → 12.9 | 17.5 → 17.5 | 0 |
| All 2,880 draws per edition | 9.6 → 9.35 | 16.3 → 16.2 | -0.05 |

The two loads did not agree on the direction of the overall median. The north gate’s P95 increased by 0.4 ms. The unchanged clock also varied. Treat the small paired changes as local observations. Test on the intended hardware before making a performance claim.

## Repeat

Use .NET 10 SDK, Chrome, Node, Python 3.11+, Playwright, Pillow and NumPy. Publish the two revisions in separate folders and start each on its own local port with its own test data. See [world checks](checks/README.md), [route checks](routes/README.md) and [actor tests](edges/README.md) for their individual commands. The viewer check uses the committed photos offline.

```powershell
$before = 'http://127.0.0.1:7101'
$after = 'http://127.0.0.1:7196'
$out = '.local-check/larkstamp-review'
python -B game/qa/larkstamp_views.py $before $after "$out/views"
python -B game/qa/larkstamp_cost.py $before $after "$out/timing.json"
python -B game/qa/larkstamp_viewer.py --screens "$out/gallery"
python -B game/qa/larkstamp_routes.py verify game/verification/arda-worlds/larkstamp/routes
python -B game/qa/refresh_sector_atlas.py $after game/verification/arda-worlds/threadwell/atlas.json "$out/plates" yerevan
```

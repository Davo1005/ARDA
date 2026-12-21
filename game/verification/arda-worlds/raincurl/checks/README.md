# Coil Market · Mail, cover and returns

The [paired checks](regression.json) compare [Quaymark](../../quaymark/checks/README.md) on 5081 with Raincurl on 7292. All 24 identifiers changed with the shared renderer. The published layouts, 814 combat meshes, 664,546 faces, 966 placements and material tables matched. Coil Market went from `7fa5e7a88e90` to `135eb92b3428`, retaining 45 meshes, 61,678 faces and 44 placements.

## The slot

The browser sampled the mail geometry at each integer millisecond from 0 to 2,100. The three ink handles are the only changed faces. The taller curves begin to clear the slot at 1,345 ms, 21 ms earlier than before. The other faces matched at all 2,101 samples. These include the wax seal, envelope folds, red canopies, perforations and number 07. At 2,020 ms the receipt matches the completed still and the replay. At every sample, active play and the reverse face returned no delivery geometry. These timings describe the animation inputs. The visible frame on a device depends on its refresh rate.

Seven views covered the van, drawer, sorter, stall and three states at the hand slot. Walking 12 steps at 60 Hz placed a target 1.2 m ahead. Both builds matched on 84 WebGL silhouette and depth comparisons across two zooms, two stances and three detail levels. A further 56 occupied and empty colour comparisons in WebGL and Canvas matched the actor silhouettes. Only the completed receipt changed.

| Changed pixels at 480 × 270 | Empty | Standing target | Crouched target |
| --- | ---: | ---: | ---: |
| WebGL 1× | 187 | 0 | 8 |
| WebGL 2× | 481 | 0 | 0 |
| Canvas 1× | 66 | 0 | 2 |
| Canvas 2× | 355 | 0 | 0 |

No change fell outside the empty view's changed pixels. The closer actor hid the print. These placements probe depth in an isolated inspection scene.

## Both teams

Cyan and Amber retained nine pieces of cover, both ramps, the 1.1 m deck and the ground bypass. Minimum clearances from the new cover were 2.025 m for Cyan and 4.432 m for Amber. There was no clear centre ray or hit across 256 directed starting checks. The 160 fixed visits and 16 pursuits finished without wall contact.

| Check | Matched results per release |
| --- | --- |
| Both stances per team | 240 routes, 32 room visits and 16 crossings |
| Shelter and movement | 16 shelter walks, 16 paired motions and 320 approach steps |
| Return | 416 door returns, at most 2 mm of return error |
| Patrols | 26 turns and 160 courier legs |
| Sight | 40,476 of 92,160 moving samples clear |
| Approaches | 23,746 positions on 32 paths and all 128 opening contact records |
| [Locker replay](../../../../qa/CoilFoot/README.md) | 1,152 moving frames and 32 controls, with outcomes matched over 10,368 moving shots and 204 stationary shots |

Each team reached the deck first 64 times. Median first contact was 2.758 seconds. The legacy `--coil-timing` fixture expects four earlier encounters from a historical change. It reported zero here and rejected that expectation. The [driver](../../../../qa/raincurl_checks.py) compares both complete opening records, including exact contact ticks, clear windows, and a stationary first arrival. All matched. Cyan had split sight windows in 79 races. Stopping the first arrival changed 14 windows on both builds.

Across two 90-second rooms per mode on each build, all three bots used devices. Classic recorded 13 and 14 bot impacts before and 13 twice after. Gun Game recorded 19 and 21 before and 16 twice after. Their snapshot counts differed. The controlled replay crossed both server assemblies and both asset sets at eight schedules in each mode. All 64 runs agreed with the corresponding versions under the same clock.

## Exploration and sound

**Fish counter → Indigo curtains → Soba kitchen** resumed from a saved stop, survived reload and replayed. Locker row and Sorting tray restored the moved camera, postcards and both exits at widths 320 and 1,120. Each run checked the player's own saved position because input release can fall on different frames. Chrome emulated touch. Both audio settings began off. Saved choices, isolated footsteps, mute, turns in place and tab hiding passed.

## Across all 24 worlds

- 384 starts, 150 cover positions, 31 active rooms, 96 deck rays and 3,072 unchanged opening outcomes.
- 2,368 fixed visits in 1,963,292 updates without wall contact and 384 successful pursuits with six existing contacts.
- 596,852 clear rays in 2,211,840 directional checks across 276,480 positions.
- 22 walks, 76 stops, 9,002 matching guide frames, 98 saved states and 196,788 matching frames across 286 paths.
- 480 static views, 139,152 floor samples and 48 lighting headings. Both renderers drew the same current scene. The 20 Coil Market views used 761 draws, 1,686 ranges and 2,259,369 vertices apiece. Culling and camera cache views matched their controls.

## Repeat

Run with Python, Playwright, Pillow, Chrome, Node 22+ and .NET 10 from the checkout root. Keep both published directories available at the matching URLs.

```powershell
python -B game/qa/raincurl_checks.py .local-check/quaymark-ready .local-check/raincurl-live .local-check/raincurl-repeat --old http://127.0.0.1:5081 --new http://127.0.0.1:7292
```

For split runs, add `--suite native`, then `--suite coil`, `--suite browser` and `--suite verify`. The result goes to `verified/regression.json` inside scratch. Use the same Chrome version and graphics backend for paired images.

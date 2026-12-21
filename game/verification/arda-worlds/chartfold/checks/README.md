# Chartfold · release checks

[Results for all 24 worlds](regression.json) compare Moorleaf with Chartfold. The [driver](../../../../qa/chartfold_checks.py) uses the [Moorleaf tests](../../../../qa/moorleaf_checks.py), including the server observer and the actual browser controls.

## Taking the Water tug postcard through the atlas

At 320 × 568, we saved a Water tug postcard, travelled to Switchyard through the sector atlas and opened Postcards. The thumbnail and pin previously extended 23 px below the journal. Both now fit with 5 px to the nearest journal edge. The browser hit all nine test points on each control, up from six. Both controls, the atlas and the filter were usable without scrolling.

| Stop | Moorleaf | Chartfold |
| --- | --- | --- |
| On arrival at Switchyard | [Before](before-arrived.jpg) | [After](after-arrived.jpg) |
| Back at the Water tug | [Before](before-back.jpg) | [After](after-back.jpg) |

Chrome ran each trip in WebGL and Canvas. The ten trips per build covered five situations.

| Trial | Chartfold result |
| --- | --- |
| Open clue and both sounds off | Back restored the clue, the 2× pose and both story choices. No audio context was created. |
| Dismissed clue and ambient sound only | The clue stayed closed at 1×. The three ambient sources returned. |
| Switchyard replied with HTTP 503, footsteps only | Back restored the clue and 1× pose. Saving was disabled while the destination was unavailable. |
| Back before a successful Switchyard response | The late response left the restored view and its clue intact. |
| New Breakwater map revision on return | The player restarted at the entrance with an update notice. The old clue and choices were cleared. |

The last two trials enabled ambient sound and footsteps. We injected the 503 in the browser, held the real successful reply until after returning, and substituted a new revision in one response. The published maps and server stayed intact. After the delayed reply, we waited 250 ms and checked the active world, picture size, focus, clue, controls and pose again.

All ten trips preserved a pinned PNG and returned it byte-for-byte through Download PNG. A separate reload test checked preview focus, a second empty browser profile and removal. The ordinary entrance and story poses stayed fixed at both zoom levels. Four touch releases and four cancellations per build stopped movement, and reopening Explore showed no drift. These are emulated touches on one computer.

## Game checks

- The releases matched across 384 spawn slots, 150 cover positions, 3,072 opening results, 2,368 fixed visits, 384 pursuits and six existing pursuit contacts. Each build passed 31 live rooms. Directional visibility matched in 2,211,840 samples at 276,480 positions, including 596,772 clear samples.
- Breakwater retained 120 routes, 16 crossings, 42 patrol legs, and eight shelter walks. Its 64 fixed visits and 16 pursuits finished without wall contact. All four team and stance circuits returned within 2 mm of spawn. The 32 approaches retained 13,140 positions and 128 results with 63 first entries per team and two ties. Recipients and damage matched for 120,336 room shots, 7,808 moving shots and 122 additional shots.
- Classic and Gun Game matched in 64 controlled replay windows. On 48 room schedules all 37 player fields matched after normalizing random IDs to seats. These 53,260 records included 454 walking and 932 aiming bot records in Breakwater. Moving human and respawn probes passed. Four live 90-second observations per release used system time. Bot impacts ranged from 8 to 14 in Moorleaf and stayed at 7 in Chartfold. Only the controlled runs replayed identical tick intervals.
- Static and lighting tests covered 480 frames, 139,152 floor samples and 48 light directions. Breakwater retained 72 actor masks and 24 occupied and empty pairs per renderer. All 286 directed paths matched for 196,788 frames. The 22 guided walks preserved 76 stops, 9,002 camera frames and 98 saved states.
- The game started with background sound and footsteps off. All four saved combinations, indoor return, mute, hidden tabs and silence after leaving Explore passed.

The server DLLs embed different Git revisions, `11c4f5529` and `e2fc257fe`. All 4,044 method definitions, 3,994 method bodies and managed resources matched. The second Chartfold package changed only the stylesheet and its compressed copies. We reused the native results after comparing the server DLL and every other web file byte-for-byte, then ran the full browser suite against the final package. The three web files changed since Moorleaf were `client.js`, `exhibit-switch.js` and `yard.css` with their compressed copies.

Four pairs of fresh processes alternated which build ran first, each replaying the same 2,368 visits. Median wall time was 1,849.83 ms for Moorleaf and 1,832.92 ms for Chartfold. Breakwater took 114.01 ms and 114.14 ms. Median total CPU time was 1,953.13 ms and 1,929.69 ms. The ranges overlapped. This measures local simulation. Client frame rates and network latency are outside the timing test.

## Repeat

Serve the two publications, then run from the repository root with .NET 10 SDK, Node 22+, Python 3.11+, Pillow, Playwright and Chrome.

```powershell
python -B game/qa/chartfold_checks.py .local-check/moorleaf-live .local-check/chartfold-r2 .local-check/chartfold-repeat --old http://127.0.0.1:5081 --new http://127.0.0.1:7305
```

Separate runs use `--suite native`, `--suite benchmark`, `--suite browser` and `--suite verify` in order. Keep the browser and graphics backend consistent. The last stage writes four photographs and a report in the scratch directory under `verified`.

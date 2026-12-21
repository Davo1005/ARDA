# Towline release checks

[Verified comparison](regression.json) of Waypane and Towline with each build’s own server and assets. Only the stylesheet, client and remote player motion script changed among 3,100 web files, including their compressed copies. All 24 world revisions, arena layouts, meshes, placements and materials matched.

## Water tug

On a 320 × 568 touch screen the scene grew from **288 × 69** to **288 × 173** at both camera scales. The same clue, choices and movement hint remained visible. The five touch controls each kept at least 44 × 44 px. The ordinary entrance retained its 288 × 196 frame.

| Zoom | Waypane | Towline |
| --- | --- | --- |
| 1× | [Before](before-webgl-1.jpg) | [After](after-webgl-1.jpg) |
| 2× | [Before](before-webgl-2.jpg) | [After](after-webgl-2.jpg) |

We opened the Water tug, toggled magnification, returned to the original entrance pose, opened it again, then moved and closed Explore. Reopening started with fresh input and no camera drift. Both WebGL and Canvas passed. Eight movement tests per release covered four touch releases and four cancellations. The test allowed 120 ms for motion to settle and checked that the pose then held for 170 ms. These were emulated Chrome touches.

## Snapshot compatibility

The [observer](../../../../qa/towline_checks_snapshots.cs) recorded 48 real rooms, one each in Classic and Gun Game in every world. At each tick it read the latest queued playing state sent to a stationary host with three bots. The schedule repeated 35, 50, 45 and 37 ms intervals for up to 12 seconds. We replaced generated player IDs with stable seats, including shooter and recipient references.

Each of the 36 previous fields matched across 13,315 states and 53,260 player records. The server still sent `snapYaw` on 932 aimed Breakwater bot samples. The new `walkYaw` flag was true on exactly 454 other records, 227 per mode. Every marked bot was moving without an opponent and had a current controller with a stored walk heading. No player received both flags.

The observer found 45 records with stale controllers. A separate moving-host and moving-respawn probe tested the first step of a new life before its old controller was replaced. Neither character inherited a walk flag or an old heading.

## Breakwater and all-world controls

- Across both teams, Breakwater retained 12 cover positions, 120 routes, 16 crossings, eight room visits and 42 patrol legs. The four stance and team circuits returned within 2 mm of spawn. All 64 fixed visits and 16 pursuits finished without wall contacts.
- The 32 signed approaches preserved 13,140 positions and 128 results, with 63 first entries per team and two ties. Of 120,336 room shots, 2,040 caused damage with no new recipients or outcomes. All 7,808 moving and 122 additional focus shots matched.
- The two assemblies and two asset sets reproduced authoritative player and combat records across 64 clock runs. The maximum public walking step remained 19.8° on a 55 ms interval. These measurements precede interpolation by the receiving client. Four separate 90-second runs used the system clock. Each Waypane run saw seven bot impacts. Towline saw seven and eight in Classic, ten and fourteen in Gun Game. These runs check for activity. The 64 controlled runs above compare combat under identical inputs.
- Both zooms and actor stances retained 72 complete masks. Canvas and WebGL each reproduced 24 occupied and empty frame pairs. Of 92,160 directional samples, 40,040 remained clear.
- Ambient sound and footsteps began off. All four combinations of saved choices passed, as did mute, hidden pages, isolated footsteps and quiet return to the waiting room.

Across all 24 worlds, 384 starts, 150 cover positions, 3,072 opening results, 2,368 fixed visits and 384 pursuits matched. The six existing pursuit contacts were unchanged. All 31 live rooms per build passed. At 276,480 positions, 2,211,840 directional samples matched, including 596,772 clear ones.

The 22 guided walks retained 76 stops, 9,002 camera frames and 98 saved states. All 286 paths matched for 196,788 frames. The 480 static frames, 139,152 floor samples and 48 lighting headings passed.

Four pairs of fresh native processes alternated which build ran first. All eight repeated the same 2,368 visits. The median total time was 1,832.74 ms on Waypane and 1,842.52 ms on Towline. Breakwater took 113.53 ms and 114.03 ms. Both ranges overlapped. The initial single runs taken during other checks varied more at 1,785.60 and 2,163.04 ms. These are local simulation timings. Network latency and client frame rates are outside this test.

## Repeat

Use .NET 10, Node 22+, Python 3.11+, Playwright, Pillow and Chrome. Serve both publications separately and run the [driver](../../../../qa/towline_checks.py) from the checkout root.

```powershell
python -B game/qa/towline_checks.py .local-check/waypane-live .local-check/towline-live .local-check/towline-repeat --old http://127.0.0.1:5081 --new http://127.0.0.1:7304
```

The driver also accepts `--suite native`, `--suite benchmark`, `--suite browser` and `--suite verify` in order. Use the same browser version and graphics backend for both stages. The report and four photographs go to `verified` inside the scratch folder.

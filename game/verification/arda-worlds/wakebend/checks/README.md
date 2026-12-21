# Wakebend release checks

[Regression report](regression.json) compares the Claylight and Wakebend publications. Each native fixture used its own release assembly. All 24 map revisions, layouts, meshes, placements and materials matched.

## What other players see

The [snapshot probe](../../../../qa/wakebend_checks_heading.cs) read the server’s actual `SnapshotPlayers` result twice after each tick. For each player it checked identity, bot status, position, respawn sequence and heading. Only a walking bot with a current controller, no opponent and a round in play could show a different heading. We measured the shorter angular distance between consecutive eligible steps in the same life.

| Breakwater, eight schedules per mode | Classic | Gun Game |
| --- | ---: | ---: |
| Consecutive walking steps | 2,738 | 2,793 |
| Largest public step in Claylight | 179.9998° | 179.9998° |
| Largest public step in Wakebend | 19.8° | 19.8° |
| Changed walking headings | 1,380 | 1,396 |
| Host samples matching the actual yaw | 2,504 | 2,547 |
| Opponent present, exact aim | 4,280 | 4,325 |
| Acquisitions with immediate aim | 80 | 83 |
| New lives with fresh headings | 38 | 39 |
| Previous controller still present | 23 | 24 |

The 19.8° maximum occurred on the 55 ms schedule. Every eligible step in Wakebend stayed within 360° per second. A separate room exercised a moving human and a bot taking its first step after respawn while the old controller still existed. Both used their actual heading.

We crossed both assemblies with both asset sets at eight fixed clock schedules per mode. The table counts each schedule once per assembly. All 64 runs matched their corresponding controls for authoritative position, yaw, health, armor, equipment, pulses, respawns and combat events. These checks measure the server projection before network delivery.

## Breakwater play

- Both teams reached cover, the deck and the return ramps. All 12 cover positions, 120 routes, 16 crossings, eight room visits and 42 bot patrol legs matched. Maximum spawn return error was 2 mm.
- All 64 fixed visits and 16 pursuits finished without wall contacts. The two deck assignments produced 40,040 clear rays from 92,160 samples.
- All 13,140 positions along 32 signed approaches matched. Each team entered first 63 times, with two ties in 128 races.
- The 120,336 room shots included 2,040 damaging shots and zero newly damaging samples. The focused moving encounters matched all 7,808 shots, including 106 interceptions in occupied rooms, and all 122 additional direct shots.
- In four separate 90-second observations per release, all three bots used devices. Playing snapshots varied from 272 to 421 and bot impacts from nine to eleven. These live rooms use elapsed time. The fixed clocks above isolate the effect of the code change.
- Standing and crouching targets from both teams retained all 72 depth masks across the quay, hose and battery views at both zoom levels. WebGL and Canvas each reproduced 24 occupied and empty frame pairs.
- The keyboard and emulated touch walks retained all three stops, checkpoint recovery and both detours. Ambient sound and footsteps started off. Saved choices, turn cues, mute, hidden pages and the quiet waiting room passed.

## All 24 worlds

Both releases passed 384 starts, 150 cover positions, 96 deck rays, 3,072 opening races and 31 live room checks. All 2,368 fixed visits remained free of wall contacts. All 384 pursuits arrived with the same six contacts. The full movement tapes matched at 276,480 positions and 2,211,840 directional samples, including 596,772 clear rays.

The 22 guided walks retained 76 stops, 9,002 camera frames and 98 saved states. All 286 paths matched for 196,788 frames. Static comparison covered 480 frames and 139,152 floor samples. All 48 lighting headings matched with culling and caching enabled.

Across 20 Breakwater frames each release submitted 151 draws, 394 ranges and 939,744 vertices. The all-world fixed visit loop took 1,878.14 ms in Claylight and 1,876.62 ms in Wakebend. Breakwater alone took 111.94 and 123.06 ms elapsed with 109.375 ms CPU time in both runs. These single timing samples include concurrent work and do not establish a frame-rate change.

## Repeat

Use .NET 10, Node 22+, Python 3.11+, Playwright, Pillow and Chrome. Serve each publication separately and run the [driver](../../../../qa/wakebend_checks.py) from the checkout root.

```powershell
python -B game/qa/wakebend_checks.py .local-check/claylight-live .local-check/wakebend-live .local-check/wakebend-repeat --old http://127.0.0.1:5081 --new http://127.0.0.1:7299
```

To split the run, append `--suite native`, then `--suite browser` and `--suite verify`. Use the same Chrome build and graphics backend for both servers. The report goes to `verified/regression.json` in the scratch directory.

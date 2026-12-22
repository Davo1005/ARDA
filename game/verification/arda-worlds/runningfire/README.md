# ARDA · Sprinting past cover

[Compare the game captures](index.html) · [Player receipt](player.json) · [Internal receipt](internal-server.json) · [Review all 17 weapons](../chamberline/index.html)

On December 22 we checked the player at [2cc82dbc1045](https://github.com/Davo1005/ARDA/commit/2cc82dbc10458c17fa31b0bcb37538c8513b944b) against [c38933ac76b2](../volleydelay/player.json). In Yerevan and Melbourne, a long sprint update could carry a player around an obstacle on one axis before the other axis reached its face. [Player.Move](../../../work/full-game/PrismYard.Server/Player.cs) now divides grounded sprints in maps with obstacles into steps up to 1/60 s. Airborne motion retains the landing split. The [package comparison](comparison.json) confirms that every web asset including weapon art and sound is unchanged.

## Reproducing the corner

Sprint forward for one second from each of 384 spawn seats with M4A4 and then knife. The native runner uses the map's starting yaw. The table reports the range of final straight-line distances from the starting point, in millimetres, over ten schedules. A miss means the server reported no wall contact during the run. These are simulated movement intervals, independent of browser frame rate.

| Map, team and zero-based seat | Slot | Old schedules missing contact | Old range | New range |
|---|---|---|---|---|
| Yerevan Amber 0 | Knife | 10 Hz | 7,144–8,524 | 7,133–7,201 |
| Melbourne Cyan 6 | Knife | 10 and 20 Hz | 7,357–8,524 | 7,357–7,413 |
| Melbourne Cyan 6 | M4A4 | Mixed | 6,237–7,224 | 6,237–6,314 |

[Before](before.json) and [after](after.json) contain 7,680 trials each. Each seat lists alternating M4A4 and knife results for each schedule. The three integers give first contact in milliseconds (−1 for none), contact count and end distance in millimetres. The maximum within-seat spread across the entire set fell from 1,380 to 124 mm. All 768 combinations now agree on whether contact occurred. Every 60–240 Hz sample matched the earlier result. Timing and final positions can still vary.

An earlier candidate split walking and braking steps as well. It changed the Depot bot shot count from 17 to 18 and failed a pace comparison. We limited the change to sprinting, rebuilt both packages and ran the original map checks again. The original pace, all 30 bot rooms and their four recovery events now match. The [24-map report](worlds.json) also matches the [previous run](previous-worlds.json) on all gameplay fields, including 2,368 bot visits, 384 pursuits, 3,072 races, 2,211,840 moving sight samples and zero exposed starting seats.

## Live controls

Two local Chrome seats played both teams in Yerevan and Cape Town. The shooter temporarily held incoming updates across the first shot. The observer confirmed the shot and reload before the shooter processed the backlog. We checked Shift, both orders of Ctrl and C, the held trigger, braking, a second shot, K and return to slot 1. For clear speed measurements, the Amber players first moved sideways in Yerevan or backed up in Cape Town using ordinary controls. Native checks always use the original starts.

* [Yerevan](new/yerevan/summary.json) and [Cape Town](new/cape-town/summary.json) recorded 8.38–8.41 m/s with M4A4 and 9.90–9.93 m/s with knife after acceleration. From rest the reference first second remains 7.224 m and 8.52432 m respectively.
* [Jumps](new/jump/summary.json) covered fire and reload in the air. [AWP](new/scope/summary.json) covered 656 frames through movement and release of the 3× view. [Touch](new/touch/summary.json) covered two Cape Town seats with no observed drift after release or duplicate cues. Chrome used muted output. Background and footsteps remained off by default.
* [17 rooms](rooms.json) recorded 1,332 shots and 102 reloads. [Reconnects](handoff.json) covered 68 returns. [WSS](wss.json) covered local 5v5 and 8v8. [Recovery](recovery.json) verified ten isolated Ranked profiles, three restores and audio settings. [Rebuilds](reproduced.json) and [native results](pair.json) cover both ZIPs.

## Recheck from a full checkout

Run `python -I -S -B game/qa/runningfire_check.py` to check stored evidence, client files and server source. Add `--port 5081` or `--port 5080` for a local health, map, mode and asset check. Match the installed DLL against the player receipt separately since the two builds have the same web assets.

To replay the native runner, set `$game` to an absolute path to a clean player extraction. Use an unused output path for each report. Rebuild against each version separately.

```powershell
dotnet build game/qa/RunningFireChecks/RunningFireChecks.csproj -c Release "-p:GameDir=$game" -o .local-check/sprint-check
dotnet .local-check/sprint-check/BotNavigationChecks.dll $game .local-check/sprint-report.json
```

With Chrome and Playwright installed, run each of the four `game/qa/runningfire_{pace,jump,scope,touch}.py` scripts with the extracted game folder and its own new output folder. Use [anchor_worlds.py](../../../qa/anchor_worlds.py) with the historical Foldsignal and Safestop extracts for the full comparison.

Next check the three corners during loaded 20 Hz local WSS matches, including braking and crouching at the wall. Public hosting, external connections, release rights, native Linux and physical devices remain unverified. Keep the previous mail timeout in the freeze rehearsal.

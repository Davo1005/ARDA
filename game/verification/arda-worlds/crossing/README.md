# ARDA · Coalclay openings and local multiplayer · 21 December 2026

[Interactive comparison](index.html) · [Opening counts](summary.json) · [Spawn rotation](rotation.json) · [WebSocket trials](wss.json) · [24 worlds](worlds.json)

The [Threshold player](../threshold/player.json) and [internal server](../threshold/internal-server.json) at `971f76aab44f` are still the active builds. This pass changes QA, records and the handoff only.

## What changes the outcome

The first player and the team arriving in force can differ. In the [8v8 replay](views/overview.jpg), A1 starts climbing at tick 597, 25 ticks before C3. C3 spends 27 ticks climbing to A1's 63 and reaches the deck 11 ticks earlier. By 12.033 seconds three amber players and two cyan players have reached it. The [six sheets](views/summary.json) use recorded positions and aim, static poses and no shot effects. The fifth-arrival comparison is a separate drill. Two pairs waiting at the same mark come within 10 cm, so entries count individual arrivals even when bodies overlap.

The [native runner](../../../qa/CoalclayOpenings/README.md) played 128 Classic openings, then reproduced them byte for byte. All 1,664 occupied seats moved and fired. None had an exposed spawn. Each rule below covers 16 runs per team size, crossing 20 and 60 Hz, marks, command order and equal or mixed controller behavior. Every seat fires one initial lane shot before aimed fire.

| Aimed fire starts | 5v5 wins, cyan / amber | 8v8 wins, cyan / amber | What the comparison measures |
|---|---:|---:|---|
| On sight | 0 / 16 | 10 / 6 | Every round ended before the first deck arrival. |
| After the shooter reaches the deck | 9 / 7 | 8 / 8 | Cyan dealt first damage in 12 runs per size and tied in four. |
| After the team's fifth arrival | 0 / 16 | 0 / 16 | The rule explicitly rewards early reinforcements. |
| At 17 seconds | 9 / 7 | 6 / 10 | Both teams reached all three timing marks. Amber was earlier at ranks three and five in every run. |

A [second control](rotated.json.gz) cycled the same five-seat window through all eight starts on each team. At 60 Hz with equal controllers, the first window gave amber four wins, the sixth gave cyan four and the other six split evenly. Amber inflicted damage 0.25 to 0.30 seconds earlier in all 32. [Base room data](rooms.json.gz) and the control contain per-seat rows. A missing rank stays unobserved when either side fails to reach it in the opening life.

**Decision.** Keep the current geometry and seat order. First contact needs a closer look. The next check should vary the approach and target independently of seat selection, include complementary seat sets and compare multiple controller cadences. These deterministic openings share routes. The counts do not predict human win rates.

## Distribution and regression checks

Two independent local rehearsals each ran the internal ZIP over HTTPS. All 1,244 original assets matched. The five film-related paths returned 404 in 20 forms. Two throwaway profiles verified by code and link through an in-memory SMTP receiver, entered Coalclay over WSS and signed back in after a server restart for Rosevault. Each session checked crouch, one shot, a mid-reload disconnect, the preserved seat and magazine, a fresh reload, knife sprint and stopping. The server canceled the interrupted reload. The new reload moved one round from reserve.

Each rehearsal also ran full Coalclay 5v5 and 8v8 WebSocket rooms. One client per room used plain frames and the others used deflate. Every client received identical starting and post-volley states. The script uses Python protocol clients and ephemeral loopback certificates. It makes no changes to the system trust store. The two game processes in each rehearsal shared a disposable profile directory. The extracted installation remained unchanged.

The [native repeat](worlds.json) verified the 3,141-file player extraction and ten schedules, 384 spawns, 150 cover checks, 3,072 races, 2,211,840 moving visibility samples, 384 pursuits and 30 bot rounds. Four brief contacts resolved within 0.45 seconds. First-second travel remained 5.4 m walking, 7.224 m sprinting, 2.85 m crouched and 8.524 m sprinting with a knife.

Public hosting, a real mail provider, external clients, physical devices and [distribution permissions](../threshold/media.json) remain open. No hosting or release occurred.

## Repeat

Use Python 3.10+ from the repository root. Omit the port for an offline check. To rerun experiments use .NET 10, the two [verified builds](../threshold/README.md), OpenSSL 3, Python websockets 15, Playwright, Pillow and Chrome. Use fresh output folders. The internal archive folder contains the ZIP and its verification.json. Use the extracted internal server for the camera replay.

```powershell
python -I -B game/qa/crossing_check.py --port 5081
python -I -B game/qa/CoalclayOpenings/run.py .local-check/threshold/player .local-check/crossing-repeat
python -B game/qa/coalclay_approach_views.py .local-check/server-extracted .local-check/crossing-repeat/camera.json .local-check/coalclay-views --wave .local-check/crossing-repeat/wave.json
python -B game/qa/crossing_wss.py ../ARDA-Verified-971f76a/internal-server .local-check/wss-repeat.json
```

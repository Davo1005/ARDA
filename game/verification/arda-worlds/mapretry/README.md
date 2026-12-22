# ARDA · Retrying a map with Enter

December 22, Yerevan time · [Compare both builds](index.html) · [Switchyard](../switchyard/README.md)

The [player](player.json) and [internal server](internal-server.json) came from [fefb406afd9c](https://github.com/Davo1005/ARDA/commit/fefb406afd9c8c851a7f50d53cf88542a7260e94). Both ZIPs remain on the build machine in `../ARDA-Verified-fefb406/`. Only the web client changed in the game source. The [manifest](release.json) and [media inventory](media.json) preserve all 24 map revisions, 320 images and 13 WAV files.

## What the player sees

If the map fails after the server has welcomed the player, the browser already has a valid seat. The old error path focused Play. Pressing Enter sent a fresh join request, which the occupied room refused. The new error path selects Return to game when it is available. Enter then uses the latest reservation. A player without a saved reservation can still use Play.

| Keyboard trials on both teams | [Previous player](keys-start/summary.json) | [Current player](keys-end/summary.json) |
|---|---|---|
| Focused action | [Play](keys-start/cyan.png) | [Return to game](keys-end/cyan.png) |
| Enter presses directed to the saved seat | 0 of 4 | 4 of 4 |
| Total socket opens per trial, including initial play | 6 | 4 |
| Round restored | After manual retry | With Enter |

Each player fired once and disconnected. During two successive returns the browser received a different revision and then HTTP 503. These faults were injected in the test browser after a real server response. Each welcome rotated the reservation. We kept the player and round identifiers in memory. After recovery, both clients agreed on 11 rounds loaded. The next deliberate shot reduced that to 10 and produced one new cue.

## Room and map checks

* **Yerevan** · In separate [original](fetch-start/summary.json) and [current](fetch-end/summary.json) trials, the first map fetch failed with HTTP 503 for cyan and a stale revision for amber. The second player observed one held seat. The candidate focused Return both times. Both players moved, fired and retained the M4A4 Cable Crossing finish. The current run checked 281 frames. Compare [before movement](fetch-end/cyan-before.webp) and [after firing](fetch-end/cyan-after.webp).
* **Depot** · We reloaded the tab while the genuine map response was pending. [Before](hidden-start/summary.json) and [after](hidden-end/summary.json), the browser aborted the request on page hide. Both teams returned within the 30 second window. The active and held seat counts went from 1 and 1 to 2 and 0. A deliberate exit left 1 active and 0 held. The current run checked 442 frames with no stale cues.
* **Delayed room entry** · [Before upgrade](pending-end/summary.json), [after upgrade](welcome-end/summary.json) and [switching to another map](arena-end/summary.json) all passed. We also retested [account outages](outage/summary.json), [cancellation](cancel-end/summary.json) and [AWP scope, crouch and knife sprint](aim-return/summary.json).

## Build and gameplay

* [All 24 maps](worlds.json) matched the previous build on both teams. The suite checked 384 starts, 3,072 races, 150 cover cases, 2,211,840 visibility samples and 384 bot pursuits. The six previous pursuit contacts remain. First-second movement measured 5.40 m walking, 7.22 m sprinting, 2.85 m crouched and 8.52 m sprinting with the knife.
* [17 firearm rooms](rooms.json) recorded 1,332 shots and 102 reloads. [68 authenticated returns](handoff.json), [all 21 slots](equipment.json), [reload timing](ready/summary.json), [544 shot origin cases](launch/summary.json), [four unranked modes](after/modes.json), [Ranked](after/ranked.json), [touch movement](after/motion.json) and [scope controls](scope/summary.json) passed on the verified runs.
* [Local HTTPS](https.json), [WSS](wss.json) and [three isolated restores with ten Ranked profiles](recovery.json) passed. The [repeat builds](reproduced.json) matched both ZIPs byte for byte. [Audio](sound/summary.json) starts with background and footsteps off. Audio choices survived on the same origin when storage was available.
* The package is for local use. Physical low-memory phones, independent external clients, original art records, hosting details and production mail remain open. We did not deploy a public site.

## Timing to investigate

During parallel runs, a package check waiting for a peer reload and tests for returns, rapid switching and scope timed out. All passed on repeat with unchanged thresholds. A preliminary map capture also failed a visual assertion once. The two subsequent baseline runs and the candidate check passed. The causes remain unconfirmed.

The [concurrent touch trace](after/fire-concurrent.json) differed from the two-shot expectation during a peer exit. The player kept the trigger pressed. Four commands were sent by the time the client observed the exit, three were accepted and no more commands appeared after the transition to waiting. The [repeat](after/fire.json) passed the original two-shot check. We retain both traces. The next test should time the peer's Leave action against the server's phase change and the last held input.

## Recheck

Run from the repository root with Python 3.10 or later. The first command checks saved evidence. Add a port to check the installed local player too.

```text
python -I -B game/qa/mapretry_check.py
python -I -B game/qa/mapretry_check.py --port 5081
```

For new browser trials use Windows, Chrome, Playwright and .NET 10. Use a fresh unpacked player folder for PLAYER, its player.json for RECEIPT and an unused output directory for each run. Run against both the previous and current players. These checks use throwaway local accounts.

```text
python -B game/qa/mapretry_keys.py PLAYER RECEIPT KEYS
python -B game/qa/mapretry_fetch.py PLAYER RECEIPT FETCH
python -B game/qa/mapretry_hidden.py PLAYER RECEIPT HIDDEN
```

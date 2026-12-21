# ARDA · Trigger Window · December 22, 2026

[Compare the captures](index.html) locally. Select the team and network timing, then switch between reload, knife and the first shot back. All images come from the packaged game. The five pictured firearms are examples from the 17 tested.

## What changed

[8cd93d88064b](https://github.com/Davo1005/ARDA/commit/8cd93d88064bd915e7d960902a0b74c2e4fdeecd) changes only `loadout-hud.js` in the game. Releasing a sprint can still move the player in the next server updates. The old HUD took that movement as a request to put the weapon list away. The focused list now stays open. Returning to the arena still closes it. The server rules, weapon art, animation timing and sound choices are unchanged.

To reproduce, fire once with the Five-SeveN, sprint, reload, switch to the knife and open the mouse picker immediately as you release movement. Compare [before](picker-start/summary.json) with [after](picker-end/summary.json). Both teams lost the menu on [Selvedge](../selvedge/sidearms/README.md) at both tested timings. All four attempts on the new build kept focus through the remaining motion. The previous build needed a second click to reopen. In both builds selecting the Five-SeveN and firing again left eight rounds. This race depends on the order of focus and movement. The delayed picker run holds incoming packets for 160 ms and adds another 160 ms after the first knife state. Its measured peaks were 369–424 ms across both versions.

## Combat checks

| Evidence | Result |
|---|---|
| [Previous](room/summary.json) and [current](ready/summary.json) paired Chrome players | Each version completed 34 reloads on 17 firearms across both teams. All 34 early taps were blocked. The 20 holds and 14 fresh taps after completion worked. Both views agreed on 88 shots including preparation and repeats. In three current runs the input landed on a later ready update. |
| Knife cancellation with [immediate](immediate/summary.json) and [delayed](lag/summary.json) delivery | Each run covered 34 returns in four private rooms, 34 blocked holds, 78 shots and ten automatic repeats. Returning to the weapon and waiting past the canceled reload produced no extra refill or shot. The delayed run schedules 160 ms on incoming states. |
| [Before](delay/summary.json) and [after](delayed/summary.json) paired WebSockets | Per build, 17 delayed pairs agreed on 61 shots, 17 blocked attempts during reload and 17 rejected outdated selections. |
| [Previous](origin/summary.json) and [current](launch/summary.json) render replay | Synthetic snapshots exercised 544 cases and 5,576 frames per build. Both motion preferences retained single shot origins through 96 frames with separate moving parts. The two sets of overview images match. |

## Release checks

Both local ZIPs [rebuilt byte for byte](reproduced.json). A concurrent first attempt timed out waiting for a browser page. The isolated rerun used the same source. [Recovery](recovery.json) used isolated profiles. [Map checks](worlds.json) covered 24 maps, both teams, cover, moving sight and speed. The 2,368 fixed bot visits had zero wall contacts. Six contacts in 384 pursuits match the [previous run](baseline/worlds.json). Trace file hashes and machine timings vary. Gameplay results are compared separately.

[Local secure rooms](wss.json) included six full 8v8 runs. The [handoff](handoff.json), five modes, 21 slots, 210 finishes, touch, scope and audio checks passed. Background and footsteps remain silent by default. Delays are simulated on loopback. Public hosting, production mail, external clients and asset clearance are still pending.

From the repository root, run `python -I -B game/qa/triggerwindow_check.py` to check the stored evidence. Add `--port 5081` to verify a running local package. See the [handoff](../../../../context/START-HERE.md) for setup.

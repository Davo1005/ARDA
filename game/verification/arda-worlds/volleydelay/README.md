# Reloading before the first shot reaches the HUD

[Compare the two builds](index.html) · [Game commit](https://github.com/Davo1005/ARDA/commit/c38933ac76b29a20f02e47d1c205f78adf005ac6) · [Previous check](../focusreturn/README.md)

The observer could see a spent round while the shooter's counter still showed 12. In that window the game discarded the player's first reload request. With a longer pause the reverse happened. Clicking or tapping Reload still sent a command after the keyboard controls had stopped accepting input.

## What changed

The browser briefly enables one manual reload after sending a ready shot from a full magazine with reserve ammo. The request goes over the same socket in order. The server still decides whether the shot spent a round and maintains all counts, cooldowns and reload timers. A rejected shot leaves the full magazine alone. Nothing is queued for later.

A weapon change, loss of controls, new life, phase change or 500 ms interruption clears the pending action. When updates stall, the button is disabled and all three input methods wait for a fresh action after recovery. Clicking the button keeps focus on the arena. [Client source](../../../work/full-game/PrismYard.Server/wwwroot/client.js) and its two compressed representations were the only changed web assets. Existing models, maps, game rules and sound choices carry over.

## Local Chrome runs

Two verified accounts joined Casual at the depot. We held incoming state messages for the shooter in order. The second browser continued receiving updates. Both teams used the M4A4. All published runs used extracted packages without a client override.

| Observation | Previous build | New build |
|---|---:|---:|
| First R accepted while still showing 12 | [0 of 2](old/keys/summary.json) | [2 of 2](new/keys/summary.json) |
| First mouse click accepted | [0 of 2](old/mouse/summary.json) | [2 of 2](new/mouse/summary.json) |
| First touch accepted | [0 of 2](old/touch/summary.json) | [2 of 2](new/touch/summary.json) |
| Clicks and taps sent during a stalled connection | 4 of 4 | 0 of 4 |
| Keyboard commands sent during a stalled connection | 0 | 0 |

The new touch requests occurred 158 and 142 ms after the last local update. Taps at 814 and 819 ms were blocked. Holding fire across the reload produced no extra shot. Both seats agreed on 12 loaded with 23 in reserve and then 11 with 23 after a new press. The viewer pairs keyboard camera frames with separate mouse captures of the actual button state.

[Cancellation trials](cancel/summary.json) dropped one outgoing shot per team, changed weapon before the reply and withheld updates for 507 and 551 ms. No old reload fired on the next shot. The server ignored the reload after the dropped shot. Returning from the knife and resuming updates each required a new request.

[Earlier mail trials](old/dispatch/summary.json) and [new mail trials](new/dispatch/summary.json) each passed three serial and two simultaneous runs with the original 9 s wait. The helper waits for the local action and the peer's observation. These runs are separate from the forced timing cases above. The original internal rebuild lacked a shooter trace so the cause of that timeout remains unconfirmed. Repeat on the frozen candidate.

## Release checks

* [Both rebuilds](reproduced.json) matched their [player](player.json) and [internal server](internal-server.json) archives. The [comparison](comparison.json) lists the exact file differences from the previous build. [Both archives](pair.json) passed 96 life and team cases and 4,896 reload transitions each.
* [All 24 worlds](worlds.json) matched the [previous run](previous-worlds.json) for both teams. The tests found zero exposed spawns across 384 seats, with 3,072 deck races, 22 cover checks, 2,211,840 sight samples and 2,368 fixed bot visits. The six known pursuit contacts remain.
* [Seventeen firearm rooms](rooms.json) recorded 1,332 accepted shots. [Seat returns](handoff.json) covered 68 interruptions. [Local TLS](wss.json) covered Yerevan and Gyumri plus full 5v5 and 8v8. [Recovery](recovery.json) exercised ten Ranked profiles, rollback and saved audio settings. Background and steps remain off for a new profile.
* Both teams returned deliberately in all five modes. [Scope](return/scope/summary.json), [touch](return/touch/summary.json) and [transition controls](return/buttons/summary.json) passed with the new client digest. The older button test originally stopped at its prior build pin. The explicit candidate digest enables this rerun while preserving the historical default.

## Reproduce

From a full checkout run `python -I -S -B game/qa/volleydelay_check.py`. Append `--port 5081` to compare the local process with the 24 world revisions and 67 client files. Use `--checkpoint volleydelay` for the two package builders. The build machine retains both ZIPs under `../ARDA-Verified-c38933a/` and the previous pair under `../ARDA-Verified-ec49cc5/`.

For new browser runs, use Playwright, Chrome and the extracted player. Give each test a fresh output folder. Replace PLAYER and SERVER with the extracted game and the directory holding the internal ZIP and verification report. The matching player receipt sits in the sibling player directory. Omit `--fixed` for the first three trials on the earlier client.

```text
python -B game/qa/volleydelay_keys.py PLAYER OUT/keys --fixed
python -B game/qa/volleydelay_keys.py PLAYER OUT/mouse --mouse --fixed
python -B game/qa/volleydelay_touch.py PLAYER OUT/touch --fixed
python -B game/qa/volleydelay_cancel.py PLAYER OUT/cancel
python -B game/qa/volleydelay_dispatch.py PLAYER SERVER OUT/dispatch
```

These are local checks with synthetic delays and Chrome touch emulation. Physical phone, external network, native Linux and physical speaker checks are still pending. Public distribution still needs artwork records, the founder's hosting details and production mail. No public deployment took place.

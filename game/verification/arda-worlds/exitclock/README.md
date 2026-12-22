# ARDA · Held fire and peer exit

December 22, Yerevan time · [View the measured timelines and 24 captures](index.html) · [Tested local build](../mapretry/README.md)

The [player](../mapretry/player.json) and [internal server](../mapretry/internal-server.json) are both from [fefb406afd9c](https://github.com/Davo1005/ARDA/commit/fefb406afd9c8c851a7f50d53cf88542a7260e94). This check adds instrumentation and evidence. The game, 30 second reservation policy, artwork, city stories, mode rules and stored sound choices are unchanged.

## Why a fourth request can appear

The [earlier concurrent run](../mapretry/after/fire-concurrent.json) logged four held requests, three confirmed shots and a transition to waiting. It did not record the exact time of the other player's Leave action or when the waiting packet reached the browser. We kept the original [two-shot regression](../mapretry/after/fire.json) and compared three exit timings on each team, first [alone](serial/leave/summary.json) and then [with concurrent rooms](joint/leave/summary.json).

| When the other player left | Requests | Confirmed on each client | Last playing magazine | Requests after waiting appeared |
|---|---:|---:|---:|---:|
| After the second shot | 2 | 2 | 10 | 0 |
| After the third shot | 3 | 3 | 9 | 0 |
| After the third shot with ordered delivery delayed | 4 | 3 | 9 | 0 |

Each row matched on both teams in both runs. The last case queues unmodified incoming messages in the firing player's tab, starting with the first ready state after shot three. The peer taps Leave. Once the waiting packet reaches the tab, we let the game process the preceding playing updates, then deliver the waiting update after the next held request. The other browser and server run normally.

In the concurrent cyan trial the peer tapped Leave at 964 ms. The waiting update arrived at 968 ms, the still-held input sent a fourth request at 992 ms, and the game received the waiting update at 998 ms. The two observers agreed on three shots and three cues. The test kept the finger down another 750 ms and checked again after release. We found no firing after the game entered waiting.

This reproduces the older counts under a controlled delay. The cause of the original timing difference remains unknown. Times use browser clocks relative to touch down. The chart uses the firing client's receipt times for confirmed shots. Remaining ammo comes from the last playing state. [While firing](joint/leave/cyan-queued-held.webp) · [After the exit](joint/leave/cyan-queued-waiting.webp)

## Scope, switches and delivery gaps

The four concurrent processes [overlapped for 12.311 seconds](joint/intervals.json). Their individual actions were independent.

* **Rapid switches** · Each [serial](serial/swap/summary.json) and [concurrent](joint/swap/summary.json) run exercised 24 trusted taps at 4× CPU throttling. Both clients saw eight shots and eight switches. No duplicate cues or stuck touches were detected. The longest observed interval since the last state at tap time was 64 ms alone and 58 ms concurrently.
* **AWP at 3×** · [Serial](serial/scope/summary.json) and [concurrent](joint/scope/summary.json) clients each confirmed three shots and one reload. The continuous listener recorded reload start and end. An intentionally late check made 141 ms and 140 ms after completion respectively saw only the completed reload. That explains how polling can miss a transient state. It cannot establish why the earlier wait for an advancing shot counter timed out.
* **Input age** · In a separate [controlled trial](gap.json) the client received no new state for more than 500 ms before a touch. Neither team sent a shot. We then delayed real outbound commands without modifying their contents. Commands already 154 and 155 ms behind the latest observed server time registered. Those 807 and 794 ms behind did not. The next fresh shot worked on both teams. The [verified sources](sources.json) use 500 ms for the client's pause and 650 ms for the server's input lifetime. Neither limit changed.
* **Reload and return** · The two earlier server timeouts occurred in slots 19 and 34. We retried those [one at a time](serial/handoff.json) and repeated the [17-room WSS matrix](joint/handoff.json) with 68 authenticated returns. Both clients agreed on ammunition and shot sequence at every checked step, including shot 32 in slot 19 and shot 44 in slot 34. The old failures did not recur. Preserve timing diagnostics if they recur during the freeze.

## World and package checks

A [fresh native run](worlds.json) matched the previous results for all 24 maps and both teams. It covered 384 starts, 3,072 races, 150 cover checks, 2,211,840 visibility samples, 2,368 bot visits and 384 pursuits. The six prior pursuit contacts remain. First-second travel from rest stayed at 5.40 m walking, 7.22 m sprinting, 2.85 m crouched and 8.52 m sprinting with the knife. Background and footstep audio stayed off by default. The [saved audio and rollback checks](../mapretry/recovery.json) still apply to this exact pair.

Chrome used emulated touch on Windows. The checks were confined to loopback. Physical low-memory hardware, independent off-site players, original art records, production mail, hosting details and public delivery remain open.

## Repeat

Run from the repository root with Python 3.10 or later. The offline check also validates the preceding package. Use the optional port for an installed local player.

```text
python -I -B game/qa/exitclock_check.py
python -I -B game/qa/exitclock_check.py --port 5081
```

Fresh runs require .NET 10, Chrome, Playwright and the existing WSS test dependencies. PLAYER is the unpacked player directory, RECEIPT its matching player.json and INTERNAL the internal-server directory containing the ZIP and verification.json. Use an unused destination for each command. The joint runner starts the three browser probes and the WSS matrix together. Logs remain in the local test folder. Only normalized reports and gameplay images are included here.

```text
python -B game/qa/exitclock_swap.py PLAYER RECEIPT swap
python -B game/qa/exitclock_scope.py PLAYER RECEIPT scope
python -B game/qa/exitclock_leave.py PLAYER RECEIPT leave
python -B game/qa/exitclock_gap.py PLAYER RECEIPT gap
python -B game/qa/exitclock_pair.py INTERNAL single.json
python -B game/qa/exitclock_joint.py PLAYER RECEIPT INTERNAL joint
```

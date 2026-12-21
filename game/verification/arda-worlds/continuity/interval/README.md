# Continuity · Return without losing the series

In Zone Control on Opal Viaduct the first round ended in a natural draw. Amber refreshed the page. While the seat was reserved, Cyan pressed Enter on the result card.

| Checkpoint | Roundtrip | Continuity |
| --- | --- | --- |
| 1 present, 1 reserved | [Next round](before-reserved.jpg) | [Waiting for return](after-reserved.jpg) |
| Enter while the seat is held | [Lost history, lobby waiting](before-attempt.jpg) | [Same result and one history entry](after-attempt.jpg) |
| Next start | [New match at round 1](before-continued.jpg) | [Same match at round 2](after-continued.jpg) |

On return, the button and keyboard hint change back to [Next round](after-restored.jpg) without a screen change. A separate [30-second expiry](timeout.json) restored [Play again](timeout-expired.jpg). The remaining player could [reopen the lobby](timeout-waiting.jpg). The guard applies to unfinished series. The existing rules for completed games and voluntary departures remain in effect. Both [old](before.json) and [new](after.json) records retain local screenshots and abbreviated observations. No account identifiers or session values were recorded.

The [16-seat loopback trials](rooms.json) used independent temporary profiles. Each room had 14 compressed connections and two plain connections. In both Casual and Gun Game, one player per team lost their transport mid-reload. We repeated the interruption with the other pair of connections. During each interruption the other 14 players moved and fired and each received at least 79 state messages. Returning seats kept their team, match, round, position in the roster, weapon and magazine counts. Sprint and reload stopped. Reloading again consumed exactly the missing rounds. All 16 readers observed the first shot after reload. The four pairs cover eight successful returns.

These tests model abrupt disconnects. They do not simulate internet packet loss or host outages. A separate [Ranked run](../ranked/README.md) checked server enforcement and ratings.

## Repeat

Use local Windows test publications with Chrome, Python Playwright, psutil and websockets 15.0.1. Each trial uses disposable local storage.

```text
python -B game/qa/continuity_interval.py BEFORE scratch before
python -B game/qa/continuity_interval.py AFTER scratch after
python -B game/qa/continuity_interval.py AFTER scratch timeout
python -B game/qa/continuity_load.py AFTER rooms.json
```

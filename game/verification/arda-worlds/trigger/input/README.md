# Trigger · Held input and magazine HUD

Holding Space or the left mouse button after pointer lock repeats fire only on an automatic weapon. The first unlocked click acquires the mouse. One tap still sends one command. A press that starts during cooldown may start repeating when the server reports ready. After an accepted shot, the next request requires a matching, newer server receipt, a ready weapon and the full local cadence. Late frames never bank extra shots.

## Two-player check

The [recorded trial](input.json) used two temporary Chrome profiles, separate loopback accounts and a private one-on-one room at Coil Market. A browser observer counted outgoing pulse commands and incoming authoritative snapshots on both seats. The game handled ordinary keyboard and mouse events including real pointer lock. The blur case dispatched a window event and the manual case clicked the Help control through the DOM.

| Action | Observed |
| --- | --- |
| Space hold and locked mouse hold | Three accepted shots each. Releasing stopped both. |
| Space tap and locked click | One accepted shot each. No extra shot on the click following mouse-up. |
| Unlock, reload, equip, manual, Escape and blur | One initial shot per trial. No continuation after returning to play. |
| Control crouch and Shift sprint | Two accepted shots each. The HUD also reported steady, moving and airborne. |
| Held sidearm and knife | One accepted sidearm shot. One knife command with the opponent out of reach and zero accepted uses. |
| Magazine exhausted | Four remaining shots, then silence. A fresh press caused one reload and no shot. |

Both clients saw 22 accepted rifle shots and one sidearm shot. The rifle finished with 14 of 36 rounds including reserve. Recorded intervals between automatic requests ranged from 237.1 to 275.3 ms at a 220 ms minimum. The trial measures loopback timings with a rendering client. Network load may change them. The server still owns all gameplay decisions.

The 33 module checks cover missing and stale receipts, cooldown, an eight-second gap, duplicate sources, player/slot/spawn changes, legacy packets, reload and empty states. At simulated 30, 60 and 144 Hz, no two requests came closer than the configured interval. The room check did not simulate loss or a live respawn.

## Readability

The hint distinguishes acquiring mouse look from firing. The reload control reads magazine, reserve, fire mode and current accuracy. Its accessible label spells out loaded and reserve counts. Automatic and single mode both fit at 320, 360, 568, 700 and 1120 CSS pixels without horizontal overflow. At 700 the existing strip wraps the reload text to a 106 px high button. The 320 and 1120 captures show the actual keyboard hints and magazine control.

![Narrow match controls](hud-320.png)
![Desktop match controls](hud-1120.png)

## Replay

From the repository root, run the offline verification with Python. Collection takes a published Windows server directory, starts a disposable loopback server using the existing QA helper and requires Chrome and Playwright. The output contains counts and timings, without account details or room credentials.

```sh
python -B game/qa/trigger_input.py verify
python -B game/qa/trigger_input.py --out .local-check/trigger-input/check collect .local-check/trigger-r1
```

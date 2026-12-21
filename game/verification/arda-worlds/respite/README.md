# Respite · 22 December 2026, Yerevan

[Compare the controls, AWP and knife frames](index.html) · [Player receipt](player.json) · [Internal server receipt](internal-server.json) · [Release plan](../../../../tasks/engineering/release-dec24.md)

Game commit [8ba28d5f7e31](https://github.com/Davo1005/ARDA/commit/8ba28d5f7e315491696dc7d1b95eabc815d40b42) changes the return controls in client.js, game-reconnect.js and yard.css. Both archives are available under `../ARDA-Verified-8ba28d5/` on the build machine. Use a fresh page to load this version.

## Cancelling a slow return

Previously the Return to game button became disabled while the browser checked identity. Leave room was still hidden. The player could only wait for the response or the timeout. The new **Cancel return** button lets the player stop the pending checks before the room socket opens. Cancellation clears the pending attempt, restores keyboard focus and keeps the seat proof available for another try. The server's 30 second hold continues from the original disconnection.

| Observation | [Before](cancel-start/summary.json) | [After](cancel-end/summary.json) |
|---|---:|---:|
| Seats with a working cancel action during the wait | 0/2 | 2/2 |
| Room sockets opened per player | 1 | 1 |
| Ammo on return, magazine and reserve | 11 and 24 | 11 and 24 |
| Unrequested actions | 0 | 0 |

Cyan used a 320 px viewport and Amber used 1360 px. We held delivery of the identity response in the page. The earlier build could resume only after that response arrived. In the new build each player cancelled and retried. We delivered a late success for Cyan and a simulated HTTP 401 for Amber after reconnection. Neither response displaced the new connection. The [repeated outage](outage/summary.json) also passed with ten failed account checks across two players.

## AWP and movement

In a [separate match](aim-return/summary.json) Chrome paused the actual identity request. Each actor had dropped the socket while crouching with the 3× optic raised. Both cancelled and the browser reported that request failed. Both returned to the same round with five rounds in the AWP and ten in reserve. The scope and crouch remained released. Both players saw the count drop to four after one deliberate shot. The observer confirmed the knife sprint started and stopped.

| Team | Before disconnect | After retry | Fresh aim | After sprint |
|---|---|---|---|---|
| Cyan | [Scoped](aim-return/cyan-held.jpg) | [AWP](aim-return/cyan-back.jpg) | [3×](aim-return/cyan-aim.jpg) | [Knife](aim-return/cyan-knife.jpg) |
| Amber | [Scoped](aim-return/amber-held.jpg) | [AWP](aim-return/amber-back.jpg) | [3×](aim-return/amber-aim.jpg) | [Knife](aim-return/amber-knife.jpg) |

## Real expiry

Two [prior trials](expiry-start/summary.json) and two [current trials](expiry-end/summary.json) held a valid account response until the reservation expired. The server clock and the eight second request timeout ran normally. The current measurements below use elapsed seconds from the disconnect.

| Seat after expiry | Click | Peer observed expiry | Response released | Outcome |
|---|---:|---:|---:|---|
| Open | 26.042 | 30.044 | 31.534 | Fresh seat on the original team, new round, M4A4 with 12 loaded and 24 in reserve |
| Taken | 26.048 | 30.041 | 31.519 | Return refused, reservation cleared and normal Play enabled. Joining worked after the replacement left. |

The new round correctly replaced the previous AWP. The candidate displayed the expected weapon in all 90 sampled frames.

## Small screens and storage

The [previous](narrow-start/summary.json) and [current](narrow-end/summary.json) packages both ran at 320 × 700 in desktop Chrome with touch enabled. Returning inside the same document worked with both localStorage and sessionStorage denied. We then let the hold expire, signed out, signed in again and joined the room. With storage enabled the lobby restored its draft automatically. With storage blocked the player had to tap Return to game on the account page, skip the opening and re-enter the code. The other player kept their seat. No horizontal overflow was detected. These are emulated dimensions. A physical phone is still needed.

## Package and match checks

* [Worlds](worlds.json) includes 24 maps, both teams, 384 starts, 384 bot pursuits, 3,072 races and 2,211,840 visibility samples. The six previous pursuit contacts remained. First-second travel from rest measured 5.40 m walking, 7.22 m sprinting, 2.85 m crouched and 8.52 m sprinting with the knife. Map revisions and authored locations are unchanged.
* [Seventeen firearm rooms](rooms.json) covered 1,332 shots and 102 reloads. The suite also checked [68 returns](handoff.json), [all 21 slots](equipment.json), [scope controls](scope/summary.json), [shot origins](launch/summary.json), [delayed input](delayed/summary.json) and [210 finishes](skins.json).
* [Local HTTPS](https.json), [local WSS](wss.json), [ten-profile Ranked recovery](recovery.json) and [both repeat builds](reproduced.json) passed. Background and footstep audio default to off. Saved choices persisted on the same origin with storage available. The [media inventory](media.json) and [release manifest](release.json) retain the prior images and audio.
* Public delivery remains pending founder hosting details, permissions, production mail and external network checks.

## Recheck

Run from the repository root with Python 3.10+. Use the optional port for the matching local player.

```text
python -I -B game/qa/respite_check.py
python -I -B game/qa/respite_check.py --port 5081
```

For new captures on Windows use .NET 10, Chrome, Playwright, an isolated unpacked player ZIP, its matching player.json and an unused directory for each output. Run the first three against both packages. The last two target Respite. Browser trials use throwaway loopback accounts.

```text
python -B game/qa/respite_cancel.py PLAYER RECEIPT CONTROLS
python -B game/qa/respite_expiry.py PLAYER RECEIPT EXPIRY
python -B game/qa/respite_narrow.py PLAYER RECEIPT PHONE
python -B game/qa/respite_scope.py PLAYER RECEIPT AIM
python -B game/qa/changeover_retry.py PLAYER RECEIPT OUTAGE --repeat
```

# ARDA · Room entry and delayed maps

December 22, Yerevan time · [Compare the captures](index.html) · [Previous package](../respite/README.md)

The [player](player.json) and [internal server](internal-server.json) were built from [728fa6ade146](https://github.com/Davo1005/ARDA/commit/728fa6ade1466f3ce489aefe028107776e3a9daa). Their ZIPs are local to the build machine in `../ARDA-Verified-728fa6a/`. The [manifest](release.json) pins the game connection policy and web files. The model and sound files in the [media inventory](media.json) match the previous build.

## A room that never opens

A server can seat a player before the browser processes the first welcome. Chrome made a real authenticated connection to a temporary room. We delayed delivery of the first messages to the game. A second browser observed occupancy independently.

| When welcome was delayed | [8ba28d5](welcome-start/summary.json) | [728fa6a](welcome-end/summary.json) |
|---|---|---|
| New join at 320 px, ten-second deadline | One seat held, retry blocked | Seat free, retry fired once |
| Return at 1360 px, ten-second deadline | The previous proof failed, retry blocked | Seat free, retry fired once |
| Leave room before the deadline | Button hidden | One Join and one Return both freed the seat |

The older browser sent an empty close. On the new build the open socket sends a deliberate Leave. Play regains focus and the user can immediately join again. Delivering saved messages from the abandoned socket after the retry left the new player, ammunition and controls intact. In a separate three-player test, leaving a stalled second room preserved the original room's reservation. Returning there restored the round with 11 rounds loaded. The next shot left 10.

Other failures occur at different points in the connection.

* **Before WebSocket upgrade** a loopback listener withheld the handshake for ten seconds. A new join occupied no seat. A returning player could still reclaim the previous seat within its original deadline. Compare [before](pending-start/summary.json) and [after](pending-end/summary.json).
* **During account checks** both players could [cancel and retry](cancel-end/summary.json). A [separate outage](outage/summary.json) injected ten account failures and ended with both players back in game.
* **While closing** the server now honors an explicit Leave even if the send loop ends first. A single preview run had an unexpected hold. Its cause was inconclusive. In the controlled [previous](close-start/summary.json) and [current](close-end/summary.json) runs, each build freed all 90 deliberate exits and allowed all six unexpected exits to return. The separate .NET check exercises 32 decisions, including the ordering that is hard to force over a live connection.

## Changing maps while a response is pending

The other player fired in Depot. The waiting player left during the arena fetch, then both joined a new room. We delivered the old Depot response after the fetch was cancelled. The current arena retained focus and the M4A4 Cable Crossing finish. Neither browser replayed the earlier shot. A fresh shot took the active player's magazine from 12 to 11. Both players agreed.

| Team | Destination | Before the old response | After the response and a new shot |
|---|---|---|---|
| Cyan | Yerevan | [Station](arena-end/cyan-before.webp) | [Station](arena-end/cyan-after.webp) |
| Amber | Cape Town | [New room](arena-end/amber-before.webp) | [New room](arena-end/amber-after.webp) |

Both the [earlier](arena-start/summary.json) and [current](arena-end/summary.json) map tests passed. The latter checked 226 frames across both clients. In [another session](aim-return/summary.json), both players returned with their AWP, crouch released and scope lowered. Each raised the 3× optic, fired once and sprinted with the knife.

## Gameplay and recovery

* [Both teams on all 24 maps](worlds.json) completed 384 starts, 3,072 races, 150 cover checks and 384 bot pursuits. No spawn was exposed. The six prior pursuit contacts remained. The visibility test sampled 2,211,840 lines of sight. First-second travel from rest was 5.40 m walking, 7.22 m sprinting, 2.85 m crouched and 8.52 m sprinting with the knife.
* [Seventeen firearm rooms](rooms.json) recorded 1,332 shots and 102 reloads. We checked [68 returns](handoff.json), [21 slots](equipment.json), [210 finishes](skins.json), [scope controls](scope/summary.json), [shot origins](launch/summary.json) and [delayed input](delayed/summary.json).
* The first sprint and reload run stopped on a lateral travel assertion. A cyan player slid along the Depot cover boundary at z = −6.30 m. The [complete repeat](ready/summary.json) used the same binary, script and threshold and passed all 34 reloads, 34 blocked early inputs and 88 accepted shots. The timing of this route can vary.
* [Loopback HTTPS](https.json) and [WSS](wss.json) included concurrent rooms and interrupted reloads. [Three isolated restores](recovery.json) verified ten Ranked profiles. Background and footstep sounds start off. Saved choices persisted on the same origin when storage was available.
* [Repeat builds](reproduced.json) reproduced both archives byte for byte. The checks ran on the build machine. External multiplayer, a physical low-memory phone, distribution permissions, founder hosting and production mail still need verification. No public deployment took place.

## Repeat the checks

From the repository root, use Python 3.10 or later. Omit the port for the offline check. The live check expects the matching local player.

```text
python -I -B game/qa/switchyard_check.py
python -I -B game/qa/switchyard_check.py --port 5081
```

For new trials on Windows use .NET 10, Playwright and Chrome. Replace PLAYER with the absolute path to an isolated unpacked player ZIP. Use its matching player.json for RECEIPT and a different unused output directory per command. The browser checks use temporary loopback accounts. The .NET decision check targets the current server DLL. Run each browser command on the previous and current packages.

```text
dotnet run --project game/qa/SwitchyardCloseChecks/SwitchyardCloseChecks.csproj -c Release -p:GameDir=PLAYER
python -B game/qa/switchyard_welcome.py PLAYER RECEIPT WELCOME
python -B game/qa/switchyard_pending.py PLAYER RECEIPT PENDING
python -B game/qa/switchyard_arena.py PLAYER RECEIPT ARENA
python -B game/qa/switchyard_close.py PLAYER RECEIPT CLOSE
```

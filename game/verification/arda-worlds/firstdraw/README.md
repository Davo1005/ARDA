# ARDA · FAMAS and immediate reloads

December 22, Yerevan · [Compare game frames](index.html) · [Game ea4a13c7266b](https://github.com/Davo1005/ARDA/commit/ea4a13c7266b9e54e49469f329186aecb48e0800) · [Previous build](../lockstep/README.md)

## What players see

The [FAMAS](../../../work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/bases/famas.js) has a higher cheek rest, a recessed sling slot, a layered sight channel, scalloped fore-end and slanted steel magazine. Warm highlights pick out wear on the edges. The left glove now reaches back to the magazine and follows it out and in. The base model changed from 1,391 to 1,720 faces, including 74 that move with the magazine. Slot 29 keeps its grip, muzzle, 15-round capacity, 210 ms cadence and 1,270 ms reload.

| Scene | Previous build | Current build |
|---|---|---|
| Profile | [Base](opening/prior/art/profile-0.webp) | [Base](opening/current/art/profile-0.webp) |
| First person | [Cyan](opening/prior/art/cyan.webp) · [Amber](opening/prior/art/amber.webp) | [Cyan](opening/current/art/cyan.webp) · [Amber](opening/current/art/amber.webp) |
| Yerevan | [Ready](opening/prior/famas/cyan-held.webp) · [Reload](opening/prior/famas/cyan-out.webp) | [Ready](opening/current/famas/cyan-held.webp) · [Reload](opening/current/famas/cyan-out.webp) |
| Interruption | [Knife](opening/prior/famas/amber-knife.webp) | [Knife](opening/current/famas/amber-knife.webp) · [Return](opening/current/famas/amber-restored.webp) |
| M4A4 after first shot | [Button available again](opening/prior/mouse/cyan-duplicate.webp) | [Button waiting for confirmation](opening/current/mouse/cyan-duplicate.webp) |

* [Both teams in Yerevan](opening/current/famas/summary.json) fired six times, interrupted one reload each by switching to the knife and completed one each. The interrupted reload left 13 loaded and 30 in reserve. After a full reload the count was 15 and 28. At 1087 × 537 the glove and lower edge obscure much of the magazine. The motion is more visible in the [full-size hand study](opening/current/art/29-31-actual.png).
* [All 11 appearances](opening/current/art/summary.json) matched their reference renders in both teams at two scales. The [worker](reload/current/worker.json) matched the direct renderer on 396 individual layers across AWP, AUG and FAMAS. [Walking, crouching and sprinting](actions.json) covered 2,340 frames, 2,052 with separate hand, weapon and magazine layers, with no exposed crop edge.

## Reload commands

The client permits an early reload after firing a ready weapon from a full magazine. Before the fix, the shot receipt could enable Reload again while the server was already reloading. A normal reload from a partial magazine also left the button enabled. The [client](../../../work/full-game/PrismYard.Server/wwwroot/client.js) disables the button when a request goes out and keeps it disabled through intermediate shot updates. A fresh update after 500 ms allows a retry if no reload began. A new phase, round, spawn or equipped weapon resets the guard. The server still owns all ammo counts.

| Two-client test | Extra requests before | Extra requests now |
|---|---:|---:|
| [Mouse and R](opening/current/mouse/summary.json) with held input and split receipts | [8](opening/prior/mouse/summary.json) | 0 |
| [Touch](opening/current/touch/summary.json) with early and regular reloads | [4](opening/prior/touch/summary.json) | 0 |

Both versions transferred ammo only once per accepted reload. The desktop run dropped from 14 requests to six for six reloads. Early touch requests reached the client send path 71 and 108 ms after Fire. Two deliberately discarded attempts recovered on fresh taps after 726 and 727 ms. Stale releases triggered no additional reloads.

## Responsiveness and release checks

[Fast swaps](opening/current/swap/summary.json) exercised AWP, AUG, AK-47 and FAMAS with a 2 GB browser memory hint. This changes the reported memory value and does not cap actual memory. The passing run checked 12 worker-prepared hands and 12 synchronous fallbacks across both teams. All 24 first frames matched the requested weapon. Eight shots, eight reloads and four moving shots passed across 953 frames.

[Initial timing observations](initial-observations.json) are retained separately because the failing tests stopped before saving complete reports. Under concurrent load two four-switch sequences took 1,224 ms with preparation and 972 ms with workers blocked. The test requires less than 800 ms between the first and fourth server timestamps. The [previous run](opening/prior/swap/summary.json) took 211–291 ms. The repeat on this build took 233–309 ms. These figures include command delivery and waiting for each switch. At freeze, measure input, receipt and first draw separately on a real phone and a controlled desktop.

One tab-return observation had a raw muzzle age of −3 ms. Rendering clamps negative trace ages to zero. The [repeat](magazine/current/tabs/summary.json) passed the original timing checks with four fresh peer traces and no late effects. A separate camera test initially recorded only one of two pointer presses inside the reconnect button. The test now waits for the disabled button to settle before targeting it again. Two consecutive runs passed on both teams with [zero camera drift](camera/summary.json).

* [24 worlds](worlds.json) ran with both teams. Of 2,211,840 moving sight samples, 596,772 had visibility. No spawn seats were exposed. Fixed visits had no wall contact. The six earlier bot chase contacts remain. [Movement](movement.json) matched 7,680 trajectories and 80 corner cases.
* [17 firearm rooms](rooms.json) covered 1,332 shots and 102 reloads. [Authenticated returns](handoff.json) covered 68 seat transfers. [Local HTTPS and WSS](wss.json) and two simultaneous 8v8 rooms ran on the [player](twoplayer.json) and [internal server](twoserver.json). The 64 cover runs had 64 contacts, zero unmatched frames and a peak server gap of 104 ms. Ordered delivery peaked at 128 ms.
* Both teams ran all five modes. Gun Game promotions, replay, rewards, stale inputs, touch, [audio choices](audio/summary.json) and profile recovery were retested. Background audio and footsteps stay off until selected. The room and browser tests ran on a single Windows host.

## Local packages

The [file comparison](comparison.json) limits web changes to five modules and their compressed copies. [Both ZIPs rebuilt identically](reproduced.json). [Rollback](recovery.json) used isolated profiles.

| Package | SHA-256 |
|---|---|
| [Local player](player.json) | `32a39ae0c35c97ffb2e53b26b4b5db12ae953822626c1552d0c7c1094824167b` |
| [Internal server](internal-server.json) | `1dc7ecf3cf1ea5a49f98fd53cc030970a0a23210b97319efd317b62c12b7c1f0` |

Public delivery awaits founder-provided hosting, address, mail service and access, distribution clearance and independent external WSS testing. Native Linux, physical phones and speaker checks remain open. Follow the [December 23 freeze and December 24 release plan](../../../../tasks/engineering/release-dec24.md).

## Repeat

Use Python 3.10 or later in a full checkout. The evidence verifier runs offline. Live capture uses a clean extraction, .NET 10, Chrome, Playwright, psutil and websockets 15. Choose a fresh output path.

```powershell
python -I -S -B game/qa/firstdraw_check.py
python -I -S -B game/qa/firstdraw_check.py --port 5081
python -I -S -B game/qa/firstdraw_check.py --port 5080
$game = ".local-check/firstdraw/player"
$receipt = "game/verification/arda-worlds/firstdraw/player.json"
$out = ".local-check/firstdraw-repeat"
New-Item -ItemType Directory -Path $out
python -B game/qa/mixedfire_art.py $game $receipt "$out/aug-art" --aug
python -B game/qa/mixedfire_art.py $game $receipt "$out/awp-art" --awp
python -B game/qa/mixedfire_art.py $game $receipt "$out/famas-art" --famas
python -B game/qa/lockstep_worker.py $game $receipt "$out/awp-art/summary.json" "$out/aug-art/summary.json" "$out/worker.json" --famas "$out/famas-art/summary.json"
python -B game/qa/lockstep_inputs.py $game $receipt "$out/actions.json" --famas
foreach ($case in "famas","swap","touch","mouse") {
    python -B "game/qa/firstdraw_$case.py" $game $receipt "$out/$case"
    if ($LASTEXITCODE) { throw "Failed $case" }
}
```

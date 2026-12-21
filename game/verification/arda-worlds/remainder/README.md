# Remainder · ARDA firearm review

December 22, 2026 in Yerevan. [Open the 3D viewer](index.html) · [Earlier catalog](before.png) · [New viewer](after.png) · [Private match checks](rooms.json)

![AK-47 shown from the rear quarter in the local viewer](turn.png)

Open `game/verification/arda-worlds/remainder/index.html` from a local checkout in Chrome. Select a weapon and finish, drag or use the arrow keys to rotate, and use **+** to zoom. Toggle **Տեղաշարժ** or hold Shift while dragging to move the enlarged model. Home resets the view. The lower section links to actual game captures. Use the selector under the model to compare the AK-47, AWP and M4A4 during a reload. These pictures show the equipment used during each test.

This is a separate review tool. The verified [Anchor player and internal server](../anchor/README.md) remain on [ec8e059ea8d0](https://github.com/Davo1005/ARDA/commit/ec8e059ea8d01cf5046cc7fa6f1d727abb5cfa12). Gameplay, timing, profiles and audio settings are unchanged. Hosting, domain, production mail, asset approvals, real devices and two external players remain outstanding. All live traffic in this review stayed on loopback.

## What was checked

The exporter reads the original ARDA vertices, faces and materials through the verified player's `getEconomyProp`. It shares repeated points and polygons across the eleven variants of each firearm, rounds positions to six decimal places and packages the geometry locally. The viewer uses its own WebGL 2 lighting and depth shading. The [previous catalog](../ratchet/index.html) supplies thumbnails and the fallback when WebGL 2 or gzip decompression is unavailable.

[Chrome](viewer.json) rendered 187 distinct frames with no edge clipping in the starting view. The test also rotated every model to two steep angles, checked keyboard and pointer control, zoom, pan and reset, decoded 66 linked captures and checked widths from 320 to 1366 pixels. The test repeated with WebGL disabled. Thirty-four pictures show the two teams selecting every firearm. Sixteen show the AWP, eight the AK-47 and eight the [previous M4A4 test](../beacon/README.md).

| Private match | Actions | Observed result |
|---|---|---|
| [Equipment switch](rooms.json) | Two seats for each of 17 firearms. Interrupt the third reload by switching away and back. Retry the two old commands after switching. | 1,332 accepted shots. 34 canceled reloads, 68 ignored stale commands, 34 successful partial transfers and 68 dry presses. No hits on either seat. |
| [Seat recovery](handoff.json) | Repeat with another 17 rooms. Disconnect each player once during a pending transfer and once after it commits. Keep the other client present. | 68 same-seat returns with fresh proofs. For each weapon one interrupted seat returned immediately and the other after the canceled deadline. Both peers agreed through another 1,332 shots. |
| [AK-47](trigger/summary.json) | Hold the trigger across depletion, interrupt the last reload, return and finish. | Both browsers saw 2+8 remain after cancellation, then 10+0. Each seat fired 36 times. No repeat shot after depletion. |
| [AWP](scope/summary.json) | Interrupt with 895 ms of 1,780 ms remaining while holding Fire. Rejoin, aim at 3× and reload. | Both seats returned at 0+3, reached 3+0 once and finished with 15 accepted shots and one dry cue each. |
| [5v5 and 8v8](wss.json) | Two controls, two sets of 64 Chrome returns and four sets of four interrupted reloads overlapping six 8v8 inventories. | All six rooms reached 36 volleys with all 16 peers in agreement, 3,456 shots in total. |

The upper counters in the viewer use the Gyumri WSS run. The separate Chrome scenes used other starting inventories. For example, Gyumri's AK-47 had 3+6 left. In Yerevan it had 2+8. Each run conserved the same total of 36.

[All 24 maps](worlds.json) matched the previous run apart from timing. Checks covered 384 protected starts, 3,072 races, 2,211,840 moving sight samples, [364 cover views](cover.json), 2,368 fixed bot visits and 384 pursuits. The six previous pursuit contacts remained. The fixed visits had none. First-second travel matched for walk, sprint, crouch and knife sprint. [All 21 slots per team](equipment.json), [four compact modes](after/modes.json), [Ranked](after/ranked.json), [24 viewport turns](after/rotate.json), [sound preferences](sound/summary.json) and [weapon changes](auto/summary.json) passed.

## Repeat

The first command uses standard Python. Omit the port for offline verification. The live runs require Chrome, Python Playwright, websockets, a trusted [extraction](../anchor/README.md) and a fresh output directory. The private WSS runs also require OpenSSL 3 or Git for Windows. Use the existing [map and movement procedure](../anchor/README.md) and [full room procedure](../beacon/README.md) with the same Anchor receipts.

```powershell
python -I -B game/qa/remainder_check.py --port 5081
$server='../ARDA-Verified-ec8e059/internal-server'
$game='.local-check/anchor-final/player'
$receipt='game/verification/arda-worlds/anchor/player.json'
$out='.local-check/remainder-repeat'
python -B game/qa/remainder_rooms.py $server "$out/rooms.json" --checkpoint anchor
python -B game/qa/remainder_handoff.py $server "$out/handoff.json"
python -B game/qa/remainder_trigger.py $game "$out/trigger" --receipt $receipt
python -B game/qa/remainder_scope.py $game "$out/scope" --receipt $receipt
python -B game/qa/remainder_models.py $game "$out/models.js" --receipt $receipt
python -B game/qa/remainder_view.py "$out/view.json"
```

The last command checks the viewer in the checkout. The preceding export writes a fresh model file separately. The [release plan](../../../../tasks/engineering/release-dec24.md) and [city queue](../../../../tasks/engineering/city-exploration.md) track the remaining work.

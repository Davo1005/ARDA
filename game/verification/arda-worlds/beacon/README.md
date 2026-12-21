# Beacon · Last magazine and browser recovery

December 21, 2026, Yerevan. [Inspect 20 browser captures and 40 synchronized room states](index.html) · [Weapon gallery](../ratchet/index.html) · [Verified player](../anchor/README.md).

The local game stays on [ec8e059ea8d0](https://github.com/Davo1005/ARDA/commit/ec8e059ea8d01cf5046cc7fa6f1d727abb5cfa12). The change is in the QA driver. The local player and internal server archives rebuilt from clean Git match [both saved ZIPs](rebuild.json) byte for byte with .NET SDK 10.0.302. Their shared server digest starts with `33621f564e4c`. Ports 5080 and 5081 still serve the verified player. No public deployment occurred.

## Why the full room timed out

Each M4A4 starts with 12 rounds in the magazine and 24 in reserve. The test requests a reload when three remain. In the third transfer only six rounds are available.

| Shots per player | Before | After | Reserve after |
|---:|---:|---:|---:|
| 9 | 3 | 12 | 15 |
| 18 | 3 | 12 | 6 |
| 27 | 3 | 9 | 0 |
| 36 | 0 | 0 | 0 |

The historic Anchor log records the failing call and lacks ammunition counters. We reproduced the same failure path with the [archived driver](original.json), real Chrome returns and the same server package. We let 64 returns finish, then delayed reporting their completion until 18 seconds so the other room could reach volley 27. The first reader timed out waiting for 12. Its last snapshot showed all 16 players ready with 9 and no reserve. [Independent observation](partial.json) across all peers recorded 3,872 frames over the old 12-second window. None showed 12 rounds after the third reload.

The [corrected driver](corrected.json) ran the same controlled delay with ordinary scheduling, finished all 576 shots and recorded 9+0 on all peers. The 12-second window, identical snapshot comparison, one uncompressed peer and 15 compressed peers remain in place. The check now conserves magazine plus reserve plus accepted shots on every synchronized action. It skips reloads with no reserve.

* [Ordinary runs](wss.json) include two controls with full 5v5 and 8v8 rooms, two Chrome return sessions and four interrupted reload sessions. The six concurrent rooms accepted 1,664 shots.
* [Six inventory runs](exhaust.json) use the same two control records and six independent 8v8 rooms. Each continued after the other room finished, through 36 volleys and 576 shots. That adds 3,456 shots. Across both groups the concurrent Yerevan sessions exercised 256 Chrome returns and 32 interrupted reloads. The longest common snapshot wait was 1,398.72 ms. The largest gap between server timestamps for one reader was 89 ms. The largest span from the oldest frame read through the match was 1,660 ms, including the reload interval. These timings measure local execution.
* Each timeline contains the ready state, a row per volley and a row per completed reload. The room summary retains the two initial handshake snapshots. The [interactive page](index.html) uses the first full Chrome run for its 8v8 slider. The pictures come from separate two-player Yerevan games. Open the page from a checkout with no web server. All 20 pictures and 40 slider positions worked at 320×568, 568×320 and 1280×900.

## Player and world checks

* [Two browser players](magazine/summary.json) agreed on all 36 shots, three transfers and a dry tap per team. R and Space with an empty inventory left the shot count at 36. The HUD showed 9/12 and +0 after the last transfer.
* [Six 740 ms renderer stalls](input/summary.json) and a [second run](repeat.json) covered sprint with held fire, crouch with a queued release and a single queued press on both teams. Input can coast until server expiry during a stall. After recovery, no motion or firing stayed latched and every new press fired once. Repeated screenshots were retained locally. [Delayed weapon changes](auto/summary.json), [sound preferences](sound/summary.json), [touch](touch.json), [aiming](after/score.json), [seat returns](rejoin.json) and [HTTPS reload timing](https.json) passed.
* [Four modes](after/modes.json) passed 84 compact checks and [Ranked 5v5](after/ranked.json) passed 12. [24 viewport turns](after/rotate.json) kept the sight and controls clear. [All 21 slots on each team](equipment.json) passed selection and observer checks.
* [24 maps](worlds.json) match the prior run except execution and mesh build times. Across 384 starts no spawn was exposed. Fixed bot visits had no wall contacts. The 384 pursuit runs retained the six known contacts. [364 cover views](cover.json), 3,072 races and 2,211,840 moving sight samples matched. First-second distances in metres were 5.40 walking, 7.22 sprinting, 2.85 crouching and 8.52 sprinting with a knife.

## Repeat from the repository root

The offline check uses standard Python. Omit the port to skip the running game. The live probes require Chrome, Python Playwright, websockets and the trusted [Anchor pair and extracted player](../anchor/README.md). Use a fresh output directory. The original regression command succeeds only when it reproduces the known archived failure and verifies the snapshot. It reads three pinned QA sources from the local Git history.

```powershell
python -I -B game/qa/beacon_check.py --port 5081
$pair='../ARDA-Verified-ec8e059'
$game='.local-check/anchor-final/player'
$out='.local-check/beacon-repeat'
$server="$pair/internal-server"
python -B game/qa/beacon_delay.py $server "$out/original.json" --original
python -B game/qa/beacon_delay.py $server "$out/corrected.json"
python -B game/qa/crossing_wss.py $server "$out/control.json" --checkpoint anchor
python -B game/qa/handback_wss.py $server "$out/chrome.json" --checkpoint anchor --browser --exhaust
python -B game/qa/handback_wss.py $server "$out/reload.json" --checkpoint anchor --exhaust
python -B game/qa/beacon_input.py $game "$out/input" --receipt "$pair/player/verification.json"
python -B game/qa/beacon_magazine.py $game "$out/magazine" --receipt "$pair/player/verification.json"
$rev='ec8e059ea8d01cf5046cc7fa6f1d727abb5cfa12'
python -I -B game/qa/verify_web_package.py --commit $rev --checkpoint anchor --out "$out/player"
python -B game/qa/dispatch_stage.py --commit $rev --checkpoint anchor --out "$out/internal-server"
python -I -B game/qa/beacon_rebuild.py "$out/rebuilt.json" --previous $pair --rebuilt $out --checkpoint anchor
```

Omit `--exhaust` for the normal completion boundary. The public site still needs the founder's hosting, domain, access, persistent storage and production mail, asset clearance and external HTTPS/WSS checks. Physical phone testing remains open. Keep [the December plan](../../../../tasks/engineering/release-dec24.md) and [city queue](../../../../tasks/engineering/city-exploration.md) together.

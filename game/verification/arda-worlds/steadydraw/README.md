# Steadydraw · ARDA · 21 December 2026

[Compare captures](index.html) · [Phone layouts](after/comparison.webp) · [Player](player.json) · [Internal server](internal-server.json)

## Reloads during a slowdown

The hand advances between server snapshots. If the next packet arrived late, the old client could move the hand back to an earlier pose and pull the magazine out a second time. The new client holds the furthest drawn position for that reload until the server catches up. Cancelling, disconnecting, respawning or changing player, slot or reload clears the limit. The server still decides when the weapon is ready.

* Four private two-player rooms tested M4A4 and AK-47 on both teams. After a real return and one shot, the replay increased incoming delay from 160 to 1,000 ms midway through a reload. Packet order and content stayed intact. [All four earlier trials](before/delays.json) showed a second magazine movement. [All four current trials](after/delays.json) showed one. The clients agreed on 12 loaded, 23 reserve and one completion. The precise timing of the original Foyer failure was unavailable.
* [Controlled clocks](after/timing.json) also reproduced the reversal on [Foyer](before/timing.json) with shorter delays. All four jitter cases passed on Steadydraw, 12 controls were unchanged and 96 reset checks matched fresh poses. [Knife interruptions](after/rejoin.webp), [moving fire](after/paired.webp) and the [3× scope](after/aim.webp) passed.

## Screen rotation

[Earlier](before/touch.json) and [current](after/touch.json) Chrome touch replays covered each team, return hints with a different image size, and changing a finish while the seat was held. Six of eight earlier layouts clipped controls or the score. Both landscape users had to scroll to fire. All eight corrected returns kept the right weapon, scoreboard and buttons visible. [Eight more returns](compact.json) covered smaller screens. The five sizes were 320 × 568, 568 × 320, 360 × 780, 780 × 360 and 1360 × 900. Each player opened and closed the rack, fired once and completed one reload confirmed by the other player. Fire and Reload are at least 48 CSS pixels tall in the four small layouts. These tests use emulation. Physical phones and rotating mid-fight still need coverage.

## Regression and delivery

Both teams passed [24 maps](worlds.json), 384 starts, 3,072 races, 30 bot rooms, 384 pursuits, 2,211,840 visibility samples and [364 cover views](cover.json). Six previous pursuit contacts remain. [Secure loopback rooms](wss.json) passed 5v5 and 8v8, 128 Chrome returns during 544 shots and 16 interrupted reloads during 1,136 shots. [Local mail](https.json), 256 upgrades, 210 finishes, 1,122 foreground samples and [sound preferences](ordinary.json) passed. Steps and ambience start off.

The clean pair comes from `b85355b59d151242d0f97f91dfe5db9f034dd105`. All 3,153 player files matched the archive. Both running loopback ports served 1,253 matching web assets. The internal server served 1,248. Keep the internal ZIP private. Public hosting, URL, access, mail and [distribution clearance](media.json) remain open. No public deployment.

## Reproduce

From the repository root, use Python 3.10 or newer with assertions. The tracked check uses the standard library. Omit the port for offline use. New captures require the .NET 10 SDK, Chrome, Playwright, Python websockets 15, Pillow, OpenSSL and Node 22.6 or newer. The paths below assume both player ZIPs are extracted, the internal ZIP and matching receipt are together and the output paths are new.

```powershell
python -I -B game/qa/steadydraw_check.py --port 5081
node game/qa/firearm_portraits.mjs
$rev='b85355b59d151242d0f97f91dfe5db9f034dd105'
python -I -B game/qa/verify_web_package.py --commit $rev --checkpoint steadydraw
python -B game/qa/dispatch_stage.py --commit $rev --checkpoint steadydraw --out .local-check/steadydraw-rebuild
$old='.local-check/foyer/player'
$game='.local-check/steadydraw/player'
$server='../ARDA-Verified-b85355b/internal-server'
$receipts='game/verification/arda-worlds/steadydraw'
$last='game/verification/arda-worlds/foyer'
python -B game/qa/turnback_rejoin.py $old .local-check/slow-old --receipt "$last/player.json" --baseline
python -B game/qa/turnback_rejoin.py $game .local-check/slow-new --receipt "$receipts/player.json"
python -B game/qa/turnback_timing.py $old .local-check/poses-old.json --reference
python -B game/qa/turnback_timing.py $game .local-check/poses-new.json --compare .local-check/poses-old.json
python -B game/qa/turnback_room.py $old .local-check/touch-old --receipt "$last/player.json"
python -B game/qa/turnback_room.py $game .local-check/touch-new --receipt "$receipts/player.json" --before .local-check/touch-old --fit
python -B game/qa/turnback_room.py $game .local-check/touch-small --receipt "$receipts/player.json" --compact --fit
python -B game/qa/quickdraw_rejoin.py $game .local-check/knife-delay --receipt "$receipts/player.json"
python -B game/qa/stride_movement.py .local-check/foldsignal-r3 $game .local-check/steadydraw-moves --candidate-release "$receipts/release.json"
python -B game/qa/roundtrip_chase.py .local-check/safestop-final/zip-fresh/game $game .local-check/steadydraw-chase
```

Use the [Foyer instructions](../foyer/README.md) for the remaining tests with this build's paths and checkpoint. Run the two-player tests on isolated data. Keep test accounts and mail out of Git.

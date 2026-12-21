# Foyer · ARDA · 21 December 2026

[Compare nine first frames](index.html) · [Contact sheet](after/comparison.webp) · [Before](before/room.json) · [After](after/room.json)

## Returning to a running match

The browser prepares the weapon while the lobby is open. A returning tab remembers the slot, finish and image size alongside the team already on file. The join request omits this hint. The current player state determines the displayed weapon. A mismatch, slow reply or blocked worker takes the direct drawing path. The game never waits for preparation. No server, map, weapon art, combat or audio rules changed.

On Breakwater, two Chrome players returned with M4A4, AK-47, Galil AR and R8 Revolver. The same round, seats, ammunition and sound settings survived all eight returns. One additional direct join used M4A4. The previous build had zero matching images prepared before the first draw. Foyer had nine. The submitted weapon pixels matched in all nine cases, including a [separate run without workers](blocked.json).

| Browser measurement | Turnstile | Foyer |
|---|---:|---:|
| First playing state to end of frame rendering, median of eight returns | 153.05 ms | 63.60 ms |
| Weapon preparation within that frame, median | 77.00 ms | 0.10 ms |
| First state to next animation callback, median | 156.05 ms | 67.95 ms |
| Direct join, first state to end of rendering, one trial | 204.90 ms | 107.30 ms |
| First uncached draw at 720, median of 16 fresh pages | 78.60 ms | 48.70 ms |
| First uncached draw at 512, median of 16 fresh pages | 64.60 ms | 32.90 ms |

These are local browser timings. Network time before the first snapshot and physical display latency are outside the measurement. The direct path can still exceed a 60 Hz frame. The [uncached comparison](after/raster.json) matched all 128 surfaces, projected frames and muzzle locations against [Turnstile](before/raster.json). [Transfer checks](entry.json) matched 168 images across 21 slots, two teams, two sizes and both standard and painted versions. The [finish matrix](skins.json) retained all 210 finishes.

## Multiplayer and movement

* [Room and queue](wss.json) covered 5v5 and 8v8, 128 Chrome returns overlapping 464 shots and 16 interrupted reloads during 1,136 shots. [256 private HTTP upgrades](loop.json) completed. [Two local HTTPS sign-ins](https.json) exercised both confirmation paths.
* One run alongside other heavy checks failed the expected draw order during a 160 ms delayed reload replay. The original transition list was lost. [One rerun](rejoin.json) and [two](repeat1.json) [concurrent reruns](repeat2.json) matched all 24 sequences. The cause is open. The replay now records surface IDs, ammo state, frame and packet counters on mismatch. A [fourth run with tracing](diagnostic.json) passed eight more cases. Retest under load before the freeze. [Moving shots](after/paired.webp), [rifle reloads](after/rejoin.webp) and [3× scope](after/aim.webp) passed. Footsteps and ambience stayed off by default and enabled preferences survived rejoining.
* [All 24 maps](worlds.json) covered both teams, 384 starts, 3,072 races, 30 bot rooms, 384 pursuits and 2,211,840 moving visibility samples. The six previous pursuit contacts remain. No spawn seat was exposed. All [364 cover views](cover.json) and movement speeds matched.

## Packages

The [player](player.json) and [internal server](internal-server.json) came from `e4ff7d940d72e3a00e24073738e7c9f315f2f809`. Archives and receipts are in `../ARDA-Verified-e4ff7d9/` on the build machine. All 3,153 player files matched. Both local ports served all 1,253 web files. The internal package served 1,248. Hosting, URL, mail, access and [media clearance](media.json) remain open. No public deployment.

## Reproduce

From the repository root, use Python 3.10 or newer with assertions. The tracked check uses the standard library. Omit the port for offline use. New captures require the .NET 10 SDK, Chrome, Playwright, Python websockets 15, Pillow, OpenSSL and Node 22.6 or newer. The paths below assume both player ZIPs are extracted, the internal ZIP and matching receipt are together and the output paths are new.

```powershell
python -I -B game/qa/foyer_check.py --port 5081
node game/qa/firearm_portraits.mjs
$rev='e4ff7d940d72e3a00e24073738e7c9f315f2f809'
python -I -B game/qa/verify_web_package.py --commit $rev --checkpoint foyer
python -B game/qa/dispatch_stage.py --commit $rev --checkpoint foyer --out .local-check/foyer-rebuild
$old='.local-check/turnstile/player'
$game='.local-check/foyer/player'
$server='../ARDA-Verified-e4ff7d9/internal-server'
$receipts='game/verification/arda-worlds/foyer'
$last='game/verification/arda-worlds/turnstile'
python -B game/qa/foyer_room.py $old .local-check/before --receipt "$last/player.json"
python -B game/qa/foyer_room.py $game .local-check/after --receipt "$receipts/player.json" --before .local-check/before
python -B game/qa/foyer_room.py $game .local-check/blocked --blocked --receipt "$receipts/player.json" --before .local-check/before
python -B game/qa/foyer_entry.py $game .local-check/entry.json
python -B game/qa/foyer_raster.py $old .local-check/raster-before
python -B game/qa/foyer_raster.py $game .local-check/raster-after --compare .local-check/raster-before
python -B game/qa/quickdraw_matrix.py $game .local-check/draw
python -B game/qa/quickdraw_matrix.py $game .local-check/prepared --prepared --compare .local-check/draw
python -B game/qa/quickdraw_matrix.py $game .local-check/paints --finishes
python -B game/qa/quickdraw_cache.py $game .local-check/races.json
python -B game/qa/turnstile_wss.py $server .local-check/loop.json --checkpoint foyer
python -B game/qa/crossing_wss.py $server .local-check/controls.json --checkpoint foyer
python -B game/qa/handback_wss.py $server .local-check/interrupt.json --checkpoint foyer
python -B game/qa/handback_wss.py $server .local-check/browser.json --browser --checkpoint foyer
python -B game/qa/gauntlet_https.py $server .local-check/https.json --checkpoint foyer
python -B game/qa/quickdraw_rejoin.py $game .local-check/delay --receipt "$receipts/player.json"
python -B game/qa/stride_movement.py .local-check/foldsignal-r3 $game .local-check/foyer-moves --candidate-release "$receipts/release.json"
python -B game/qa/roundtrip_chase.py .local-check/safestop-final/zip-fresh/game $game .local-check/foyer-chase
```


Repeat the reload check in two terminals with different output folders. Keep test profiles and local mail out of Git. The [earlier checks](../quickdraw/README.md) cover additional weapon replays.

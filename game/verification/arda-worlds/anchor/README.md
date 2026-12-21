# Returning to a match and restoring a local profile

[Compare the two builds](index.html) · [Browse the weapons](../ratchet/index.html) · [Review the finish sources](../../../../legal/evidence/arda-finish-source-inventory.md)

Only `client.js` changed in the player. After Chrome switches tabs the game sends neutral input and focuses **Resume controls**. Holding Space while firing or Enter while aiming used to activate that button when the key repeated. Resume now ignores those repeats. Release the key and press it again, or click the button. The round keeps running while the controls are released.

In [Ratchet](before/tabs/summary.json) both teams accidentally resumed in all four trials. In [Anchor](after/tabs/summary.json) none resumed and all eight deliberate keyboard and pointer activations worked. The two browser profiles used native tab changes. Both players tested sprint and automatic fire with the M4A4, then crouch and 3× aim with the AWP. Neither sequence left movement, aim or fire active. Hidden gain fell to zero. [Audio settings](after/sound/summary.json) persisted. Ambience and footsteps start off. The viewer passed all 12 comparisons at widths of 320, 568 and 1,280 pixels.

## Reload timing and the open multiplayer issue

* The [Ratchet](../ratchet/README.md) simultaneous crouch and reload assertion could not identify which condition failed. The updated private HTTPS rehearsal records key events, page arrival times, game state and shared server times from both perspectives. Four fresh Ratchet trials and four Anchor trials each covered both teams. During the [first](https.json), [second](https-repeat.json), [concurrent](https-pressure.json) and [independent](https-regression.json) successful Anchor runs, the largest pre-interruption frame gaps per actor ranged from 61 to 96 ms. Each interrupted magazine held 11 with 24 in reserve. Fresh reloads finished with 12 and 23.
* The [first instrumented departure](departure.json) exposed a legitimate extra update. Both live checks had already observed crouched reload. Unloading the page sent neutral movement at server time 11,096 ms and the seat was held at 11,098 ms. The checker permits that one additional stance change only after both samples and within one 50 ms server tick of suspension. The live assertion and all ammunition checks are unchanged.
* A [separate synthetic test](stall.json) blocked the page for 580 ms after pressing R. The actor's gap was 633 ms and the observer's was 62 ms. Both saw the player stand while still reloading. The client sent neutral movement before C was released. This demonstrates how stale movement can be cleared. The historical failure remains inconclusive. The synthetic result is excluded from the successful rehearsal counts.
* **Open P0** — one private 8v8 trial under concurrent load timed out waiting for a common snapshot. The test lacked the failing peer's counters. The diagnostic now records the volley, number of frames and an anonymous count of ammunition and ready states without relaxing the timeout. Five further runs succeeded, including two concurrent runs. Repeat on the freeze candidate. Keep the original timeout open until its cause is known.
* Across the [main run](wss.json), [repeat](wss-repeat.json) and [concurrent run](wss-pressure.json) there were six passing browser trials with 384 returns during 1,712 shots. Five independent reload trials interrupted 20 reloads during 1,376 shots. The latter two files reuse the original controls and some reload rows. Counts exclude reused rows. [256 private upgrades](loop.json) passed.
* One baseline tap timed out at 750 ms and a candidate trial timed out waiting for the initial accepted shot. Both passed on repeat. The [two](rejoin.json) [completed](rejoin-repeat.json) immediate-input runs measured 14–106 ms within the unchanged 160 ms limit. [All 24 rapid sequences](rapid.json) passed, as did [six delayed changes](after/holds/summary.json). These checks use Chrome on Windows. Phones were emulated.

## Recovery on isolated data

[Ten disposable accounts](recovery.json) completed two real Ranked 5v5 series. The first awarded 25 XP per account, with team ratings 1,020 and 980. After the second, every account had 50 XP and a rating of 1,000. The rehearsal copied closed profiles and checked economy, moderation and ranked databases. No existing player data was used.

| Application | Snapshot | Fresh sign-ins | XP per account |
| --- | --- | ---: | ---: |
| Ratchet | After series 2 | 10 | 50 |
| Ratchet | After series 1 | 10 | 25 |
| Anchor | After series 2 | 10 | 50 |

The same browser origin retained the selected volume, mute, ambience and footsteps through all recoveries. Browser preferences are separate from the account database.

## Map and package checks

[Fresh movement and pursuit runs](worlds.json) covered both teams and 24 maps with 384 concealed starts, 3,840 spawn jumps, 1,920 ramp crossings, 3,072 races, 30 bot rooms, 384 pursuits, [364 cover views](cover.json) and 2,211,840 moving sight samples. The six existing pursuit contacts persisted. Fixed visits had zero wall contacts. Map revisions and movement speeds match Ratchet.

[Player](player.json) and [internal server](internal-server.json) archives are in `../ARDA-Verified-ec8e059/`. All 3,153 player files matched. Ports 5080 and 5081 served 1,253 verified assets each, and the internal package served 1,248. The [media recheck](media.json) matched all 320 images and 13 WAVs. The reconstructed [inventory](inventory.json) matched 289 modules and icons across both ZIPs, including 210 finish sources for 21 equipment families assigned to seven groups on the historical loadout board. All original family ledgers are still missing. Public distribution approval, host, address, access, production mail, real devices and external multiplayer are outstanding. No public deployment took place.

## Repeat from the repository root

The offline check needs only Python. Omit the port to skip the running game. Browser runs use fresh output paths, Windows, Chrome, Python Playwright and websockets 15.0.1. The map comparison needs .NET 10 and the referenced historical builds. [Ratchet](../ratchet/README.md) lists the earlier firearm and browser checks.

```powershell
$rev='ec8e059ea8d01cf5046cc7fa6f1d727abb5cfa12'
python -I -B game/qa/anchor_check.py --port 5081
python -I -B game/qa/verify_web_package.py --commit $rev --checkpoint anchor
python -B game/qa/dispatch_stage.py --commit $rev --checkpoint anchor --out .local-check/anchor-rebuild
$old='../ARDA-Verified-4eaf3a9/player'
$pair='../ARDA-Verified-ec8e059'
$game='.local-check/anchor-final/player'
$server="$pair/internal-server"
python -I -B game/qa/anchor_inventory.py --archives $pair
python -B game/qa/anchor_worlds.py $game "$pair/player" .local-check/foldsignal-r3 .local-check/safestop-final/zip-fresh/game .local-check/anchor-maps
python -B game/qa/anchor_rollback.py .local-check/anchor-recovery --previous $old --current "$pair/player" --pair ratchet anchor
python -B game/qa/anchor_tabs.py .local-check/ratchet-final/player .local-check/anchor-before --receipt "$old/verification.json" --reference
python -B game/qa/anchor_tabs.py $game .local-check/anchor-after --receipt "$pair/player/verification.json"
python -B game/qa/gauntlet_https.py $server .local-check/anchor-https.json --checkpoint anchor
python -B game/qa/handback_wss.py $server .local-check/anchor-room.json --checkpoint anchor --browser
python -B game/qa/anchor_stall.py $server .local-check/anchor-synthetic.json --checkpoint anchor
```

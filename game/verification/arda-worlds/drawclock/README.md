# ARDA · Galil AR and shot timing

December 22, Yerevan · [Compare the frames and switch times](index.html) · [Game b795192420ac](https://github.com/Davo1005/ARDA/commit/b795192420ac6d4b48e8f691b1d636451e4521ad) · [Previous build](../firstdraw/README.md)

## What players see

The [Galil AR](../../../work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/bases/galil-ar.js) now has a flared eyepiece, a recessed lens, a raised side dial and a padded stock with a reinforced brace. The handguard picks up a thin row of reflected highlights. The folded magazine edges move with the left hand. The base model grew from 1,375 to 2,053 faces. The grip, muzzle, equipped finishes and gameplay values are unchanged.

| View | Previous | Current |
|---|---|---|
| Profile | [Base](timing/prior/art/profile-0.webp) | [Base](timing/current/art/profile-0.webp) |
| First person | [Cyan](timing/prior/art/cyan.webp) · [Amber](timing/prior/art/amber.webp) | [Cyan](timing/current/art/cyan.webp) · [Amber](timing/current/art/amber.webp) |
| Interrupted reload | [Amber](timing/prior/touch/amber-interrupt.webp) | [Amber](timing/current/touch/amber-interrupt.webp) |
| Shot at 53 ms | [Cyan](timing/prior/touch/cyan-fire-3.webp) | [Cyan](timing/current/touch/cyan-fire-3.webp) |

The [render report](timing/current/art/summary.json) checks all 11 looks, 44 held views and 24 reload samples. The [reload worker](reload/current/worker.json) agreed with the foreground renderer on 528 layers for AWP, AUG, FAMAS and Galil AR. Across [3,120 moving frames](actions.json) no cropped boundary became visible.

[Two emulated touch players](timing/current/touch/summary.json) lost one M4A4 reload command each and switched to the Galil. Both early reloads went through, 453 and 390 ms after the loss, 91 and 73 ms after firing. Interrupting the Galil reload left 15 loaded and 32 in reserve. The original rifle still showed 11 and 24. Fresh attempts worked on both weapons. The two seats saw 12 traces from six shots, with no stale actions.

## Why the first frame changed

The browser assigns a time to a frame before the callback runs. A real room update can arrive in between. In the previous build the observer could pose a muzzle using a negative age while the visible trace already used zero. The [frame callback](../../../work/full-game/PrismYard.Server/wwwroot/client.js) now samples both at the latest of the browser timestamp, last snapshot arrival and previous presentation time. Server rules, weapon cadence and ammo remain unchanged.

The test held real messages until the next browser frame, then delivered them ahead of the game's own callback. Both teams returned from a hidden tab. Times below are floored milliseconds from shot receipt to the first sampled pose.

| Observer | [Prior muzzle](timing/prior/tabs/summary.json) | [Current browser timestamp](timing/current/tabs/summary.json) | Current muzzle and trace |
|---|---|---|---|
| Cyan | −4, −1 | −3, −1 | 1, 0 |
| Amber | −3, −1 | −3, −1 | 0, 0 |

The earlier renderer already clamped visible trace ages to zero. The fix aligns presentation time. It does not reduce network latency. The new run covered 393 frames, six shots, four fresh observer traces and no stale sounds or traces.

## First draw and rapid switching

[Prior timings](timing/prior/swap/summary.json) · [Current timings](timing/current/swap/summary.json) · [Movement and firing during switches](opening/current/swap/summary.json)

Each build recorded 64 menu selections on the two teams, switching through AWP, AUG, AK-47 and FAMAS twice per case. All first frames matched the intended weapon. The first pass used either pre-rendered hands or main-thread rendering with the workers blocked. The second pass could reuse cached hands. The 2 GB value is a browser memory hint. The CPU slowdown uses Chrome emulation. The two builds ran at different background load levels.

Median time from click to the canvas draw call in milliseconds, across eight selections per cell. The gallery shows the mean of the two teams for each weapon separately. The measurements exclude display scanout.

| Build | CPU | Prepared | Unprepared | Unprepared on repeat | First uncached composition |
|---|---|---:|---:|---:|---:|
| Prior | 1× | 25.60 | 70.10 | 26.35 | 45.15 |
| Prior | 2× | 33.65 | 123.35 | 27.55 | 97.15 |
| Current | 1× | 26.70 | 70.40 | 26.80 | 40.50 |
| Current | 2× | 31.65 | 125.00 | 28.70 | 89.90 |

The current four-switch sequences ranged from 216 to 497 ms. 0 of 16 reached the 800 ms threshold. The separate gameplay run, including movement and reloading, took 213–306 ms from the first to the fourth server timestamp. Keep the [two previous overruns](../firstdraw/initial-observations.json) for the freeze retest. CPU contention, room delivery and uncached rendering need separate measurements. The first AWP peer test timed out during registration. A clean retry passed with 1,026 frames and two fresh traces.

## Release checks

* [All 24 worlds](worlds.json) ran on both teams with eight seats per side. Of 2,211,840 moving sight samples, 596,772 were visible. No spawn seats were exposed. No fixed visit hit a wall. Six earlier pursuit contacts remain. [Movement](movement.json) matched 7,680 trajectories and 80 corner cases.
* [17 firearm rooms](rooms.json) exercised 1,332 shots and 102 reloads, including 34 cancellations. [68 authenticated returns](handoff.json), [local HTTPS and WSS](wss.json), two concurrent 8v8 rooms on each of the [player](twoplayer.json) and [internal server](twoserver.json) packages, and all five modes passed.
* The three concurrent [ordered delivery runs](orders-3.json) peaked at 130, 69 and 285 ms between consecutive server timestamps. The largest gap was in the last Melbourne 5v5 room. All 1,664 ordered deliveries per run matched across clients. The [later repeat](orders-repeat.json) peaked at 64 ms. These intervals include simulation and delivery scheduling. The 64 cover trials recorded 64 contacts, 0 unmatched samples and a peak server gap of 105 ms.
* Both teams retested sprint, crouch, knife travel, scoped fire, Gun Game, replay, rewards, reconnection and [audio choices](audio/summary.json). Ambience and footsteps stay silent until selected.

## Local packages

The [file comparison](comparison.json) limits web changes to two modules and their compressed copies. [Both ZIPs rebuilt identically](reproduced.json). [Rollback](recovery.json) used isolated profiles.

| Package | SHA-256 |
|---|---|
| [Local player](player.json) | `500ef0025ad3226fd06ad2c8822c031aed5dbfce0da98d0f5fc054073406eb5b` |
| [Internal server](internal-server.json) | `ca88c318ddc06f0fb3a74f565956234b69bf25905f2bb609ed13764d659b2218` |

Public delivery awaits founder-provided hosting, address, mail service and access, distribution clearance and independent external WSS testing. Native Linux, physical phones and speaker checks remain open. Follow the [December 23 freeze and December 24 release plan](../../../../tasks/engineering/release-dec24.md).

## Repeat

Use Python 3.10 or later in a full checkout. The evidence verifier runs offline. Live capture uses a clean extraction, .NET 10, Chrome, Playwright, psutil and websockets 15. Choose a fresh output path.

```powershell
python -I -S -B game/qa/drawclock_check.py
python -I -S -B game/qa/drawclock_check.py --port 5081
python -I -S -B game/qa/drawclock_check.py --port 5080
$game = ".local-check/drawclock/player"
$receipt = "game/verification/arda-worlds/drawclock/player.json"
$out = ".local-check/drawclock-repeat"
New-Item -ItemType Directory -Path $out
python -B game/qa/mixedfire_art.py $game $receipt "$out/aug-art" --aug
python -B game/qa/mixedfire_art.py $game $receipt "$out/awp-art" --awp
python -B game/qa/mixedfire_art.py $game $receipt "$out/famas-art" --famas
python -B game/qa/mixedfire_art.py $game $receipt "$out/galil-art" --galil
python -B game/qa/lockstep_worker.py $game $receipt "$out/awp-art/summary.json" "$out/aug-art/summary.json" "$out/worker.json" --famas "$out/famas-art/summary.json" --galil "$out/galil-art/summary.json"
python -B game/qa/lockstep_inputs.py $game $receipt "$out/actions.json" --famas --galil
foreach ($case in "swap","touch","tabs") {
    python -B "game/qa/drawclock_$case.py" $game $receipt "$out/$case"
    if ($LASTEXITCODE) { throw "Failed $case" }
}
```

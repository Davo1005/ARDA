# ARDA · First-person shots near cover · 21 December 2026

[Compare the station wall](index.html) · [Previous build](before/checks.json) · [Corrected build](after/checks.json) · [Source manifest](release.json)

## What the player sees

At the waiting room wall the first-person tracer started 75 cm from the camera even when the shot struck cover only 46 cm away. The wall could hide both the tracer and its impact. The local shooter now sees a short spark. Moving the launch point back along its projection ray preserves the muzzle pixel. A depth adjustment keeps the spark visible over the wall trim.

Only first-person misses from a visible weapon within one metre receive the adjustment. The original room endpoint, confirmed player hits, scope, observers, ammo and timing retain their prior behavior. The [runtime change](../../../work/full-game/PrismYard.Server/wwwroot/long-emitter-feedback.js) is confined to the visual effect.

## Comparison

Chrome replayed native occupied-room shots on the extracted [previous](../frontdoor/player.json) and [current](player.json) player builds. The test places a stationary player at the middle of one tall face per map. It compares identical 640 × 360 renders at 105 ms with the impact, without its ring, without the entire trace and without the hit marker. A repeat frame must have zero pixel drift.

| Case | Result |
|---|---|
| 46 cm, unscoped | The impact ring appeared in 32 of 252 views before and 252 of 252 after. Both teams used the M4A4 and AWP on all 24 maps. The station trial added the other 15 firearms. WebGL and Canvas both passed. |
| 3× scope | All 104 measurements matched. At 46 cm the server's torso-height endpoint projects below the circular sight. The game does not invent a hit at the center. |
| Extra distances | Both teams used the AWP at 80 and 110 cm in the station trial. At 110 cm the measurements were unchanged. |
| All 364 view pairs | No wall miss produced a player-hit marker. This sample covers specific wall faces, stances and camera angles. It does not exhaust every prop or slope. |

Keys encode world, seat, slot, distance in cm, zoom and renderer. Each value lists launch depth in metres, ring pixel count, ring width and height, pixels changed by the entire effect, hit marker pixels and the first-person anchor flag. The two builds each supplied 130 native shots. One shot can drive several views.

[Earlier combat cases](ordinary.json) matched in all 36 snapshot pairs, 68 rendered views and 96 listener checks. The comparison uses SHA-256 of compact JSON with sorted keys, using only the output section of the room report. Fresh ambience and footsteps stayed silent. Volume and mute choices persisted. [Room checks](matches.json) repeated 15 account returns and all five active modes, including ten signed-in Ranked players on loopback. The touch profiles use Chrome emulation.

[First-person handling](weapons.json) repeated all 17 firearm views, normal and reduced motion, the four knives, reload interruption and 34 paired states in a two-player room. The artwork captures stay in local QA storage. The report records their hashes.

## Release checks

* [Player](player.json) served 1,249 assets. Both running local ports matched that inventory. [Internal server](internal-server.json) served 1,244 and excluded the three films and two trailer files listed in its manifest. It passed local mail verification, sign-in, crouch, shooting, reload and knife sprint. The .NET workload check issued an advisory during packaging. Neither ZIP is a public release.
* [Media inventory](media.json) covers the previous internal server plus a byte comparison with this one. All 3,128 current manifest entries matched. The 320 images and 13 WAV files have identical grouped digests. The Tokyo radio performance is still bundled independently of the films. Its digest matches the studio recording. Confirm distribution permission for that recording and the remaining works before public use. No permission follows from a file match.
* [Coalclay](coalclay.json) reproduced the previous 49 cyan first arrivals, 78 amber and one tie. The deterministic pairings reuse 32 walks. At 60 Hz the median cyan route was 4.68 m longer and 0.70 s slower. Cyan had the fastest individual on each mark. Amber led arrivals three through six. Geometry stays unchanged pending a fully active side-swapped trial. Independent walks cannot predict match outcomes.

## Reproduce

Run from the repository root. The offline check needs Python 3.10 or newer. Add `--port 5081` to check a running local game. For fresh builds use Git, the .NET 10 SDK, Chrome and Python Playwright and Pillow. Extract the entire player ZIP into a fresh folder with `wwwroot` directly inside. Use a separate empty destination for each run.

```powershell
python -I -B game/qa/threshold_check.py
python -I -B game/qa/verify_web_package.py --commit 971f76aab44f37335836fc719cd7b9c1b4366502 --checkpoint threshold --out .local-check/threshold-rebuild
python -B game/qa/dispatch_stage.py --commit 971f76aab44f37335836fc719cd7b9c1b4366502 --checkpoint threshold --out .local-check/threshold-internal
python -B game/qa/threshold_cover.py .local-check/threshold-extracted .local-check/threshold-trial
python -B game/qa/frontdoor_lobby.py .local-check/threshold-extracted .local-check/threshold-rooms
python -B game/qa/firearm_views.py .local-check/threshold-extracted .local-check/threshold-art
```

Use the same cover command on the [previous player build](../frontdoor/README.md) for the comparison. For a short station-only check add `--quick`. The browser tests use disposable profiles. Repeat on physical devices and over the approved public connection after provisioning.

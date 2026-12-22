# ARDA · M4A4 and weapon changes on the move

December 22, Yerevan · [Compare actual game frames and 11 finishes](index.html) · [Game a52b0945287a](https://github.com/Davo1005/ARDA/commit/a52b0945287a5b5097368ffa0b180135204a23a9) · [Previous build](../mixedfire/README.md)

## What changed

The [M4A4 model](../../../work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/bases/m4a4.js) has a rounded stock, a clearer rear aperture with raised sides, a ribbed fore-end, a darker steel finish and fine wear on raised edges. Its base mesh grew from 1,389 faces to 1,743. Panel art cuts the curved surfaces differently for each finish. Both [before](carbine/prior/summary.json) and [after](carbine/current/summary.json), the grip, muzzle and 76 magazine faces retained their alignment. Each build passed 44 worker versus synchronous hand comparisons and 24 standard reload samples against a full reference render. We also checked that all AK-47 hand and side images still matched the previous build. Only the M4A4 artwork changed.

At 1280 × 800, switching from a rifle to a knife removed the reload button. That changed the height available to the arena and forced a different hand scale. The button label and instructions could also move the controls horizontally. The [action row](../../../work/full-game/PrismYard.Server/wwwroot/yard.css) now reserves space for the magazine and uses a passive knife label while Reload is hidden. The [client](../../../work/full-game/PrismYard.Server/wwwroot/client.js) reserves room for the longer firing hint, even during a connection warning. Keyboard shortcuts, fire timing, sprint speed, map data and server rules are unchanged. Background sound and footsteps remain opt-in.

| Check | [Prior](swaps/prior/sizes.json) | [Current](swaps/current/sizes.json) |
|---|---:|---:|
| Viewport trials with moving buttons out of 14 | 14 | 0 |
| Trials with a canvas change out of 14 | 6 | 0 |
| Arena at 1280 × 800, rifle → knife → rifle | 1176 × 504 → 540 high → 504 high | 1176 × 572 throughout |
| Hand scale during the same change | 512 → 720 → 512 | 720 throughout |

The layout test makes 42 changes across seven viewport sizes and two browser configurations. The separate [two-player test](swaps/current/swap/summary.json) interrupted a moving magazine with K on both teams. [Four jumps](swaps/prior/swap/summary.json) fell to zero over 1,071 recorded frames. The first image after each swap matched the correct hand. Returning to the AK-47 left 11 loaded and 24 in reserve. The first fresh shot took that to 10 and 24. Reloading brought it to 12 and 22.

## Movement and delayed fire

* [Touch emulation](swaps/current/pace/summary.json) measured roughly 6 world units per second walking, 8.4 sprinting and 3 crouched. Players travelled 4.206 and 4.161 units while reloading in a crouch. The two clients agreed on 11 loaded and 23 in reserve after shooting. The test sampled 1,335 frames including 135 with separate reload layers.
* In [Yerevan](swaps/current/peer/summary.json) each observer returned from a hidden tab. Older shots arrived 1,509 and 1,407 ms late. Fresh shots arrived 62 and 5 ms late. Both clients agreed on the ammunition and posture. All four observed fresh traces started at the animated muzzle, with no old tracer or old sound.
* The [promotion test](effects/current/summary.json) submitted all 64 expected traces. [Eight reconnects](ending/current/return/summary.json) ignored 71 stale events. The [reward test](ending/current/reward/summary.json) preserved 50 XP for each player across both games and fresh sign-ins.

## Package checks and limits

Checked [24 maps](worlds.json) on both teams, 150 cover cases, 384 pursuits, 2,368 visits, 2,211,840 sight samples, [7,680 movement trajectories](movement.json) and 80 corner cases. No starts were exposed. Retain the six-contact pursuit baseline. [17 firearm rooms](rooms.json) completed 1,332 shots and 102 reloads. Also tested [68 authenticated seat returns](handoff.json), [16 private races](current/wss.json), local [5v5 and 8v8](wss.json), and two simultaneous 8v8 rooms on each [player](twoplayer.json) and [internal](twoserver.json) package.

One loaded Melbourne 8v8 run stopped before recording the expected knife contact in the brake test. The original assertion failed and the harness did not write a receipt. A fresh [hold run](hold2.json) passed the same assertion. The first [leave run](leave1.json) also recorded unmatched samples while other tests ran. Keep both on the freeze checklist. The Harbor camera test passed. A mixed sound test timed out waiting for the observer's third shot. A repeat passed unchanged. The probe now explicitly waits for the shooter's second shot acknowledgement before sending the next command. This removes a test race. The first timeout's cause is unconfirmed. A separate control test needed its output directory created.

The internal packaging check initially stopped at the changed HTML hash. We compared both lobby files against the previous versions with only the knife label added and pinned the new film-free digest alongside the earlier ones. The [comparison](comparison.json) limits web changes to four files and their compressed copies. Both ZIPs [rebuilt identically](reproduced.json). [Rollback](recovery.json) used isolated data.

| ZIP | SHA-256 |
|---|---|
| [Player](player.json) | `8355f5b0704631f08688913fe6dff1c1a683ce4fc3cc1c34046d7be8ca6042f0` |
| [Internal server](internal-server.json) | `c0ade0ce85c40c95d9ea16d95da5fbc062085a6701820658d911ed4fe5193a47` |

These were local Windows and Chrome tests. Physical devices, speakers, native Linux, external WSS players, public asset permissions, founder hosting details and production email still require verification. No public deployment.

## Repeat

Use Python 3.10 or newer with a full checkout. For browser captures use a clean player extraction, .NET 10, Chrome, Playwright, psutil and websockets 15. Use a new output folder. To check the previous package, substitute its matching [receipt](../mixedfire/player.json) and extraction. Add `--reference` to the sizes command only.

```powershell
python -I -S -B game/qa/marchline_check.py
python -I -S -B game/qa/marchline_check.py --port 5081
python -I -S -B game/qa/marchline_check.py --port 5080
$game = ".local-check/marchline/player"
$receipt = "game/verification/arda-worlds/marchline/player.json"
$out = ".local-check/marchline-repeat"
New-Item -ItemType Directory -Path $out
python -B game/qa/mixedfire_art.py $game $receipt "$out/carbine" --m4a4
python -B game/qa/marchline_sizes.py $game $receipt "$out/sizes.json"
foreach ($case in "swap","pace","peer") {
    python -B "game/qa/marchline_$case.py" $game $receipt "$out/$case"
    if ($LASTEXITCODE) { throw "Failed $case" }
}
```

# Cinder Library · A7 looking at C5

[Open the offline replay](index.html) · [Measurements](time.json) · [Nightfold observation](../../nightfold/README.md#visibility)

**The shelf hides C5 at the displayed position.** At aim 14, A7 damaged C5 on ticks 11 and 12 in every stance pairing. The display put C5 three steps (150 mm) behind the current position. Hiding just shelf 19 in Chrome revealed C5 in all eight cases, with 12–25 body pixels each with smoothing off and 40–54 on. Restoring the shelf reproduced every delayed reading.

The shot cleared the shelf by 51 mm on tick 11 and 113 mm on tick 12. It passed inside the 450 mm radius of C5’s current position and outside that radius at the displayed position. Only the current position determined damage. The shots one step earlier and later stopped at shelf 19 and wall 4 respectively.

## Moving the feet alone

Counts show hits with any colour change, smoothing off / on. The body pass omits C5’s held item. A7, the other 14 peers, Wayfinder, slot 19 and the clock stay fixed per hit.

| C5 position | Behind | Distance from shot | Body | Equipped |
| --- | ---: | ---: | ---: | ---: |
| Displayed | 50 ms | 474 mm | 0 / 0 | 2 / 2 |
| One step forward | 33 ms | 424 mm | 1 / 1 | 3 / 3 |
| Two steps forward | 17 ms | 374 mm | 5 / 4 | 6 / 7 |
| Current | 0 ms | 324 mm | 6 / 6 | 7 / 8 |

At tick 11 a standing C5 contributed no body colour even at the current position. None of the seven walking phases revealed C5’s body at 50 ms. Suppressing the stride exposed four faint body pixels in one smoothed case with A7 standing and C5 crouching on tick 12. Network timing and damage rules remain unchanged.

## Reproduce

Use Python with Playwright, Chrome and Pillow, .NET and Node. With Moonwake running, from the repository root run

```powershell
python -B game/qa/moonwake_time.py http://127.0.0.1:5081 .local-check/moonwake-time .local-check/moonwake-time/result --game .local-check/moonwake-release
```

The [probe](../../../../qa/moonwake_time.py) regenerated 368 native shots and matched the [Bookcloth ledger](../../bookcloth/cinder/native/after-cinder-readability-summary.json). The Moonwake DLL has a different build hash. Both generated files must identify that DLL. The probe compares all remaining bytes with Bookcloth and records the actual hashes in `measuredBuild`. Omit `--game` and its path to use the archived poses. All 32 endpoint records matched Bookcloth. Compared with Nightfold, 12 pixel digests changed. One equipped count dropped from four to three pixels. All body counts and hit-level visibility classifications held.

The 512 views use desktop Chrome WebGL at 360 × 204 High. Another 32 remove and restore the shelf. Keys give stance (A7 then C5, standing or crouching), tick, position lag and phase lag. Negative lags select later phases. Pixel counts cannot establish recognition on a phone.

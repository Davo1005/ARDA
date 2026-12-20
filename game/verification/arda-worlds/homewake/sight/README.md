# Homewake · who is in front of the lockers?

At +350 mm, standing A7 hits C5 even though A5 hides the entire target. Crouching lets A7 see past A5. From C5's side, A7 is visible but A5 takes the hit. Each outcome held across five aim headings and all four display settings.

![The lane with and without A5 at each height and from each side](detail.webp)

These 4× nearest-neighbour crops use heading 15. Each row shows, in order, the full room, A5 omitted, then the same pair at 2× with smoothing on. The first pair uses 1× with smoothing off.

| Row | Observer and target | 1× body pixels with / without A5 | 2× body pixels with / without A5 | Recipient with / without A5 |
|---|---|---:|---:|---|
| 1 | [Standing A7 → standing C5](after/a7-ss-15-350-1x-off-full.webp) | 0 / 21 | 0 / 130 | C5 / C5 |
| 2 | [Crouched A7 → standing C5](after/a7-cs-15-350-1x-off-full.webp) | 21 / 21 | 130 / 130 | C5 / C5 |
| 3 | [Standing C5 → standing A7](after/c5-ss-15-350-1x-off-full.webp) | 23 / 31 | 140 / 170 | A5 / A7 |
| 4 | [Standing C5 → crouched A7](after/c5-sc-15-350-1x-off-full.webp) | 16 / 26 | 104 / 144 | A5 / A7 |

A5 explains only part of the loss of visibility. At [0 mm](after/a7-ss-15-0-1x-off-full.webp), [omitting A5](after/a7-ss-15-0-1x-off-noa5.webp) exposes no C5 body pixels at either zoom. With smoothing on at 1×, four pixels of carried equipment survive.

## Millimetre probes

These body counts use ordinary 1× WebGL at 360 × 204 with smoothing off. Each sample is a separate native room attempt. The reverse observer uses the opposite angular correction to aim at the same side of the cylinder.

| Direction and offsets | Samples | Body visible | Visible without A5 | Native target lane clear |
|---|---:|---:|---:|---:|
| A7 → C5, original residuals | 374 | 155 | 186 | 0 |
| C5 → A7, same offsets | 374 | 186 | 186 | 186 |
| C5 → A7, additional residuals | 190 | 146 | 190 | 0 |

The 31 restored forward views all have standing A7. The 44 restored reverse views in the last row remain blocked. In the middle row the 186 clear paths all hit A5 until that player is omitted. See the [native comparison](../edges/comparison.json) for the independent shot tests.

## Measurement and replay

The [ledger](sight.json) contains 864 detailed comparisons per build. Heading 15 spans all 23 positions at 50 mm intervals. Four additional headings cover +350 mm. The 128 lossless photographs per build sample 0, +300, +350 and +400 mm. Each matches a replay without renderer instrumentation. The 1× photographs include the local weapon. The 2× inspection uses the Explore magnifier with the same roster and no local weapon. Smoothing renders 408 rows and resolves to 204. These desktop Chrome tests do not measure human recognition on a phone.

In each row, `victim` and `withoutA5` give the original and reduced room recipients. `room` identifies the rendered roster. `body` counts visible samples by pixel after omitting the target's weapon faces. `full` includes them. The masks retain all other actors' depth. The saved offsets are 360 × y + x from the top left. `rgb` counts colour changes after removing the target, including shadows. `onBody` restricts them to the body mask.

The two builds match across the photographs, counts and 1,876 millimetre depth checks. All 34 C8 controls retained visible body colour in each setting. Both 1× modes reproduced the [Bookcloth](../../bookcloth/README.md) body and equipped pixel counts.

Run from the repository root with Chrome, Playwright and Pillow. The last command checks the saved evidence offline.

```powershell
python game/qa/homewake_sight.py before --url http://127.0.0.1:5081
python game/qa/homewake_sight.py after --url http://127.0.0.1:6952
python game/qa/homewake_sight.py archive
python game/qa/homewake_sight.py verify
```

The default input is the [archived room feed](../edges/poses.json.gz) and its [reverse supplement](../edges/extra-poses.json.gz). Add `--nav .local-check/homewake-edges` to use freshly generated room ledgers.

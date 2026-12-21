# Dyer’s Cut · See original at 2×

Open **Explore Dyer’s Cut → Find the forgery → Hidden jars → Dyed screens → Water census → Census lens**. Choose **Smooth → See original** and keep 2× on. At 1120 × 790 the control hint now fits below the jar without scrolling. The feather and ring are fully visible. **Notched** leads to the same close view.

| Screen | Waystitch | Pinroll | Panel overflow before → after |
| --- | --- | --- | --- |
| 900 × 700 | [Before](before-match-900.jpg) | [After](after-match-900.jpg) | 119 → 0 px |
| 960 × 800 | [Before](before-match-960.jpg) | [After](after-match-960.jpg) | 121 → 0 px |
| 1120 × 790 | [Before](before-match-1120.jpg) | [After](after-match-1120.jpg) | 76 → 0 px |
| 1280 × 720 | [Before](before-match-1280.jpg) | [After](after-match-1280.jpg) | 61 → 0 px |
| 1440 × 900 | [Before](before-match-1440.jpg) | [After](after-match-1440.jpg) | 66 → 0 px |
| 320 × 568 touch | [Before](before-match-320.jpg) | [After](after-match-320.jpg) | 0 → 0 px |

## Frame and controls

One CSS selector now lets the ordinary desktop jar frame fit below the toolbar at either zoom. At 1120, the [old postcard](before-match-1120.png) used a 1044 × 628 canvas. The [new postcard](after-match-1120.png) uses 1044 × 552, the same image as [Notched](after-original-1120.png). The camera eye stays at 0.57 m. The renderer fits the new height by widening the horizontal field from 36.78° to 41.44°. No tested view lost horizontal field. The player, artwork and renderer code are unchanged.

- The [paired data](tour.json) covers both answers at 1× and 2×, ordinary and expanded, with the journal closed. Ten of 88 WebGL desktop measurements had 51–121 px of overflow. All ten now fit. The 48 emulated touch measurements match the baseline.
- Canvas repeated the eight poses at each of 1120 × 790 and 320 × 568. Its 1120 **See original** case also fits. The remaining 141 of the 152 paired observations across both renderers preserve their measured frames, controls, poses and projection. Touch highlights can differ in screenshots captured immediately after tapping.
- Measurements use the actual draw calls and 98 face references in the carving. At 1120 the lowest point at 2× is 164.789 px above the bottom. At [1×](after-original1-1120.jpg) the margin remains 9.386 px. The ring’s four sampled edges read 226 in both 2× WebGL postcards, with 12 at the centre on an 8-bit grayscale scale.
- Keyboard checks cover crouch, turn and walking away at both zooms. The [expanded view](after-matchExpanded2-1120.jpg), both returns and reopening preserve their intended cameras. Synthetic active-play draws check that the display offset stays disabled. All 24 postcard downloads matched their click-time canvas.
- The [Quill tour](../../../../qa/quill_tour_check.py) retains 18 identical visits per input. The [Presswell recorder](../../../../qa/presswell_jar.py) agrees on the 56 shared views’ layout and poses. Projection uses the [Waystitch driver](../../../../qa/waystitch_jar.py), which also measures the rendered eye.

## Separate open-journal study

After **Smooth → See original**, open **Field journal**. At 1120 × 790 the [published view](after-matchJournal-1120.jpg) still needs 78 px of outer panel scrolling. The [Notched control](after-originalJournal-1120.jpg) fits. The same issue appeared in ten of eleven desktop sizes on both releases, ranging from 3 to 123 px. Closing the journal restores the ordinary 2× view.

A [private browser trial](trial-matchJournal-1120.jpg) removed only `:has(#field-journal[hidden])` from the fine-pointer jar selector. The 1120 canvas shrank from 1044 × 352 to 1044 × 273, matching the other answer. All ten outer panels fit in the trial. The journal list keeps its own scroll. This override is confined to the test. Before adoption, check 1×, the journal filters, opening saved postcards and restoring the route after travelling to another entry.

## Repeat

Run the offline verifier from the repository root. The second command uses Pillow for the ring samples.

```powershell
python -B game/qa/pinroll_jar.py verify
python -B game/qa/pinroll_jar.py ring
```

Use Playwright and Chrome with the matching publications to record fresh pairs in scratch. Naming the candidate folder `after` also records the isolated journal trial beside it. Only `seal` replaces the archive.

```powershell
python -B game/qa/pinroll_jar.py http://127.0.0.1:5081 .local-check/pinroll-jar/repeat/before
python -B game/qa/pinroll_jar.py http://127.0.0.1:7287 .local-check/pinroll-jar/repeat/after
python -B game/qa/pinroll_jar.py seal .local-check/pinroll-jar/repeat
```

The [driver](../../../../qa/pinroll_jar.py) stores main observations in `builds` and `canvas`, 2× follow-ups in `zoom`, comparisons in `matches` and the private study under `trial`. Prefix each of the 32 `photos` keys with `before-` or `after-`. The trial photograph has its own digest. To check a serving Pinroll build, import `pinroll_jar` from `game/qa` and call `live(url, touch, folder)` with a fresh scratch directory for eight WebGL poses and two downloads.

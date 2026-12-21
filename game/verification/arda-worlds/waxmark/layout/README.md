# Tideglass Works · private layout test

**Explore → Send water → Find loop** wraps the desktop toolbar around a longer clue. At 1120 × 790 the normal Sealed flasks canvas keeps its 630 px height. Its bottom lands 16.16 CSS pixels beyond the viewport. The keyboard hint sits below the picture and the dialog scrolls by 95 px. The same problem affects the Half gate hint.

The existing fine-pointer rule in `yard.css` lets the picture shrink when the walk guide or a second story choice is visible. Neither is visible at these two stops. The [test](../../../../qa/waxmark_layout.py) extends the three matching selector lists in the stylesheet response, only inside a private Chrome page. No player files changed. The additional selector inside each `:has(...)` is

```css
#inspect-ferry:where([data-stage="seal"], [data-stage="rope"]):not(.expanded-view *)
```

The expanded-view exclusion preserves the full picture when the toolbar is hidden. Existing touch sizing already fits.

| Viewport | Current bottom inset | Trial bottom inset | Trial canvas height |
| --- | ---: | ---: | ---: |
| [1120 × 790](shipped-1120.jpg) | −16.16 | [+78.80](trial-1120.jpg) | 535.05 |
| 1366 × 768 | −19.84 | +62.98 | 525.17 |
| 1024 × 720 | −64.72 | +77.36 | 417.92 |
| [320 × 568](shipped-320.jpg) | +97.50 | [+97.50](trial-320.jpg) | 125.31 |
| 390 × 844 | +102.50 | +102.50 | 411.86 |

[Measurements](report.json) use CSS pixels. Negative insets indicate clipping. All five trial layouts fit without internal scrolling. Each pair covers Half gate, Sealed flasks at normal 2×, expanded 2× and 1×, normal 1×, Read gauge and Check loop. The clue and controls retain their positions. The desktop hint moves up with the shorter canvas. The driver also checks non-overlapping controls, visible canvas bounds, 44 px touch targets and return to the start. Expanded layouts, both emulated touch layouts and the two-choice gauge retain their previous bounds. The 320 px screenshots match byte-for-byte.

[The published layout](../fit/README.md) now includes the desktop adjustment and a fresh wax and splice comparison. The camera pose is unchanged but the image scale can change. This test covers these stops in Chrome with reduced motion. It does not establish behaviour on physical devices or with the journal open.

Run the first command offline from the repository root. To repeat the experiment with Playwright and Chrome, point the second command to an unmodified Waxmark publication. Only the last command replaces this evidence.

```sh
python -B game/qa/waxmark_layout.py verify
python -B game/qa/waxmark_layout.py capture --url http://127.0.0.1:7270 --scratch .local-check/waxmark-layout/repeat
python -B game/qa/waxmark_layout.py seal --scratch .local-check/waxmark-layout/repeat
```

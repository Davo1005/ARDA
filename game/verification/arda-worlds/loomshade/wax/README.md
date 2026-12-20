# Coil Market · what the gate view loses

The [repair wall](../mural/README.md) shows a courier carrying a letter. Its wax repeats the chevron between the large wings. At a standing 1× and 360 × 204 we tried a pale centre on the small seal alone. Removing just the chevron in a second capture isolates its contribution. The two large seals and the rest of the painting stay in place.

| Camera | Gold chevron pixels | Cream chevron pixels | Strongest channel difference |
|---|---:|---:|---:|
| [Gate](gate-0-0-0.png) | 2 | 2 | 34 → 45 |
| [Gate, smoothed](gate-1-0-0.png) | 9 | 10 | 23 → 30 |
| [Shelter](shelter-0-0-0.png) | 49 | 49 | 68 → 89 |
| [Shelter, smoothed](shelter-1-0-0.png) | 84 | 84 | 67 → 88 |

The light centre increases the measured difference, but the two unsmoothed gate pixels form a single column. That column cannot convey the direction of the V. With smoothing neither colour reached 32 levels at the gate. Compare the [pale disk](shelter-0-1-0.png) with the [original](shelter-0-0-0.png). It also loses the visual connection to the gold seals. Keep the original colour in the game. Next test a broader gold stamp with a dark cut and check whether both sloping arms survive at the gate.

[Measurements and checksums](comparison.json) describe 16 full-size PNGs. The three numbers in a name give smoothing, cream centre and chevron hidden, respectively. Value 1 enables the corresponding option. Recheck with `python -B game/qa/loomshade_wax.py`. Add `--url http://127.0.0.1:5081` to repeat the private page overrides against this build. All images use desktop Chrome.

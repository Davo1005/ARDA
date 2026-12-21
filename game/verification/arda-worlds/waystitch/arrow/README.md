# Frostwheel · Reading the rescue mural

[Try the grayscale exercise](index.html). Choose a worker. The ring around the right answer follows the actual arrow location at each size. **Մինչև** shows the previous image, **Մոխրագույն** toggles colour, and **Սկզբից** resets the question. This exercise runs offline. The [in-game story](../story/README.md) keeps the original **Red** and **Blue** controls and uses the new shape in the clue and retry.

The [browser check](browser.json) exercises all ten pictures at four viewport widths. Each [measurement](report.json) compares the current mural with a test render that omits just the two white arrow faces. A second intact render must match the first. Counts use an absolute grayscale difference of at least 32 levels on an 8-bit scale. The browser's grayscale filter and the measurement's Pillow luminance conversion can differ. The test measures rendered contrast. Player recognition still needs a usability test.

| WebGL AA | Before | Omit only the arrow | Waystitch | Changed pixels ≥ 32 | Peak change |
| --- | --- | --- | --- | ---: | ---: |
| 288 × 136 at 1× | [View](before-smooth-288-136-1.webp) | [View](plain-smooth-288-136-1.webp) | [View](after-smooth-288-136-1.webp) | 14 | 107 |
| 288 × 136 at 2× | [View](before-smooth-288-136-2.webp) | [View](plain-smooth-288-136-2.webp) | [View](after-smooth-288-136-2.webp) | 51 | 111 |
| 288 × 138 at 1× | [View](before-smooth-288-138-1.webp) | [View](plain-smooth-288-138-1.webp) | [View](after-smooth-288-138-1.webp) | 14 | 110 |
| 288 × 138 at 2× | [View](before-smooth-288-138-2.webp) | [View](plain-smooth-288-138-2.webp) | [View](after-smooth-288-138-2.webp) | 53 | 111 |

The [earlier study](../../presswell/coats/README.md) exchanged clothing pigments and found no changes above this grayscale threshold. The 288 × 136 test matches the new mobile canvas. The 288 × 138 test matches the original diagnostic. Both use the actual 1× and 2× camera poses.

```powershell
python -B game/qa/waystitch_arrow.py verify
python -B game/qa/waystitch_quiz.py
```

In a separate checkout, use the following command with the old and new builds to replace the measurements. Refresh the ring coordinates if the arrow moves.

```powershell
python -B game/qa/waystitch_arrow.py capture --before http://127.0.0.1:5081 --after http://127.0.0.1:7286
```

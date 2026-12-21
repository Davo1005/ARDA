# Tideglass Works · wax seals

Choose **Explore Tideglass Works → Send water**. Look at the upper-right copper tab on each flask. The pressed rim catches a short pale highlight. On a narrow screen, expand the 2× view using the icon at the top right. **Find loop** steps back to show the pump and the cord below the middle flask.

| Input | Half gate at 2× | Expanded 2× | Sealed flasks at 1× |
| --- | --- | --- | --- |
| 1120 × 790 keyboard | [Earlier](before-pump-1120.jpg) · [Now](after-pump-1120.jpg) | [Earlier](before-expanded-1120.jpg) · [Now](after-expanded-1120.jpg) | [Earlier](before-cordWide-1120.jpg) · [Now](after-cordWide-1120.jpg) |
| 320 × 568 emulated touch | [Earlier](before-pump-320.jpg) · [Now](after-pump-320.jpg) | [Earlier](before-expanded-320.jpg) · [Now](after-expanded-320.jpg) | [Earlier](before-cordWide-320.jpg) · [Now](after-cordWide-320.jpg) |

## What changed in the public view

Each cell counts changed canvas pixels by seal, left to right. These comparisons use reduced motion and the same camera and zoom in both builds. The rectangles contain all three flask labels. The driver projects each existing copper tab into the canvas and counts changed RGB pixels before JPEG compression.

| View | 2× | Expanded 2× | 1× | Expanded 1× |
| --- | --- | --- | --- | --- |
| Half gate, 1120 | 767 / 681 / 604 | 915 / 797 / 702 | 206 / 186 / 170 | 247 / 226 / 195 |
| Half gate, 320 | 51 / 46 / 41 | 89 / 77 / 70 | 16 / 14 / 14 | 23 / 26 / 21 |
| Sealed flasks, 1120 | 167 / 180 / 173 | 201 / 201 / 203 | 54 / 60 / 56 | 60 / 62 / 60 |
| Sealed flasks, 320 | 10 / 10 / 10 | 22 / 25 / 22 | 4 / 4 / 2 | 8 / 10 / 9 |

Ten changed pixels have centres just beyond the projected rectangles, all in expanded 320 Sealed flasks views. Those pixels are included in the table and fall within the 0.75 px margin used for antialiasing. No changes in the sampled regions extend beyond that margin. The 48 drop-centre probes and all 96 samples around the central splice retain identical colours and screen coordinates.

At Half gate, all pale slit centres retain their earlier colour. At the more distant Sealed flasks view, four of the 48 total slit samples change. All four are on 320 at 1×, the three regular samples and the expanded middle sample. Fine features blend together here. On the 320 close-up the new highlight clears the bright threshold on the right seal alone at normal size. Expanded 2× gives two bright pixels on each seal. The threshold is R ≥ 158, G ≥ 145, B > 109 and an increase in red over 30. The count measures contrast. Physical phone readability remains untested.

The [desktop follow-up](../fit/README.md) fixes the original clip. In both archived art builds at 1120 × 790, the regular Sealed flasks canvas extends 16.16 CSS pixels below the viewport. The complete sample region and choice buttons remain visible. Expanding fits the canvas. All measured portrait layouts fit.

## Story and ordinary route

For each input on each build the [driver](../../../../qa/waxmark_tour.py) visits 28 [ferry story](../../../../qa/ferryman_tour_check.py) stops and follows all 16 directed choices. It checks the [seized arm](after-jam-320.jpg) and [closed gate](after-blocked-320.jpg), retries, manual zoom, both carriers in motion, [delivery](after-safe-320.jpg), Replay, Rewind, New run, saved-camera restoration, exit and reopening. Five short SoloCamera probes check forward travel. A second delivery with reduced motion confirms that the receipt appears only on Check seals and resets on New run.

The 16 additional route observations cover the Half gate and Sealed flasks detour, both sides of the crossing, the wheel, the assembly arm, Gate fault, the half-raised gate and restoration of the starting pose. The [record](tour.json) stores visits, route survey, ferry state and frame samples in `builds.before` and `builds.after` in keyboard then touch order. Pixel counts are under `matches[].frames`. The archive includes SHA-256 digests of 32 JPEG pairs and 32 unpacked RGBA rectangles.

## Repeat

Use Pillow and Playwright from the repository root. The first command verifies the archive offline. The live check uses Chrome, writes to scratch and checks per-seal counts within 3% or four pixels, whichever is greater. Omit `--touch` for keyboard.

```sh
python -B game/qa/waxmark_tour.py verify
python -B game/qa/waxmark_tour.py live .local-check/waxmark-story/live-touch --url http://127.0.0.1:7270 --touch
```

To regenerate, use Copperband and the initial Waxmark art publication at commit 415a509d0 respectively. Only the last command replaces the archive.

```sh
python -B game/qa/waxmark_tour.py http://127.0.0.1:5081 .local-check/waxmark-story/story-before
python -B game/qa/waxmark_tour.py http://127.0.0.1:7270 .local-check/waxmark-story/story-after
python -B game/qa/waxmark_tour.py seal .local-check/waxmark-story
```

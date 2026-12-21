# Dyer’s Cut · Where is the missing vane?

Open [Dyer’s Cut](http://127.0.0.1:5081/?world=marrakesh) and follow **Find the forgery → Hidden jars → Dyed screens → Water census → Census lens**. Try **Notched** first to study the [actual signature](quill-320-original.jpg). Choose **Try again → Smooth** to find the [machine copy](quill-320-copy.jpg).

The crew carved a feather with a gap running to its stem. The machine copied the outline without the gap. How much of the mark is the player actually seeing?

| 288 × 137, small WebGL view | Installed | Filled control | Pixels changed | Strong change |
| --- | --- | --- | ---: | ---: |
| Jar, 1× | [Cut](cut-original-smooth-288-1.webp) | [Filled](filled-original-smooth-288-1.webp) | 30 | 11 |
| Jar, 2× | [Cut](cut-original-smooth-288-2.webp) | [Filled](filled-original-smooth-288-2.webp) | 76 | 42 |
| Seal, 1× | [Cut](cut-seal-smooth-288-1.webp) | [Filled](filled-seal-smooth-288-1.webp) | 41 | 14 |
| Seal, 2× | [Cut](cut-seal-smooth-288-2.webp) | [Filled](filled-seal-smooth-288-2.webp) | 98 | 51 |

The [test](../../../../qa/slingpost_notch.py) plays 18 visits each with keyboard and emulated touch before the comparison. It keeps the world files intact. In one isolated browser page it restores the missing vane on the genuine feathers by omitting one skip in the mesh builder. The installed version then repeats in a fresh page. All 24 baseline views repeated exactly. No pixels changed in the eight controls looking at the machine copy.

The [record](test.json) counts a pixel as strong when at least one RGB channel changes by 32 or more on the 0–255 scale. At 1× the entire difference on the small jar view fits in six pixels by six, close to the lower edge. These counts describe image contrast. They cannot tell whether a player solved the puzzle. Next try a thin light edge on the two vanes beside the gap. Keep the opening, curved surface, existing clues and AI answer intact. Test both zoom levels, guided returns and portraits before replacing any art.

Run `python -B game/qa/slingpost_notch.py verify` with Python Playwright and Pillow. To recapture with Chrome, replace `verify` with the URL of a running Slingpost build.

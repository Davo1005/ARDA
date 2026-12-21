# Frostwheel · Who leads the stretcher?

At the bakery, the workers painted the rescue on a wall. Start [Frostwheel](http://127.0.0.1:5081/?world=montreal) and choose **Find the medics → Crew**. The [front worker](carry-320.jpg) wears blue. **Red** sends you to the [rear pole](wrongRear-320.jpg). **Retry → Blue** reveals [the bundle](bundle-320.jpg). Try the [other approach](crewLast-320.jpg) with **Die → Four → Crew**. Continue to [the medical chest](chest-320.jpg).

## What we measured

[Two tours](study.json) recorded 60 stops each on touch emulation and keyboard. The route records retain the original capture names. This folder includes six selected photographs per route. Both paths finished without browser errors. The [study](../../../../qa/presswell_coats.py) changes one coat at a time inside an isolated browser, repeating the original render as a control. No Frostwheel game asset changed. The two poses use the actual 1× and 2× camera heights.

| Bakery, 288 × 138 AA | Installed | Rear painted blue | Front painted red |
| --- | --- | --- | --- |
| 1× | [View](installed-smooth-288-1.webp) | [View](red-smooth-288-1.webp) | [View](blue-smooth-288-1.webp) |
| 2× | [View](installed-smooth-288-2.webp) | [View](red-smooth-288-2.webp) | [View](blue-smooth-288-2.webp) |

At 1×, replacing blue with red changed 61 pixels by at least 32 in one RGB channel. The largest change after grayscale conversion was 21. Replacing red with blue changed 64 pixels at that threshold with a grayscale peak of 20. Across eight views and two swaps none reached 32 grayscale levels. This is a colour sensitivity check. It does not measure player accuracy or simulate a particular visual impairment.

## Proposed next test

Give the front worker a light, directional cuff or shoulder mark and a matching shape clue in both accounts. Keep **Blue**, **Red**, the direction of movement, hand positions and the two camera heights. Check that the mark separates from the stretcher at 288 × 138, including in grayscale. Repeat both orders, retries, bundle, die, chest and return. Check any changed atlas view against Presswell first.

```powershell
python -B game/qa/presswell_coats.py verify
```

To capture a fresh baseline in a separate checkout, start the local game and run both commands. The second replaces this archive.

```powershell
python -B game/qa/spokeline_tour_check.py http://127.0.0.1:5081 .local-check/frostwheel-tour
python -B game/qa/presswell_coats.py http://127.0.0.1:5081 .local-check/frostwheel-tour
```

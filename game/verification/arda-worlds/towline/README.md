# Towline · a larger view of the first clue

Open the [Armenian gallery](index.html) from a local checkout. Compare 24 story openings, eight views from the tug and eight frames of walking bots. The controls show both images or either one on its own. The [viewer check](viewer.json) decoded all 80 images offline at widths of 320, 390, 760 and 1,280 px.

## Starting elsewhere

Use Git, Python 3.10 or later and the .NET 10 SDK. Follow the [handoff](../../../../context/START-HERE.md) to clone or update the project. Run the first two commands in the repository root. When the server starts, use a second terminal for the third.

```powershell
python -I -B game/qa/towline_smoke.py
python tools/run_local.py --port 5081
python -I -B game/qa/towline_smoke.py --url http://127.0.0.1:5081
```

The first command works offline with Python alone. It verifies the local game sources, [release](release.json), 144 [atlas pictures](atlas.json), archived measurements and gallery. The URL adds health, 24 map revisions and three served client files. HTTP alone cannot identify the running server binary. Restart the game from this checkout and reload the page. The [clean launch](portable.json) used 1,320 files from the Git index. Accounts and saved preferences stay local. New profiles start with ambience and footsteps off. The game respects each saved audio choice separately.

## Try it on a phone

In [Breakwater](http://127.0.0.1:5081/?world=harbor) select **Explore world → Follow the sand**. Find the two hourglasses. The second one is next to the boat. Tap the lit **2×** button once for the full pressure gauge. Turn the phone sideways, open the field journal and select **Walks**. Close the journal and choose **Signal tug → Fish → Tug glass**. Raise and lower the flag, then return to the start.

| Touch view | Waypane | Towline |
| --- | --- | --- |
| Water tug at 320 × 568 | [288 × 69](touch/before-breakwater.jpg) | [288 × 173](touch/after-breakwater.jpg) |
| Rotated to 568 × 320 | [502 × 62](touch/tug/before-webgl-320-landscape-2.jpg) | [289 × 229](touch/tug/after-webgl-320-landscape-2.jpg) |
| Journal in landscape | [Before](touch/tug/before-webgl-320-rotated-walks-2.jpg) | [After](touch/tug/after-webgl-320-rotated-walks-2.jpg) |

The [touch comparison](touch/README.md) found 16 cases of overflow in 502 screens on Waypane and none on Towline. At 320 × 568 the median height of the first picture rose from 136 to 191 px. The larger 2× view crops the left edge of the pressure gauge. Both timers fit. Use 1× for the whole dial.

All 24 first pictures gained height at 320, 360, 390 and 420 px. At 421 px all 24 kept the previous layout. The [width test](../../../qa/towline_widths.py) opens the story, resizes it, takes the first available choice and returns. It compares the clue, choices and pose rounded to nine decimal places. The [results](widths.json) include a digest of that matched state. Run `python -B game/qa/towline_widths.py verify` offline. To record new results, use Chrome and Playwright with separate servers. Run the driver with `before --url URL`, then `after --url URL` and finally `compare` to replace the report.

## The turn by the lighthouse

A 172 ms gap used to make the walking bot turn up to 21.21° per 60 Hz frame. In the [queued replay](burst/README.md) the new peak was 18°. The change affects only consecutive walking poses from a current Breakwater bot. Across 32 approaches the extra blend took at most 8.93 ms. The worst lag behind a received heading rose from 56.43° to 57.52°. All 50 target acquisitions were immediate. Regular delivery and fixed 70 ms delays produced the same turns as before.

[Regression checks](checks/README.md) matched all prior player fields, 384 starts, 150 cover positions, 2,368 fixed visits and 2,211,840 visibility rays. Six pursuit contacts remained. Four alternating pairs of fixed visits gave medians of 1,832.74 and 1,842.52 ms with overlapping ranges. Map revisions and the three [Breakwater atlas views](plates.json) stayed unchanged.

[Player checks](live.json) covered 19 flag visits, five timers, two wide views and a return with each input method. The keyboard test first flagged four height differences from the older Brineglass archive. [Fresh keyboard recordings](keyboard.json) on Waypane and Towline matched exactly, including the four heights. Chrome emulated touch. Delivery timings were simulated.

## Next checks

At 60 Hz the first step from rest can still turn 59.96°. A saved postcard can still require scrolling inside the journal to reach its pin. The [work queue](../../../../tasks/engineering/city-exploration.md#next-in-line) separates these from continuous walking and story framing.

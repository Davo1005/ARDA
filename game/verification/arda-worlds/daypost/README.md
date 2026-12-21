# Daypost · The opening at one o’clock

In [Parallax](http://127.0.0.1:5081/?world=observatory), choose **Explore world → Send a letter**. The snowy peaks, red seal, needle and two pale pins now fit in one view. The sun on the badge and the opening in the brass rim both point to one o’clock. Use that opening to slip a letter past the AI survey.

| [Crestmail](../crestmail/README.md) | Daypost |
|---|---|
| ![The close view cropped the pins](photos/before-sunletter-1120-letter.jpg) | ![The whole badge and the gap in the dial](photos/after-sunletter-1120-letter.jpg) |
| [Touch entry](photos/before-sunletter-320-letter.jpg) · [Return](photos/before-sunletter-320-clear.jpg) | [Touch entry](photos/after-sunletter-320-letter.jpg) · [Return](photos/after-sunletter-320-clear.jpg) |

Open the [Armenian comparison viewer](index.html) from a checkout. Select **Նամակը** for the opening or **Պատասխանը** for the green seal. The arrows cycle through 31 stops. Switch between the 320 and 1120 pixel captures and click either photo to see its original size.

## Starting elsewhere

Use [the handoff](../../../../context/START-HERE.md) to clone or update the repository. From the root of this release with Python 3.10+ and the .NET 10 SDK, run the archive check and start the game.

```text
python -B game/qa/daypost_smoke.py
python tools/run_local.py --port 5081
```

In a second terminal run `python -B game/qa/daypost_smoke.py --url http://127.0.0.1:5081`. The standard library check reads the [release](release.json), archived measurements and photo hashes. The URL adds a live check of the catalog and the story script. **The map revision alone cannot identify this release.** All 24 maps retain their revisions. A [fresh start](portable.json) from 1,319 tracked inputs matched the two local player ports.

## Playing the route

1. Press **Follow trail → Find mirrors → Centre → Read dial → Fit mirror**. The mirror starts at ten. Select **Turn +1** three times, then **Send**. If the beam hits the rim, turn again or read the dial.
2. Press **Check radio**. The crew’s green seal and the radio appear together. **View seal** returns to the mirror. **New letter** reopens the route.
3. Try the manual **2×** control on the radio. The two overview stops start wide and the next ordinary stop restores your chosen magnification. You can still zoom in far enough to crop the radio. Exiting restores the original position and lens.

Only [the Parallax story](../../../work/full-game/PrismYard.Server/wwwroot/frontline-tour.js) selects a new camera setting. It uses the existing overview behavior on `letter` and `clear`. The same file now uses LF endings on eleven previously mixed lines in the kiln story. Their content is unchanged. Match optics, the regular crew viewpoint, collision, art and audio settings remain intact.

## Evidence

* [Tour](tour.json) covers 56 states with each input. The first letter, receipt and repeat entry widened per input. The other 106 states matched, including the wide return in reduced motion. Comparison allows less than 1e−10 radians of yaw variation. [Player ports](live.json) repeated the complete route plus 26 choices per input covering every **Check radio** branch. [The viewer](viewer.json) loaded all 62 pairs at four widths.
* [Frame bounds](frames.json) project 286 vertices from the badge and 154 from the dial into the actual canvas. Both fit at entry and return at eight browser sizes, with minimum edge margins of 16.69 and 23.03 CSS pixels respectively. Neither intersects the expand button. At 844 × 390 the canvas is only 62 pixels high and the dial measures about 15 pixels across. Physical phone readability remains open.
* [Regression](checks/README.md) covers both teams, 384 starts, 150 cover positions, 22 walks, 98 saves and all 144 [atlas photographs](atlas.json). All 2,368 fixed visits completed without wall contact. The six prior pursuit contacts remain. Independent live room hit counts varied. All 3,987 compiled method bodies matched. Fresh sessions start with ambience and steps off. Saved choices return.
* [Case edges](edges/README.md) and [Salt Archive](salt/README.md) are private tests. Guards cover the original 54 apparent gaps but leave openings in a finer sweep and hide some opponent fragments. An earlier warning clears the steady 1,300 ms crossing. Longer holds introduce delays and leave failures at other departures. Neither trial changes player builds.

## Rendering cost

[Desktop measurements](timing.json) use the recorded camera, both story stages and two detail levels. Each mode rotates the old view, the wider view and a second old view through 48 paired blocks of six draws. Completion includes a pixel readback. The last column is the median change within pairs, in milliseconds.

| Renderer | Old median / p95 | Wide median / p95 | Paired change |
|---|---:|---:|---:|
| WebGL 800 × 450 | 3.00 / 4.00 | 2.90 / 3.90 | −0.10 |
| WebGL 360 × 204 | 1.30 / 1.60 | 1.35 / 1.90 | +0.10 |
| Canvas 640 × 360 | 11.10 / 17.80 | 10.70 / 19.80 | −0.225 |

The unchanged comparison had zero paired median change in all three modes. Canvas p95 rose by 2 ms. These measurements used a desktop browser with emulated touch for the narrow tour.

## Repeat the checks

The full checks use Chrome, Playwright, Pillow, Node 22+ and .NET 10. Use separate servers for Crestmail and Daypost in place of `OLD_URL` and `NEW_URL`. Capture commands update the tracked evidence, so use a disposable checkout. For the offline comparison use `verify` on the tour and cost scripts, and omit `--url` on the bounds check.

```text
python -B game/qa/sunletter_tour_check.py OLD_URL WORK/story-before --close-radio
python -B game/qa/sunletter_tour_check.py NEW_URL WORK/story-after
python -B game/qa/daypost_tour.py seal --work WORK
python -B game/qa/daypost_tour.py branches --url NEW_URL
python -B game/qa/daypost_frames.py --url NEW_URL
python -B game/qa/daypost_viewer.py
python -B game/qa/daypost_cost.py capture --before OLD_URL --after NEW_URL
python -B game/qa/daypost_edges.py verify
python -B game/qa/daypost_salt.py verify
```

[The three original station comparisons](plates.json) and the [rail and loft controls](controls.json) accompany the route records.

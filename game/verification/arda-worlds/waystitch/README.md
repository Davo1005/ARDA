# Waystitch · Frostwheel

The mill crew painted their escape on the bakery. Under the watchful red lens, two workers carry a friend through the snow. The rear coat has three brass buttons. The front coat carries a white arrow on a dark patch, pointing the same way as the rescuers.

[Compare 270 pairs](index.html) · [Find the arrow in grayscale](arrow/index.html) · [Play the rescue](story/README.md) · [Check the jar](jar/README.md) · [Review the 24 worlds](checks/README.md) · [Next study](pins/README.md)

## Starting elsewhere

Install Git, Python 3.10+ and the .NET 10 SDK. See [START-HERE](../../../../context/START-HERE.md) for checkout and update commands. From the repository root start the game. Run the second command in another terminal.

```powershell
python tools/run_local.py --port 5081
python -B game/qa/waystitch_smoke.py --url http://127.0.0.1:5081
```

This standard-library check compares the hashes at the Waystitch revision. Omit the URL for an offline check. Open the local copy of [index.html](index.html) directly to see the slider. Click **Մոխրագույն** to remove colour, **Սլաքը** for the leading coat or **Աչքը** for the lens. The **Կուժը** tab shows the second location. The **Ուղին** tab follows the rescue.

## Play

- [Frostwheel](http://127.0.0.1:5081/?world=montreal) — **Explore Frostwheel → Find the medics → Crew** or **Die → Four → Crew**. Try **Red**, then **Retry**. The hint identifies blue as the coat with the arrow. Choose **Blue** and follow the wheel on the blanket to the chest. The [tour](story/tour.json) follows 240 visits per build, including 12 returns and six postcards. At 320 × 568 the die-first prompt now wraps to three lines. Its 2× canvas is 288 × 136 instead of 288 × 149. The arrow remains visible. Use 2× if the ordinary view is too small.
- [Dyer’s Cut](http://127.0.0.1:5081/?world=marrakesh) — **Find the forgery → Hidden jars → Dyed screens → Water census → Census lens**. Try **Notched** or **Smooth → See original**. Switch to 1× to see the gold ring. At 1120 × 790 the ring clears the bottom by 9.386 pixels on both paths. The adjusted eye applies only at the stationary wide inspection. Walking, turning, crouching and combat retain their old cameras.
- The [jar tests](jar/tour.json) compare 152 views. All 33 earlier crops were resolved. None lost horizontal field. Ten older 2× WebGL poses still need vertical scrolling. The 48 WebGL touch poses retained their measurements. Touch tests used Chrome emulation. The release still needs a physical phone check.
- Background sound and footsteps start silent. Each respects its own saved choice.

## Art and gameplay

The [paired renderings](views/comparison.json) cover 14 viewpoints, four renderer modes, standing and crouched poses and both zoom levels. 160 pairs changed at the mural. The 64 die, market wheel, chest and press pairs match exactly. The [arrow study](arrow/README.md) isolates its two white faces from the rest of the art. The new lens, arrow, coats and snowdrifts add 49 faces to one mesh. A preflight caught three shutter rays sharing depth with a horizontal stripe. Staggering the rays between layers cleared all three.

The [server checks](checks/README.md) cover all 24 worlds. Both teams kept their starts, cover and bot paths. Frostwheel retained its 20,441 sampled positions, 256 door returns, 96 shelter returns, 472 occupied poses and 252,008 shot outcomes. All 64 matched clock schedules agreed.

The shared tour file changes revision identifiers for eleven worlds. Only Frostwheel changed geometry. All 144 [atlas images](atlas.json) stayed identical. The [three local plate comparisons](plates.json) match before and after compression. The other ten worlds retain their previous tour text.

## Frame times

[Local measurements](timing.json) use 864 frames per renderer per build, covering the mural, the leading coat and the view from the street. The two right columns pair 144 blocks. The control repeats the older build. Times are in milliseconds.

| Renderer | Presswell median / p95 | Waystitch median / p95 | Paired change | Control |
| --- | ---: | ---: | ---: | ---: |
| WebGL 800 × 450 | 3.60 / 6.10 | 3.60 / 6.30 | 0.00 | −0.05 |
| WebGL 360 × 204 | 1.40 / 2.20 | 1.50 / 2.30 | +0.05 | 0.00 |
| Canvas 640 × 360 | 14.40 / 16.20 | 14.50 / 16.10 | +0.10 | +0.10 |

The Canvas paired change matched the control. These values describe this browser and machine. See the [recorded blocks](timing.json.gz).

## Reproduction

The [release](release.json) changes five production files. A [clean start](portable.json) used 1,319 tracked inputs and matched 1,237 package assets. The local preview and both active player ports matched on the server assembly, 24 maps and 1,145 served files each. The [rescue](live.json) and [jar](jar/live.json) then passed on both player ports. Only 5081 is needed on a fresh checkout. Local accounts, settings and private storage stay on their original device.

To verify recorded evidence use Python, Playwright, Chrome and Pillow from the checkout root. The viewer and quiz run in Chrome from local files. The [full comparison guide](checks/README.md) covers the two game builds.

```powershell
python -B game/qa/waystitch_views.py verify
python -B game/qa/waystitch_cost.py verify
python -B game/qa/waystitch_story.py verify
python -B game/qa/waystitch_jar.py verify
python -B game/qa/waystitch_arrow.py verify
python -B game/qa/waystitch_pins.py verify
python -B game/qa/waystitch_viewer.py
python -B game/qa/waystitch_quiz.py
```

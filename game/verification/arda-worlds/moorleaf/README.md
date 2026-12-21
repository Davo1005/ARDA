# Moorleaf · postcards from 24 crews

Open the [Armenian gallery](index.html) from a checkout. Choose a hand-drawn mark, then **Բացիկը** to see the picture and read the clue. The gallery includes 24 original PNGs and 37 pairs of photographs. [Offline checks](viewer.json) exercised all 98 pictures at 320, 390, 760 and 1,280 px.

## Starting elsewhere

Install Git, Python 3.10+ and the .NET 10 SDK. See the [handoff](../../../../context/START-HERE.md) for clone and update commands. From the repository root run the first two commands, then use the third in another terminal once the game is listening.

```powershell
python -I -B game/qa/moorleaf_smoke.py
python tools/run_local.py --port 5081
python -I -B game/qa/moorleaf_smoke.py --url http://127.0.0.1:5081
```

The first command works offline with Python alone. The [smoke test](../../../qa/moorleaf_smoke.py) checks the tracked game inputs, 144 [atlas pictures](atlas.json), gallery, server sources and archived results. The URL adds health, 24 revisions and five client files. HTTP alone cannot identify the server executable. The [clean launch](portable.json) used 1,321 files from the Git index. Restart the game and reload the page together. Fresh profiles start with ambience and footsteps off. Each saved choice works independently.

## Pin a picture

Open [Breakwater](http://127.0.0.1:5081/?world=harbor) and choose **Explore world → Follow the sand → Save postcard**. Open **Field journal → Postcards**. Look for the sand timer next to the photo. Choose **Pin postcard**, then reopen the journal in the same browser at the same address. Open the saved entry to download its original PNG.

| 320 × 568 | Towline | Moorleaf |
| --- | --- | --- |
| Water tug | [Scroll 130 px](pin/before-breakwater.jpg) | [Pin in view](pin/after-breakwater.jpg) |
| Last tram | [Before](pin/before-switchyard.jpg) | [Torn ticket](pin/after-switchyard.jpg) |
| Station clock | [Before](pin/before-rosevault.jpg) | [Platform clock](pin/after-rosevault.jpg) |

[All 24 stories at both zooms](pin/README.md) kept the latest photo and pin within reach. Across 186 downloads the saved PNGs matched their originals byte for byte. Two separate captures in Saffron Tideworks differed by four pixels and one pixel. That variation also occurs on the older build. The [story marks](../../../work/full-game/PrismYard.Server/wwwroot/postcard-marks.js) are drawn from the saved world key. An older pin receives its mark when reopened. The artwork stays outside the PNG.

The [collection test](../../../qa/moorleaf_collection.py) pinned all 24 cards in one temporary profile, restarted Chrome and exported each one from the saved list. [The album](collection/album.json) records the order, camera, paths and hashes. The checked-in examples travel with the project. Personal pins stay in the local browser profile and origin. The existing [storage test](../../../qa/pinned_postcards_check.py) ran on desktop and phone with WebGL and Canvas. [All four quota failures](storage.json) left the previous saved photo and independent download available.

## Leaving the pier

After two stationary updates a Breakwater bot can take up to 75 ms to turn into its first step. This affects reversals over 120°. [Seven recorded departures](departure/README.md) capped the peak visible step at 80°, 40° and 20° on 30, 60 and 120 Hz clocks. At 60 Hz the prior peak was 59.96°. Backwards travel in the main set rose from 19.47 to 29.93 mm. Shifting the queued deliveries through eight offsets reduced the worst case from 293.58 to 144.70 mm. Timing matters. These are simulated connections and Chrome touch emulation.

[Both teams](checks/README.md) retained their routes, cover, starts and visibility. The four paired native runs had overlapping timing ranges. All 37 player fields matched. All three [Breakwater atlas poses](plates.json) stayed identical. The [local replays](live.json) on 5081 and 5080 each covered 19 flag visits, five timers, two wide views and a return.

## Atlas arrivals

An older pinned card can still be partly below the journal after an atlas trip, before entering the next story. At 320 × 568 the [24 arrivals](arrivals.json) clipped the bottom of the retained card and 21 hid the centre of its disabled pin. The [Switchyard arrival](pin/trip/after-arrived.jpg) shows the extra toolbar row.

A [CSS experiment](trial/toolbar.css) applied only to a test page fit all [24 cases](trial/arrivals.json) at that size. Compare [Switchyard](trial/switchyard.jpg), [Opal Viaduct](trial/opal-viaduct.jpg), [Glaze Circuit](trial/glaze-circuit.jpg) and [Breakwater](trial/breakwater.jpg). Verify the action labels, other sizes, rotation, returning to the story and previously dismissed clues before shipping it. The [queue](../../../../tasks/engineering/city-exploration.md#next-in-line) has the two follow-ups.

## Repeat

Run `python -B game/qa/moorleaf_collection.py verify` and `python -B game/qa/moorleaf_arrivals.py --trial` offline. With Chrome, Playwright and Pillow installed, the commands below replace the corresponding evidence. The atlas trial changes the test page only.

```powershell
python -B game/qa/moorleaf_collection.py collect --url http://127.0.0.1:5081
python -B game/qa/moorleaf_arrivals.py --url http://127.0.0.1:5081
python -B game/qa/moorleaf_arrivals.py --url http://127.0.0.1:5081 --trial
python -B game/qa/moorleaf_viewer.py
```

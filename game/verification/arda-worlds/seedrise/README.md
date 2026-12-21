# Seedrise · Glaze Circuit

The sorter marks cracked bowls for disposal. The growers have a use for this one. They fit the lost jade leaf, repair the seam with gold and use the bowl to grow food. The shoots now appear when the player sows the seeds.

[Compare 88 pairs and plant the bowl offline](index.html) · [Follow both orders](story/README.md) · [Open the jar journal](jar/README.md) · [See all 24 checks](checks/README.md) · [Inspect the ferry](ferry/README.md)

## Starting elsewhere

Follow [START-HERE](../../../../context/START-HERE.md). Install Git, the .NET 10 SDK and Python 3.10 or later. From the checkout root, start the local game. Run the second command in a second terminal. Without the URL the same script checks the recorded release offline using Python’s standard library.

```powershell
python tools/run_local.py --port 5081
python -I -B game/qa/seedrise_smoke.py --url http://127.0.0.1:5081
```

Open the local [album](index.html) in a browser. Drag the gold line, or focus it and use the arrow keys. In **Թասը**, choose **Ցանել սերմերը** to see the five shoots from the same angle. The game itself moves to the other side after planting. **Բացիկներ** contains actual game captures and **Օրագիրը** shows Dyer’s Cut. All 212 pictures loaded offline at four widths in [Chrome](viewer.json).

## Play

- Open [Glaze Circuit](http://127.0.0.1:5081/?world=seoul) and choose **Mend the bowl**. Take the shard and find the gold in either order. Choose **Check stamp → Fit leaves**. Look for two jade leaves in the glaze and the brown soil under the rim. Choose **Sow seeds**. The five new shoots are lighter than the foliage behind the bowl. **Before → After** compares the rejected bowl with the planted one. **Start again** resets the story.
- At [Dyer’s Cut](http://127.0.0.1:5081/?world=marrakesh) choose **Find the forgery → Hidden jars → Dyed screens → Water census → Census lens → Smooth → See original** and open **Field journal**. Compare **Notched**. The controls now fit in all 76 tested open views. The 152 closed views stayed unchanged. Test the six filters and reopen a pinned card after visiting a different landmark.
- At the first launch, ambience and footsteps are silent. The [checks](checks/README.md) include saved sound choices. Touch was emulated in Chrome. Physical devices remain untested.

## What changed

[Three production files](release.json) changed. Glaze Circuit is the only new world revision. Its [tray](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/seoul/seed-trays.js) builds a separate inspection scene with 581 rack faces during the joined step. The original 621 faces remain in combat and after planting. The [client](../../../work/full-game/PrismYard.Server/wwwroot/client.js) restores the scene on departure, failure and close. The [jar selector](../../../work/full-game/PrismYard.Server/wwwroot/yard.css) reserves room for the open journal.

The [fixed views](views/README.md) compare 36 cameras and settings. The [story](story/README.md) adds 108 paired visits with immediate saves, manual walks, direct exits and returns. The [Cableway regression](cableway/README.md) repeats 198 paired visits through the same scene restoration code. All 144 [atlas files](atlas.json) retained their hashes. Repeated renders of the three [Glaze Circuit plates](plates.json) also matched before compression.

The [clean build](portable.json) used 1,319 tracked inputs and matched 1,237 packaged assets. The preview and both player ports agreed across 24 arenas, the game assembly and 1,145 served files. Public [bowl](live.json) and [jar](jar/live.json) runs passed on both ports. Another computer only needs one local server. Accounts, sessions, databases and schedules stay local.

## Drawing times

[Timing results](timing.json) use alternating foreground tabs in headless Chrome. At each camera and zoom, discard the first four callbacks for steady motion. Each mode has 24 blocks per build and 576 measured intervals. The first interval separately includes switching the scene, rendering and waiting for the next callback. All times below are medians in milliseconds. These are browser callback intervals on one machine.

| Mode | Moving before | Moving after | First before | First after |
| --- | ---: | ---: | ---: | ---: |
| WebGL 360 × 204 | 17.70 | 17.70 | 17.55 | 196.90 |
| WebGL 800 × 450 | 17.70 | 17.70 | 17.60 | 195.00 |
| Canvas 640 × 360 | 19.65 | 19.50 | 21.35 | 198.55 |

The change adds a noticeable pause when entering or leaving the bare bowl. A [separate browser trial](preparation.json) kept the two prepared geometries and measured twelve switches in each renderer. Median first intervals fell to 18.60 ms on WebGL 800 and 40.05 ms on Canvas. All eight centre images matched. The trial held 16,007,112 bytes in vertex and normal arrays alone. Both preparations ran before measurement, moving work into setup. The production game still rebuilds on the transition. Check initial loading, memory release, renderer recovery and repeated visits before adopting a cache.

Other remaining issues include the [desktop story hint](story/README.md#desktop-footer-trial), the [bottom of the inlay at 1× on touch](jar/README.md#touch-trial) and the [covered frame notches](ferry/README.md) at Rime Ferry. Each has a browser experiment. The original layouts and story controls remain in place there.

## Repeat

With Chrome, Playwright for Python and Pillow installed, run the following from the Seedrise checkout. The [combat report](checks/README.md) covers the additional .NET and Node checks. Use two separate checkouts to repeat comparisons with Pinroll at commit `b7ff091244ba6d22368d224ae76830b3cd187743`. The test URLs assume Pinroll on 5081 and Seedrise on 7288. The two current player ports both run Seedrise.

```powershell
python -B game/qa/seedrise_views.py verify
python -B game/qa/seedrise_winch.py verify
python -B game/qa/seedrise_story.py verify
python -B game/qa/seedrise_story_fit.py verify
python -B game/qa/seedrise_jar.py verify
python -B game/qa/seedrise_ferry.py verify
python -B game/qa/seedrise_timing.py verify
python -B game/qa/seedrise_preparation.py verify
python -B game/qa/seedrise_viewer.py
```

For a separate timing run use `python -B game/qa/seedrise_timing.py capture --output timing-repeat.json`. The browser-only trial uses the Seedrise URL with `python -B game/qa/seedrise_preparation.py capture --url http://127.0.0.1:5081 --output preparation-repeat.json`.

# Kilnrest · Glaze Circuit

Open the [Armenian comparison](index.html) from a checkout. Start with **Հետո** and **Մինչև** on the 400 × 320 view. The journal scrolls independently. The Expand control sits between the arrow groups, clear of the blue rim and gold seam. All 70 pairs and the timing charts work offline at widths of 320, 390, 760 and 1280 pixels.

In [Glaze Circuit](http://127.0.0.1:5081/?world=seoul) choose **Mend the bowl → Take shard → Find gold → Check stamp → Fit leaves → Sow seeds**. You can collect the materials in either order. The growers reclaim the machine's rejected pottery and raise a seedling in it.

- [Bowl and journal](story/README.md) covers 108 paired visits and 1,160 layouts. In 716 cases the footer or controls previously needed scrolling. The narrow landscape pass checked 4,010 touch targets. All 32 saved cards match the current frame. Four desktop cards are shorter because the movement hint now fits.
- [Other sectors](panels/README.md) covers 356 observations. Single-choice story frames in 13 of the other 23 sectors recovered the hint in 32 cases. The ordinary Explore entrance and return still scroll by 51–57 pixels in the two desktop entry tests.
- [Controls and world checks](checks/README.md) covers both teams, 384 starts, 150 cover placements, bots, visibility, fresh requests, failed loads, cancellation and saved audio. A silent solo visit creates no audio context and loads neither combat cue index. [Keyboard and touch tests](audio.json) also exercised the next Join gesture without submitting a room. Waiting room controls retain their previous behavior.
- [Tray checks](trays.json) compare 152 fixed views, 125 Canvas draws, both geometry states, WebGL recovery and release of the two mesh preparations. Both captures were identical, so one copy is stored. The [three fixed atlas views](plates.json) have zero changed pixels. No map identifier changed.

## Entry timing

The [final measurements](timing.json) used Chrome at 1120 × 790 with an alternating build order. Each fresh page opened Explore twice. The table gives the median in milliseconds from activation to each request, the duration of the first draw, and total time to the test callback following the draw. These measures overlap. The total includes scheduling and excludes physical display latency.

| Renderer and visit | Pairs | Request before → after | Draw before → after | Total before → after |
| --- | ---: | ---: | ---: | ---: |
| Canvas first | 12 | 16.00 → 1.20 | 169.40 → 172.20 | 216.55 → 216.35 |
| Canvas repeat | 12 | 1.70 → 0.10 | 64.20 → 64.35 | 83.70 → 85.10 |
| WebGL first | 8 | 15.80 → 1.20 | 10.75 → 10.35 | 179.45 → 162.55 |
| WebGL repeat | 8 | 1.75 → 0.10 | 0.60 → 0.55 | 42.75 → 42.35 |

The earlier [708 ms observation](../claylight/README.md#glaze-circuit-timing) recorded 195.1 ms of drawing. Its missing timestamps cannot be recovered. In a new 762.4 ms Wakebend visit the response took 0.6 ms, scene preparation ended at 28 ms, and rendering began at 553.4 ms. In the longest comparable local Kilnrest visit the response took 0.6 ms, preparation ended at 26.8 ms and rendering began at 501 ms. The ready-to-draw interval includes application work and waiting for a callback. Further profiling is needed to attribute it. Canvas first visits were faster in six of twelve local pairs.

The same test included four pairs per renderer with 80 ms simulated network latency. Median first visits went from 450.5 to 302.1 ms on Canvas and 361.9 to 386.25 ms on WebGL. In a [separate run alongside other tests](timing-concurrent.json), a 724.2 ms Canvas opening waited 234.4 ms after rendering before the probe resumed. Both runs include outliers. These desktop tests cannot predict performance on physical phones.

## Starting elsewhere

Use the [Armenian handoff](../../../../context/START-HERE.md) to clone or update main. Python 3.10+ suffices for the offline check. The launcher also needs the .NET 10 SDK. Run from the repository root and use a second terminal for the last command.

```powershell
python -I -B game/qa/kilnrest_smoke.py
python tools/run_local.py --port 5081
python -I -B game/qa/kilnrest_smoke.py --url http://127.0.0.1:5081
```

The [clean launch](portable.json) used 1,319 inputs. The [release](release.json) checked 1,145 assets per port and 1,237 packaged files. [Post-install replays](live.json) used emulated touch on 5081 and keyboard on 5080. The web check validates health, map revisions and application files. Binary identity is recorded separately for the release machine.

To repeat browser captures use Python 3.11+, Playwright, Pillow and Chrome. In a disposable checkout serve Wakebend and Kilnrest separately. The [timer](../../../qa/kilnrest_timing.py), [audio probe](../../../qa/kilnrest_audio.py) and [tray tests](../../../qa/kilnrest_glaze.py) accept `capture --before URL --after URL` or `verify`. The linked reports give the full native and interaction checks.

# Drydock · Spindle Quay

[Open the Armenian comparison](index.html) · [Photographs](views/README.md) · [Rain in motion](rain/README.md) · [Gameplay across all 24 maps](checks/README.md)

The observer on the bridge stood 22 cm outside the roof. The whole scene received rain from there, including the person in the stair room. One step indoors made even the yard look dry. At the same 16,618 ms instant the 640 × 360 room view now has **zero** rain pixels in either renderer, down from 590. The yard retained all 604. Looking out from the kitchen now shows rain within the door.

The [rain pass](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/cape-town/rain.js) uses the seven entrances of four buildings and one open upper window. It projects both faces of an opening against the camera and clips the existing rain strokes. Near an entrance, outdoor rain recedes from the opening and returns across the view as the observer backs away. Interior figures on the same floor receive a conservative silhouette mask. It can also leave a small dry area near the shoulders. This screen effect does not model every piece of furniture, glass pane or outdoor prop. New building trim needs the same visual checks.

## Evidence

* [1,352 paired views](rain/comparison.json) matched exactly with rain removed. The intermediate pass drew 771 pixels of rain over the foreground figure across 24 indoor trials. The final pass drew none and kept 519 elsewhere through the opening. The actor in the yard retained all 152 overlaps. A [sill replay](rain/README.md) separates pixel centres on the boundary from centres strictly inside.
* [Gameplay](checks/regression.json) retained 384 starting seats, 150 cover sites, 2,368 visits, 384 pursuits, 3,072 races and 2,211,840 moving sight decisions. The existing fixed visit contact in Ink Junction and six pursuit contacts are still present. Background sound and footsteps started off and respected saved choices.
* [Both player ports](live.json) completed the Harbour walk with touch or keyboard, including saved progress, reload and replay. [Clean launch](portable.json) verified all 24 map revisions from 1,319 tracked inputs with an isolated data directory.
* [Release](release.json) compares Icebound `3d5a7b0099cf` with the installed game. The shared renderer refreshed 11 map hashes. Thirteen historical hashes stayed fixed. The 33 recaptured [atlas](atlas.json) plates matched their earlier versions. Only three uncompressed client files changed. The server sources did not change. The local assembly hash changed with the build. Each port served all 1,145 checked assets byte for byte.

## Frame timing

[Six-frame blocks](timings.json) use 800 × 450, full weather detail, four camera sweeps, 144 frames per build per renderer and a second Icebound control. Every order of the three pages runs once per camera. Forced completion reads a pixel after each render. WebGL completion medians were 5.40 and 5.45 ms with both 95th percentiles at 7.8 ms. Canvas medians were 82.1 and 64.4 ms. Its 95th percentiles reached 577.4 and 569.8 ms, with the control at 573.5 ms. The control and baseline also varied substantially, so this does not establish a speedup.

[Single-page playback](playback.json) measures animation-frame intervals in milliseconds without forced reads. Chrome opened one page at a time, with six warmup frames and 30 recorded intervals on each of the same four camera sweeps. These short local measurements include browser scheduling.

| Mode | Icebound median | Drydock median | Icebound p95 | Drydock p95 |
|---|---:|---:|---:|---:|
| WebGL | 17.8 | 17.8 | 18.5 | 18.4 |
| Canvas | 54.0 | 53.85 | 161.9 | 428.8 |

Canvas had six animation intervals over 200 ms in Icebound and seven in Drydock out of 120 each. That extra long interval moved the 95th percentile into the cluster of pauses near half a second. The median Canvas submission was 58.5 ms before and 55.2 ms after. No cause can be assigned from this short run. Separate software drawing, browser scheduling and presentation when profiling the remaining stalls.

## Repeat

From the repository root, start the game with `python tools/run_local.py --port 5081`. Open [Spindle Quay](http://127.0.0.1:5081/?world=cape-town) and walk from the raised bridge into the east workshop. Turn back towards the clock. Check the upper window above the open book, then repeat while zoomed. With Chrome, Playwright and Pillow installed, use a second shell.

```powershell
python -B game/qa/drydock_smoke.py
python -B game/qa/drydock_rain.py verify
python -B game/qa/drydock_views.py verify
python -B game/qa/drydock_chart.py --verify
```

For timings, serve Icebound and Drydock on separate loopback ports with isolated data. The following commands use example ports and write fresh results outside the archive.

```powershell
python -B game/qa/drydock_cost.py http://127.0.0.1:7242 http://127.0.0.1:7241 timings-local.json
python -B game/qa/drydock_playback.py http://127.0.0.1:7242 http://127.0.0.1:7241 playback-local.json
```

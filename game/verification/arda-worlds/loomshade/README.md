# Loomshade · the watch lens turns

[Play Opal Viaduct](http://127.0.0.1:5081/?world=opal-viaduct) and choose **Explore world → Fly signal → Gold → Fly → Right → Star**. The machine follows the crew's kite as two pennants open below the span. Answer Moon first to try the hint, or pull Left to watch the line go slack. The new effect also appears in the settled reduced-motion view.

[Open the Armenian comparison](index.html) locally. On the first tab choose a zoom, slide through seven instants and compare the eye before and after. The second tab follows the whole challenge on keyboard or touch. The last tab isolates the character behind C3 while A3 approaches the crossing.

![The drone follows the kite as the pennants open](signal/after-webgl-2-120.png)

## Release checks

Only [the kite flight script](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/opal-viaduct/kitewire.js) changed in the game. One map revision changed. No new audio, lights in live combat, control settings, route rules, player models or collision surfaces were introduced.

- [Lens and flight](signal/README.md) cover 484 animation steps per edition and 56 photo pairs. Of the 90 [flight reference images](tour/flight.json), only the two successful endpoints changed. The [two local listeners](live.json) each completed all 18 links over 36 visits without browser errors.
- [The A3 approach](edge/README.md) reveals why a lighter wall cannot fix the weakest view. C8 occupies the pixel behind C3. The test material stayed in one private browser page. On both mark assignments C3 still takes the second shot at step 112.
- [The occupied room](routes/README.md) kept all 5,344 geometric and colour mask readings and the recipients of 1,152 distinct shots. Both 16-seat rooms discarded the Explore signal. The 32 bot paths matched at all 31,640 samples.
- [The 24-map comparison](checks/README.md) includes 384 starting positions, 150 cover checks, 22 guided walks, 384 completed pursuits, 3,072 opening races and both audio settings. Background and steps start muted and independent choices persist. Two previously recorded Opal pursuit contacts remain. All 144 atlas photographs and [three fresh views](plates.json) still match.
- [Salt Archive](salt/README.md) compares four alternatives at the A6 crossing. Variable update durations expose six late stops in each order. The [earlier warning study](brake/README.md) follows those cases. No trial changed bot movement in the game.
- [Coil Market](mural/README.md) recorded 6,144 frames at the repair wall and gate. A [private letter study](wax/README.md) found that changing the wax colour alone still leaves only one column of chevron pixels at the unsmoothed gate. The player's artwork stayed intact.

## Timing

The [frame measurements](timing.json) used a second copy of Twinfoil as a control. Each build drew 864 measured frames per surface in 144 matched six-frame groups across both load directions, all six draw orders, two detail levels and both zooms. The camera moved slightly during each pass. The three windows begin at animation steps 0, 12 and 60. Times include a readback after drawing. Values below are milliseconds. The median paired block difference was 0.00 ms on all three surfaces.

| Surface | Median before → after | p95 before → after | Control p95 |
|---|---:|---:|---:|
| WebGL 800 × 450 | 2.45 → 2.40 | 3.6 → 3.6 | 3.6 |
| WebGL 360 × 204 | 1.20 → 1.20 | 1.9 → 1.9 | 1.9 |
| Canvas 640 × 360 | 8.30 → 8.25 | 9.3 → 9.5 | 9.4 |

These are desktop measurements in Explore. A physical phone and live network play can give different results.

## Starting elsewhere

Follow the [handoff](../../../../context/START-HERE.md) for Git, Python 3 and the .NET 10 SDK. In a clean checkout of this release, start the game from the repository root.

```sh
python tools/run_local.py --port 5081
```

Use a second terminal for the check below. Omit the URL for an offline verification using just the Python standard library. The script checks this release's source bytes, evidence and atlas. It will flag subsequent intentional changes to these files.

```sh
python -B game/qa/loomshade_smoke.py --url http://127.0.0.1:5081
```

The [staged publication](portable.json) was built from 1,319 tracked inputs. Both [player listeners](release.json) were checked against 1,237 packaged web files and 1,145 publicly served assets each. Accounts, browser settings and running servers remain local to each computer.

## Detailed replay

For the following checks, use Python 3.10+, Playwright, Pillow and Chrome. The viewer command regenerates its data script and records the browser version. The preceding commands read the archived measurements.

```sh
python -B game/qa/loomshade_signal.py verify
python -B game/qa/loomshade_tour.py
python -B game/qa/loomshade_cost.py verify
python -B game/qa/loomshade_routes.py verify
python -B game/qa/loomshade_edge.py
python -B game/qa/loomshade_salt.py verify
python -B game/qa/loomshade_brake.py verify
python -B game/qa/loomshade_mural.py verify game/verification/arda-worlds/loomshade/mural
python -B game/qa/loomshade_wax.py
python -B game/qa/loomshade_viewer.py
```

To take new readings, launch [Twinfoil](https://github.com/Davo1005/ARDA/commit/48f4f2595ce1c9e2141ed9753e9534b5fe2fd372) and this version on different ports. Use a separate worktree to keep the originals. The signal and timing commands accept `capture --before OLD_URL --after NEW_URL`. To compare walk and flight records, run `kitewire_tour_check.py` and `kitewire_flight.py` once per URL with separate output folders. Use `loomshade_tour.py --before OLD_WALK --after NEW_WALK --flight OLD_FLIGHT NEW_FLIGHT`.

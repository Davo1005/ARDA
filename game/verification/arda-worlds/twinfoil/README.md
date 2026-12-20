# Twinfoil · Opal Viaduct

The AI still signals a safe crossing. The crew marked the actual route with two holes in gold foil. In [the local game](http://127.0.0.1:5081/?world=opal-viaduct) choose **Explore world → Fly signal → Gold**. Compare with Teal, read the vane, fly the kite and find the flags. The dark strip now opens out towards the pale ends of the marker on both sides of post 30.

[Open the Armenian viewer](index.html) from a checkout. The first tab compares both faces and both approaches, the second follows nine stops on touch and keyboard, and the third lets you turn by 1/16 pixel. All pictures are local.

## What changed

Only [the foil geometry](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/opal-viaduct/waypost.js) changed in the player package. Four new faces bring the map to 17,691. The marker occupies the same area on the post. All seven holes, the blank reverse, the two colours, the camera and the player's smoothing setting are preserved.

- [The two approaches](posts/README.md) gained 88 split readings with no loss across 612 small turns. The far approach still has 150 misses. This is a screen measurement on desktop Chrome. Recognition on a physical phone remains open.
- [Both teams](routes/README.md) retained the same outcomes for 912 accepted shots and all 2,656 silhouette masks. The 32 paths matched for 31,640 positions. The two existing pursuit contacts remain. Each of the two full rooms shed the kite and flags on entry to live play.
- [The flight](tour/flight.json) matched across 90 distinct file names in WebGL and Canvas, including reduced motion and exit. [The walk](tour/tour.json) matched at both zooms for 36 visits per viewport. The local release repeated it on [both ports](live.json).
- [All 24 worlds](checks/README.md) kept their routes, 384 starts, 150 cover checks, 22 guided walks and silent defaults for background and footsteps. Saved audio choices persist. [All 144 atlas photographs](atlas.json) stayed identical. Three new [camera comparisons](plates.json) confirmed that no atlas replacement was needed.
- [Salt Archive](salt/README.md) has a separate navigation experiment. The timed pause clears seven difficult controls per planning order but delays arrival and still misses some crossings. The game retains its existing movement.

### Follow-up checks

At [the edge of cover](edge/README.md), C3 contributed just one pixel at the weakest standing angle with smoothing off. The difference from the empty control was one RGB level. This needs a moving comparison before changing the background.

[Coil Market](coil/README.md) kept both sides of the print. At 1× the paired estimate was +0.100 ms in both load directions, with larger variation between control runs. The combined estimate for both zooms was 0.000 ms. All ten reference images, 13,692 clear doorway samples and 24 blocked samples matched.

## Frame time

[Paired measurements](timing.json) used two copies of Sealwake and one Twinfoil copy. Three cameras face the post without other players. Both load directions, all six execution orders, both detail levels and both zooms contribute 144 blocks of six completed frames per build on each surface. The paired median block difference was 0.00 ms on all three. Values below are milliseconds to completion. Tail variation is comparable with the control. These are local renderer measurements without the full match load.

| Surface | Median before → after | p95 before → after | p95 second baseline |
|---|---:|---:|---:|
| WebGL 800 × 450 | 3.0 → 3.0 | 5.0 → 4.6 | 4.9 |
| WebGL 360 × 204 | 1.4 → 1.4 | 2.0 → 2.1 | 2.2 |
| Canvas 640 × 360 | 13.8 → 13.8 | 16.8 → 17.0 | 16.9 |

## Starting elsewhere

Use a clean checkout of main with Git, .NET 10 SDK and Python 3. The [handoff](../../../../context/START-HERE.md) includes first checkout and update instructions. From the repository root run the following in separate terminals.

```sh
python tools/run_local.py --port 5081
```

```sh
python -B game/qa/twinfoil_smoke.py --url http://127.0.0.1:5081
```

Omit the URL to check the archive offline with Python alone. The check expects this release's source and atlas. Later releases may legitimately change them. The [delivery record](release.json) identifies the parent, both ports and their 24 map revisions. The [staged publication](portable.json) used 1,319 source files. Each player listener served 1,145 verified assets from 1,237 packaged web files. No account files or local preferences travel with this patch.

For the detailed browser checks install Python Playwright and Chrome. The following commands use the saved samples. The viewer test rebuilds the small data script and its browser report locally.

```sh
python -B game/qa/twinfoil_posts.py verify
python -B game/qa/twinfoil_routes.py verify
python -B game/qa/twinfoil_tour.py
python -B game/qa/twinfoil_cost.py verify
python -B game/qa/twinfoil_salt.py verify
python -B game/qa/twinfoil_edge.py
python -B game/qa/twinfoil_coil.py verify game/verification/arda-worlds/twinfoil/coil
python -B game/qa/twinfoil_viewer.py
```

For new captures, use the [parent revision](https://github.com/Davo1005/ARDA/commit/d37c24d7244596373ff14056df70305b25610714) and this checkout on separate ports. Pass their base URLs to the posts and cost tools with `capture --before OLD --after NEW`. Save each run of `kitewire_tour_check.py` and `kitewire_flight.py` in its own folder. Pass the four folders to `twinfoil_tour.py --before OLD_WALK --after NEW_WALK --flight OLD_FLIGHT NEW_FLIGHT`. Use separate output folders to retain the originals.

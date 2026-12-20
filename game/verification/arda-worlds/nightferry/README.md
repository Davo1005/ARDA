# Nightferry · Salt Archive

[Compare the eight stops offline](index.html) · [Visit Salt Archive](http://127.0.0.1:5081/?world=salt-archive) · [Verified build](release.json)

[![A red paper boat passing under the archive eye](views/after/webgl/harbour.webp)](index.html)

On the Salt peaks approach, look past the sign toward the bank of drawers. The red sail carries a page across the lake under the machine eye. Follow the little lamp around the right end of the cabinet. On the other side the same fold is a fox guarding an open book. The two halves share the old keeper, the gold thread and the line of the mountains.

[![Fox above the open book on the opposite side](views/after/webgl/shore.webp)](index.html)

## What changed

The two prints sit within shelf 20's original profile. The shelf grew from 2,005 to 2,310 triangles. The other 26,982 triangles and the sunlight projection match. [Baked depth](edges/sunlight.json) changes only in the low-order channel at 12 of 262,144 texels. The artwork changes no route, collision, movement, objectives, bot logic, aiming, effects or audio. Background and footsteps remain silent on first launch. Saved choices take precedence.

* [Camera comparison](views/comparison.json) covers 61 poses in both WebGL and Canvas before and after. The offline viewer offers eight stops, two heights, two zoom levels and a draggable comparison. Its two magnifiers accept clicks, taps and arrow keys. The machine reader hides most of the fox in the distant shot. Look for the ears just above it.
* [Atlas](atlas.json) retains the original reference in `source` and `before`. Compare `after` with [Wickflash](../wickflash/atlas.json) for this release. Two of 144 pictures changed at fixed viewpoints. Only the Salt Archive map revision changed from Wickflash.
* [Gameplay](checks/README.md) covers 24 worlds, 384 starts, 150 cover checks, 2,368 visits, 384 chases and 3,072 races. All 4,060 shelf masks and 720 station masks match. Body and equipment stay separate. The existing C2 view of A2 through gear remains unchanged.
* [Approaches and bot routes](routes/README.md) retain all ten paired ledgers. The 32 movement traces contain 23,366 samples. The experiment reproduces the 442 versus 576 update return at 60 Hz. Moving only the departure feet accounts for 573 updates. The sweep to the first cell changes at the edge of shelf 19. Keep the experiment isolated.
* [Sightlines and lamp tests](edges/README.md) preserve 32 shot views and 40 actor controls. Reducing the disks saved 88 triangles but changed the keeper's hand and knots. Both p95 values were 8.9 ms. Keep the complete drawing.

## Cost of the two prints

[Paired drawing times](timing.json) in milliseconds at 800 × 450. Each view has 96 paired blocks of six draws. Browser page creation order and the side drawn first both vary. The last column pairs block medians before taking the median difference.

| View | Median, old → new | p95, old → new | Paired change |
| --- | ---: | ---: | ---: |
| Boat | 5.5 → 6.6 | 8.5 → 9.5 | 0.95 |
| Fox and ledger | 5.4 → 6.65 | 8 → 9.4 | 1 |
| Oblique approach | 5.3 → 5.9 | 8.8 → 9.4 | 0.375 |
| Lamp return | 5.9 → 6 | 9.7 → 9.7 | 0.1 |
| Charge bank control | 3.8 → 3.8 | 7 → 7.2 | -0.025 |
| All 2,880 draws per edition | 5.2 → 5.9 | 8.8 → 9.4 | 0.35 |

Both orders show a cost when the print fills the view. The boat and the ledger add about one millisecond each when viewed head on. The control at the charge bank is nearly flat. Next, test a cheaper backing behind the paper while preserving the pinheads, gaps, shading and return shots. Measure it against a second unchanged copy.

## Separate timing check for the hit marker

[Room replay](frame.json) compares Larkstamp, Wickflash and an independent second process running the identical Wickflash package. This experiment predates the new prints. Two process orders cover three openings, hits and misses, 1× and 3× at 640 × 360. Each of the 144 cases records the initial draw, the first 105 ms draw, then the warmed samples. Each row gives render time, time in the finish call, time reading one pixel and total time in milliseconds. A synchronized read can also wait for preceding work.

| Median paired change | Larkstamp → Wickflash | Larkstamp → copy | Wickflash → copy |
| --- | ---: | ---: | ---: |
| WebGL | −0.15 | −0.075 | −0.1 |
| Canvas | +0.1 | −54.05 | −4.9 |

There is no consistent marker penalty in this run. At the Rosevault north opening the Wickflash Canvas median read took 639.75 ms of a 645.85 ms median total. The Salt control took 20 ms total. Even identical builds differ and other QA workloads overlapped parts of the replay. These are local diagnostic draws. Measure actual frame pacing with reads disabled before attributing the delay to gameplay.

## Recheck on another computer

Follow [the launcher instructions](../../../../context/START-HERE.md). A [clean Windows copy](portable.json) of the 1,312 runtime files started on the same computer and matched all 24 revisions. The [two local ports](live.json) cover keyboard and emulated touch walks, including saved completion. Both passed the same 1,138 HTTP asset hashes. Physical phones and another GPU remain untested.

For the offline checks use Python, Pillow, Playwright and Chrome from the repository root. For the paired tests serve Wickflash (`05b81c0`) and this release separately. Substitute their URLs for BEFORE and AFTER. Write fresh results to a scratch directory. The [Wickflash shot harness](../wickflash/edges/README.md) supplies the room fixtures for the separate timing check.

```sh
python -B game/qa/nightferry_viewer.py
python -B game/qa/nightferry_routes.py verify game/verification/arda-worlds/nightferry/routes
python -B game/qa/nightferry_views.py BEFORE AFTER .local-check/replay/views
python -B game/qa/nightferry_cost.py BEFORE AFTER .local-check/replay/timing.json
python -B game/qa/nightferry_frame.py .local-check/larkstamp-live .local-check/wickflash-live .local-check/replay/frame.json
```

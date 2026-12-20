# Opal Viaduct · A3 aims at C8 and hits C3

[Comparison](comparison.json) · [Twinfoil shots](before-edge.json.gz) · [Loomshade shots](after-edge.json.gz) · [Before traces](before-lines.json.gz) · [After traces](after-lines.json.gz)

**The line opens twice.** A3 hits C8 at tick 105. At tick 112 the same centre aim crosses standing C3 first. A3’s line passes 294.479 mm from C3’s centre, inside the 450 mm radius. The server encounters C3 at 44.044 m and would reach C8 at 51.720 m. Cover stops the shot at 26.884 m one tick earlier and 35.504 m one tick later. These distances use the standing pair on assignment A.

Each release replayed two racers in a fresh 16-seat room at every tick from 102 through 122. The other 14 players stayed at spawn. Two assignments, both shooting directions and all four standing and crouching combinations give **336 accepted shots**. Of those, 24 hit the intended player, 8 hit C3 and 304 missed. Both publications gave identical damage, sight and collision results. The [original 912 controls](../../twinfoil/routes/README.md) also matched. They share 96 shots with the sequence, for 1,152 distinct cases.

## The C3 silhouette

Each number counts pixels that change colour inside C3’s silhouette when the renderer hides C3. A3 and C8 stand. Both assignments agree. The camera follows A3’s exact aim at C8 in each frame. The [earlier camera turn](../../twinfoil/edge/README.md) shifts that aim and tests a different view.

| Graphics | 109 | 110 | 111 | 112 | 113 | 114 |
|---|---:|---:|---:|---:|---:|---:|
| WebGL 800 × 450 | 15 | 15 | 11 | 9 | 4 | 4 |
| WebGL 360 × 204 | 8 | 4 | 3 | **1** | 2 | 0 |
| Smoothed WebGL 360 × 204 | 32 | 19 | 21 | 4 | 9 | 5 |
| Canvas 640 × 360 | 14 | 6 | 6 | 5 | 4 | 2 |

C3 first contributes colour at tick 109. At 360 × 204 without smoothing, the standing view alternates between zero and one pixel from 114 to 122. Hiding all carried equipment keeps every C3 geometric mask and every tick 112 reading intact. The only C3 pixel count that changes with equipment occurs at tick 110 with smoothing, standing A3 and crouched C8. It rises from 18 to 20 on both assignments.

All **5,344 paired mask readings** matched across releases, including the recorded colour measurements. The original 2,656 controls are joined by 1,344 views of the aimed rival and 672 views each of C3 with and without equipment. Desktop Chrome simulated the narrow viewport. A single pixel gives little evidence that a person can recognise C3.

## From two flags to a live match

After *Fly signal → Teal → Gold → Vane → Fly → Right → Star*, the settled flight returned 299 faces in [Twinfoil](before-live.json) and 305 in [Loomshade](after-live.json). We closed Explore without reloading the page and played Gun Game with 15 bots on temporary servers. All 295 and 291 active frames respectively retained the 108 permanent survey light faces. No kite or tug state entered the matches.

The two OpalArrivals runs preserve 31,640 samples across 32 walks, 128 opening assignments, crossings, returns and patrols. Both teams reached the deck first 64 times each.

## Verify

Run `python -B game/qa/loomshade_routes.py verify` from the repository root with Playwright and Pillow installed. The offline verifier restores the second publication from each saved baseline and its paired change record, checks both digests and replays the ordering of the two target distances.

For new Chrome and .NET 10 captures run the [driver](../../../../qa/loomshade_routes.py) with `before`, `after`, then `compare`. The defaults use Twinfoil on 5081 and Loomshade on 7255. Supply `--publication` and `--url` for other locations. The [live rooms](../../../../qa/loomshade_routes_live.py) use 7280 and 7281. The [server replay](../../../../qa/loomshade_routes.cs) writes the full sequence and separate line measurements. Pass `--arrivals` with the sealed directory of the corresponding OpalArrivals run to reuse its records.

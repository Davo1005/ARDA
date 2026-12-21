# Stitchrail · West drying rack

The west rack in Cinder Library now has a visible barrier on all 120 sampled lines stopped by the server. The two sheets, seam and end boards still leave all 96 successful lines open. [Recorded results](comparison.json) · [North rack controls](../../boundleaf/routes/README.md)

## Occupied rooms

C1 and A2 walk to opposite sides of the rack from spawn. The other 14 players keep their seats. The test alternates the shooter and combines standing and crouching for both players. The first three sets of shots aim through the two sheets and the seam. The remaining sets test all four edges. On Boundleaf sixteen blocked shots per edge and eight across the seam missed the visible surface. All **72 gaps** found on Boundleaf close on Stitchrail. The server's first stop and every recipient stay the same.

Each edge uses signed offsets of 4, 40 and 180 mm inside and outside the cover. Player endpoints use a 2 mm tolerance. The west rack is 380 mm deep, so the two deepest rows remain 20 mm apart. All 216 west shots are distinct. The north control still uses 216 shots with 208 distinct lines. The north and south approaches to that narrower rack share a centre line.

The new west end boards reach both faces of the original box at z 24.61 and 24.99 m. Across the 72 repaired lines the first model intersection lies between 0 and 184.17 mm behind the server boundary. On 32 previously marked lines the surface moves 12–133.38 mm closer. On the north rack, sixteen blocked end-on shots meet the same oak 3.00–3.01 mm farther in because the inlays now sit flush. All 120 north stops still meet visible material.

## Movement

| Per build | West | North control |
| --- | ---: | ---: |
| Navigation legs | 48 | 48 |
| Navigation steps | 22,742 | 21,145 |
| Wall contacts | 0 | 0 |
| Largest arrival distance | 256.33 mm | 145.71 mm |
| Close passing steps | 628 | 628 |
| Minimum walking clearance | 20.41 mm | 18.74 mm |

All 16 seats independently approach each rack, turn around and return. The eight passing runs per rack cover both faces, directions and player heights. The server and rendered scene both keep torso sight open throughout.

## Actor measurements

For each west-side pass we hold the camera at the opposing player's position and follow the rival with its bearing. The 27 stations cover both sheets and the central binding. At each station Chrome renders the current position with the displayed stride, then the same actor at its interpolated 20 Hz position. There are 432 passing views, 216 aimed views and 512 checks repeated from Boundleaf.

Each pose runs with equipment and with the held item hidden on WebGL 800 × 450, WebGL 360 × 204 with smoothing off and on, and Canvas 640 × 360. The 9,280 comparisons track target area and colour separately. WebGL records depth-tested pixel positions and alpha. Canvas records where the target adds depth. Within that area both count pixels whose colour changes with the actor present. The WebGL check also records contrast strength. These desktop readings do not establish recognition on a physical phone.

**All successful shots still show a rival.** On the west rack, the standing A2 view of standing C1 at the north edge retains 929 of its previous 1,638 visible pixels in narrow WebGL. The nominal line is 4 mm outside cover. Both players keep the centre shot open. The table shows the smallest contrasting area on a clear line and the lowest retained fraction of the depth-tested mask among all 96 clear lines. The minima agree with and without equipment.

| West rack | Minimum visible pixels | Least retained coverage |
| --- | ---: | ---: |
| WebGL 800 × 450 | 3,411 | 57.17% |
| WebGL 360 × 204 | 748 | 56.72% |
| Smoothed WebGL 360 × 204 | 979 | 59.92% |
| Canvas 640 × 360 | 2,164 | 57.24% |

For the west rack, 112 of the 120 blocked shots showed at least part of a rival before the work. That number falls to 96 in every pass. The boards hide the last fragment in eight cases 40 mm inside the edges and eight cases 180 mm inside. All were already blocked by the server. The seam still shows some of the rival in every case, with at least 89 contrasting pixels.

All 768 clear north projections retain their original target masks. The thinner inlays change 118 blocked north masks without hiding another rival. Both racks retain exact coverage in all 5,120 passing views. Background colour can still affect contrast there. Overall 1,590 masks change across the two racks, including 1,530 differences in covered pixel count. A further 3,957 readings change in colour alone.

The repeated opening sweep covers 129,056 accepted shots per build with 760 intended hits and no interceptions. The [shelf 19 control](../../moonwake/cinder/README.md) repeats the earlier 636 stationary and 368 moving shots. At aim 14, the displayed target still trails the current position by 150 mm on the eight hits.

## Reproduce

Use the repository root with Python, Pillow and Playwright. The offline check reads the archive without opening a browser.

```
python -B game/qa/stitchrail_routes.py verify
```

To record again, serve the matching publications separately. Chrome, Node and the .NET 10 SDK are also required.

```
python -B game/qa/stitchrail_routes.py capture --before .local-check/boundleaf-live --after .local-check/stitchrail-live --baseline-url http://127.0.0.1:5081 --candidate-url http://127.0.0.1:7264
```

The [driver](../../../../qa/stitchrail_routes.py) writes west-specific copies of the [room checks](../../../../qa/airwave_routes.cs) and [triangle checks](../../../../qa/airwave_routes.mjs) to scratch storage. It changes the block, coordinates and route targets. The same original checks also run against the north rack. Fresh north and shelf baseline readings match the [Boundleaf archive](../../boundleaf/routes/comparison.json). The verifier reuses that copy, reconstructs the two new actor passes from changed rows, checks complete digests and recomputes the comparison. In the comparison, `visits` describes the west rack and `north` describes the control. The groups `edges`, `seam` and `prior` subdivide the west `blocked` group.

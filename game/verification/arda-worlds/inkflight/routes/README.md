# Inkflight · Coil Market routes and opening turns

## Print workshop

Both teams walked the lane from x=42.5 to 53.075 at z=10, passed both door thresholds and returned upright and crouched. The eight traversals took 435 ticks upright or 841 crouched at 60 Hz, totalling 5,104 movement updates. The smallest remaining clearance was 437 mm. Each of 16 starting seats also approached and returned along the same seven stops. All 224 bot legs finished with one plan and no wall contact. The 56 reciprocal sight probes include 16 clear and 40 blocked. Collision and torso lines do not establish the number of visible character pixels.

## Opening trials

Keep the live layout. A thin cap can change the cost of a neighbouring cell before it removes a useful shot. At the west end of #111, increasing the test extension from 25 to 26 mm changes nine routes without removing any additional hits. At the east end of #108, increasing 350 to 351 mm changes 17 routes, again with no additional protection. The 349 mm alternative keeps the original paths. These boundaries apply at the sampled millimetres and this mesh resolution.

For each of the 16 layouts the isolated harness replays all ten directed pairs in the occupied room. It checks 109 stationary aim samples, four stance combinations and three models, plus the original moving and return controls. All trial additions stay inside the test process. Each of the 48 routes uses the production planner, steering and movement. The cost audit reprices the original and replacement grids with both sets of numeric neighbour masks. A missing cost means an edge is gone. It charges ten units per step, three when entering a cell with fewer than four neighbours and 26 for a narrow edge. These first plans have no busy or avoided cells. The audit separates the first affected grid cell from the first change to the steering target.

With 349 mm at #108 and 26 mm at #111, the three cells at x=−0.8, z=−21.6, −21.2 and −20.8 lose all edges. The old C8 approach passes one column west and stays legal. Its three neighbours at x=−1.2 each lose the east link. C8’s old and new A paths both cost 670 on the original graph and 679 on the trial graph. At tick 110 the controller aims toward z=−10 instead of −8.4 and enters deck A 55 ticks earlier. On the kitchen route C7’s old path rises from 2,210 to 2,213, while the replacement stays at 2,210. Six other kitchen routes change in tied searches with no increase in total cost.

A separate priority-queue probe uses identical anchors and a copy of the server’s search order. It reproduces each production grid before switching one factor at a time. Removing edges alone changes nine routes. Applying only the neighbour penalty changes eight. Both together change nine, and eight of those differ from the edges-only result. These are diagnostic searches only. At #108 the 351 mm plate instead occupies the old A2 grid point (−2.8,12.4). A2’s aim changes at tick 10 and the mark A entry is delayed 97 ticks.

The single millimetre at #111 removes one available moving aim for A1→C8 at 450 ms and A8→C8 at 100 and 500 ms. Each still lands on C8 after re-aiming. C8 contacts the wall at 400 ms and z=−22.275 throughout. At 120 mm the two C8 directions are protected at that instant, but the nine changed paths remain. With all six fitted ends, 981 stationary hits, seven re-aimable pairs, 73 of 120 advancing hits and two of four return hits remain. The widest combined test with 349 mm at #108 eliminates the sampled stationary openings but retains 19 advancing hits and changes 30 routes. For the next isolated trial, vary the depth and longitudinal placement at #111 within the 25 mm west limit. Keep the full 48-path comparison and the C8 checks before considering any balance change.

## Repeat

Run from the repository root with Python 3, Node and the game’s .NET SDK. Supply two published folders with their original server assemblies and web assets.

```powershell
$check = 'game/qa/inkflight_routes.py'
$proof = 'game/verification/arda-worlds/inkflight/routes'
python -B $check before .local-check/leafpress-live
python -B $check trial .local-check/leafpress-live before
python -B $check queue .local-check/leafpress-live before
python -B $check after .local-check/inkflight-live
python -B $check trial .local-check/inkflight-live after
python -B $check queue .local-check/inkflight-live after
python -B $check seal .local-check/inkflight-nav/reproduced
python -B $check verify $proof
```

The last command verifies the archived evidence offline. `studio.json.gz` contains the workshop walk, contacts, and reciprocal lines. `trial.json.gz` contains all isolated sweeps, 60 Hz path hashes, turn decisions and adjacency changes. `queue.json.gz` contains the four search combinations. `turns.json` lists changed routes, their first steering difference and their prices on both graphs. Return tests use an explicit respawn whenever trial cover prevents a recorded defeat. Forced counts are separate.

To avoid duplication, `comparison.json` binds both builds to the full shared ledgers by SHA-256. Only the original server and map stamps are restored for each edition. The existing camera and native market ledgers come from Goldfold, the booth and room ledgers from Gatefoil. They include the known kitchen south pocket limitation where bots stop about 2.15 m short. These checks do not repeat the browser courier journey.

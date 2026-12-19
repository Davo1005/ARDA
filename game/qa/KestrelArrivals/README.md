# Kestrel Cableway first sight and deck arrivals

Run from the ARDA root with .NET 10 and Python 3.10+. Each command compiles against the indicated publication’s server assembly, verifies the loaded DLL and saves records under `sealed/` in the output directory.

```sh
python game/qa/KestrelArrivals/run.py before .local-check/flaskline2-player .local-check/lampline-native Flaskline
python game/qa/KestrelArrivals/run.py after .local-check/lampline-player .local-check/lampline-native Lampline
```

## Reading the replay

- `*-kestrel-tracks.json.gz` is gzipped JSON. Each of the 32 paths contains a team, one-based slot, mark, arrival tick and samples. Decode the row arrays using the top-level `fields` list. Tick zero is the spawn. Each subsequent interval ends at the given XYZ and supporting surface. Inputs, steering targets, physical events and time-budget terms describe that interval. The west and east ramp centres are at X 17.25 and 23.75, respectively.
- `*-kestrel-contact.json` holds both Cyan 7 versus Amber 6 assignments at every tick from zero through 60. The camera can use the genuine walking yaw or the separately named centre-aim yaw. Both directions include torso heights, native target-cylinder entry distance, solid intersections, centre-line sight and aimed pulse reach. The two stationary controls hold one player at the original spawn and move the other on its genuine recorded path. Signed clearance is the screen’s south-edge Z minus the ray Z at the east face, measured along Z. A positive value clears that particular corner.
- `*-kestrel-openings.json` contains reciprocal sight windows and both arrival ticks for every one of the 128 signed pairings. Window endpoints are inclusive. The earlier entrant continues receiving ordinary controller inputs until the later entrant reaches the deck. There are two standing players and no bystanders, human reaction, networking or combat.
- `*-kestrel.json` contains the physical timing, outcomes under the movement controls, median decomposition, first-sight measurements and regression fingerprints. `split.pairs` gives individual pairwise effects. The grouped mark comparison counts each actual winning seat separately.
- `*-kestrel-returns.json` contains both team/stance spawn-protection sweeps, 32 doorway starts, four full signed route circuits, and both autonomous patrols. Those records must match the Windbreak physical archive. `comparison.json` requires equal native evidence across the two publications, preserving their individual identities.

## Measurement

All racers use the signed opening navigator and standing 60 Hz movement. Entry is first grounded access to the flat deck footprint. Per-seat positions and heights must exactly match the independent signed walk sampler. Every paired winner and first contact must match the published Flaskline matrix. The focus record uses the same pose, ray intersection and pulse checks as Tideglass.

The six elapsed-time components use the Tideglass ordered control protocol. Begin with actual horizontal distance divided by published walking speed. Four native reference players measure the additional effects of acceleration from rest, the actual request magnitude, steering/inertia and terrain. Comparing the terrain-only replay with the original supplies direct collision time. The components sum to one native tick. A fixed input tape separates direct effects on movement from the navigator’s route choices.

Each of the 128 pairings reports who wins on distance alone, then after adding startup and actual waypoint input magnitudes, then under full native movement. All estimates retain the observed paths. The separately reported median timing uses each team’s eighth and ninth **arrival times** across its sixteen walks. Those four walks explain the timing median; they do not alone determine the 128 pairwise winners.

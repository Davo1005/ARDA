# Glaze Circuit first sight and deck arrivals

Run from the ARDA root with Python 3.10 or later and .NET 10. Each command loads the named publication’s map assets and builds the native fixture against its server DLL.

```sh
python game/qa/GlazeArrivals/run.py before .local-check/downbeat-player .local-check/goldleaf-native Downbeat
python game/qa/GlazeArrivals/run.py after .local-check/goldleaf-player .local-check/goldleaf-native Goldleaf
```

Results are in the output directory’s `sealed/` folder. Append `--return-control <receipt.json>` to compare a second signed return recording. Use `--seal-existing` to repeat all assertions on a previously completed capture.

- `*-glaze-tracks.json.gz` and `*-glaze-openings.json` record all 32 standing walks, both mark assignments and all 128 paired races. First arrivals and contact ticks are checked against the Sightlines archive distributed with Downbeat.
- `*-glaze-contact.json` follows C1/A6 and C1/A7 at ticks 0–60. At each pose the fixture independently fires in a duel, an occupied room and fourteen rooms each missing a single bystander. It records actual recipients, blocker contacts and body chords. Positive clearance means the aim passes the nominated edge across the full depth of its solid. Held-at-spawn measurements isolate each mover’s contribution.
- `*-glaze-interception.json` replays the same two C1/A6 routes and traces both possible aim headings. On ticks 29–38, aiming at A6 intersects parked A2’s hit area. Aiming directly at parked A2 first clears a line on tick 37. In a separate race with A2 walking, C1/A2 first have sight on tick 31.
- `*-glaze-returns.json` checks both teams standing and crouched, 28 directed routes per circuit, six doors in both directions, four rooms, kiln viewpoints, four studio turns and both 18-leg patrols against Seedling.
- `*-glaze.json` summarizes the edition. `comparison.json` checks unchanged paths, opening windows, actual recipients, parked-target controls, signed walks and patrol turns.

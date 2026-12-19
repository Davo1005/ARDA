# Dyer’s Cut first sight and deck arrivals

Run these commands from the ARDA root with Python 3.10 or later and .NET 10. Each run builds the fixture against the specified published server and loads its map assets.

```sh
python game/qa/DyerArrivals/run.py before .local-check/watchglass-player .local-check/quill-native Watchglass
python game/qa/DyerArrivals/run.py after .local-check/quill-player .local-check/quill-native Quill
```

Both commands write under the output directory’s `sealed/` folder. To compare a separately recorded native return circuit, append `--return-control <receipt.json>`. Use `--seal-existing` to repeat the assertions on a completed capture.

- `*-dyer-tracks.json.gz` contains all 32 standing walks. The `fields` array names each value in a tick. The two marks are opposite points on the flat deck.
- `*-dyer-openings.json` records the 128 paired races, reciprocal sight windows and times of first access. The fixture checks the recorded arrivals against the archived Canopy races distributed with Watchglass.
- `*-dyer-contact.json` follows C6/A6 and C5/A5 through ticks 0–60 on both assignments. Each direction takes one fresh, centre-aimed shot per pose in a duel, a full room, and fourteen rooms each missing one bystander. Separate held-at-spawn controls isolate each mover’s contribution. The near screen blocks Seat 6. For Seat 5 the fixture checks both the screen and the terrace’s horizontal section at the standing torso height of 1.21 m. Positive clearance describes that edge alone. Another building closes the Seat 5 line at tick 37 with Cyan on A.
- `*-dyer-returns.json` checks 32 door returns, four team and stance circuits, both 43-leg patrols and the starting protection matrices against Indigo.
- `*-dyer.json` summarizes each publication. `comparison.json` records the two release identities and checks equality of the native samples, opening windows, roster, shot outcomes and physical returns.

The shot windows measure what a player could hit from each recorded position. The browser photographs in the Quill gallery independently measure visible body colour.

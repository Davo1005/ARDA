# Resonance first sight and deck arrivals

From the ARDA root, use Python 3.10 or later and .NET 10. Each run builds the fixture against the supplied published server DLL and loads that publication’s world assets.

```sh
python game/qa/ResonanceArrivals/run.py before .local-check/quill-player .local-check/downbeat-native Quill
python game/qa/ResonanceArrivals/run.py after .local-check/downbeat-player .local-check/downbeat-native Downbeat
```

The output directory contains a `sealed/` folder. Append `--return-control <receipt.json>` for comparison with a separately recorded return circuit. Use `--seal-existing` to repeat the assertions on an existing capture.

- `*-resonance-tracks.json.gz` records all 32 automatic standing walks to the flat deck, with sample fields named in the header. `*-resonance-openings.json` contains all 128 races and reciprocal sight windows through both deck arrivals. Timing and contact are checked against the Signal races distributed with Quill.
- `*-resonance-contact.json` contains both C6/A1 and C2/A1 mark assignments at ticks 0 through 60. The fixture fires a fresh centre-aimed shot in each direction in a duel, an occupied room, and each of fourteen rooms missing a single bystander. Separate controls hold either mover at spawn. Positive `clearanceEastM` means the horizontal centre ray passes the screen’s east edge. An independent edge calculation checks each margin and the entry distance of every blocked native ray.
- `*-resonance-returns.json` checks four team and stance circuits against Tuner. Each includes 26 directed routes, all four doors in both directions, five rooms, six cover visits, deck crossings, guide viewpoints and shelter sightlines. Both eleven-leg bot patrols must reproduce the signed turns.
- `*-resonance.json` summarizes the release. `comparison.json` verifies unchanged walk samples, opening windows, roster, actual recipients, visits and patrols. The browser photographs in the Downbeat gallery independently show the opponent’s rendered body at the same poses.

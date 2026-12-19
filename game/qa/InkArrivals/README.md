# Ink Junction first sight and deck arrivals

Run from the ARDA root with Python 3.10+ and .NET 10. Both commands use the named installation’s server DLL and write portable files beneath the output directory’s `sealed/` folder.

```sh
python game/qa/InkArrivals/run.py before .local-check/lampline-player .local-check/broadsheet-native Lampline
python game/qa/InkArrivals/run.py after .local-check/broadsheet-player .local-check/broadsheet-native Broadsheet
```

## Records

- `*-ink-tracks.json.gz` contains all 32 standing walks. Decode each path’s sample arrays with the top-level `fields` list. Tick zero is spawn. Later rows are the end of each native 1/60 s movement interval. The original signed walker independently replays the full XYZ stream; every coordinate must match.
- `*-ink-openings.json` contains all 128 opposing seat and mark assignments, inclusive contact windows in both directions, and the native bot patrols. The earlier entrant keeps steering until the other entrant reaches the flat deck.
- `*-ink-contact.json` captures C5 and A7 on both mark assignments through tick 60. Walking yaw is recorded on each actor. The separately named aim yaw points at the opposing player. Each direction supplies the actual torso ray, aimed pulse trajectory, target-cylinder entry distance and first solid intersection. Signed clearance is west-edge X minus the centre-ray X at the north face of `gallery-west-cheek`. Positive values clear that northwest corner. Single-mover controls keep the other player at the original spawn.
- Each focus frame also contains `duel` and `occupied` results. For each roster and tick, a fresh native room replays both actors’ original movement inputs and verifies the exact position, floor height and yaw. It accepts one centred slot-19 pulse in each direction and records the actual recipient from health/armour changes. The occupied case keeps the other 14 Fitter players at their spawns. The duel omits them without resetting the two signed seats. The room clock and health are reset between independent samples. These are firing opportunities at each recorded position, not a sustained stream of fire.
- `*-ink-returns.json` contains the original four standing/crouched route circuits for both teams, including Printer’s wall, both deck approaches, the ground bypass, the van and relay outposts, Delivery lane, On air and the authored street routes. These must match Carbonleaf’s archived physical results. An additional production `BotRoute` patrol visits the five press and tower stops and returns to its own spawn, ten legs per team. This checks navigation without combat or other players.
- `*-ink.json` summarizes the timings, every pairing’s winner, mark swaps, focused geometry, room damage and physical controls. `comparison.json` requires movement, every input and time component, all contacts, actual victims, bot legs and signed trips to agree between the editions, and records each map and DLL identity.

## Timing

Deck time ends on the first grounded tick at flat-deck height. Timing uses the same navigator, per-tick movement terms and counterfactual sequence as the Kestrel and Tideglass fixtures. Compare each pair by actual horizontal path length at full walking speed, then add startup and actual waypoint request magnitude, then steering, terrain and direct collision. The six terms sum to one native movement tick before rounding. Holding the navigation input tape fixed when removing terrain or blockers isolates their direct effect on motion.

The team median averages each team’s eighth and ninth actual arrival times and compares those same routes’ contributions. The split counts each of all 128 pairwise outcomes, so it can favour a different side from the median. The fixture independently checks both against Lampline’s signed opening matrix.

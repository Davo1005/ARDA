# Tideglass Works deck arrivals

Run from the ARDA root with Python 3.10+ and .NET 10. Each command builds against the named publication’s actual server assembly, runs native movement and seals portable evidence in the output’s `sealed` directory.

```sh
python game/qa/TideglassArrivals/run.py before .local-check/old .local-check/flaskline-native Eastwind
python game/qa/TideglassArrivals/run.py after .local-check/review .local-check/flaskline-native Flaskline
```

## Movement and time

The signed opening controller walks all eight standing starts per team to both deck marks at 60 Hz. Entry is the first grounded step inside the flat footprint at deck height. X and Z are horizontal metres. Positive Z is north. A timing summary uses the eighth and ninth **arrival times** for each team and averages all contributing measurements over those same two walks.

Four reference players start at rest and replay the same number of native movement ticks. The first walks straight at full input on level ground. The second walks straight with the measured input magnitude. The third replays the measured magnitude and heading on level ground. The fourth walks the same tape with the real terrain and solid blockers removed. The signed player walks the full map. Changing one condition at a time separates startup, reduced waypoint input, heading and inertia, terrain and direct collision. Divide each consecutive horizontal step difference by the measured release walk speed of 6 m/s. These five differences plus the actual horizontal distance divided by speed add to 1/60 s per tick, before rounding. Individual signed differences may be negative when decelerating. Removing blockers from the replay holds the route fixed and cannot identify alternative plans the navigator might choose.

Actual input magnitude is verified against the released waypoint response on every tick: distance to the current steering target divided by 0.95 m, clamped to 0.15–1. A turn is a heading change of at least 15° after the spawn tick. A slow tick covers less than 2 cm and a stopped tick less than 1 µm. The approach runs through the first interval ending on the ramp. The climb runs from then through first flat-deck entry. Five-metre intervals of distance travelled and five-by-five-metre map cells assign each tick by its endpoint. The map cells start at integer multiples of 5 on X and Z.

## Reading the replay

- `*-tideglass-tracks.json.gz` is a gzip-compressed JSON object. Each `paths` entry names the team, seat, mark and arrival tick. Decode sample arrays using the top-level `fields` list. Row zero is the spawn. Each later row gives end-of-step position and supporting surface, the waypoint and movement input used on that tick, contact/plan events, and the six signed time-budget components. The independent signed route runner must reproduce every XYZ exactly.
- `*-tideglass.json` summarizes all 32 walks, their phases, rank-based attribution, exposure and archived physical checks. `timing.pathBands` and `timing.mapTiles` locate the input reductions along the four median walks.
- `*-tideglass-openings.json` contains all 128 simultaneous pairings and the original race matrices. Each direction’s windows are inclusive intervals where both native torso sight and the centre-aimed pulse reach the opposing player. Sampling continues until both players have entered. The earlier entrant keeps receiving ordinary route inputs. Opportunities are tested without firing or any third player.
- `*-tideglass-contact.json` records both C2/A6 assignments at every tick from 0 to 60. Player yaw is the walking yaw; each direction’s `aimYaw` points at the opponent. Records include model, loadout, stance, torso height, target-cylinder entry distance, exact blocker intersection, and the signed ray clearance at the west face of the identified screen. Clearance is measured along the Z axis. For the separate single-mover controls, freeze the other player at the original spawn and repeat native sight and pulse tests at the same tick.
- `*-tideglass-returns.json` contains the released physical visits, door returns and patrols. Their prior measurements are checked against the Reed archive, while the complete opening results must match Eastwind.

`comparison.json` records both map and server hashes, the median decomposition, contacts, and checks for equality of all native movements, time budgets, exposure windows, focused rays and physical accessibility.

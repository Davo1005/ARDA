# Fifthnote · score, workshop and yard

**Both routes matched Rimshift in both directions.** [Results](results.json) identify the two published builds and include the hashes of the shared measurements. The comparison checks each sample, including complete native player routes, bot leg records, route digests and cover contacts. Only assembly and map revision stamps are separated out.

| From the music stand | One way | Walking / crouched Explore steps | Native player steps | Bot goals | Bot steps |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Original route](camera.json.gz) past both instruments to the street | 20.8182 m | 212 / 420 | 8,138 | 320 | 46,612 |
| [Extended route](extended.json.gz) through the west gate | 33.9782 m | 346 / 685 | 11,630 | 416 | 52,532 |

The Explore test follows [Ferrule's route](../../ferrule/resonance/cameras.json) from the third guide stop. It holds forward, turns at each waypoint and shortens the last 60 Hz step of each leg to land on the mark. Counts are per direction. After the street at (−21.14, 8.68) the extended test visits (−24.85, 8.68), (−24.85, 14.70) and (−21.42, 14.70). Both routes also start at the far end and retrace all waypoints.

## Native movement

The [workshop](workshop.json.gz) and [extended](extension.json.gz) ledgers include both teams' standing and crouching approaches, with normal acceleration and braking. Native player counts combine both directions and both stances across both teams. Approach and spawn-return steps are recorded separately. The smallest clearance after subtracting the player radius was 209.74 mm beside the music stand.

Bots started independently from all 16 team seats with prescribed targets. Each completed the route, retraced it and returned to spawn, with no wall contact or replan. They use the normal pathfinder and steering. The farthest finish from a requested point was 0.326 m after grid snapping. Every bot reached its chosen cell within the 75 mm arrival tolerance. This measures whether bots can take the route when assigned.

The separate [original circuits](circuits.json.gz) retain 104 signed routes, 20 room visits, 24 cover inspections, 16 crossings, 24 sight checks, 24 viewpoint visits and 22 bot turns. The player circuits cover 930,026 simulation ticks.

## Doorways and cover

The centre of a player can move laterally over 0.90 m at the score gate and 1.20 m at each workshop and yard entrance. A 1 mm sweep through the three openings verified 3,297 open samples and 600 negative controls. Exact tangencies are recorded separately.

Across the two teams, two stances and two directions, 24 torso-level pulses were clear and 40 were stopped. The checks match the first obstructing footprint and distance. These describe the game's pulse rules. They do not measure rendered visibility or recipient damage.

**Follow-up at bench 69.** From (−22.55, −0.50) toward (−22.55, 5.65), both endpoints allow standing. The rehearsal bench begins at z 1.62, 2.12 m down the line. The legacy solid footprint intercepts the pulse and caps the reported height at 0.84 m even when the standing torso line is 1.21 m high. The crouched line is 0.83 m high and contacts at that height. From the opposite direction the maker's bench, block 80, intercepts the line first at z 3.83. The two publications agree. A separate visibility check should measure the player silhouette above the lower bench before any gameplay decision.

## Repeat

Run from the repository root with .NET 10, Chrome and the standard Python QA environment, including Playwright and Pillow. Point each phase at its matching running publication. The final command checks the saved receipts offline.

```powershell
python -B game/qa/fifthnote_routes.py before .local-check/rimshift-run http://127.0.0.1:5081
python -B game/qa/fifthnote_routes.py after .local-check/fifthnote-run http://127.0.0.1:7082
python -B game/qa/fifthnote_routes.py seal .local-check/fifthnote-nav/paired
python -B game/qa/fifthnote_routes.py verify game/verification/arda-worlds/fifthnote/routes
```

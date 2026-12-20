# Rimshift · a new goal beside the ramp

[Open the five-pair comparison](index.html) in a local checkout. At the east deck a bot pushed off the grid receives a new destination half a second into its departure. The earlier build brakes 4.51 m short and runs out of retries. The new one takes a clear turn, finishes within 5.73 cm and never touches the wall.

[Wheeltrack](../wheeltrack/README.md) could follow a known route past that lip. When the goal changed, the nearest straight entry could be blocked. Rimshift checks up to 15 adjacent cells toward the new goal, a maximum approach of six metres. It tests the floor, free passage, early turn and final connection before using normal pathfinding. Any subsequent plan clears the extra corner. Occupancy reflects the reservations reported at that planning decision. A changing match can still introduce new obstacles.

## What changed in the tests

- [Departure traces](routes/README.md) show all 288 arrivals, including 16 recoveries, with the other 272 motion hashes unchanged. The 144 extra cases split evenly between arrival and rejection. Eight of the accepted cases brake past the originally reserved cell before replanning. The original 7,152 departures and 16 seat exits remain intact.
- [Across the game](checks/README.md) all 384 moving targets and 2,368 standard visits had the same traces. These ordinary visits retain 59 contacts, and pursuits retain seven. The 3,072 race assignments, 150 cover points, 22 walks and saved audio settings passed.
- The pinned departure test measured roughly 200 ns per steering call in both releases. It excludes planning. The [whole-route timings](checks/regression.json) include planning. In the isolated comparison mean process CPU rose by 2.7% while elapsed times overlapped. The first run overlapped other work on the host.
- The [server](release.json) changed. All 24 map revisions and the client are unchanged. [Live walkthroughs](live.json) on 5080 and 5081 verified the four stops, reopen, resume and replay. The touch check used browser emulation. No physical phone was tested.

## Reading the photos

The [WebGL comparison](views/comparison.json) uses actual post-movement poses from the +74 mm test at 60 Hz, with an outward impulse and a changing facing direction. The target changes at the start of tick 30. Gallery times start there. The previous run ends at tick 126. Only the final pair at tick 145 holds its last position for another 19 ticks. Each pair has a common camera, animation clock and byte-identical empty background. Walking animation uses the client tracker. The gallery works offline.

Run these checks from the repository root with Python, Playwright and Chrome. The first two commands use the archived traces. Add `--refresh` to the second to regenerate the gallery measurements. The final command is for a new capture with Wheeltrack on 7062 and Rimshift on 7072.

```sh
python -B game/qa/rimshift_nav.py verify game/verification/arda-worlds/rimshift/routes
python -B game/qa/rimshift_viewer.py
python -B game/qa/rimshift_views.py http://127.0.0.1:7062 http://127.0.0.1:7072 game/verification/arda-worlds/rimshift/routes .local-check/rimshift-photos
```

# Wheeltrack · Frostwheel east exit

[Open Շրջադարձը](index.html) from a local copy. Choose any of four times to compare the first cyan runner from a fixed camera. The slider covers every recorded move at 60 Hz. Play advances the measurements at quarter speed and shows the closest of four photo pairs. The controls also work offline. The [images](views/README.md) are WebGL replays of server traces. The gallery is separate from the game.

**All 16 departures cleared the edge on the first plan.** This route starts after the player reaches the east stop. The previous version had 15 contacts on departure. Cyan now arrives 13 ticks earlier, seven amber seats gain 11 ticks, and the last amber seat has the same arrival. Movement speeds, route cells, goals, collisions and the first trip to the stop are unchanged.

The numbers under the photos give straight-line metres to the final grid centre (17.6, −8). Time starts before the first move. The first recorded pose is tick zero at 1/60 s. The controller checks arrival within 75 mm before movement. Each trace ends with that last move and the page holds the final reading.

## Verification

- [Departures and timing](routes/README.md) cover 7,152 starts with no contact. Pinning the test to one logical processor gave a local cost of approximately 0.13 µs extra per steering call on the affected leg. The unrestricted runs varied much more. This is a steering measurement only.
- [All 24 worlds](checks/README.md) retained 2,368 identical standard visits and 660,274 sight checks, including 59 existing contacts on 46 visits. The controls include 3,072 opening races, cover, active rooms, 22 tours and saved audio choices. Overall replay time ranges overlapped.
- [Publication](release.json) records the updated server and unchanged world revisions. Both local ports served 1,120 matching assets each. The [four-stop walk](live.json) passed with keyboard and emulated touch, including resume and replay. No physical phone was tested.

## Remaining cases

The [288 additional runs](routes/results.json) went from 220 completions to 272. Eight mid-route goal changes still fail after an outward push, on both reused and fresh routes. All 16 failed before as well. Avoid deploying the test driver’s continuous replanning. Its successful lateral-clearance experiment still needs a bounded retry strategy and checks for moving goals and occupied cells.

## Reproduce the comparison

The gallery needs only a browser. To validate it with Python, Playwright and Chrome, run the commands below from the repository root. The first check uses the archived data and needs no running game. To rebuild the distance series after replacing the recordings, add `--refresh` to the second command.

```sh
python -B game/qa/wheeltrack_nav.py verify game/verification/arda-worlds/wheeltrack/routes
python -B game/qa/wheeltrack_viewer.py
```

The route, image and regression reports above include the publication-specific commands. Use the [previous build](https://github.com/Davo1005/ARDA/commit/e0d035188deae7278b590d9ca2a4b0518ac5235b) for Ferrule and this revision for Wheeltrack. Give each a separate loopback port. The gallery reads its local files even when both servers are stopped.

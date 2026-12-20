# Tiller · Spindle Quay

[Հայերեն դիտիչ](index.html) · [Photographs](views/README.md) · [Native movement and CPU times](sweep/README.md) · [24-world checks](checks/README.md) · [Start on another computer](../../../../context/START-HERE.md)

At the foot of the eastern stairs, Cyan 5 used to stop for a moment before turning. Select step 429 in the viewer. The previous runner has stopped. The new runner is already turning at 1.213 m/s. By step 490 the new runner has reached the loft. The old one needs two more updates.

## What changed

[BotRoute.cs](../../../work/full-game/PrismYard.Server/BotRoute.cs) now tries a quarter-speed exit when an overshoot makes the normal half-speed turn unsafe. It first checks that the sideways velocity can settle within one arrival radius. The projected quarter-speed path must also clear the wall. The bot keeps that limit through the start of the exit. If either check fails it brakes as before. Route planning, player movement, arrival tolerance and all map data stay the same.

The [C5 replay](traces/comparison.json) starts at phase zero, with movement updates of 3, 100, 36, 100, 5, 43, 2 and 56 ms. Every build follows the same 163 cells.

| Build | Arrival | Wall contacts | Closest recorded gap at wall 22 |
|---|---:|---:|---:|
| [Sailframe](traces/early.json.gz) | 20,644 ms | 2 | 0 mm |
| [Starboard](traces/before.json.gz) | 21,289 ms | 0 | 56.57 mm |
| [Tiller](traces/after.json.gz) | 21,184 ms | 0 | 5.21 mm |

The first deviation from Sailframe is step 204 near the low wall. Starboard and Tiller match through step 427. At that moment C5 has 91.37 mm of room beside wall 22. Stopping the sideways component would take 69.60 mm. With the 3 mm allowance, the half-speed drift estimate is 127.79 mm and quarter speed needs 90.18 mm. The new steering begins at 428. The closest recorded gap at wall 20 is 9.60 mm. These distances use the sampled centre positions and the collision radius. The movement engine checked contacts independently.

The change saves **105 ms** for C5. The two-contact Sailframe visit is still 540 ms faster. One trial lifted the speed cap on the next update and brought back wall contacts. Holding the cap alone cost C6 and C7 an additional 43 ms on the 24 ms clock. The final rule also requires the sideways stopping distance to fit within 75 mm.

## Results and limits

* [Both lofts](sweep/README.md) · On 8,192 visits, 64 arrivals improved by 105 or 240 ms. All 5,052 previously clear times and all plans held. The 2,048 regular results and 3,456 variation arrival times also held.
* [Eastern loft](traces/clocks.json) · A separate sweep varies the second interval across every whole millisecond from 1 through 100. With 16 starts, two headings and eight phases this covers 25,600 visits per build. Of those, 208 arrived earlier, 25,392 tied and none hit a wall. The two sweeps overlap.
* [CPU](sweep/README.md#local-steering-cost) · The 90 ms eastern batch went from 98.50 to 100.58 µs of steering per visit. At 60 Hz it rose from 125.15 to 129.92 µs. Neither build allocated managed memory in steering. These are local measurements.
* [Views](views/README.md) · Eight instants from the same observer in WebGL and Canvas. All 340 weather pairs and 160 fixed target masks match. Four angles looking downhill crop the rival out in both builds. The [viewer](viewer.json) compares 16 photo pairs and 84 synchronized steps at three widths.
* [Game](checks/README.md) · Both teams reached both lofts at all five fixed rates. All 2,368 regular visits and 384 pursuits across 24 worlds matched, including six existing pursuit contacts. The 31,708 additional Ink Junction and Frostwheel visits also matched. Ambience and footsteps start muted and saved choices persist. [Touch and keyboard](live.json) completed the harbour walk on both ports.

## Starting elsewhere

The [release](release.json) follows Starboard at `8d4f5b90`. The [clean build](portable.json) used 1,319 tracked files. Both local ports served the same 1,145 checked resources. The [atlas](atlas.json) and all 24 map identifiers stay unchanged. The URL check verifies sector data. To test steering on a new machine, use the native replay with a fresh publication.

```powershell
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/tiller-repeat
python -B game/qa/tiller_smoke.py --build .local-check/tiller-repeat
python -B game/qa/tiller_trace.py verify
python -B game/qa/tiller_sweep.py verify
python -B game/qa/tiller_clocks.py verify
python -B game/qa/tiller_return.py verify
```

The smoke test uses Python 3.10 or later. Without `--build` it checks the archive alone. Pass `--url http://127.0.0.1:5081` to compare a running player as well. Open [index.html](index.html) from a checkout for the interactive comparison.

To regenerate the route evidence using historical publications, run the following from the root. The capture steps replace the corresponding archived evidence. See the linked reports for full game and browser prerequisites.

```powershell
$a = '.local-check/starboard-live'
$b = '.local-check/tiller-live'
python -B game/qa/tiller_trace.py early .local-check/sailframe-live
python -B game/qa/tiller_trace.py before $a
python -B game/qa/tiller_trace.py after $b
python -B game/qa/tiller_trace.py seal
python -B game/qa/tiller_clocks.py before $a
python -B game/qa/tiller_clocks.py after $b
python -B game/qa/tiller_clocks.py compare
python -B game/qa/tiller_return.py capture --typebar .local-check/typebar-live --tiller $b
```

## Next return

[Amber 2 at Frostwheel](return/comparison.json) selects the last straight two updates sooner than Typebar on the 94/60 clock. The earlier turn begins at step 96. The runner crosses the goal between steps 278 and 279. Both sampled endpoints are outside 75 mm. On the return, step 284 is still 77.34 mm away. The next sample is inside and arrival registers at 286. That takes 11,244 ms, 45 ms longer than Typebar. Compare [Typebar](return/typebar.json.gz) and [Tiller](return/tiller.json.gz) before experimenting with the last approach. Keep the 99/54 recovery, C2, and the arrival radius intact.

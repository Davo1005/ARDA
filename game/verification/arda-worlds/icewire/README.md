# Icewire · Rime Ferry

[Open the offline comparison](index.html) after checkout. Drag the divider to compare Seedwake and Icewire. Choose a bank or runner and switch between WebGL and Canvas. [First shot](index.html#sight) draws the centre line for the same starting seats in both directions. [All worlds](index.html#worlds) lets you check first entry and contact for 3,072 distinct assignments.

In [Explore](http://127.0.0.1:5081/?world=stockholm), look along the canal from the crossing. The red seam follows both stone banks. The lock repeats the gate emblem. Watch for two gold bands on the rail when the deck hides the markings below. The line describes a fixed AI barrier. Whether a shot clears depends on the position of each player.

## From both sides

* In [60 paired photographs](art/icewire.json), the marks remain visible from both banks and both southern corners. The test measures full 1280 × 720 views, then stores pairs at 640 × 360 per side. Each view has at least 4,465 distinguishable marked pixels. Amber 8 sees the rail stripe but cannot see the lock shackle at the test angle.
* Cyan 7 enters the deck at tick 187. At [320](art/webgl-ab-c7-aim-320.jpg) Amber 8 is almost completely visible, yet the centre shot still crosses the water. At [321](art/webgl-ab-c7-aim-321.jpg) the shot clears. If Cyan stays at the original entry point, the line stays blocked through [321](art/webgl-ab-a8-parked-321.jpg) and opens at [322](art/webgl-ab-a8-parked-322.jpg). Amber arrives at 405. One tick is 1/60 s.
* The [server comparison](comparison.json) covers 12,526 positions, 128 assignments with continuous steering and a further 128 with the early runner held. Each side reaches the deck first 64 times. In 26 assignments contact comes after first entry. The rule that the channel blocks a centre shot remains unchanged. The alternate height probe runs only in QA.

## What changed during review

The first version put the paint in the canal mesh. The client mistook the new horizontal strokes for flooring, changing 16 material and height samples. The [final mesh](../../../work/full-game/PrismYard.Server/wwwroot/assets/worlds/stockholm/icewire.js) is decorative. It leaves space for boots and wraps the step between the granite and the street. A 12 cm trim at both ends of the stripe restored the last partially covered pixel in the held test at tick 320.

The [moving check](motion/icewire-sight.json) matched all 3,248 floor samples and 23,904 body masks. It found 7,438 clear, 5,823 partial, 9,089 covered and 1,554 offscreen cases. Colour contrast changed in 2,283 comparisons. Hiding only the 265 new faces recovered the previous readings in all of them. In 360 filtered views the number of distinguishable pixels shifted by −10 to +5. No player disappeared.

## Other checks

* [Four local rooms](rime-rooms.json) recorded 782 active snapshots, eight hits between bots and 44 on the stationary host. All 12 bots used devices and moved at least 20.441 m. The [38-leg patrols](after-rime-returns.json) on each side and [92,160 moving sight samples](sight.json) match Seedwake.
* [Both crossing approaches](crossings.json) retained their paths and cover. Ten overlapping suites ran 3,456 races. The other 23 maps kept their original revisions. [286 paths](paths.json) matched across 196,788 frames. [20 walks](walks.json) retained 68 stops and 8,338 frames. At [320](tour-320.json) and [1120](tour-1120.json) pixels each tour returned from 72 detours.
* [Ferry loading](story/seedwake.json), [the lamps](trays/trays.json), [seals](fixtures/catkin.json), [hand release](lever/rime.json) and [station walk](walk/walk.json) passed on the final build. The ten earlier stories ran on the preceding candidate. All uncompressed client files matched the final release except the length of the Rime Ferry rail marking in icewire.js.
* [Audio](audio.json) starts with ambience and footsteps silent, restores saved choices and stops the mix when muted. The indexed project started via tools/run_local.py with a fresh profile. All 24 map revisions matched.

## Rendering cost

[Five fixed poses](views.json) kept 534 draw calls. Ranges went from 958 to 947 and vertices rose from 1,285,815 to 1,315,527. The other maps matched. Each inspection run measured 288 frames per release at 800 × 450 on High, including a WebGL finish and readback.

| Run | Seedwake median ms | Seedwake p95 ms | Icewire median ms | Icewire p95 ms |
|---|---:|---:|---:|---:|
| [First](inspection-first.json) | 3.7 | 7.2 | 3.8 | 7.6 |
| [Repeat](inspection-quiet.json) | 6.3 | 8.4 | 6.6 | 9.6 |
| [Reverse](inspection-reverse.json) | 6.8 | 8.7 | 6.95 | 8.8 |

The new markings cost 0.1–0.3 ms at the median in these runs on a shared desktop. The [recorded match](performance.json) compares individual draw calls and multi-draw within Icewire. The fixed camera, image and frustum counts agree in both modes. No physical phone or internet session was measured.

## Next check

[Kiln Arcade](kiln-seed.json) has 32 assignments with more than one clear window. Three have a one-tick opening. Try Cyan 8 → A against Amber 5 → B. At 171 the north wall clips the line by 15.4104 mm. At 172 the line clears the south doorway by 15.0963 mm. At 173 the south wall blocks it by 16.2269 mm. It reopens at 559. Keep those openings intact while improving the approach markings.

[Reproduction commands](../../../../context/TECHNICAL.md#icewire-checks) · [Handoff](../../../../context/START-HERE.md) · [Next work](../../../../tasks/engineering/city-exploration.md#next-in-line)

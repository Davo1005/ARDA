# Claywing · Goldfold comparison

The [receipt](regression.json) pairs the two published games. Four Rosevault art modules and their compressed copies changed. All 144 atlas images matched.

## What players can see

Every [original camera](../../goldfold/rose/cameras.json) has an opponent on its original heading. The 21 positions and 63 neighbouring pairs cover the station, dial bench, shutters, tower, north arch, pottery lane and both jars. Each pair is checked both ways with standing and crouched players. The local controls also sample 24 ticks on C1 and C5 against A7, both deck assignments, looking each way. They use the recorded 60 Hz positions and the 20 Hz rival gait with extra crouch variants.

The test compares 3,168 WebGL masks and 1,056 software masks, including all 168 combinations of posture and direction on the 21 original lines. The WebGL checks compare the alpha plane at three detail settings and include an unobstructed reference. Software counts depth samples, including horizontal subsamples at the centre. The two counts use different units. These isolated opponents carry equipment. All 448 directly hit Wayfinder positions showed an opponent on both renderers. The 102 local floor and clearance samples matched.

Of 4,224 local mask comparisons, 96 WebGL and 19 software masks changed. Every visible actor stayed visible. The 1,536 moving comparisons matched exactly. The largest reductions were nine covered pixels in WebGL and twelve depth samples in software. All reductions occurred within the bottom three rows of the original visible silhouette. In a blocked, crouched view past the fired jar (`jar/3/cyan/C`), one higher pixel changed alpha at all three detail levels. Its count remained 210. See `rosevault.contactRows` for the exact affected rows. Replaying each change checked its original and final hashes.

All 144 station backgrounds at 800 × 450 and 720 station actor masks matched.

## Reproduced limitations

- At ten edges the Wayfinder centre shot missed and the centred camera saw no rival pixels in WebGL. The room could still award damage at offset angles. Retargeting the camera to the first, middle and last successful indices in each of four posture pairs gave 120 samples. WebGL showed no actor pixels in any of them. Software showed one depth sample at `fired/3/cyan/CC/98`, from (−36.55, 51.29) toward (−42.6, 53.6). The other 119 showed none. Both games agreed. See `rosevault.offCentre` for source, target, offset indices and counts. Each key names the target team and the observer posture comes first. This shows a difference between rendered coverage and the room's hit test. It does not establish that a ray penetrated solid cover.
- In both games A3 received all 24 damaging straight-ahead spawn shots when C1 or C5 aimed at A7. The other 1,512 centre shots missed. The moving controls check actual recipients in duels, occupied rooms and two seat-omission variants.
- The fixed local checks relocate C1 and A1 and keep the other 14 seats occupied. The platform approach at (−2, 12) is only 0.5 m from A3 at spawn. It tests a crowded line, with A7 receiving some offset shots. The local actor masks isolate one opponent. These are stationary fixtures, separate from continuous walk checks.

## Movement and rooms

All 387,168 static shots per build matched by recipient. That count covers 109 angles for each posture, direction, model and pair at the occupied starts and on the 84 local lines. The distinct moving test compares 1,952 native shots. All 92,160 moving sight tests agreed. Rosevault's four player circuits include 416 door returns and 96 shelter returns. The 106 bot turns match Goldfold exactly. The historical Postbell record has eight different turn durations, already present at the start of this comparison. The check retains Postbell's destinations, nonbot circuits, contacts and protections, then verifies the complete Goldfold bot trace separately.

Across the 24 worlds, both builds passed the 384 starts, 150 cover objects, 2,368 visits, 384 pursuits and 3,072 opening races. All 286 routes retained 196,788 camera frames and all 22 walks retained 76 stops and 9,002 frames. The checks include 24 story returns, 31 ordinary rooms and four additional 90-second Rosevault matches per build. Room activity varies with scheduling. Background and footsteps start silent and respect saved choices. Mute, isolated steps, page changes and the waiting room also passed.

## Repeat

Use PowerShell at the repository root with .NET 10, Node, Python 3.11+, Pillow, Playwright and Chrome. Serve Goldfold and Claywing in isolation. Substitute paths and addresses for these examples.

```powershell
./game/qa/claywing_checks.ps1 -Before .local-check/goldfold-run -Old http://127.0.0.1:7101 -After .local-check/claywing-live -New http://127.0.0.1:7143
```

The command writes `.local-check/claywing-checks/verified/regression.json`. The archive used concurrent independent checks. The command runs them sequentially.

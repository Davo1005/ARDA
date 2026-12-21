# Boundleaf · Cinder Library

The linen join and oak ends fill **72 previously empty sight lines** through the north rack. All 96 successful shots still clear the art. All 120 stopped shots now meet a visible surface. The rack and its solid cover still occupy the same 3.50 × 0.36 × 2.20 m box. [Comparison and release hashes](comparison.json) · [Earlier Airwave measurements](../../airwave/routes/README.md)

## Shots and visible gaps

C1 and A2 walked from spawn in a 16-seat room. They fired in both directions in all four standing and crouched combinations. The [room harness](../../../../qa/airwave_routes.cs) checks the recipient, the first server obstacle and sight between torsos. The [triangle test](../../../../qa/airwave_routes.mjs) checks the same trajectory up to the near side of the target cylinder.

Sixteen gaps closed along each edge, plus eight at the join. The 216 room tests include 208 distinct shots. The north and south controls labelled −180 mm approach the same centre line. Each is run independently. Offsets refer to requested endpoints, with a walk tolerance of 2 mm.

The [additional scan](../../../../qa/boundleaf_routes.mjs) shifts both ends together in 1 mm increments. It preserves the two directions and four stance combinations. It excludes the exact boundaries at each edge. At the join it covers 180 mm on either side including the centre. These are idealized geometric probes. Room outcomes come from the separately recorded shots.

| Region | Lines inside the box | Gaps in Airwave | Gaps in Boundleaf |
| --- | ---: | ---: | ---: |
| North | 1,440 | 430 | 0 |
| South | 1,440 | 440 | 0 |
| East | 1,440 | 570 | 0 |
| West | 1,440 | 576 | 0 |
| Join | 2,888 | 1,172 | 0 |
| Total | 8,648 | 3,188 | 0 |

All 5,760 outside rays stay open. The 14,408 lines sample these bands at torso height. They do not establish complete opacity from every direction or height.

## Rival visibility

Chrome rendered 512 poses with equipment and again with the held item hidden in each of four modes. WebGL checks the pixel indices and target alpha after depth testing. Canvas checks where adding the target increases depth. Both measure how many target pixels change colour. WebGL also compares the strength of the colour change. The archive separates changes to the target mask from changes in contrast alone.

All 768 projections of successful shots still show the target. The biggest loss is the standing A2 view towards standing C1, 4 mm outside the north edge. The oak end reduces visible target area from 7,132 to 4,097 pixels in WebGL at 800 × 450. The centre shot stays open. The table gives the smallest remaining count of contrasting pixels among all successful shots in each mode, and the lowest fraction of the original area retained by any successful shot.

| Mode | Equipped minimum | Item hidden minimum | Least retained area |
| --- | ---: | ---: | ---: |
| WebGL 800 × 450 | 3,404 | 3,404 | 57.45% |
| WebGL 360 × 204 | 746 | 746 | 59.83% |
| Smoothed WebGL 360 × 204 | 973 | 974 | 66.70% |
| Canvas 640 × 360 | 2,141 | 2,141 | 58.10% |

A visible limb can extend around cover even when a torso shot stops. Every newly filled line still shows part of the rival, down to 16 pixels at an edge and 169 at the join. Of 960 blocked projections, 128 lose the last fragment behind the boards. These are the repeated centre-line controls. They were already blocked on Airwave. Across all 4,096 paired views, 1,536 mask areas change and a further 1,310 readings change only in colour. These are desktop projections. Physical phone readability remains untested.

## Movement and other controls

* All 16 bot seats approach, turn and return in 48 legs over 21,145 steps with no wall contacts. They finish within 146 mm of the target.
* Eight close walks cover both faces and both stances with 18.74 mm minimum clearance. All 628 steps keep open torso sight. Sampling 13 positions on each walk at current and displayed feet gives 1,664 matched coverage masks across the eight passes.
* All 704 shelf 19 readings match. The [A7 and C5 timing issue](../../moonwake/cinder/README.md) remains. At aim 14 the displayed model trails by 150 mm and contributes no body colour on the eight hits. The 636 stationary tests and 368 moving shots preserve all outcomes.
* The independent opening sweep repeats 129,056 accepted shots on each build, 760 hits and no interceptions.

## Reproduce

From the repository root, with Python, Playwright and Pillow installed, check the local archives without launching a browser.

```
python -B game/qa/boundleaf_routes.py verify
```

For fresh captures also install Node, Chrome and the .NET 10 SDK. Serve matching published builds and run the [driver](../../../../qa/boundleaf_routes.py).

```
python -B game/qa/boundleaf_routes.py capture --before .local-check/airwave-live --after .local-check/boundleaf-live --baseline-url http://127.0.0.1:5081 --candidate-url http://127.0.0.1:7263
```

The baseline was captured again and matched the [Airwave archive](../../airwave/routes/comparison.json) on all native and actor readings. The after files store changed rows and both full digests. The verifier reconstructs each pass, checks room and route outcomes, validates the scan intervals and recomputes the comparison. In the coverage section, `edges` and `seam` are subsets of `blocked`. The `current` and `shown` groups describe passing rivals at native and interpolated positions.

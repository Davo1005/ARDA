# Reedtip checks

[Paired results](regression.json) compare Fanlight and Reedtip in 24 worlds. Only Coil Market changed revision, from `3de95664ff95` to `01633c603edf`. The only client changes are in `assets/worlds/tokyo/lantern-court.js` and its compressed copies. All 144 atlas images, 144 station backgrounds and 720 station actor masks matched.

## Looking past the kitchen door

The native room still accepts shots at all 38 tested doorway offsets. In each game the browser draws the target from the same native poses and camera headings at 480 × 270. One pass hides the held item while retaining the same outfit and pose. The other includes the item. The WebGL figures count visible pixels. Canvas also records subsamples near the screen centre. Visibility here means a nonzero count in each renderer.

At the kitchen door, heading 107 used to hide a crouching Amber courier from two observer stances. Both now show the same number of samples with and without equipment. `SC` means a standing observer looking at a crouching target. `CC` means both crouched.

| Kitchen lane at tick 0, heading 107 | WebGL before → after | Canvas before → after |
| --- | ---: | ---: |
| SC | 0 → 25 | 0 → 22 |
| CC | 0 → 31 | 0 → 70 |

The remaining 36 doorway shots retain a visible target. Across all 38, 26 native aim lines intersect the rendered body mesh. The two new glimpses show part of a crouching courier beside the reticle.

The log distinguishes three questions. Did the server accept the shot and credit the intended recipient? Did a triangle of the posed character intersect the aim line? Did the observer see any of the target? An off-centre hit inside the 450 mm radius can miss all body triangles.

* All 400 direct and 108 east gap offset controls retained a visible target. No opaque triangle crossed any of the 546 tested successful lines before they entered the target radius.
* Body samples used 860 poses including both directions, standing and crouched targets, fixed approaches, 48 moving centres and their retargeted controls. All 576 intended hits showed a body in both renderers, up from 574. For the other 284 poses, the room blocked the shot. 151 now show at least part of the target in both renderers, up from 146. Another blocked pose, `lane/0/amber/SC/5/107`, shows two WebGL pixels and no Canvas samples. Of the 284 blocked poses, no shot changed recipient. These finite controls do not establish clearance at every possible angle.
* The additional equipped tests compared 3,888 WebGL and 1,296 Canvas samples around the yard, the kitchen and the C2/A2 moving and stopped encounters. No equipped count fell. Another 768 covered both print room entrances, the press, windows and opposite streets. The retargeted east gap tests added 432 samples.
* The stationary room sweep retained the recipients of 523,200 shots across three models, 109 headings and four stance pairs, counting the shared spawn sweep once. Coil Market kept 160 bot visits and split its 128 opening races evenly between teams. All 16 courier circuits, 16 shelter walks and 92,160 moving sight samples agreed.

## Playing and returning

In Chrome, keyboard and emulated touch reached Fish counter, Indigo curtains and Soba kitchen. Hiding and resuming, reloading after completion, replay and restoring a prior Rosevault checkpoint passed. Carry mail retained all 43 visits per layout, including wrong turns, the receipt, magnification, reduced motion and exit. The Locker row and Sorting tray controls downloaded four postcards per build and restored both magnified and moved views. The UI waits for more than 18 cm of travel before releasing the forward control. Exact travel varies with frame scheduling. Each run verifies its own saved camera on return.

The global checks covered 384 starts, 150 cover positions, 2,368 bot visits, 384 pursuits, 3,072 races, 31 live room checks and 196,788 frames on 286 paths. The 22 guides retained 76 stops, 9,002 camera frames and 98 saved states. Ambience and footsteps start silent. Saved choices, footsteps alone, mute, hidden-page cutoff and closing Explore in a waiting room passed.

## Replay

Use PowerShell, .NET 10 SDK, Python with Playwright and Pillow, Chrome and Node. From the repository root, point the script at two separately served builds with independent local databases.

```powershell
./game/qa/reedtip_checks.ps1 -Before .local-check/fanlight-atlas-live -Old http://127.0.0.1:7101 -After .local-check/reedtip-brass-live -New http://127.0.0.1:7202 -Scratch .local-check/reedtip-repeat
```

The script writes `verified/regression.json` under the scratch folder. It reruns both games. We reused [Fanlight's recorded general controls](../../fanlight/checks/regression.json) for movement, pursuit, routes and browser checks after matching the server DLL, client manifest and saved measurements. The Coil Market measurements, both games’ races and the active rooms ran directly. The 860 body counts captured on Fanlight also match [Pinwing's final measurements](../../pinwing/checks/regression.json). Live room event counts vary with the host clock.

# Gatefoil · comparison with Nutfall

[The paired report](regression.json) compares both publications. In Coil Market, **none of the 508 sampled damaging shots now cross opaque scenery before entering the rival’s target radius**. Nutfall had 46 such crossings at the east doorway. The first triangle belonged to the lantern rim in 27 cases, the kitchen beam in 16 and its end in three. No shot changed recipient.

## At the east door

These checks keep the original 400 direct hits and 108 offset shots. The offset angles are the first, middle and last accepted indices in each successful east-door heading sweep, with duplicates removed. All 508 views showed a body in WebGL and software, even with the held item removed. All 400 direct body counts stayed equal.

| View at the 108 offset angles | WebGL | Software |
| --- | ---: | ---: |
| Body counts increased | 72 | 73 |
| Body counts decreased | 0 | 0 |
| Smallest body count after | 119 | 110 |
| Smallest equipped count after | 125 | 114 |

For `gap/13/amber/CC/0/44`, both players crouch. The observer is at (52.095, −3.66) and faces the rival at (51.55, −8.09) with the offset at index 44. The body grew from 14 to 132 WebGL pixels and from 18 to 110 software samples. With equipment, it grew from 14 to 137 and from 18 to 114. Software samples include extra samples near the screen centre. Images use 480 × 270.

In `coil.trim.corrected`, the last two numbers of each key give the signed movement tick and heading index. The team is the target. The two stance letters are observer first, then target. `mesh.d` is the former first opaque triangle distance in metres. `entry` measures the near edge of the 450 mm target radius. Body count pairs use WebGL then software. `coil.retargeted.samples` shows the equipped versions at three WebGL settings and in software, with the zero tick omitted from the key.

## Limits and controls

- The 860 body-only controls reuse the [Nutfall traces](../../nutfall/checks/coil.json.gz). The check verifies the source digest and map revision, reproduces the original 46 intersections on the served baseline and renders all poses on Gatefoil. No sampled body count fell. The earlier 38 damaging angles for `lane/0` and `return/0` still show no body on either renderer. [Nutfall’s analysis](../../nutfall/checks/README.md) explains the clearance between the visible model and the room’s target radius. The 96 sidestep frames reuse those original native poses.
- All 72 direct counter shots stopped. The same five body slivers remain visible. The occupied rooms replayed 460,416 stationary shots per build, counting the 167,424 spawn shots once alongside 177,888 original and 115,104 additional local shots. Tests kept 14 other seats, three model choices, both directions, four stance combinations and 109 headings.
- The separate equipped checks compare 3,888 WebGL and 1,296 software masks, plus 432 at the offset headings. Of the first 5,184 masks, 135 WebGL and 40 software results changed. Visible counts rose in 120 WebGL and 40 software samples. No visible count fell. All C2/A2 moving and held controls matched, including ticks 36–37 and both sides of post 109. Both releases agree on 123 local floor readings and 92,160 moving sight tests. All 16 courier circuits completed.
- Across the 24 worlds, both teams passed 384 starts, 150 cover positions, 2,368 bot visits, 384 pursuits and 3,072 opening races. The scene checks also covered 480 static frames and 139,152 floor readings. All 286 paths retained 196,788 frames and the 22 guided walks retained 76 stops and 9,002 frames. The 24 story returns, 144 atlas photographs, 144 station backgrounds and 720 station actor masks matched. Both builds passed 31 general room samples and four extra market matches. Activity totals can vary with scheduling.
- Background and footsteps start silent. Stored choices, isolated footsteps, mute, page changes and the waiting room passed. The client changes are confined to `lantern-court.js`, `lantern-seal.js` and their compressed copies.

## Repeat

Use PowerShell from the repository root, .NET 10, Node, Python 3.11+, Pillow, Playwright and Chrome. Keep the two published games on separate local ports. Substitute the publication directories and addresses as needed.

```powershell
./game/qa/gatefoil_checks.ps1 -Before .local-check/nutfall-live -Old http://127.0.0.1:7101 -After .local-check/gatefoil-live -New http://127.0.0.1:7184
```

This writes `.local-check/gatefoil-checks/verified/regression.json`. The command runs sequentially. Independent checks ran concurrently for the archived report.

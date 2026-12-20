# Brassline · Claywing comparison

The [receipt](regression.json) compares the two published games. Only the Waymark and platform inlay modules and their compressed copies changed among client files. All 144 atlas photographs matched. The 144 station backgrounds and 720 actor masks matched in Chrome.

## West platform

The 32 new pairs include both directions past the cabinet edge, crossing approaches, and close shots beside the brass line. The room test places C1 and A1 at the endpoints and keeps the other 14 seats occupied. All 83,712 shots matched individually across the two builds. Of these, 54,900 damaged the intended opponent, 36 reached A5, 24 reached A7, and 28,752 missed. All 528 direct hits over the 768 centre shots had visible targets in the isolated Wayfinder tests on both renderers.

Moving the line of fire two millimetres across the west edge changed the shot in both builds. At z 12.95 looking toward z 15.05, the standing view at x −1.526 hit the centre and 55 of 109 angles hit the intended rival. At x −1.524 the centre missed but 54 angles still hit. The rival was partly visible in both views, with 7,733 and 7,664 WebGL pixels respectively. See `platform.lines` keys `lane/8/amber/SS` and `lane/9/amber/SS`. A key names the target team, with the observer stance first.

The additional masks use the 32 room lines, eight [earlier headings](../../claywing/platform/survey.json) and 20 sightlines over the inlay. These last 28 pairs are visual probes. The tests compare equipped opponents in both directions and all four stance combinations. All 603 local floor checks agreed, including 425 samples at five lateral offsets every 10 cm from z 9.8 through 18.2.

## Retained controls

The 84 Claywing pairs include 21 [camera headings](../../goldfold/rose/cameras.json) and 63 neighbouring lines. Moving views cover 24 ticks for C1 and C5 against A7, both deck assignments and both directions. They use the native positions and the displayed rival gait. Across these and the platform views all **4,608 WebGL masks and 1,536 software masks matched**. WebGL measures alpha coverage at three settings. Software records depth samples, including extra samples near the centre. The counts use different units.

All 470,880 stationary shots per release agreed by recipient across 109 angles, three models and four stances. That total includes the platform shots, the earlier pairs and the occupied starts. The separate moving controls matched on 1,952 room shots and 92,160 directional sight tests. Four Rosevault player circuits, 416 door returns, 96 shelter returns and 106 bot legs also matched.

Two previous limitations remain.

- At ten edges a straight shot missed and the centred WebGL view showed no opponent. The room still awarded damage at offset angles. Looking along the first, middle and last accepted angles in each stance pairing reproduced all 120 cases in `rosevault.offCentre`. WebGL showed no actor pixels. Software showed a single depth sample in `fired/3/cyan/CC/98` and none elsewhere. These counts alone cannot identify the blocking surface.
- The local masks isolate one rival. The full room may place another player on the line. In the older fixture at (−2, 12), A3 starts only 0.5 m away and A7 receives some offset shots. At the occupied starts, A3 receives all 24 damaging centre shots from C1 or C5 toward A7. The remaining 1,512 centre shots at spawn miss.

## All 24 worlds

Both teams passed 384 starts, 150 cover objects, 2,368 visits, 384 pursuits, 3,072 opening races and 139,152 floor checks. The 286 routes kept all 196,788 frames. The 22 guided walks retained 76 stops and 9,002 frames. Both builds completed 24 story returns, 31 ordinary rooms and four additional 90-second Rosevault matches. Room snapshot and bot impact totals vary with scheduling. Background and footsteps start silent. The checks include saved preferences, mute, isolated steps, page changes and the waiting room.

## Repeat

Use PowerShell from the repository root with .NET 10, Node, Python 3.11+, Pillow, Playwright and Chrome. Serve Claywing and Brassline separately and supply the publication paths and addresses.

```powershell
./game/qa/brassline_checks.ps1 -Before .local-check/claywing-live -Old http://127.0.0.1:7101 -After .local-check/brassline-live -New http://127.0.0.1:7155
```

The command writes `.local-check/brassline-checks/verified/regression.json`. It runs sequentially. The archived run executed independent checks concurrently.

# Goldfold · paired regression

[The comparison](regression.json) covers the published Inkferry and Goldfold games. The only changed client files were the market's three art modules and their compressed versions. Both games used the same 144 atlas photographs.

## Kitchen, counter and umbrella yard

The [original inspection poses](../../inkferry/coil/cameras.json) informed 68 pairs of level positions. These include the fish hall, kitchen entrance, both sides of the counter, loading lane, turn and both umbrella doors. Each fixture moves C1 and A1 to the test coordinates and keeps the other fourteen room seats occupied. The check compares 109 horizontal angles for each orientation, posture pairing and uniform model selection. All 177,888 local recipient results matched. For each model, 360 of 544 centre shots reached the target, including 88 across the lantern approaches and 80 around the return gate.

**Standing rivals remain visible across an impenetrable counter.** In both games, from x 48.75, z −5.05 toward z −8.09, the standing Wayfinder contributes 4,862 WebGL pixels at high detail. The reverse camera sees 5,720. Across the nine counter pairs every native shot missed, even with both players standing. The masks show an isolated opponent with held equipment. They measure visibility independently of whether the server awards damage.

**Off-centre shots at spawn were already possible.** All 1,536 straight seat-to-seat shots missed. The full 167,424-angle set produced 2,157 damaging shots across ten directed seat pairs in each release. The largest count was A3 toward C3 with 492, summed across the posture and model variants. The two signed angle families sample nearby headings unevenly. These counts are test outcomes and do not estimate a probability.

## Couriers and the wider world

The courier checks include the 16 bot round trips, the paired C2 and A2 contact at ticks 36 and 37, both sides of post 109 and the delayed second approach if A2 holds on arrival. `coil.focus` gives the actual openings. The masks use native 60 Hz positions with the 20 Hz rival animation, with extra visual crouch controls. The two numbers for each standing example are the WebGL actor pixels and software depth samples, respectively. Software includes extra samples near the centre.

Both directions at the local positions and courier controls contribute 2,832 WebGL masks at three detail levels, their empty-depth references and 944 software masks at 480 × 270. The 74 floor readings and every mask matched. All 360 direct Wayfinder controls retained a visible actor across both renderers.

Across all 24 maps, 384 start positions, 150 cover objects, 2,368 fixed visits, 384 pursuits and 3,072 races were checked. All 22 walks retained 76 stops and 9,002 camera frames. There were 286 directed paths with 196,788 matching frames, 24 story returns and 720 station actor comparisons. The room tests include the 31 ordinary samples and four additional 90-second market matches per publication. Activity varies with scheduling. Audio checks include silent background and footsteps by default, stored settings, mute, waiting-room and navigation behaviour.

## Repeat

Use PowerShell at the repository root with .NET 10, Node, Python 3.11+, Pillow and Playwright with Chrome. The command uses example paths and temporary ports. Serve Inkferry and Goldfold as isolated publications and substitute the corresponding paths and addresses.

```powershell
./game/qa/goldfold_checks.ps1 -Before .local-check/inkferry-live -Old http://127.0.0.1:7101 -After .local-check/goldfold-run -New http://127.0.0.1:7132
```

The script rebuilds the captures sequentially in `.local-check/goldfold-checks` and writes `verified/regression.json`. Independent capture groups ran concurrently for this archive.

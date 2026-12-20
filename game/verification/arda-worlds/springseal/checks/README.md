# Springseal · regression against Gatefoil

[The paired report](regression.json) checks the inspection controls, routes and combat in the two published games. Salt Archive was the only world whose revision changed. The client file differences were confined to `counterfoil.js`, `springseal.js`, their compressed copies and the current Salt Archive machine photograph. The other 143 atlas photographs, 23 external maps and all cover layouts matched.

## Salt Archive

The five-stop Register walk reached Salt peaks, Paper drawer, Dish reader, Missing record and Core Gallery on both keyboard and emulated touch. Journal resume, reload, hide and reopen, replay, and the two inspection returns all passed. The Paper drawer and Dish reader controls covered magnification, postcard export and returning on foot.

- **Find the well** kept its 42 visits, clues and cameras at both widths.
- **Mark well** and the orchard used six runs per build. WebGL and Canvas both ran at 320 and 1120 pixels wide with reduced motion. WebGL repeated the routes with motion enabled. All 240 states matched by action, selected slot, camera and zoom. Checks covered dry choices, retry, the correct well, the water wheel, harvest and returning to the original position.
- Six downloaded postcards per build matched the frame displayed at export. The checks verify each `Well restored` and `First harvest` image against its own frame. These are desktop Chrome tests. Touch is emulated.

Both teams crossed Sample Hall, Imprint Hall and Core Gallery standing and crouched. All 160 door returns, 96 shelter returns and two 49-leg patrols passed. The arrival tests retained 23,366 positions, 109 split windows and six one-tick openings. C2/A3 opened at tick 18, C4/A1 at 34 and C7/A1 at 40 in both mark assignments. C5/A2 with Cyan bound for B regained sight at 268 in motion and 314 when held.

The 92,160 directional sight tests and all 124,696 stationary shot outcomes matched. Each build registered 448 hits with Wayfinders and 448 with Fitters. The mixed drawer group and the isolated pair both remained blocked. No bystander took damage in these controls. Four additional 90-second Salt Archive matches per build exercised both modes with active bots. Activity counts vary with scheduling.

## All 24 worlds

Both teams passed 384 starts, 150 cover checks, 2,368 bot visits, 384 pursuits and 3,072 opening races. The 286 directed routes retained 196,788 frames. All 22 walks retained 76 stops and 9,002 frames. All 24 story exits and 31 general room samples passed. Both ambience and footsteps started off. Saved preferences, isolated steps, camera turns, page hiding, mute and waiting-room silence passed.

Of 144 crew, cover and machine backgrounds at 800 × 450, 142 matched. Only the 1× Archive drawers and Missing record frames changed. The 2× versions and all tested camera positions stayed fixed. The 720 actor masks and their 720 unobstructed references matched exactly. The Salt Archive composites at 480 × 270 changed in WebGL with the background. The corresponding Canvas images matched. Both renderers showed the rival.

## Repeat

Use PowerShell in the repository root with .NET 10, Node, Python 3.11+, Playwright, Pillow and Chrome. Serve the two published builds on separate ports and substitute the directories and URLs as needed.

```powershell
./game/qa/springseal_checks.ps1 -Before .local-check/gatefoil-live -Old http://127.0.0.1:7101 -After .local-check/springseal-live -New http://127.0.0.1:7194
```

This recreates the Salt arrival ledgers and writes `.local-check/springseal-checks/verified/regression.json`. The archive used the same ledgers from the navigation suite, with matching revision and server hashes. Independent suites ran concurrently. The command runs them sequentially.

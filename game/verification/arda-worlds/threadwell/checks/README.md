# Threadwell · regression against Springseal

[The paired report](regression.json) compares the two published games. All 24 map revisions changed because the game includes `assets/frontline-art.js` in every map’s revision hash. Only Salt Archive uses the new artwork. The other client changes were `ledger.js`, `threadwell.js`, compressed copies and `06-crew-now.webp`. The 143 other photographs, 23 external maps and cover layout files matched.

## Saved walks

All **98 checkpoint states** loaded at the expected stop across the 22 guided walks. The [session test](../../../../qa/threadwell_checks_walk.mjs) runs the two published guides in Node. Springseal records the start and each reached stop. A separate Threadwell guide reads a copy of each stored session string. The test checks each resume position and the next label, including 22 starts and 54 partial walks. The 22 completed walks offer Repeat and restart at the first stop. The test models a game update within one browser session. It does not test moving a session to another site.

## Salt Archive

The five-stop Register walk reached Salt peaks, Paper drawer, Dish reader, Missing record and Core Gallery on both keyboard and emulated touch. Journal resume, reload, hide and reopen, replay, and the two inspection returns all passed. The Paper drawer and Dish reader controls covered magnification, postcard export and returning on foot.

- **Find the well** kept its 42 visits, clues and cameras at both widths.
- **Mark well** and the orchard used six runs per build. WebGL and Canvas both ran at 320 and 1120 pixels wide with reduced motion. WebGL repeated the routes with motion enabled. All 240 states matched by action, selected slot, camera and zoom. Checks covered dry choices, retry, the correct well, the water wheel, harvest and returning to the original position.
- Six downloaded postcards per build matched the frame displayed at export. The checks verify each `Well restored` and `First harvest` image against its own frame. These are desktop Chrome tests. Touch is emulated.

Both teams crossed Sample Hall, Imprint Hall and Core Gallery standing and crouched. All 160 door returns, 96 shelter returns and two 49-leg patrols passed. The arrival tests retained 23,366 positions, 109 split windows and six one-tick openings. C2/A3 opened at tick 18, C4/A1 at 34 and C7/A1 at 40 in both mark assignments. C5/A2 with Cyan bound for B regained sight at 268 in motion and 314 when held.

The 92,160 directional sight tests and all 124,696 stationary shot outcomes matched. Each build registered 448 hits with Wayfinders and 448 with Fitters. The mixed drawer group and the isolated pair both remained blocked. No bystander took damage in these controls. Four additional 90-second Salt Archive matches per build exercised both modes with active bots. Activity counts vary with scheduling.

## All 24 worlds

Both teams passed 384 starts, 150 cover checks, 2,368 bot visits, 384 pursuits and 3,072 opening races. The 286 directed routes retained 196,788 frames. All 22 walks retained 76 stops and 9,002 frames. All 24 story exits and 31 general room samples passed. Both ambience and footsteps started off. Saved preferences, isolated steps, camera turns, page hiding, mute and waiting-room silence passed.

Of 144 station backgrounds, only the 1× views of Salt peaks and Archive drawers changed. All camera positions, 2× views, 720 visible actor masks and 720 unobstructed references matched. The WebGL and Canvas colour checks at 480 × 270 covered each world with and without a rival. All 96 frames matched between builds, and the rival changed the image at every station tested. The static checks agreed on 480 frames and 139,152 floor readings.

## Repeat

Use PowerShell in the repository root with .NET 10, Node, Python 3.11+, Playwright, Pillow and Chrome. Serve the two published builds on separate ports and substitute the directories and URLs as needed.

```powershell
./game/qa/threadwell_checks.ps1 -Before .local-check/springseal-live -Old http://127.0.0.1:7101 -After .local-check/threadwell-live -New http://127.0.0.1:7195
```

This recreates the Salt arrival ledgers and writes `.local-check/threadwell-checks/verified/regression.json`. For this comparison, the baseline client manifest, server and map identities matched the [Springseal report](../../springseal/checks/regression.json). We reused its raw route, survey, station, postcard, pursuit and Salt room records. Both game builds ran the global opening, guided path, live sound and shot comparisons. Both Salt arrival ledgers came from the navigation suite. The command recreates both sides from scratch and runs the checks sequentially.

# Nightferry paired gameplay checks

[The report](regression.json) compares the published Wickflash and Nightferry games. Salt Archive was the only map whose revision changed. Two shelf modules and their compressed copies changed. Two atlas photographs were refreshed, the Salt Archive crew and machine views. The remaining 142 atlas images match. The live station views changed at `crew/0` and `machine/0`. The Salt machine colour frames include the changed background on both renderers. All 720 station actor masks are unchanged.

## Shelf and opponent visibility

The [original 236 firing positions](../../wellmark/native/after-reopening.json) were tested with both shooters and two room rosters, covering **944 sightlines**. The camera aims at the rival’s torso. The shelf 20 supplement covers 56 more views at ticks 10–16 from A2, C2 and C5. The comparison also isolates the actual recipient for 15 shots intercepted by another player. These controls keep the same observer, stance, weapon, target position and motion phase in both builds.

The local comparison uses 480 × 270 in Chrome. WebGL records the opponent’s alpha over all remaining scene and player depths. Canvas records depth changes including the extra centre samples. Each test runs with the rival’s weapon and with its mesh hidden while preserving the pose. Masks measure exposed geometry. They do not establish that an observer recognised the opponent or that a shot should hit.

The comparison covers 1,015 observations on each renderer with and without equipment. All 4,060 masks match between Wickflash and Nightferry. WebGL shows some part of the equipped target in 992 observations, including two in which only equipment appears (C2 looking at A2 on tick 14, both rosters). Canvas shows some part of the equipped target in 990 observations.

## Regression scope

- All 24 worlds retain both team starts, 150 cover positions, 2,368 bot visits, 384 pursuit runs and 3,072 opening races. Active play was checked in all 24 rooms and four additional Salt Archive matches per publication. Scores and observed match timing can vary.
- The 286 movement paths retain 196,788 frames. The 22 guided walks retain 76 stops and 9,002 camera frames. The newer guide reads 98 prior progress states. Keyboard and touch checks in Salt Archive and Rosevault include resuming, reloading and restarting the walks. Narrow screens and touch were emulated in desktop Chrome.
- Salt Archive retains four team and posture circuits, 49 patrol legs per side, 160 door checks, 96 shelter checks, 23,366 movement samples, 92,160 sight probes and 124,696 accepted shots per build. The survey checks 240 states and six postcards per build.
- Both publications start with ambience and footsteps off, remember the player’s choices on reload and silence the waiting room after leaving Explore. The checks exercise browser sound settings without changing the computer’s volume.

## Reproduction

Use PowerShell, .NET 10 SDK, Node, Chrome and Python with Playwright and Pillow. Serve both published packages separately with isolated local data. From the repository root, substituting the actual server URLs, run

```powershell
./game/qa/nightferry_checks.ps1 -Before .local-check/wickflash-live -Old http://127.0.0.1:7101 -After .local-check/nightferry-live -New http://127.0.0.1:7198
```

The command regenerates both sides under `.local-check/nightferry-checks` and writes `verified/regression.json`. This comparison reused the [Wickflash](../../wickflash/checks/regression.json) raw baseline after checking the server, client, routes, race signatures, room observations, movement, camera signatures and survey records. The shelf masks were rendered afresh on both games. The candidate used two independent workers, alternating rows. The script uses a single worker by default. The Salt paths use the same ParallaxArrivals checks as the navigation report.

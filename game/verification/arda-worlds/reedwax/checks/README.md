# Reedwax · Coalclay and all 24 worlds

The [paired report](regression.json) compares [Loomshade](../../loomshade/checks/README.md) with Reedwax. Only Coalclay's revision changed. The two gatehouse signs now include a broken machine seal above the arrow and three capped copper staples over a crack.

## Scope

Chrome assembled each sector from both publications. Only the two decorative meshes `thread-yard` and `thread-ramp` changed, from 20 faces to 31 each. Coalclay kept 35 meshes and 35 placements. It grew from 35,824 to 35,846 faces, bringing the total across the 24 sectors to 662,447. Materials, placements and all served layouts matched after separating the map revision.

The two publications shared 3,097 web file paths. Only `assets/worlds/gyumri/thread-sign.js` and its gzip and Brotli copies changed. Both compressed copies expanded to the matching module on each build. The comparison checked all 144 atlas files and fetched the script and six Coalclay plates from each private server.

At the standard stations all 144 background hashes matched, along with 720 actor masks, 720 depth controls and 48 colour frames each for WebGL and Canvas.

## Coalclay

Both teams reached both cover positions, both ramps and the ground bypass. All 80 fixed visits and 16 pursuits ended without contact. The same 4,012 of 92,160 moving sight checks were clear. No position or sight outcome changed.

The [deck arrival test](../../../../qa/CoalclayArrivals/README.md) matched 25,213 positions over 32 walks, including 94 recorded bend samples. In 128 races, Cyan arrived first 49 times and Amber 78 times, with one tie. The unchanged difference between median deck entries was 42 ticks at 60 Hz, or 0.70 seconds in Amber's favour.

Four 90-second rooms per build covered Classic and Gun Game twice each. Three bots used their devices in each room and bots hit one another at least once. The two Gun Game samples recorded 16 impacts apiece in Loomshade and three apiece in Reedwax. These live counts vary with scheduling. The controlled trajectories, opening races and moving sight checks matched exactly.

All 16 spawn seats in both stances completed seven door checks, 224 in total. Four return walks went through three rooms and five outposts each. Four workshop circuits included 56 sight checks. The walkers returned within 2 mm of their starts. Each team's patrol completed 30 legs.

The 12 arch-turn exercises matched between Loomshade and Reedwax, including the held turns. A historical difference predates this release. In the forced lateral-input return, both builds took 597 ticks against 596 in Kilnthread. The closest sampled distance to the reference corner was 0.2 mm against 0.1 mm. The end position and single plan matched.

The original crouched test walker reproduced its one replan at the tight corner. The adjusted test walker completed the circuit without replanning. This adjustment applies only to the scripted test.

## Explore and sound

The three-stop Courtyard walk resumed from its first stop, reopened the completed walk after a reload and replayed on keyboard and touch. At 320 and 1120 px the kiln story matched across 27 visits per width, including the wrong clamp, wrong kiln, retries, firing and restart.

Cold kilns and Drying yard each restored the saved outpost view after moving, returned from the scenic view and saved postcards. Real input durations varied between runs. Each return restored the camera saved by that run.

The first live screenshots differed at 1×. Repeating both stops with only the renderer clock fixed at 1,250 ms yielded eight identical RGBA frames across the two widths and both zoom levels. These pictures check the outposts. The sign close-ups use separate cameras.

## Wider controls

| Test | Result per build |
|---|---|
| Access | 384 starts, 150 cover positions, 96 deck rays and 31 active rooms |
| Fixed bot routes | 2,368 arrivals in 1,963,292 updates with no wall contact |
| Pursuits | 384 arrivals with the same six contacts and zero empty plans |
| Openings | 3,072 matching race outcomes |
| Moving sight | 276,480 positions and 2,211,840 tests, 596,852 clear |
| Guided walks | 22 walks, 76 stops, 9,002 matching camera frames and 98 saved states |
| Travel | 286 paths, 196,788 matching camera frames and 24 story returns |
| Rendering | 480 static views, 139,152 floor samples and 48 lighting headings |

Both builds opened with ambience and footsteps off. Saved choices survived reloading. Footsteps alone, turning in place, muting, hiding the tab and closing the waiting-room preview all passed.

Spindle Quay retained 160 fixed loft visits. All 38,720 Frostwheel schedules matched without contact. Salt Archive reproduced the 256 shelf orders including the existing cabinet contact at step 47 and six timing traces.

## Repeat

Use the [test driver](../../../../qa/reedwax_checks.py) from the repository root with Python 3.10+, Pillow, Playwright, Chrome, Node 22+ and .NET 10. Supply the two publications and a new scratch directory. The private HTTP servers use individual databases on ports 7268, 7269, 7271, 7274, 7275, 7277, 7279, 7282 and 7283.

```powershell
python -B game/qa/reedwax_checks.py .local-check/loomshade-live .local-check/reedwax-live .local-check/reedwax-repeat
```

For separate stages use `--stage before` and then `--stage after`. Run `--suite native` before `--suite local`. The `browser`, `geometry`, `stills`, `salt` and `intervals` suites run independently. Finish with `--suite verify` to produce `verified/regression.json` under scratch. Reproducing the archived pixel hashes requires the same browser and renderer. Live room counts vary with scheduling.

# Sealcut · Coil Market and all 24 worlds

The [paired report](regression.json) compares [Reedwax](../../reedwax/checks/README.md) with Sealcut. Only Coil Market's revision changed. The served layouts matched after separating the revision labels.

## Publication

The courier's envelope carries a broader V over a flattened gold seal. Only the `goldfold-shelter` mesh changed. It still has 260 source faces. Coil Market retained 45 meshes, 61,542 faces and 44 placements. Material definitions and placements matched. Across all 24 sectors there are 814 meshes, 662,447 faces and 966 placements.

Of 3,097 web files only `assets/worlds/tokyo/shelter.js` and its gzip and Brotli copies changed. Both compressed copies expanded to the matching script on each publication. The driver checked all 144 atlas files and fetched the six Coil Market plates and the module from each server.

All 144 station background hashes, 720 actor masks and 720 depth controls matched. WebGL and Canvas each retained 48 colour frames. These are fixed station views. The repair wall close-ups use separate cameras.

## Coil Market

The two teams retained nine cover positions, both ramps and the ground bypass. All 160 fixed visits and 16 pursuits arrived without contact. The same 40,476 of 92,160 moving sight checks were clear. No actor moved relative to the matching sample.

Four standing and crouched circuits covered 240 routes, including both returns through the umbrella workshop, 32 room visits and 16 crossings. The four walkers returned within 2 mm of their starts. Each bot patrol covered 13 turns. The 16 paired motion traces and 16 shelter walks matched. The 256 directed opening checks across both stances found no clear starting line and no direct hit.

The 16 seats in both stances gave 416 door returns and 320 approach checks. All 160 courier legs matched. The 32 deck approaches retained 23,746 positions. In 128 races each team arrived first 64 times. Median first contact was 2.758 s and median first deck entry was 7.683 s. In 79 assignments Cyan could see Amber during more than one interval. Holding the first arrival on the deck changed the sight intervals in the same 14 assignments in both builds.

The [locker-step replay](../../../../qa/CoilFoot/README.md) covered 31 recorded poses plus the smoothed control in both directions, two extended eastbound approaches and 32 stationary controls. The 1,152 moving frames and all 10,572 shot outcomes matched. These include 10,368 moving shots and 204 stationary shots.

Four 90-second rooms per build covered Classic and Gun Game twice each. Bots hit one another in every room. One Sealcut Classic game recorded two device users. The other seven rooms recorded three. See the [matched Classic replays](rooms.md) for the separate timing test.

## Explore

The Market walk resumed and replayed through Fish counter, Indigo curtains and Soba kitchen using both keyboard and touch. Visitors could leave the tour for Locker row and Sorting tray, save postcards and return to the original camera. Carry mail repeated 43 choices at both 320 and 1120 px. These included the wrong number, both marks, a scanner detour, the winged slot, a receipt, replay and reduced motion.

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

Use the [driver](../../../../qa/sealcut_checks.py) with Python 3.10+, Pillow, Playwright, Chrome, Node 22+ and .NET 10. Run from the repository root with both publications and a new scratch directory. Keep the publications under the repository so the route fixtures can resolve their archives. The private HTTP servers use separate databases on 7268, 7269, 7271, 7274, 7275, 7277 and 7279.

```powershell
python -B game/qa/sealcut_checks.py .local-check/reedwax-live .local-check/sealcut-live .local-check/sealcut-repeat
```

Use `--stage before` and then `--stage after` to split the run. Run `--suite native` before `--suite local`. The `approaches`, `geometry`, `browser`, `salt` and `intervals` suites run independently. Finish with `--suite verify` to produce `verified/regression.json` under scratch. Reproducing the archived pixel hashes requires the same browser and renderer.

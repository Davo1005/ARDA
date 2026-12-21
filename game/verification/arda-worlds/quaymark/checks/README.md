# Rime Ferry · Access, signals and the bow

The [paired report](regression.json) compares [Seedrise](../../seedrise/checks/README.md) on 5081 with Quaymark on 7291. The shared renderer changed all 24 revision identifiers. Every served layout matched after removing the revision. Of 814 meshes and 966 placements, only the ferry mesh changed. The final browser run checked that the crane clue points **beside** the frames. The earlier build on 7290 had the same server assembly, world revisions and assets apart from that clue and its compressed copies. Its native room and movement tests apply to both. We repeated the browser and guided walks against the final wording.

## The markers

The hull gained 26 faces, from 892 to 918. All 889 faces outside the old three marks retained their materials and coordinates. The two brackets, brass plates, dark insets and three marks add 29 faces. The closest new vertex is 9.7 m outside the arena. The ferry still ends 7.962 m beyond the playable boundary. The new white marks measure 160 × 282 mm.

Six standing or crouched camera positions cover the gate, landing, crane, two individual frames and opposite bank. Each camera moved forward for 12 steps at 60 Hz, reaching an actor position 1.2 m away with clearance for a 0.45 m radius. WebGL matched 72 pairs of visible and unobstructed actor masks across both zooms, standing and crouched targets and three detail levels. WebGL and Canvas matched the actor silhouettes in 48 additional colour comparisons at 480 × 270. No occupied difference fell outside the empty scene changes. Changes touching an actor in WebGL were confined to partially covered pixels.

| Standing target at 2× | WebGL empty → occupied | Canvas empty → occupied |
| --- | ---: | ---: |
| Gate | 1,404 → 40 | 800 → 25 |
| Landing | 1,234 → 609 | 719 → 545 |
| Crane | 1,400 → 112 | 829 → 60 |
| Opposite bank | 815 → 0 | 592 → 0 |

The counts measure changed pixels between releases. These are ordinary ferry views with no tray animation.

## Both teams

Cyan and Amber each retained eight starts, both ramps, 1.1 m of deck height and the ground bypass. Minimum cover clearances were 7.108 m and 2.487 m respectively. Four team and stance circuits covered 56 routes, 12 room visits, eight raised crossings and four hand releases. Maximum return error was 2 mm. The 76 patrol legs, 80 fixed visits and 16 pursuits matched. The fixed visits and pursuits had no wall contacts.

All 128 first contacts and 32 deck arrival times matched. Each team reached the deck first 64 times. Of 92,160 moving sight samples, 37,358 remained clear. None changed position or visibility. The comparison used the current starts in both builds. The older Boom fixture expects two historical seat relocations and does not apply here.

| Test | Attempts | Intended hits | Other seats | Misses |
| --- | ---: | ---: | ---: | ---: |
| Starts | 167,424 | 0 | 0 | 167,424 |
| Local replay | 46,216 | 31,280 | 2,028 | 12,908 |
| Centre subset of local replay | 424 | 284 | 20 | 120 |

All recipients matched, including the existing interceptions. Two 90-second rooms per mode recorded three device users each. Classic recorded two and three bot impacts before, then three twice. Gun Game recorded six and two before, then six twice. Snapshot counts varied. All 64 controlled trials agreed at matched clock schedules, crossing both server assemblies and both asset sets at eight schedules per mode.

**Ticket window → Waiting porch → Chart table** retained its saved stop, reload, completion and replay. Both banks and the hand release retained their postcards, one-metre steps and exits at widths 320 and 1,120. Timed inputs can stop on different frames. Each run checked the restored coordinates against its own saved position. Chrome emulated touch. Ambience and footsteps started silent. Saved choices, footsteps alone, mute, turns in place and tab hiding passed.

## All 24 sectors

- 384 starts, 150 cover positions, 31 active rooms and 96 deck rays.
- 2,368 fixed arrivals without contact, 384 pursuit arrivals with six existing contacts, and 3,072 matching races.
- 276,480 positions and 2,211,840 directional samples with 596,852 clear.
- 22 walks, 76 stops, 9,002 guide frames, 98 saved states and 196,788 comparable frames on 286 paths.
- 480 static views, 139,152 floor samples and 48 lighting headings. The static test compared the previous and current renderers on the same updated scene. Culling and camera caching matched the uncached control. The ferry's 20 poses used 534 draws and 1,343,223 vertices on each renderer.

## Reproduce

Run the [driver](../../../../qa/quaymark_checks.py) with Python, Playwright, Pillow, Chrome, Node 22+ and the .NET 10 SDK. Use the two published directories with the corresponding servers running and an empty scratch folder.

```powershell
python -B game/qa/quaymark_checks.py .local-check/sprout-live .local-check/quaymark-ready .local-check/quaymark-repeat --old http://127.0.0.1:5081 --new http://127.0.0.1:7291
```

To split the work, run the same command with `--suite native`, then `--suite ferry`, `--suite browser` and `--suite verify`. Verification writes `verified/regression.json` in scratch. Keep the Chrome version and graphics backend fixed for the paired pixel tests.

# Nutfall · comparison with Shutterfin

[The paired report](regression.json) compares the two published games. Only three Rosevault modules and their compressed copies changed among client files. The 144 atlas photographs, 144 station backgrounds and 720 station actor masks match.

## Rosevault

**At the original 120 successful firing angles, 96 now show the rival on both renderers.** Previously WebGL showed none and software showed one. The selection stays fixed to the original ten directions, four stance pairs and first, middle and last accepted shot indices. The two remaining directions are `fired/7/amber` and `north/12/cyan`. All 24 angles in those directions still deliver damage with no visible rival in the isolated actor test.

Examples from `rosevault.offCentre.angles` use standing players at 480 × 270. The team in the key is the target.

| Fixture and heading | WebGL pixels after | Software samples after |
| --- | ---: | ---: |
| `clock/0/amber/SS/96` | 96 | 194 |
| `relay/5/cyan/SS/13` | 134 | 346 |
| `fired/3/cyan/SS/98` | 41 | 67 |

The separate centred checks cover 84 original local pairs, 60 platform pairs and 24 movement ticks for C1 and C5 against A7 in both deck assignments. The 4,608 WebGL masks use three detail settings. The 1,536 software masks include the renderer's extra centre samples. Coverage changed in 360 WebGL and 120 software masks. All changes retained or increased the visible count. WebGL regained the opponent in 32 views across all three settings. Software regained 31. The masks include equipped opponents. The platform masks and all 603 local floor probes matched.

In each build the test fired 167,424 shots from the occupied starts and 303,456 from 116 fixed local pairs. All recipients matched. Of 2,784 stationary local centre shots, 1,872 reached the intended rival and 912 missed. The 1,952 moving room shots and 92,160 moving sight checks agreed. Both builds completed four player circuits, 416 door returns, 96 shelter returns and 106 bot legs.

## All 24 worlds

Both teams passed 384 starts, 150 cover objects, 2,368 bot visits, 384 pursuits and 3,072 opening races. All 286 paths retained 196,788 camera frames and the 22 walks kept 76 stops and 9,002 frames. Both games passed 139,152 floor checks and 24 story returns, plus 31 ordinary rooms and four additional 90-second Rosevault matches. Room activity varies with scheduling. Background and footsteps start silent. Saved choices, mute, isolated steps, page changes and waiting-room silence passed.

## Coil Market doorway diagnosis

The [compressed traces](coil.json.gz) record 102,896 room shots per build, including 1,140 detailed traces and 860 camera poses. Each pose uses three independent passes for the full rival, body and held gear. They keep the same Wayfinder, pose, slot 19, eye and 4,500 ms clock. WebGL counts covered pixels at 480 × 270. The software renderer counts depth samples including extra centre samples. These measurements can overlap across passes. Both published servers ran every sweep. The Coil revision and all of its client and renderer files match exactly, so the camera pass ran once on Shutterfin.

**All 38 previously hidden hits still reached the rival at the accepted yaw.** None showed a body or held item on either renderer. Every shot missed the full lateral span of the posed mesh. Each reached the near edge of the 450 mm target radius before any opaque scenery. This is a mismatch between the room's target radius and the visible model. A hidden hit here does not prove the shot went through solid cover.

| Observer and target | Direct shot | Accepted headings | After sidestepping |
| --- | --- | --- | --- |
| Lane, (48.75, −5.05) toward (53.075, −5.05) | Wall 88 stops it after 3.260 m | Index 107 hits against the crouched rival with either shooter stance. The line passes 449.99 mm from the rival centre. | After −10 ticks the standing shooter sees 101 WebGL body pixels and 99 software body samples at 107. |
| Return, (48.75, −11.36) toward (44.71, −12.98) | Wall 99 stops it after 3.458 m | Indices 16, 100–106 and 108 hit in all four posture pairs. | After +10 ticks the standing pair shows 106 WebGL body pixels and 266 software body samples at 103. |

Shots use native body height. The observer moves from rest for ±5, ±10 or ±16 ticks at 60 Hz, then turns toward the same stationary rival. Each stop gets a separate occupied room and 109 headings. At the 48 stops, all centre shots missed. Of 28 damaging shots at the tracked offsets, ten still had no visible rival. A shorter sidestep does not always give a useful view.

### Counter controls

- The body appeared on both renderers in every one of the 400 direct-hit controls and all 108 [previously verified eastern angles](../../shutterfin/checks/README.md).
- All 72 shots directly across the nine counter pairs stopped. The five remaining visible slivers were body only, with 31 to 91 WebGL pixels.
- Of the 108 accepted angles from the east, 46 crossed visible trim before reaching the target radius. The first trim was the lantern rim in 27 cases, the kitchen beam in 16 and its end in three. None hit the new counter shutter first. For the next check, compare the lantern rim against the native post at these angles and retain the narrow visible crouch views as controls.

In `coil.json.gz`, `sweeps` stores all 109 recipient codes for each shot set. An asterisk marks a hit on the intended rival and a dot marks a miss. Keys in `traces` append the heading index to the site, pair number, target team, stance pair and signed tick count. Shooter stance comes first. Index 8 is the centre. `native.first` extends the ray two metres past the target, so compare its distance with `native.entry`. `full.shotMesh` is the first opaque triangle on that line. There is no hit on a model where `body.body` or `gear.body` is null in its respective isolated pass.

## Repeat

Use PowerShell from the repository root with .NET 10, Node, Python 3.11+, Pillow, Playwright and Chrome. Serve the two published games independently. Example paths and addresses follow.

```powershell
./game/qa/nutfall_checks.ps1 -Before .local-check/shutterfin-release -Old http://127.0.0.1:7101 -After .local-check/nutfall-live -New http://127.0.0.1:7173
```

The command writes `regression.json` and `coil.json.gz` to `.local-check/nutfall-checks/verified`. It runs sequentially. The archived run executed independent checks concurrently. The door script compiles a private copy of the Brassline room checker with the walking test enabled in every stance.

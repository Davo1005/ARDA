# Fifthnote · paired regression

Run from the repository root with .NET 10, Python 3.11+, Playwright with Chrome, Node and two local published builds. The PowerShell command reuses the Wheeltrack, Rimshift, Goldspoke and Resonance checks.

```powershell
$env:PYTHONPATH = (Resolve-Path ../browser-tools).Path
./game/qa/fifthnote_checks.ps1 -Before .local-check/rimshift-run -Old http://127.0.0.1:5081 -After .local-check/fifthnote-run -New http://127.0.0.1:7082
```

The [receipt](regression.json) is generated in `.local-check/fifthnote-checks/verified`. Intermediate fixtures remain in scratch. Both publications load their own game assembly for the room replays. The only changed public files were five Resonance scene modules and their compressed variants.

## Around the workshop

At 33 sightlines near the score, side gate, bench and exit, each player looked back along the same line. Tests switched the observer and target between standing and crouched, at three detail settings. The walking rival held item 19. WebGL recorded the actor's alpha at 480 × 270 against the scene and again with scene depth cleared. All **792 scene masks and 792 reference masks** matched, along with floor height and material at the 36 sampled locations. Of the scene masks, 102 were entirely hidden, 576 partial and 114 complete. They sample specific angles and a fixed gait phase.

## Match controls

- On the 32 team-to-deck routes, all 15,594 native positions and 128 paired outcomes matched. Each team retained its first entries, 63 for Cyan and 65 for Amber.
- The two focused pairings produced 7,808 accepted shots across duels, occupied rooms and omitted bystanders. Eight paired motion traces, eight shelter approaches and 92,160 directional sight samples were unchanged, including 44,438 clear lines.
- The stationary comparison tested 129,056 shots per build. All 792 damaging samples retained their fixtures, actors, stances, aim indices and recipients. Four 90-second bot rooms per build recorded player activity and impacts. Their wall-clock outcomes vary.
- The 24-world checks retained 384 starts, 150 cover positions, 2,368 visits, 384 pursuits, 3,072 races, 286 directed paths, 22 walks and 24 story returns. The 31 standard live rooms passed on both publications. Audio stayed muted by default, respected saved choices and stopped after leaving Explore.

Across the 24 maps, 720 actor masks and the empty and occupied frames from WebGL and Canvas matched at the standard stations. The static renderer check draws the final scene through both renderer implementations. It verifies rendering consistency separately from the before-and-after scene captures.

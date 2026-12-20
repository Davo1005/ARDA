# Bluewake · cross-world checks

[Regression record](regression.json) · [Room shots and movement](../routes/README.md) · [Visible masks](../lamp/README.md) · [Player walks](../live.json)

Keelturn and Bluewake share all 384 starting positions and the same cover and navigation data. The only changed client file is the lamp module and its two compressed representations. All 144 atlas photos match. The browser received the revised module through the normal map loader.

| Check | Result |
|---|---|
| Bot visits and pursuits | The same 2,368 visits and 384 pursuits. All pursuits arrived. Across all worlds 27 visit contacts and six pursuit contacts remain. |
| Cerulean Lift | No wall contact on 144 visits and 16 pursuits. All 18 staircase trials preserve foot positions. |
| First encounters | 3,072 opening races reproduce the previous results. |
| Moving visibility | All 2,211,840 server probes match. In the revised world all 92,160 samples keep their positions and sight decisions. |
| Floor and lighting | 139,152 floor checks, 480 static frames and 48 headings. |
| Guided routes | 22 walks, 76 stops and 98 progress states. Light path, Carry supplies, both viewing panels and the Bakery walk passed. |
| Audio | Ambience and footsteps both start off. Stored preferences, footsteps alone, mute and turning in place passed. |

The server probe tests visibility against collision geometry. See the separate image tests for partial reductions in the visible area of the character. The instrumented movement tests do not rule out problems under untested timing or network conditions.

## Repeat

Use .NET 10 SDK, Node 22+, Python 3.10+, Pillow, Playwright, Chrome and PowerShell 7 from the repository root. Publish the previous build and the revision under test separately. Start the two servers in their publication directories, each with its own disposable economy and social databases and mail in loopback mode. The default paths and addresses below match the harness. Adjust them for other scratch directories. The script runs live room and progress tests on those isolated servers.

```powershell
./game/qa/bluewake_checks.ps1 -Before .local-check/keelturn-live -After .local-check/bluewake-live -Old http://127.0.0.1:7256 -New http://127.0.0.1:7259 -Scratch .local-check/bluewake-checks
```

The final comparison checks both server assemblies and all 24 served revisions. The result goes to `.local-check/bluewake-checks/verified/regression.json`. The release player was checked separately after switching ports. Touch on 5081 and keyboard on 5080 both resumed from the first stop, reopened the walk, reloaded completion and replayed the route.

# ARDA

Local multiplayer web game. This snapshot includes the 66-second Last Hope opening, eleven city maps, thirteen archive maps and ten furnished city houses. In Gyumri, choose **Explore world → Courtyard walk** to reach the pottery workshop and its apricot courtyard.

**Նոր Codex-ի համար սկսիր [նախագծի հանձնումից](context/START-HERE.md)**։ It covers the founder's decisions, release state, technical setup, story, team roles, and the integrated residential routes.

With Git, Python 3 and the .NET 10 SDK installed, run `python tools/run_local.py --port 5081` from the repository root. On Linux use `python3` and install the system SQLite 3 library. Open [the lobby](http://127.0.0.1:5081/) or [Cinder Library](http://127.0.0.1:5081/?world=cinder-library). The launcher defaults to 5080 without `--port`. See [setup and local profiles](context/TECHNICAL.md#verify-a-checkout) and [the next ticket](tasks/engineering/city-exploration.md#next-in-line).

## Play

[Compare all 17 weapons](game/verification/arda-worlds/gunmetal/index.html) in a local checkout, or see [the first-person comparison](game/verification/arda-worlds/gunmetal/compare.jpg) and [the side profiles](game/verification/arda-worlds/gunmetal/profiles.jpg).

The default M4A4 and the other 16 firearms and four Chroma knives are available under **Open loadout**. Hold the right mouse button with the AWP for a 3× scope. Move with WASD, hold Shift to sprint, and hold Ctrl or C to crouch. Press J to jump and K to equip the Chroma Crescent. Each knife adds 18% to ground speed. A jump keeps its takeoff multiplier until landing. Hold Space or the captured primary mouse button for automatic fire. Single-shot weapons fire once per press. Use R to reload. Switching weapons cancels the reload. See the [current checks](game/verification/arda-worlds/safestop/README.md), [before and after views](game/verification/arda-worlds/safestop/index.html) and [release plan](tasks/engineering/release-dec24.md).

## Windows without Python

This alternative uses a separate local profile by default. From the repository root, run the following commands in PowerShell.

```powershell
$env:Identity__Mail__Mode = "Loopback"
dotnet run --no-launch-profile --project game/work/full-game/PrismYard.Server -- --urls http://127.0.0.1:5081
```

Open [the lobby](http://127.0.0.1:5081/). With this setting, you can open your local test mail from the registration page.

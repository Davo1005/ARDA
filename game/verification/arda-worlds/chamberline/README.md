# ARDA · First-shot reloads across all 17 firearms

[Open the Armenian gallery](index.html) · [Rotate the 3D models](../remainder/index.html) · [Verified player](../volleydelay/README.md)

The same early R worked in **34 of 34** cases on [c38933ac76b2](https://github.com/Davo1005/ARDA/commit/c38933ac76b29a20f02e47d1c205f78adf005ac6). On [ec49cc5e5da0](https://github.com/Davo1005/ARDA/commit/ec49cc5e5da0e3533836c56dffff0e9f402168ea) all 34 required a second press. This December 22 review adds local comparisons and tests. The game and both verified ZIPs are unchanged.

## Inspect a weapon

Open `index.html` from a local checkout in Chrome. Pick a thumbnail, use the arrow keys or change teams. The two pictures show the current model before firing and during reload. The expandable section below the grid shows the actual button from each build after the first press. The 3D link opens the matching weapon in the earlier model viewer. Selecting the separate AWP 3× tile shows the scope trial at the depot.

[Viewer checks](viewer.json) exercised the 17 weapons and scope on both teams at widths 320, 768 and 1366. All 108 selections displayed the expected team, the 17 model links opened the right slot, and all 140 referenced comparison images decoded without external requests. The camera crops come directly from live Chrome canvases. Button images are browser captures. The thumbnails come from the game.

## Browser trials

Two signed-in players joined a private Casual match. Both used the game's loadout menu. For each side we held the shooter's inbound updates while leaving the observer connected normally. Before pressing R we required both a spent round on the observer and a real held packet with the same sequence, weapon and spent round. The shooter's display still showed a full magazine.

| World | Weapons | Earlier first press | Current first press |
|---|---|---:|---:|
| Yerevan | M4A4, AK-47, Five-SeveN, AWP | [0/8](old/yerevan/summary.json) | [8/8](new/yerevan/summary.json) |
| Cape Town | R8 Revolver, XM1014, AUG, Desert Eagle | [0/8](old/cape-town/summary.json) | [8/8](new/cape-town/summary.json) |
| Gyumri | MP5-SD, Tec-9, UMP-45, MP7 | [0/8](old/gyumri/summary.json) | [8/8](new/gyumri/summary.json) |
| Lisbon | FAMAS, Galil AR, P250, P90, MAC-10 | [0/10](old/lisbon/summary.json) | [10/10](new/lisbon/summary.json) |

Each current trial accepted one shot, reloaded one round and waited for a fresh press to fire again. Both browsers agreed on all five ammo states. Holding Space through completion did not fire another shot. The full-magazine press before firing and a press during the reload sent nothing. The server recorded the start of the reload 6–25 ms after the shot on this local run. Those times describe the local test with controlled delivery.

In the initial Lisbon reference run, the observer saw the shot before a single state was held locally in three trials. The harness now explicitly waits for the matching inbound packet. Both complete four-room runs were repeated with the stronger check and the original 9 s waits. The earlier internal rebuild timeout still has no definitive cause.

* [R8 Revolver](reserve/summary.json) used the last reserve round exactly once, blocked another reload with zero reserve and finished empty on both teams. Each pair agreed on 25 states.
* [Rapid changes](switch/summary.json) canceled a pending request after switching to the knife and back. Reload worked during the AWP cooldown. A refused trigger on a newly equipped Five-SeveN did not grant an extra round.
* [AWP on emulated touch](scope/summary.json) kept 3× magnification during the reload. The tests covered overlapping fingers and consecutive taps, with four shots and two reloads across both teams. New profiles kept ambience and footsteps off.

## Release regression

[All 24 maps](worlds.json) matched the [previous package run](../volleydelay/worlds.json) across both teams. The runs included 384 spawn seats with zero exposed starts, 3,072 races, 22 cover checks, 2,211,840 moving sight samples and 2,368 fixed bot visits. The six known pursuit contacts remain. [Private rooms](rooms.json) accepted 1,332 shots. [Authenticated seat returns](handoff.json) passed 68 interruptions. [Local HTTPS and WSS](wss.json) passed Yerevan, Gyumri, full 5v5 and full 8v8 matches.

This check does not establish performance on a physical phone or across an external proxy. The native Linux and physical audio checks remain open. Public release still depends on the artwork records and founder-supplied hosting and mail configuration.

## Reproduce

Run the offline verifier from a full checkout with `python -I -S -B game/qa/chamberline_check.py`. Append `--port 5081` or `--port 5080` to check the local service and thumbnail hashes. The browser tests require Chrome, Playwright, .NET and extracted player packages. Use fresh output folders and substitute the two installation paths.

```text
python -B game/qa/chamberline_magazines.py PREVIOUS game/verification/arda-worlds/focusreturn/player.json OUT/old --reference
python -B game/qa/chamberline_magazines.py CURRENT game/verification/arda-worlds/volleydelay/player.json OUT/new
python -B game/qa/chamberline_reserve.py CURRENT OUT/reserve
python -B game/qa/chamberline_scope.py CURRENT OUT/scope
python -B game/qa/chamberline_switch.py CURRENT OUT/switch
python -B game/qa/chamberline_viewer.py OUT/viewer.json
```

To add the gallery and 3D review to the [quick checkout](../../../../context/START-HERE.md), run the following from its repository root.

```text
git sparse-checkout add game/verification/arda-worlds/chamberline game/verification/arda-worlds/remainder game/verification/arda-worlds/ratchet game/verification/arda-worlds/beacon/magazine
```

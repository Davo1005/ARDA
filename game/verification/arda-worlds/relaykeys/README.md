# ARDA · Relay Keys · December 22, 2026

[Open the comparison](index.html) from the local checkout. The upper image shows the actual game canvas for either team, one slot at a time. The comparison underneath shows the picker after selecting the Five-SeveN. Choose either row of number keys, or try the wheel case. These are recorded Chrome runs in local private rooms.

## Gameplay and QA handoff

The [first change](https://github.com/Davo1005/ARDA/commit/743875da9393040d409a86339ddfd557f258f2a7) restored movement after selecting a weapon from an open picker. The [packaged change](https://github.com/Davo1005/ARDA/commit/3472ff8c5161bb413c8e3e7748d8b04cecf97401) also prevents scrolling the page from changing weapons while controls are released. Only `loadout-hud.js` changed in the game. Firing rules, server timing, artwork, player movement speeds, audio settings and map revisions are unchanged.

With the picker focused, choose a weapon using 1–9 or the numeric keypad. Alternatively, move the pointer over the arena and turn the wheel. Either choice now returns keyboard input to the arena. The old version equipped the weapon but kept input on the previous button, so pressing D had no effect. Scrolling inside the picker still browses the list. Escape inside the picker returns to its toggle. Escape on the arena releases controls.

| QA check | [Trigger Window](../triggerwindow/README.md) | Relay Keys |
|---|---|---|
| [Number keys before](number-start/summary.json) and [after](number-end/summary.json) | The picker retained focus on all 72 choices. Eight follow-up movement attempts produced no travel. | All 72 choices returned focus immediately and matched the second player. All eight movement attempts covered 1.069–1.147 game units without a click. |
| [Wheel before](wheel-start/summary.json) and [after](wheel-end/summary.json) | Both players lost the next movement input. Both changed weapons when scrolling over the arena with controls released. | Both moved on the first input. Both kept the same weapon while controls were released. Wrapping between slots 18 and 38, rapid wheel filtering, Ctrl and list scrolling passed. |
| [Keyboard browsing before](tab-start/summary.json) and [after](tab-end/summary.json) | 22 focus checks passed. | Tab, Shift+Tab and Escape passed. Four Enter or Space choices reached the other player without firing. Eight modified or repeated shortcuts had no effect. |
| [Tab switches before](blur-start/summary.json) and [after](blur-end/summary.json) | Four switches stopped held movement and fire. | Four real Chrome tab switches passed with twelve intended shots and zero stale shots. A held key did not activate Resume. |

Both teams used standard and keypad digits in local rooms with either no added delay or 160 ms of scheduled inbound delay. Blur tests used the same timing pairs. Wheel and keyboard browsing tests used local delivery. The wheel debounce check dispatched its second event in the first event handler. Composition checks used synthetic key events. These checks do not measure external internet latency.

## Combat and release coverage

- [Desktop](arsenal/summary.json) and [touch](equipment.json) agreed on names, slots, loaded rounds and shot progression for 17 firearms and four knives per team. The 42 desktop images show the canvas before firing. The round counts alongside them are the server results after firing. Each firearm fired once on each team. The desktop test checked selection only for knives.
- [Moving switches](filament_input/summary.json) covered six taps and six holds. [Touch switching](sable_switch/summary.json) retained the movement pad and crouch through changes of weapon. [Sprint release](picker-end/summary.json) left the focused menu open until a choice was made.
- [Two-player reloads](ready/summary.json) recorded 34 blocked early taps and 88 accepted shots. Knife cancellation and return passed 34 times with [normal delivery](immediate/summary.json) and 34 times with [delayed delivery](lag/summary.json). The [delayed socket check](delayed/summary.json) covered 17 rooms. [Synthetic replay](launch/summary.json) checked 544 cases and 5,576 frames for duplicate shot origins.
- [Before](baseline/worlds.json) and [after](worlds.json) agreed on gameplay across 24 maps, both teams, 22 cover checks and 2,211,840 visibility samples. The 2,368 fixed bot visits had no wall contacts. The same six pursuit contacts remain across 384 chases. Walking, sprinting, crouching and knife sprinting measured 5.4, 7.224, 2.85 and 8.52432 game units per second.
- [Both ZIP rebuilds](reproduced.json), [three isolated recoveries](recovery.json) with ten Ranked profiles, local [HTTPS](https.json), [WSS](wss.json), [68 seat returns](handoff.json) and all five modes passed. Ambient audio and footsteps remain off by default. Hosting, external clients, production email and rights clearance remain outstanding. Nothing was deployed publicly.

From the repository root run `python -I -B game/qa/relaykeys_check.py`. Add `--port 5081` to compare the running package with the stored evidence. For setup on another machine see [START-HERE](../../../../context/START-HERE.md).

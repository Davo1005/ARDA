# ARDA compact controls and weapon selection

[Open the gallery locally](index.html) · [Compare rotations](after/comparison.webp) · [Player receipt](player.json) · [Internal server receipt](internal-server.json)

The tested game revision is `eef320bff482b0d9a44955dfa6b36cf011a81148`. Only `client.js` and `yard.css` changed in the game since [Steadydraw](../steadydraw/README.md). Compact screens now keep score, objective, clock and weapon controls apart. Layout follows the screen orientation during play. The 21 weapon models, 210 finishes, audio choices, maps and server rules stayed the same.

## Chrome touch checks

| Exercise | Previous build | This build |
| --- | --- | --- |
| [84 layouts](before/modes.json) across Casual, Zone Control, Relay Run and Gun Game | 40 panel overlaps and six racks too short for a 36 px tile. All 36 racks missed the target size. | [Zero failed layouts](after/modes.json). All 756 options scrolled fully into view and passed center hit tests. |
| [12 Ranked layouts](before/ranked.json) in round one at 1–0 | Six series overlaps and one aiming conflict | [No overlaps](after/ranked.json). All 126 options at least 40 px on each side. AK and M4 taps registered at six sizes. |
| [24 live rotations](before/rotate.json) during shots, reloads and open weapon selection | 20 clipped samples out of 48, four racks without a complete option | [Zero clipped samples](after/rotate.json). All eight shots, eight reloads and eight selections registered with the same seat, match and round. |

The four unranked modes ran on both teams at 320×568, 360×780 and 390×844 in both orientations. Gun Game assigns weapons automatically. Ranked used two Chrome tabs and eight authenticated socket clients. These are local tests with emulated touch. Physical phones and public internet play still need verification.

[42 weapon selections](equipment.json) cover both teams, one in each orientation. All 34 firearm taps consumed one round each. The eight knife taps were out of range and correctly did no damage. This exercise does not test close hits. One early attempt lost the open rack after a shot. The completed run allowed 200 ms after weapon readiness and 110 ms after opening. Repeat the rapid sequence under load. The [portrait AWP view](equipment/amber-27.jpg) also shows a mouse hint covering part of the player tag. Check touch scope access and fix the hint next.

## Regression coverage

Both teams ran on all 24 maps. The checks covered 384 starts, 3,072 races, 30 bot rooms, 384 pursuits, 2,211,840 moving visibility samples and 364 cover frames. No exposed starts appeared. The six previously recorded pursuit contacts were unchanged. Multiplayer checks included 128 browser returns during 480 shots, 16 interrupted reloads during 1,168 shots and 256 loopback upgrades. Both renderers retained normal and reduced motion at 3× zoom. The guest rejoin test now selects the team size before entering the room code because resolving the host hides guest settings.

Both local ports served all 1,253 matching player assets. The running instance retained its profile and binary built from unchanged server source. Both archives were checked separately. The internal server exposes 1,248 assets. Public release remains pending hosting, address, access, mail and media clearance.

## Reproduce

Run from the repo root with assertions enabled. The first command also works offline by omitting the port. Use fresh output paths, isolated data and extracted player packages with their matching receipts. Follow [Steadydraw](../steadydraw/README.md) for prerequisites and regression commands using the new paths.

```powershell
$rev='eef320bff482b0d9a44955dfa6b36cf011a81148'
python -I -B game/qa/deckview_check.py --port 5081
python -I -B game/qa/verify_web_package.py --commit $rev --checkpoint deckview
python -B game/qa/dispatch_stage.py --commit $rev --checkpoint deckview --out .local-check/deckview-rebuild
$old='.local-check/steadydraw/player'
$game='.local-check/deckview/player'
$proof='game/verification/arda-worlds/deckview'
$prior='game/verification/arda-worlds/steadydraw'
python -B game/qa/deckview_modes.py $old .local-check/modes-old --receipt "$prior/player.json" --reference
python -B game/qa/deckview_modes.py $game .local-check/modes-new --receipt "$proof/player.json"
python -B game/qa/deckview_ranked.py $old .local-check/ranked-old --receipt "$prior/player.json" --reference
python -B game/qa/deckview_ranked.py $game .local-check/ranked-new --receipt "$proof/player.json"
python -B game/qa/deckview_rotate.py $old .local-check/rotate-old --receipt "$prior/player.json"
python -B game/qa/deckview_rotate.py $game .local-check/rotate-new --receipt "$proof/player.json" --before .local-check/rotate-old --fit
python -B game/qa/deckview_slots.py $game .local-check/slots-new --receipt "$proof/player.json"
```

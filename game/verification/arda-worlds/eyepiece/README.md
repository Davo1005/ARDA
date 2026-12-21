# ARDA · AWP optics and rapid weapon changes

[Open the gallery locally](index.html) · [Both teams](after/scope.webp) · [Original rifle](before/27.webp) · [New rifle](after/27.webp)

Game revision `349c090e930c190c775b8ee3a4553929a71559b4` updates the olive finish, faceted adjustment cap and reflections on the AWP. The new glass has a shaded edge, double rim and graduated crosshair. The 3× projection, aim center, damage, movement speeds and server rules are unchanged. Use the right mouse button or tap **3×** and drag across the canvas. A second tap exits. Switching, losing focus or leaving also closes the scope.

## Observations

* [Before](before/touch.json) the AWP mouse hint covered the player tag by 31.44 and 42.44 px. [After](after/touch.json) both overlaps measured zero. Both two-player rooms replicated 12 swipes with less than 0.0001 rad error. The same swipe turns one third as far under magnification. Orientation changes, firing and reloading retained zoom. Both players saw ammo go from 5+10 to 4+10 to 5+9.
* Recoil continued after the gun was ready. Its displacement closed the rack as if the player had walked. [20 of 24 rapid selections failed](before/rapid.json) on the previous package under 4× Chrome CPU throttling. [All 24 passed](after/rapid.json) after excluding the push through its final frame. Both teams confirmed one shot and one equip each time, without duplicates.
* Both teams passed all 24 maps with 384 starts, 3,072 races, 30 bot rooms, 384 pursuits, 364 cover views and 2,211,840 moving visibility samples. Six previously recorded pursuit contacts remained. Five modes passed 96 layouts and 24 rotations. [Private WSS](wss.json) covered full 5v5 and 8v8 rooms, 128 browser returns during 496 shots and 16 interrupted reloads during 1,120 shots.
* One [concurrent test](timing.json) delivered a deliberately delayed response after 425 ms, short of the test's 500 ms minimum. No invalid draw occurred. The [separate eight-case run](rejoin.json) met the timing requirement. All 210 finishes passed, with artwork differences confined to the AWP. Steps and ambience remain off by default.

At 568×320 the score panel covers the top edge of the lens. The crosshair and loadout controls stay clear. These checks used Chrome touch emulation. Physical phones and external players remain untested. The [player](player.json) and [internal server](internal-server.json) archives stay local. Hosting, mail, access and distribution clearance remain pending.

## Reproduce from the repository root

Follow [Deckview](../deckview/README.md) for prerequisites, isolated profiles and other regression runs. Use matching extracted player packages and fresh output paths. Omit the port for offline verification.

```powershell
$rev='349c090e930c190c775b8ee3a4553929a71559b4'
python -I -B game/qa/eyepiece_check.py --port 5081
node game/qa/firearm_portraits.mjs
python -I -B game/qa/verify_web_package.py --commit $rev --checkpoint eyepiece
python -B game/qa/dispatch_stage.py --commit $rev --checkpoint eyepiece --out .local-check/eyepiece-rebuild
$old='.local-check/deckview/player'
$game='.local-check/eyepiece/player'
$proof='game/verification/arda-worlds'
python -B game/qa/eyepiece_touch.py $old .local-check/lens-old --receipt "$proof/deckview/player.json" --reference
python -B game/qa/eyepiece_touch.py $game .local-check/lens-new --receipt "$proof/eyepiece/player.json" --before .local-check/lens-old
python -B game/qa/eyepiece_rapid.py $old .local-check/rapid-old.json --receipt "$proof/deckview/player.json" --reference
python -B game/qa/eyepiece_rapid.py $game .local-check/rapid-new.json --receipt "$proof/eyepiece/player.json"
```

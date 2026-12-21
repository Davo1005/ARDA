# Rosevault · Two starts behind the departure board

Aiming at Amber 7 from Cyan 1 or 5 used to hit Amber 3 before movement. The departure board already had a narrow binding. Widening that solid further would block the protected connection from the station to the house. [Moving only Amber 3](../../raincurl/openings/README.md#testing-an-eastward-move) exposed other angles. The two starting points now share the existing board's cover. The armour, aiming, player cylinders, friendly-fire rules and movement code are unchanged.

| Starting seat | Earlier X | Current X | Z | First entry on either deck mark |
| --- | ---: | ---: | ---: | ---: |
| Amber 3 | −1.500 | −1.464 | 12 | 409 → 411 ticks |
| Amber 7 | −1.500 | −1.462 | 16 | 428 → 431 ticks |

## Damage at rest

The [room log](room.json.gz) pairs 32,976 shots on each build. For each heading the checker observes the actual player who lost armour or health. The [verifier](../../../../qa/amberfold_starts.py) compares complete sets of pose, angle index and victim. The original result has 1,176 hits. The new one has 468. Every remaining sample had the same recipient before the change.

* 32,256 shots cover both teams, three character models, four stance pairs and 21 offsets. The 24 exact-centre hits disappeared.
* 720 additional shots vary shooter, intended target and bystander models. All 432 standing and crouched interceptions disappeared. Omission and movement controls still miss.
* A separate [dense sweep](../checks/README.md) used 167,424 starting shots per version. The equal 40 mm trial had cleared the smaller test while transferring hits on the finer grid. The selected 36 and 38 mm pair clears both.
* **Once people move**, the result depends on their actual position. In the separate 303,456-sample local test, 60 shots reached the intended player instead of a bystander. Twelve became misses. A stationary comparison cannot guarantee safety during an advance. See the [moving camera study](../opening/README.md).

## The first steps

The [128 races](races.json) repeat each numbered pairing with reversed team and deck assignments. At 60 Hz, 106 initial contact times matched, 22 came later and none came earlier. The standing C1 and C5 pairs with A7 first see each other at tick four, previously tick one. This test uses an unobstructed aimed pulse between two runners. Other people can still intercept a pulse sooner in a populated room.

Median first contact went from 1.992 to 2.025 seconds. Median first deck entry remained 5.783 seconds with 64 first entries per side. An individual A3 arrival took 33 ms longer and A7 took 50 ms longer. Both kept the same endpoints. First entry measures arrival only. Contested control and human play remain unmeasured.

Open the [album](../index.html) and expand the last section to compare any two seats. Run `python -I -B game/qa/amberfold_starts.py` offline. To regenerate the native reports, use the checker builds from the [paired suite](../checks/README.md). Store the new reports in scratch.

```powershell
$old = ".local-check/raincurl-live"
$new = ".local-check/amberfold-live"
$q = ".local-check/amberfold-checks"
dotnet "$q/before-bot/BotNavigationChecks.dll" --openings $old "$q/initial.json"
dotnet "$q/after-bot/BotNavigationChecks.dll" --openings "$q/initial.json" "$q/races.json" $new
dotnet "$q/after-bot/BotNavigationChecks.dll" --rosevault-room-damage $old $new "$q/room.json"
```

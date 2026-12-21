# Trigger combat checks

Two runs against the same release produced identical [results](combat.json). The checker verifies the loaded server DLL against the publication and records its SHA-256 in `assembly`.

| Case | Observed |
| --- | --- |
| Inventory | 17 distinct profiles, 10 automatic and 7 single. Four knife slots have no magazine and retain the 1.18 movement multiplier. |
| Switching | All 441 ordered slot pairs rejected a second use 1 ms early, then accepted it at the first item's deadline. The matrix includes repeated use of the same item. |
| Ammunition | 666 accepted misses consumed the initial magazines and two reserve loads per profile. Each run included an interrupted reload, partial top-up, automatic reload, final short transfer and respawn. |
| Aim | All 85 profile and stance combinations matched their snapshots. At 100 world units steady and braced openers hit the centre. Moving, sprinting and airborne openers missed along the reported ray. A rejected input left the burst unchanged. |
| Damage | Each `damage` array records armour plus health lost at 1, 1.5, 2 and 2.5 times full range. All 68 distances matched rounded falloff and its floor. Cover stopped all 17 profiles and all four knives. |
| Bots | All 17 console bots emptied a magazine, reloaded and resumed. At 20 world units all stationary openers hit. With 50 ms of movement 16 hit and slot 21 missed as predicted by spread and the 0.45 target radius. |

A completely exhausted slot consumes its own cooldown on an empty click to prevent repeated feedback. Switching items preserves that delay. An empty slot with reserve starts a reload. The suite also rejects a waiting-room shot, a client damage claim, a repeated command sequence and manual progression in Gun Game.

## Repeat

Use the .NET 10 SDK from the repository root. Point `$pub` at a complete server publication. The project uses the server's existing friend assembly name for internal access.

```powershell
$pub = (Resolve-Path .local-check/trigger-r1).Path
$out = '.local-check/trigger-native'
dotnet build game/qa/TriggerChecks -c Release --artifacts-path "$out/art" -o "$out/bin" "-p:GameDir=$pub"
dotnet "$out/bin/BotNavigationChecks.dll" $pub "$out/combat.json"
```

Tests run the actual room command handlers and bot ticks in synthetic lanes. The fixture controls the room stopwatch and freezes movement between samples except for explicit travel steps. Bot equipment is assigned before its first decision. The suite checks server state and shot results. Browser input repetition, network latency, presentation and full-map balance need separate coverage.

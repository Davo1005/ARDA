# Cerulean Lift first sight and deck arrivals

From the ARDA root, run with Python 3.10 or later and .NET 10. The fixture builds against each publication’s server DLL and loads its map assets.

```sh
python game/qa/CeruleanArrivals/run.py before .local-check/goldleaf-player .local-check/handline-native Goldleaf
python game/qa/CeruleanArrivals/run.py after .local-check/handline-player .local-check/handline-native Handline
```

Outputs are under `sealed/`. Append `--return-control <receipt.json>` to compare a separate recording of the physical return circuit. `--seal-existing` repeats the assertions on a completed capture.

- `*-cerulean-tracks.json.gz` records all 32 standing walks. `*-cerulean-openings.json` records all 128 races and both directions’ sight windows through deck access. The fixture checks the race results against the Signal archive distributed with Goldleaf.
- `*-cerulean-contact.json` follows C8/A3 and C8/A6 for 61 ticks on both mark assignments. Each tick includes actual shots in both directions from a duel, a full room and fourteen separate bystander omissions. Three margins describe the east wall edge and the west and east sides of the lamp post. The fixture compares these edges with the game’s torso and pulse contacts. Two controls hold either racer at spawn.
- `*-cerulean-interception.json` traces C8’s direct aim at parked A3 separately from the A6-aimed pulse. A3 intercepts the latter on tick 28 and ticks 36–38. At tick 39 both bodies remain reachable, and A6 passes A3 in projected distance along the ray. In the reverse direction the shot starts inside teammate A3’s horizontal hit area on ticks 36–39 and reaches C8 on each tick.
- `*-cerulean-returns.json` checks 50 directed routes and seven rooms per team/stance circuit, all 12 doors in both directions, the clinic and brake visits, and both 13-leg patrols against Hoist.
- `*-cerulean.json` summarizes each edition. `comparison.json` verifies that positions, movement inputs, contact windows, recipients, static A3 controls, signed visits and patrols match between publications. The separate C8/A8 race records sight on tick 29, followed by a second window from tick 37.

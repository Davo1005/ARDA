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

## Wickglass guide and lamp

With Node 22 or later available, the following command runs both native suites, four bot rooms per edition, the stationary damage comparison, moving sight and the guide.

```sh
python -B -X utf8 game/qa/CeruleanArrivals/wickglass.py .local-check/gullwing .local-check/wickglass-final .local-check/wick-nav
```

Use `--summarize` to check existing captures and regenerate `sealed/wickglass-navigation.json`. Run from the checkout root and use two complete publications. The script loads the final story from the second and walks the same stops on both. It visits the five camera positions in story order, including repeated states, using all 16 starts and both stances.

The lamp test uses the original shaft and the marker's static scene geometry. It casts finite torso segments from spawn until both racers reach the deck, including the faster player's movement after entry. It checks every clear opening against those two meshes. Box crossings count all segments that touch the lamp's footprint and height, including segments that also hit another obstacle. The base marks the collision boundary. The upper shaft remains narrower. The direct line to stationary A3 is separate from the A6 shot intercepted by A3. The script simulates both success and failure of the bank image decoder and checks that the lamp meshes and instances survive both paths. The tour's animated overlays, real image decoding and device pixel coverage are outside this geometry test.

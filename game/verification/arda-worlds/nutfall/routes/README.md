# Nutfall · Rosevault routes and Coil Market cover

## Rosevault

Shutterfin and Nutfall produced identical movement, bot timings and cover results at both clockmaker entrances, both pottery gates and the platform cabinet. All counts below are per publication. The checks measure passage and server sight. The changing walnut paint and actor outlines require the separate image tests.

| Test | Result |
| --- | --- |
| Station, clockmaker and pottery loop | Both teams, standing and crouched in both directions. 28,995 player steps and 6,900 Explore steps. All 21 viewpoints reached four times. |
| South and west shop doors | 48 passes and 32 deliberate stops with clean releases. Player centre widths remained 1.60 m and 0.84 m respectively. The original 58 bot goals and 171 bird animation samples matched. |
| Gates and plinths | 41,760 positions at 1 mm intervals and 92 approaches, including 44 deliberate stops. 56 clear and 56 blocked sight lines. |
| Assigned bot travel | All 16 seats reached 800 goals in 67,701 ticks. Each leg took one plan without wall contact. |
| Clockwork bird | Chrome completed six journeys and 192 visits with WebGL, Canvas, motion and reduced motion. Six exported cards retained the correct framing. |
| Unguided platform bend | Desktop keyboard and emulated portrait touch cleared both ways in both stances. All four returns came within 4 mm. Native movement added 2,524 player steps and 128 bot legs without contact. |

The [comparison](comparison.json) contains the two sets of publication hashes. The offline check restores those stamps on the shared [Pinion](../../pinion/routes/README.md) and [Claywing](../../claywing/routes/README.md) data and validates each digest. The two new browser recordings are `bird.json.gz` and `manual.json.gz`.

## Coil Market · separate cover experiment

**Keep the current layout for this release.** The only tested change that preserved every bot travel time left all ten opening directions vulnerable at some headings. The wider plates blocked every sampled shot but shifted 29 of 32 deck entry times. The largest delay was 97 ticks, about 1.62 seconds at 60 Hz, for A2 toward B.

The test rebuilt four copies of the arena in memory, using each published server. Only `base` is the live layout. No spawn, damage or cooldown rule changed. The [earlier witnesses](../../shutterfin/routes/README.md) provide the ten directions, 109 historical headings and four immediate second shooters.

| Layout | Static hits / 13,080 | Original first hits / 10 | Hits after return / 4 | Both forward / 120 | Changed goal times / 48 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Base | 2,157 | 10 | 4 | 100 | 0 |
| Raise 112 and 113 to 1.55 m | 2,109 | 7 | 4 | 97 | 0 |
| Pocket at 105 and 111 | 1,505 | 5 | 0 | 54 | 13 |
| Six short plates | 0 | 0 | 0 | 23 | 30 |
| Six plates with wider ends | 0 | 0 | 0 | 0 | 44 |

The static count uses three models, four stance combinations and a fresh damage state at every angle. For the ordinary first hits, the ten centre lines all meet cover. The successful headings pass to one side, intersect the 450 mm target radius and meet the first solid farther away. For A1 toward C8, cover 111 stops centre aim at 40.175 m. The recorded heading passes 348 mm off centre, enters the target at 42.713 m and meets block 54 at 44.911 m. The pocket plate stops the same heading at 40.176 m.

A classic room ignores a pulse with the last seat unfilled. At 16 seats the archived heading strips 50 armour at time zero on the live layout. Pulses at 299 and 599 ms fail. At 300 ms the target drops to 50 HP. At 600 ms it returns with full armour, which a different shooter can immediately remove. A1 and A8 alternate against C7 and C8. Where cover prevented that defeat, the harness explicitly respawned the target at 600 ms for the second shooter. These direct controls are flagged in `insertedRespawn` and counted in `forcedReturns`. They account for two of the four height trials and all four in each plate layout.

Each movement trial starts a fresh full room. Both players hold forward. Every 50 ms through 600 ms the harness tests the historical headings and integer mouse shifts from −180 to +180 at the exact feet, then sends one normal pulse with a viable heading if available. C8 reaches the south face of 111 at z −22.275 after 400 ms in every layout. With the six short plates, A8 toward C7 and C7 toward A2 first hit at 200 ms, A1 toward C7 at 400 ms. The wider trial grows the west end of 105 from 360 to 760 mm and the east end of 108 from 260 to 600 mm. Every assigned bot still reached both deck goals and the kitchen counter with one plan and no contacts. The changed times make this a balance decision.

`coil.json.gz` records the plates in `variants.*.add`, first solids and entry points in `rows`, damage in `sequence` and `sweep`, and 60 Hz travel hashes in `paths`. The tests sample controlled inputs. Other paths, human response, rendering and network delay remain outside the experiment.

## Repeat

From the repository root use Python with Playwright and Chrome, Node and .NET 10. Serve the two publications on separate ports. The last command checks the saved data offline.

```sh
python -B game/qa/nutfall_routes.py before .local-check/shutterfin-release http://127.0.0.1:7101
python -B game/qa/nutfall_routes.py after .local-check/nutfall-live http://127.0.0.1:7173
python -B game/qa/nutfall_routes.py seal .local-check/nutfall-nav/proof
python -B game/qa/nutfall_routes.py verify game/verification/arda-worlds/nutfall/routes
```

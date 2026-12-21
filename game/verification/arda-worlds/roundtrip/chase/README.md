# Roundtrip pursuit contacts

Trigger and Roundtrip produced [identical pursuit and room measurements](chase.json). All 384 pursuit pairs reached their destinations with 8,296 valid plans. Their complete route digest matches [Stride](../../stride/movement/movement.json). **Keep the routes and collision bounds intact.** Every contact cleared, and the room simulations never reproduced a contact on any of the six affected approaches.

## The six contacts at 60 Hz

[Rimshift](../../../../qa/rimshift_checks.cs) sends one runner to the crossing and steers the opposite seat toward its changing position. These actors share no team reservations and make no combat decisions. The table uses one-based seats and zero-based ticks. The block numbers give the index in `WorldDefinition.Blocks` and then in the sector’s `assets/frontlines.json` cover list.

| Sector and seat | Block / cover | Tick | Position X, Z | Slow steps | Steps to move 0.10 m |
| --- | ---: | ---: | ---: | ---: | ---: |
| Opal Viaduct C8 | 30 / 7 | 471 | 1.599983, −6.85 | 9 | 13 |
| Opal Viaduct A2 | 30 / 7 | 627 | 1.599932, −5.15 | 0 | 5 |
| Rosevault A5 | 90 / 6 | 348 | −2.025, 4.747089 | 2 | 7 |
| Rosevault A8 | 87 / 3 | 320 | 3.2, 10.266729 | 0 | 3 |
| Resonance A5 | 87 / 6 | 138 | 2, 21.066453 | 0 | 3 |
| Dyer’s Cut C5 | 53 / 2 | 133 | 5.2, −19.286664 | 0 | 2 |

A slow step means consecutive travel below 0.25 m/s immediately following contact. A bot can stay tangent to a block while advancing. At Opal the grid path at X = 1.6 runs exactly along the post clearance. Residual lateral movement put the chasers less than 0.07 mm inside that line on approach. C8 slowed for 150 ms and cleared the post on the next plan at tick 480. A2 replanned one tick after contact. Rosevault A5 crossed the corner about 3 mm short of clearance. The final three slid along the edge. At the server's usual 20 Hz these six pursuits produced three contacts and zero immediate slow steps.

## Full rooms

Each release ran 30 rounds with one stationary host and 15 active bots. Classic ran on all 24 sectors at 20 Hz. The four sectors above also ran at 60 Hz, with Opal Relay Run at both frequencies. The real room controller makes its own patrol, ally, cover, target and firing decisions. The 12,865 room ticks included 934 bot pulses and four separate contacts.

Parallax A3 and Frostwheel A1 slid along walls, with two contacts for A1. Rime Ferry C2 caught the east ferry porch post at tick 125, fired once while recovering, cleared it eight steps later and moved 0.10 m within 450 ms. Each bot recovered in the same life. The half-second progress check is a regression bound for these schedules. These controlled server clocks omit network traffic, human input and irregular update intervals.

## Repeat

From the repository root with Python 3 and .NET 10, supply both server publications and a scratch directory. The [runner](../../../../qa/roundtrip_chase.py) compares the original pursuit traces and rejects any difference between the two sets of diagnostics.

```powershell
python -B game/qa/roundtrip_chase.py .local-check/trigger-r1 .local-check/roundtrip-r1 .local-check/roundtrip-chase-repeat
```

# Larkstamp · corner and route checks

## Rosevault

The north gate and the shelf use different edges. [Native tests](comparison.json) keep the 450 mm target and all physical boundaries. Each marked step starts at rest in a 16-seat room. A1 faces C1 at the north gate. C1 faces A1 at the shelf. Step −5 and −1 move left. Steps 0–12 move right at 60 Hz. The number gives the count of held inputs. Both shooters and targets take both stances.

| Corner | Blocking edge X, Z | First hit at centre, standing / crouched shooter | First offset hit |
| --- | --- | --- | --- |
| North, block 72 | −35.50, 60.225 | 7 / 7 | 0 |
| Shelf, block 70 | −39.44, 54.65 | 10 / 11 | −1 |

At the gate, aiming 440 mm off centre clears the corner by 2.69 mm at rest. One left step blocks it by 0.37 mm. The shelf's 400 mm offset clears by 20.34 mm at rest. Those distances are perpendicular to the aim, separate from player clearance. The 120 poses produce 108 offset hits and 34 centre hits. In 74 poses only the offset shot hits. This is intercepted damage evidence. It says nothing about recognisable body pixels.

[Native evidence](rose.json.gz) retains each first solid, signed corner margin, target entry and recipient. The original two shots per pose were replayed alongside two additional forward probes and two reverse probes. The reverse offset also adds a positive angle to its own centre bearing and therefore samples the opposite edge of the lane. Its only two hits are north step 12 with the stepping player standing. Reverse centre lines agree throughout.

The original station route covers 114.62 m one way, including the 30.9 m jar loop. It retained 6,900 Explore steps and 28,995 server player updates. Both teams traversed both ways on foot and crouched. The extra loop walks each shooting and receiving position from the gate and shelf, along with the reciprocal route. Its 8,746 player updates clear the nearest wall by at least 573.97 mm. All 16 bot seats completed 800 station orders and 288 extra orders using one plan each without a wall contact. The 112 cover rays, 41,760 millimetre passage tests, 92 bump and release trials and 48 platform offsets retain the legacy outcomes.

Every build replayed the original Gatefoil room driver. The Threadwell run also matched the original room file byte for byte. The verifier pins its 120 rows separately from the build hash, so a different DLL stamp can be evaluated. Common route evidence stores per-leg frame hashes and both publication signatures in place of duplicate trajectory archives.

## Salt Archive · hold the steering change

**The Threadwell trial still fails when an order changes twice.** Its earlier [settled experiment](../../threadwell/routes/README.md) preserved the two patrols, all 256 shelf orders and the global control results. Those records were verified again here. The new test runs the same correction in an isolated copy of the server sources. Larkstamp uses the released steering controller.

Each of the 16 seats runs nine orders at 20 and 60 Hz. All 288 paired cases reach the target in both conditions. Ten A1 traces change. With a fixed goal A1 saves 30 ticks at 20 Hz and 96 ticks at 60 Hz. All 64 busy and 64 avoided cases preserve the original traces. The planner uses softer penalties for a teammate's reservation. It keeps that cell in four first plans. No first plan uses the avoided cell.

The counterexample starts at A1 facing east, heading for the north side of the shelf. Request the spawn point again at 400 ms and the original target at 800 ms. Earlier changes to velocity survive the new order. A1 touches shelf 19 and needs a fourth plan at 2.8 s. The original controller reaches the same destination with three plans and no contact.

| Simulation | First adjusted steps | Contact step | Short of clearance | Arrival before → trial |
| --- | --- | ---: | ---: | --- |
| 20 Hz | 6–7 | 28 | 1.2084 mm | 130 → 198 |
| 60 Hz | 17–20 | 93 | 0.0752 mm | 425 → 654 |

Sixteen follow-up runs held those orders fixed and changed the gaze. A1 looked east, west, northeast or along its actual direction of travel. All four choices gave the same contact history, plan times and arrival tick at each rate for each policy. Removing the fixed heading did not remove the delay.

[Results](retarget.json) and [step records](pilot.json.gz) include the changed trajectories, full seat outcomes, and 16-player simulations with one host and 15 bots. These simulations use a fixed clock in the game’s advance loop. The ping stressor writes alternating goal positions for each team every 600 ms. It bypasses the network and ping UI. The unprompted rooms match. With alternating orders at 20 Hz the result changes from Cyan winning 3–2 to Amber winning 3–2. At 60 Hz Cyan wins both, and the trial takes 21 more updates. This is a reason to reject the controller. These deterministic runs cannot estimate match win rates.

For timing, discard four warmups per condition and run six ABBA blocks, with A denoting the original controller and B the trial. Each sample advances exactly five simulated seconds, excluding room setup and networking. The table gives median elapsed milliseconds per sample and total process CPU milliseconds over twelve samples per controller. The process clock has coarse increments and includes runtime worker activity. The two conditions can also diverge during combat. Treat these figures as workload measurements. They cannot isolate the cost of a single sweep.

| Hz | Orders | Extra sweeps | Median elapsed A → B | Process CPU A → B |
| ---: | --- | ---: | --- | --- |
| 20 | Ordinary | 122 | 28.77 → 29.81 | 609 → 672 |
| 20 | Alternating | 94 | 32.38 → 36.14 | 781 → 750 |
| 60 | Ordinary | 249 | 10.27 → 11.36 | 391 → 500 |
| 60 | Alternating | 102 | 13.24 → 15.85 | 313 → 297 |

A future experiment should test corrections only after a failed advance and only if the intended destination is still current. Recheck both reversals, the full room controls and the original global suite before adoption.

## Repeat

Use Python 3.10+, Node and .NET 10 at repository root with the two published builds. The optional final argument to `before` is the original Threadwell `rosevault/room.json` for a byte comparison. Run the benchmark on an otherwise idle machine.

```sh
python -B -X utf8 game/qa/larkstamp_routes.py before .local-check/threadwell-live
python -B -X utf8 game/qa/larkstamp_routes.py after .local-check/larkstamp-live
python -B -X utf8 game/qa/larkstamp_routes.py pilot .local-check/threadwell-live
python -B -X utf8 game/qa/larkstamp_routes.py bench .local-check/threadwell-live
python -B -X utf8 game/qa/larkstamp_routes.py counter .local-check/threadwell-live
python -B -X utf8 game/qa/larkstamp_routes.py salt .local-check/larkstamp-nav/proof
python -B -X utf8 game/qa/larkstamp_routes.py seal .local-check/larkstamp-nav/proof
```

Verify the archived results offline with Python.

```sh
python -B -X utf8 game/qa/larkstamp_routes.py verify game/verification/arda-worlds/larkstamp/routes
```

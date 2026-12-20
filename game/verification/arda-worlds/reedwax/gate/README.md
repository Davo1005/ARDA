# Coalclay · Isolating the two signs

[Before](before/report.json) · [After](after/report.json) · [Full scene timings](../timing.json) · [Driver](../../../../qa/reedwax_gate.py)

At normal zoom the yard sign contributes pixels from the deck, corridor and turn. Only the ramp sign shows on the return turn. This is true for both versions. Each plate has 91 triangles today, up from 57. The two together account for 182 of 71,518 static triangles.

Each of four fixed cameras compares five draws of the 800 × 450 game scene. The first uses the loaded scene. The second rebuilds without edits. The other three omit the yard plate, ramp plate or both. The original sunlight and shadow texture remain bound. Each case occupies every order position twice per run. Repeat in a new browser with the load order reversed. Check hashes after warmup and timing. The unedited rebuild must reproduce the loaded image in both runs.

| Camera at 1× | Rebuild control | Yard only omitted | Ramp only omitted | Both omitted |
|---|---:|---:|---:|---:|
| Turn | −0.025 | −0.100 | +0.100 | +0.025 |
| Return | +0.025 | 0.000 | +0.025 | +0.075 |
| Corridor | −0.075 | −0.100 | −0.075 | −0.050 |
| Deck | −0.050 | +0.075 | −0.100 | −0.275 |

Values are the signed median paired differences in milliseconds, loaded minus variant, for Reedwax. Each cell uses 20 blocks of six complete frames. The [earlier blocks](before/blocks.json.gz) and [current blocks](after/blocks.json.gz) each contain 2,400 measured frames. The return-side difference is +0.025 ms, the same as the unchanged rebuild. At the deck the two orders disagree about the yard sign. Omitting the invisible ramp sign at the turn also moves the timing. These measurements cannot establish a reliable saving for removing either sign.

Use the separate [three-way test](../../../../qa/reedwax_cost.py) to compare full publications. It rotates the old version, its duplicate and the new version through six orders. Both zooms and both detail settings are tested from the turn, the return and the deck. Its [raw samples](../timing.json.gz) include 864 frames per version and rendering mode. All measurements are from desktop Chrome.

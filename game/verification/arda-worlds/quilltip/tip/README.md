# Coil Market · Slight turns near the gate

[Counts and missed angles](comparison.json) · [Captured pixels](offsets.json.gz) · [Replay](../../../../qa/quilltip_tip.py)

Begin at each of the first three [outbound positions](../cut/README.md). Turn the standing camera in sixteenths of a pixel at the centre of the 360 × 204 frame. The 17 samples span half a pixel either side of the original view. Zero repeats the recorded angle, so this test overlaps the walking test.

| Step | Smoothing | Sealcut | Quilltip | Offsets with a flat point in Quilltip |
|---|---|---:|---:|---|
| 474 | Off | 14 | 15 | −7, +4 |
| 474 | On | 10 | 10 | −8, −7, −6, +1, +4, +7, +8 |
| 475 | Off | 14 | 16 | +2 |
| 475 | On | 10 | 13 | −6, +1, +5, +7 |
| 476 | Off | 15 | 17 | None |
| 476 | On | 16 | 17 | None |

Both arms remain distinct in all 102 views. The point passes in 88, up from 79. At 474 with smoothing the same seven offsets still fail. At 474 without smoothing +4 is a new miss. The original camera at 475 now passes in both settings.

Start the next comparison at 474, checking +4 with and without smoothing. Preserve all 214 route and gate results, both arms, the gold border and the folded paper. Inspect the unchanged 2× standing crop separately.

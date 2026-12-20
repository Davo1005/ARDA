# Coil Market · fish gate return

[Measurements](timing.json) · [Samples](samples.json.gz) · [Repeat and verify](../../../../qa/twinfoil_coil.py)

**The 1× return suggests a small cost.** The paired estimate was +0.100 ms with either load order. Five of six launches gave a positive value. The second estimate was +0.075 ms and the empty control centred on 0.000 ms. Individual 1× control estimates ranged from −0.150 to +0.450 ms, so a tenth of a millisecond is too small here to justify removing the print.

At 2× the estimate was −0.100 ms and the second estimate was 0.000 ms. Across both zooms median completion was 6.6 ms with and without the print. The order dependence in the [earlier comparison](../../gillmark/timing.json) persists at a smaller scale in this pooled sample.

| Which tab loaded earlier | Blocks | Print, ms | Empty control, ms | Second print estimate, ms |
|---|---:|---:|---:|---:|
| Omitted print first | 216 | -0.050 | +0.050 | -0.050 |
| Complete first | 216 | +0.050 | -0.075 | +0.050 |
| Combined | 432 | 0.000 | 0.000 | 0.000 |

Each number is the median of paired six-frame differences in synchronous WebGL completion time. A positive print value means drawing the print took longer. The print estimate compares the complete scene against a private copy with only the fish gate print faces omitted. The empty control compares the complete scene against an identical scene filtered for a nonexistent dye. The second print estimate uses the filtered complete copy against the omitted print.

The [original return](../../gillmark/timing.json) used an equipped courier at tick 32. This test reused that exact pose, kit, camera and small yaw sweep at 800 × 450. Six Chrome launches covered all orders of the three tabs. Each launch balanced all six drawing orders at three detail tiers and both zooms. There were 2,592 measured frames per variant. Each tab kept its original light texture, extent and light direction. Timings exclude setup and warmup, and include a one-pixel readback. They describe this Intel UHD 770 and Chrome session.

At 1×, removing the print or courier changed the reference frame. At 2×, removing the print had no effect on the centre frame. The empty control matched the complete image at both zooms.

## Gate checks

The [opening and timber records](../../gillmark/routes/posts.json) matched a fresh run. The south timber still spans x 45.360 to 45.5415 m. The gap measures 2.04 m. At 30 and 60 Hz in both directions, walking, crouching and sprinting passed at offsets through ±570 mm and stopped at ±571 mm. That gives 13,692 successful crossings and 24 blocked attempts.

The umbrella yard and print geometry matched the original hashes. The carp has 108 triangles and the machine eye has 112 per side. All four panels total 440 triangles with eight dyes. All ten [Gillmark photographs](../../gillmark/views/comparison.json) matched byte for byte in a fresh capture of the two standing views, the elevated red and blue close-ups and the low doorway view in WebGL and Canvas.

## Repeat

Use the Twinfoil publication and its matching local URL, Chrome, Node 22+, Python 3.10+, Playwright and Pillow. Run from the repository root.

```powershell
python -B game/qa/twinfoil_coil.py capture http://127.0.0.1:7254 .local-check/twinfoil-live .local-check/coil-repeat
python -B game/qa/twinfoil_coil.py seal .local-check/coil-repeat .local-check/coil-repeat/report
python -B game/qa/twinfoil_coil.py verify game/verification/arda-worlds/twinfoil/coil
```

The last command checks the archived sample digest, geometry, doorway results, order balance and timing summaries offline.

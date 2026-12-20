# Coil Market · The courier’s gold seal

**The oval keeps both arms of the V visible from the gate.** At the exact standing camera it produces seven contrasting pixels across three columns with either smoothing choice. The original seal gives two pixels in one column without smoothing and none above the threshold with smoothing. In the close view all six designs preserve a distinct V.

[Original gate](../../loomshade/wax/gate-0-0-0.png) · [Oval](oval-gate-0-whole.png) · [Smoothed oval](oval-gate-1-whole.png) · [Round at the wall](deep-shelter-0-whole.png) · [Oval at the wall](oval-shelter-0-whole.png)

## How often does the shape survive?

Each count is out of 17 camera angles at 360 × 204, 1×. Pairs give smoothing off / on. Dimensions are fractions of the letter width. Only the tiny gold centre, its bronze rim and dark cut changed in each private browser tab. The two large winged seals stayed untouched.

| Gold centre | Cut | Both arms | Distinct V |
|---|---|---:|---:|
| Original 29.2% | Leather | 1 / 0 | 0 / 0 |
| Round 37.6% | Leather | 10 / 0 | 0 / 0 |
| Round 46% | Leather | 17 / 0 | 5 / 0 |
| Round 46% | Night | 17 / 12 | 5 / 1 |
| Round 51.6% | Night | 17 / 17 | 9 / 5 |
| Oval 61% × 43.8% | Night | 17 / 17 | **12 / 9** |

**Next trial** — keep the oval and its height. Widen the dark cut near its centre and lower the point slightly. Both arms survive all 34 gate samples, yet the tip still flattens into the arms in eight smoothed views. Retest those offsets and preserve the close-up envelope folds before considering a release. The game still uses the original.

## Method

The camera turns by −8 through +8 sixteenths of a projected centre pixel. At each bearing we render the whole V, each arm alone and a blank stamp. We take the largest absolute RGB change at each pixel. A strong pixel changes by at least 32 levels against the blank. Each arm must also have a strong pixel whose change comes from that arm alone. To score a distinct V, a column between arm samples must have both its top and bottom strong pixels lower than those of both outer columns.

This is a pixel test in desktop Chrome. It cannot establish human recognition. The [readings](comparison.json) include a separate one-level diagnostic where faint blended pixels can join neighbouring columns. The archive contains [lossless sample windows](tiles.json.gz) from 864 frames. The unmodified centre frames match [Loomshade](../../loomshade/wax/README.md) pixel for pixel.

Run `python -B game/qa/reedwax_wax.py` with Playwright and Pillow to verify offline. Add `--url http://127.0.0.1:5081` on Reedwax to repeat the [private page overrides](../../../../qa/reedwax_wax.py).

# Resonance · what the gate costs

The [musician](../../fifthnote/views/after/webgl/gate.webp) sits on three overlapping opaque fields. Kilnmark draws the innermost field first, then the brass layer and the backing. This lets a depth test discard covered fragments. Fine details still follow their original paint order.

## Compare the layers

The [first experiment](../gate-profile.json) served one Fifthnote build with four versions of the gate module in separate Chrome pages. It rotated draw order between six-frame blocks. Each alternative uses the same 216 reference frames. These local overrides were only used for measurement.

| Gate at the music stand | Median finish, ms | p95, ms |
|---|---:|---:|
| Original | 5.1 | 10.8 |
| Gate panel omitted | 4.2 | 9.4 |
| All faces ordered by depth | 4.5 | 8.8 |
| Backing cut into narrow rims | 4.5 | 9.3 |

The last two experiments affected a few pixels on oblique views. The release changes only the order of the first three faces. Comparing oriented vertex lists and materials in the original order recovers the same 164 faces.

## Check the release

The [paired replay](../timing/rio-de-janeiro.json) used the two real publications in both loading orders. It alternated which page drew first. Each camera ran 96 matched blocks per edition, six frames each, across three detail settings with standing 1× and crouched 2×. The [gate](../../fifthnote/views/after/webgl/gate-close.webp) median moved from 6.7 to 6.4 ms and p95 from 10.8 to 10.4 ms. The median paired block difference was −0.175 ms in both loading orders. The gain varied with draw order and only 55 of the 96 blocks improved. The [return](../../fifthnote/views/after/webgl/return.webp) median remained 7.3 ms. The combined median stayed at 6.9 ms. This is a small local difference in synchronous draws on one machine.

[Both sets of checksums](comparison.json) point to identical image bytes at all 32 cameras in WebGL and Canvas. The archive reuses the existing [WebGL](../../fifthnote/views/after/webgl) and [Canvas](../../fifthnote/views/after/canvas) files. Running the capture again creates both full sets. All [792 local mask comparisons](../checks/README.md) matched. Previously clipped high details in crouched 2× views remain clipped.

# Cloudbell floor at the west turn

**Keep Wayfern in this release.** The centred inlay is the best candidate for an art review. It preserves the target at (8, 3) and the eastward bearing, and matched all 6,624 archived actor masks. Its eastern branch is shorter, leaving two gaps. Check that both approaches still lead a visitor to the bend before adopting it. Compare the overhead and eye-level views at 360 and 640 pixels, then repeat keyboard steering, gallery captures and performance checks on a published build.

## Where the pixel went

At 640 × 360, on the crouched west-north return at tick 58, the alpha of pixel (310, 290) fell from 64 to 0. The recorded pulse still landed. The mask retained 7,724 of 7,725 pixels. Projecting the four corners onto the tile places the entire pixel between x = −10.733 and −10.696. The nearest inlay starts at x = 2.522. [The geometric trace](triangle.json) puts this pixel strictly **inside** the floor triangle in both versions. Carving the same level tile changed which triangle covered the boot. Keeping the original two triangles restores the pixel with the painted cabinet still in place. The data support a depth interpolation difference. This test does not sample the hardware depth buffer directly.

## Tested alternatives

[The recorded masks](findings.json) repeat the [21 Wayfern changes](../../wayfern/checks/regression.json) under six hall substitutions. All trials retain the Wayfern cabinet and the original step surfaces.

| Hall treatment | Hall faces | Mismatched masks out of 21 |
|---|---:|---:|
| Wayfern, cut tile and shade faces | 1,393 | 21 |
| Original hall | 882 | 0 |
| Retain tile, still cut grout and shadows | 1,319 | 10 |
| Keep all original faces and add the full inlay | 1,161 | 3 |
| Narrow the east sprig and shift it 54 cm north | 1,174 | 0 |
| Keep the sprig centred and shorten it | 1,154 | 0 |

The insert sits at y = −0.020 m, 3 mm above the tile and 3 mm below the lower grout surface. The three remaining full-inlay changes were all at the cabinet. The northward shift left the tested line, so only the centred version received the broader comparison. Its east sprig spans x = 9.363 to 10.434 m. The 2,208 native approach and return samples per setting cover nine sites, both travel directions and all four stance pairs. WebGL alpha matched [Petal's archived walks](../../petal/motion/samples.json.gz) at 640 × 360, 360 × 204 and smoothed 360 × 204. RGB, other movement trajectories and other GPUs remain untested for this variant.

## Repeat from the repository root

Use Python with Playwright, Chrome and Node. Point the URL and publication directory to Wayfern. Only the browser's in-memory hall changes. The last command checks the saved records without opening a browser. To check a fresh run, replace the last path with the scratch directory.

```powershell
python -B game/qa/haulback_edge.py http://127.0.0.1:5081 .local-check/wayfern-release .local-check/haulback-edge/replay
node game/qa/haulback_edge.mjs .local-check/wayfern-release .local-check/haulback-edge/replay
python -B game/qa/haulback_edge.py --verify game/verification/arda-worlds/haulback/edge
```

# Kestrel Cableway · Two adapters and two browsers

The [original experiment](../../bowline/colour/README.md) found that successive reads of the output canvas changed the recorded colours after 101 frames. We repeated the same 32 cameras in Chrome and Edge, once using Intel UHD Graphics 770 and once using NVIDIA GeForce RTX 4070. On the discrete runs the per-process preference was `--force-high-performance-gpu`. WebGL reported the actual renderer on every run.

For each browser and GPU we opened four clean sessions in order. First the usual output canvas, then two with explicit `willReadFrequently: false`, then another usual canvas. A fifth clean session visited lowFront and the seven late poses first. All 20 sessions include 2,176 colour hashes and 3,264 full and visible mask pairs. Each 128-frame series matched its own repeat exactly. Chrome and Edge also matched each other on the same GPU and option. No mask changed when switching that option.

| GPU | Frames that differed between the two settings | Fresh short sequence against explicit |
| --- | --- | --- |
| Intel | 102–128 | All 32 matched |
| NVIDIA | 73 and 102–128 | 31 matched. The empty lowFront frame differed. |

The extra NVIDIA discrepancy is [one channel level at a single pixel](low-front.json), at x 23, y 32 in the unoccupied WebGL view. The [two decoded frames](low-front.rgba.gz) retain all 480 × 270 RGBA bytes, implicit first. Alpha is identical. Repeating the first 19 poses reproduced both hashes in both browsers. All 28 late frames in each fresh short sequence match the explicit long sequence.

The GPU choice matters. Three of 192 visible area counts and three full area counts differed by one pixel across the two adapters. Use a fixed adapter and output context for paired comparisons, keep all masks and original colours, and record the render order. Browser internals remain untraced. No player or shared capture defaults changed.

[Report](report.json) · [Saved observations](runs.json.gz) · [Test](../../../../qa/quillmark_colour.py)

The long series used the first Quillmark build. The short series and 19-pose probes used the release build. Only stylesheet assets and generated metadata differed. Both used the same Kestrel revision and renderer. The capture harness uses its own canvas. Repeat on a host with the two named GPUs, Chrome, Edge and Python Playwright. Use an empty scratch folder. Sealing and probing replace the archive.

```powershell
python -B game/qa/quillmark_colour.py capture --url http://127.0.0.1:5081 --folder .local-check/colour-repeat
python -B game/qa/quillmark_colour.py seal --folder .local-check/colour-repeat
python -B game/qa/quillmark_colour.py probe --url http://127.0.0.1:5081 --folder .local-check/colour-repeat
python -B game/qa/quillmark_colour.py verify
```

# Detent · First use of a character loadout

[Inspect the nine frames offline](index.html) · [Run Salt Archive locally](http://127.0.0.1:5081/?world=salt-archive) · [Repeat the comparison](../../../../context/TECHNICAL.md#detent-checks)

[![First-person view of the storage banks, frame 78](views/after/webgl-78.webp)](index.html)

The three slowest timestamps from the [earlier test](../homewake/timing/README.md) are the only three new character buffers after the first second of this replay. Each new combination of character and equipment used to grow an array of numbers for the whole mesh and copy it to a typed array. The renderer now counts the triangles, allocates the final buffer once and writes each corner directly into it. The cache still prepares a combination on first use.

## Match playback

All values below are milliseconds. Each row compares the same frame across twelve fresh runs of each build. The first and second halves exchange package order. Adjacent 12-frame blocks alternate which package runs first. Times cover the complete render call and the trailing WebGL finish. They exclude the separate profiling passes and photographs.

| Frame | Seconds from start | Pinion | Detent | Earlier live submission |
| ---: | ---: | ---: | ---: | ---: |
| 57 | 5.054 | 1.00 | 0.95 | 1.20 |
| **58** | 5.142 | 6.30 | 5.50 | 1.00 |
| 59 | 5.231 | 1.05 | 1.15 | 0.80 |
| 77 | 6.830 | 1.15 | 1.20 | 1.50 |
| **78** | 6.919 | 5.80 | 2.95 | 1.20 |
| 79 | 7.007 | 1.15 | 1.35 | 1.30 |
| 82 | 7.273 | 1.25 | 1.10 | 1.20 |
| **83** | 7.361 | 8.80 | 3.85 | 1.30 |
| 84 | 7.448 | 1.45 | 1.35 | 1.40 |

At frames 58, 78 and 83, the Pinion medians were 6.30, 5.80, 8.80 ms. Detent took 5.50, 2.95, 3.85 ms. Across all 94 warmed timestamps the median was 1.00 / 1.00 ms and the 95th percentile was 1.83 / 1.90 ms, in Pinion / Detent order. Most frames reuse a cached character. Frames 78 and 83 improved in both orders. Frame 58 was mixed. Its first six pairs went from 6.75 to 5.15 ms, while reversing order gave 6.30 to 7.35 ms. The 95th percentile across timestamps rose a little in both orders. This run does not show a general frame rate gain.

**How to read this result.** The final column is the original live call on the [recording](../wellmark/salt-archive.json.gz). The recorder stored all 528 CPU timings and sampled the scene 106 times. Reconstructing the timestamps from all 527 intervals puts these nine samples at exactly every fifth submission. Intermediate live calls and any earlier preparation can change which frame pays for an asset. The original submission timings also exclude the extra finish. The comparison measures first use in fresh replays. It cannot establish that these three intervals caused visible pauses in the original match.

## What takes the time

The independent [Pinion probes](timing/before.json.gz) and [Detent probes](timing/after.json.gz) each use four fresh cold pages and four fresh pages with CPU models prepared ahead of the replay. No variant pre-uploads the three WebGL buffers. The same actors, byte counts and upload positions remain in both groups. Values in each cell are Pinion / Detent medians in ms. Compilation and buffer submission are inside the actor pass. The static GPU timer runs on the GPU timeline and can overlap work on the CPU.

| Frame and loadout | Compile | Upload call | Cold actors | Prepared actors | Static GPU | Uploaded bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 58 · Amber 18 | 4.85 / 1.20 | 0.90 / 0.45 | 6.75 / 2.50 | 1.00 / 1.10 | 0.84 / 1.00 | 717,600 |
| 78 · Cyan 18 | 5.25 / 1.10 | 0.30 / 0.40 | 6.80 / 2.55 | 1.10 / 1.20 | 0.72 / 0.85 | 720,096 |
| 83 · Cyan 33 | 5.50 / 1.50 | 0.40 / 0.30 | 7.35 / 3.30 | 1.40 / 1.45 | 0.73 / 0.88 | 833,352 |

- At frame 58 the camera faces a wall. The Amber Fitter with slot 18 is still inside the conservative view bounds. The depth test can hide the actor after the CPU has prepared the model.
- At 78 a Cyan Fitter with slot 18 first enters the rendered set with that equipment. At 83 the Cyan Fitter now has slot 33. The [photographs](views/README.md) include both neighbouring timestamps and both rendering paths.
- The probes time calls made by the browser, including CPU submission of the upload and time at the final finish. They cannot separate every driver wait, browser scheduling delay or garbage collection pause. Neither moving the build to startup nor changing the upload size was necessary.

## Integrity

The [forward](timing/forward.json) and [reverse](timing/reverse.json) runs retain the 106 actor sets and all 16 earlier image checks. Six more images cover the rest of the windows. Every world and static colour channel matched, as did the actor masks with and without world depth. The [forward samples](timing/forward.json.gz) and [reverse samples](timing/reverse.json.gz) retain every frame, including warm-up and separate three-camera load controls. The uninstrumented runs used Chrome on this desktop at 800 × 450, High. Physical handset timing is open.

[Every one of 4,548 equipment combinations](rigs/README.md) retained identical packed bytes and Canvas geometry. [The 24-world suite](checks/README.md) includes both teams, cover, bot routes, audio preferences, retained paths and actor visibility. [The atlas](atlas.json) retains all 144 historical and current images. Eleven revision identifiers track this shared renderer directly. Thirteen use historical renderer inputs, including Salt Archive. Use the [renderer and server hashes](release.json) to identify the build. [Both local player ports](live.json) also reproduced the two renderer paths and both Rosevault postcards.

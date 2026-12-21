# Moorleaf · compact journal pins

At the first story stop of each of the 24 sectors, both camera scales now put **Pin postcard** and the latest picture within reach at the top of the journal. In 48 fresh touch sessions all four controls, the place label and the confirmation fit. Each 78×60 pin and each recent picture had at least 5 pixels of clearance. No scrolling was needed to open the latest picture or pin it.

[The gallery](manifest.json) pairs the first Postcards view before any pin or scroll on Towline and Moorleaf. [Measurements](measurements.json) include each label, rendered motif, both SVG paths, accent colour, zooms, edge clearances, image hashes and the atlas trip results.

| 320×568 on the first visit | Towline | Moorleaf |
|---|---:|---:|
| Pin centres in reach | 0 of 48 | 48 of 48 |
| Latest picture buttons completely visible | 0 of 48 | 48 of 48 |
| Scroll to centre the pin at the default zoom | 115–130 px | 0 px |
| Breakwater pin clearance | [−77.87 px](before-breakwater.jpg) | [+5 px](after-breakwater.jpg) |
| After rotating to 568×320 | [−119.86 px](trip/before-landscape.jpg) | [+5.38 px](trip/after-landscape.jpg) |

## What was checked

- Each sector started in Explore on a fresh mobile Chrome context with reduced motion. The main sequence saved the opening view, selected Postcards, pinned it, closed and reopened the journal, downloaded from the pinned list and removed the entry. It repeated at the other zoom in the same context. Camera pose, clue, choices and frame returned intact. All 24 pin motifs were distinct and matched the corresponding rows. Each motif used two nonempty paths within the 32×32 drawing area.
- A separate clean context for each zoom checked the four exposed controls using their corners, edge midpoints and centres. The latest picture and pin were activated at their screen coordinates. The baseline pin was out of sight in all 48 of these sessions, so this check left it alone. In the main baseline sequence the harness scrolled to reach the old pin. Browsing the older pins can still require scrolling. The native filter was selected using Playwright's select control.
- In 48 clean Moorleaf sessions the latest card opened and exported, focus returned on close, the pin became disabled with the caption **Pinned**, and the status line **Postcard pinned.** cleared the journal edge by 5 pixels. Closing and reopening the journal after removing an older photo also restored the top on the new build.
- Breakwater also ran in WebGL and Canvas at 320×568, 360×640 and 390×844, including sideways rotation. Each run exercised all six filters, both angle directions in the atlas and its front, crew and machine viewpoints. It saved a second picture while scrolled down, checked the [new picture at the top](trip/after-new-upload.jpg), travelled to Switchyard with two pins, replaced the recent picture with [Last tram](trip/after-replacement.jpg) and reopened all three [pinned photos](trip/after-list.jpg). All three were removed, the return restored the departing camera and a full exit cleared the latest picture. The tests used disposable browser profiles.

## Download fidelity

Both builds generated 114 source PNGs. Each contained the live camera pixels, the expected dimensions and the sector and place caption. Every [journal export](trip/after-preview.jpg) matched its own original PNG byte for byte. The baseline completed 66 pins and 138 exports. Moorleaf completed 114 pins and 186 exports, including the 48 additional pins and exports made directly in the fresh sessions.

Of 114 independent cross-build capture pairs, 112 were byte-identical. The two Saffron Tideworks 1× pairs differed at four pixels and one pixel respectively on the same image row. Two independent baseline sessions also differed there. The camera matched and each saved image exported intact. The cause of this variation was not isolated.

## Remaining atlas case

At 320×568, [the Switchyard atlas arrival](trip/after-arrived.jpg) shows a retained, already-pinned Breakwater photo before the Switchyard story starts. The extra toolbar row leaves a 91-pixel journal. The lower 23 pixels of both the picture button and the disabled pin sit below the visible area, and the old status requires scrolling. Both centres remain reachable and the picture opens and exports. The same condition on Towline placed the pin 69.09 pixels below the visible area. The new controls fit on starting Last tram and at both larger arrival sizes. On both builds the return from the atlas restores the Water tug camera with an empty arrival clue.

## Repeat

Use Python with Playwright, Pillow and Chrome from the repository root. For a local browser tools installation put that directory on PYTHONPATH. The default servers are Towline on port 5081 and Moorleaf on 7304. Each browser script accepts `--url` and writes under `.local-check/moorleaf-pin`.

```powershell
foreach ($side in 'before','after') {
    foreach ($script in 'moorleaf_pin','moorleaf_pin_reach','moorleaf_pin_trip') {
        python -B -X utf8 "game/qa/$script.py" $side
        if ($LASTEXITCODE -ne 0) { throw $script }
    }
}
python -B -X utf8 game/qa/moorleaf_pin_report.py seal
```

Sealing checks the raw captures and rebuilds this gallery. Use `python -B -X utf8 game/qa/moorleaf_pin_report.py verify` to check the archived manifest, measurements and photo hashes offline. These results cover Chrome touch emulation. Physical handsets and other browser engines remain untested here.

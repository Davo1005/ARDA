# Ripcord · Reaching the clue and the walk controls

Hemline left [53 story or cover visits](../../hemline/landscape/README.md) where a short screen required scrolling the whole Explore panel. Ripcord keeps the clue, view and walking controls in the same screen on all 114 such visits tested. The 876 earlier sign observations retain their layout, text, active controls and camera pose.

## Landscape

| Viewport in CSS px | Story openings needing scroll | Cover stops needing scroll | Opal Viaduct story |
|---|---|---|---|
| 740 × 360 | 24 → 0 | 14 → 0 | [Before](before-740-story.jpg) · [After](after-740-story.jpg) |
| 844 × 390 | 7 → 0 | 4 → 0 | [Before](before-844-story.jpg) · [After](after-844-story.jpg) |
| 915 × 412 | 2 → 0 | 2 → 0 | [Before](before-915-story.jpg) · [After](after-915-story.jpg) |

The sweep pairs 990 observations across 24 maps. It includes ten crossing circuits in both directions, their return stops, and repeated views at three sizes. The story and cover counts include 72 opening views and 42 cover stops without the platform action. On these 114 visits, the shortest control side grew from 38 to 44 px. The shortest canvas grew from 64 to 80.83 px. Clue text stays at 14 px. At Opal Viaduct the 740 px [cover stop](before-740-cover.jpg) had 135 px of vertical overflow. [The revised stop](after-740-cover.jpg) fits with the same camera and actions.

The landscape rules reuse Hemline’s compact toolbar and side-by-side journal for coarse pointers with a visible platform, district or story action, at least 700 px wide and up to 440 px tall. Opal Viaduct adds 24 paired checks of cover, story, expand, restore, both zooms and the journal. The focused checks include control centre hits and the ↑ compass.

The [Cinder Library close-up](after-send.jpg) also has a separate camera adjustment from [the previous view](before-send.jpg). At 740 × 360 the test follows Find book five through Send, switches to 1× and back, expands and restores the view, and returns home. Only the final 2× views in this sequence use the new standing pose and yaw of −0.012 rad. The 1× pose is unchanged. The ordinary 2× view height increases from 64 to 93.5 px.

## Portrait

[Broken span before](before-inset-crew.jpg) · [Broken span after](after-inset-crew.jpg) · [Journal before](before-inset-journal.jpg) · [Journal after](after-inset-journal.jpg)

The main inset run visits Opal Viaduct and Rime Ferry. A separate check below covers Frostwheel. The 136 portrait pairs exercise 320 × 568, 340 × 640, 360 × 640 and 390 × 844. Top and bottom screen insets in CSS px are (0, 0), (24, 21) and (44, 21). The photos show 320 × 568 with a simulated 44 px top inset. Chrome reserves the inset through CSS without drawing a physical sensor cutout.

- Controls intruded into the top inset in 96 of the original states and zero of the new ones. The first control begins at least one pixel below each simulated inset. In ordinary crew views, a 24 px top inset costs 4 px of view height and a 44 px inset costs 24 px. Zero inset preserves the ordinary frame.
- The tests temporarily place messages in the postcard and journal status regions. The narrowest journal plus message had 12 px of overflow. All six overflow cases now fit. The smallest measured control side including the journal filter grows from 39 to 44 px.
- In a separate 320 × 568 visit with the 44 px top inset, swiping moved the journal 45 px while the panel stayed still. All places, Walks and Landmarks could each scroll to the end and back. Closing the journal and switching signs restore the original view.

These measurements use muted Chrome with emulated touch and reduced motion. The device check remains open. Check sensor cutouts, browser chrome and larger system fonts on a physical handset. The landscape sweep covers first story views across all maps and further choices at Cinder Library. It does not enumerate every branch.

## Repeat

Run the offline check with Python 3.10 or newer from the repository root. It reads [samples.json.gz](samples.json.gz), validates the frame and control comparisons, checks all 14 image hashes and reconstructs [report.json](report.json).

```sh
python -B game/qa/ripcord_layout.py verify
```

With Chrome and Python Playwright, replay the 17 portrait and eight landscape steps at Opal Viaduct against the running Ripcord build. This leaves the evidence intact.

```sh
python -B game/qa/ripcord_layout.py live --url http://127.0.0.1:5081
```

For a complete repeat use both releases on separate ports. Start with a fresh scratch directory because completed visits are reused. The optional seal command replaces the archived evidence. The check pins the two CSS hashes and expects only Saffron Tideworks to have a new map revision.

```sh
python -B game/qa/ripcord_layout.py capture --before http://127.0.0.1:5081 --url http://127.0.0.1:7274 --scratch .local-check/ripcord-repeat
python -B game/qa/ripcord_layout.py seal --scratch .local-check/ripcord-repeat
```


## Market wheel follow-up

While reviewing the world identifiers we found that Rime Ferry had been labelled Frostwheel in the draft. The two are separate worlds. We retained the original measurements and [recorded 68 additional Frostwheel observations per variant](market.json.gz). At 320 × 568 with a simulated 44 px top inset, the full Market wheel clue, journal and movement hint take 8 px more than the dialog, or 14 px with a two-line message. The controls clear the reserved area and keep 44 px edges. Hemline had 31 px overflow with the message at all three insets.

A [browser-only experiment](../../../../qa/ripcord_market.py) tightens spacing around the clue and hint while the journal is open. It clears both cases. Retest the spacing with the other worlds and enlarged text before adopting it. Run `python -B game/qa/ripcord_market.py verify` for all three archived variants. To reproduce them, supply the server URL and separate output folders named before, after and trial. The trial uses Ripcord with `--trial`. The optional `seal` argument followed by their parent folder updates the archive.

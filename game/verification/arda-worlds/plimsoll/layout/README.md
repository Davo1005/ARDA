# Plimsoll · Reading the Market wheel clue

At the Frostwheel crew stop, the dismiss button now sits next to the compass. The clue can use the full row below. This gives the sign and walk controls room at 320 × 568 with 44 px reserved above and 21 px below. The change applies on portrait touch screens up to 360 × 650 while visiting a platform sign. The expanded view keeps its existing layout.

| Visit | Ripcord | Plimsoll | Outer panel overflow in CSS px |
|---|---|---|---|
| Market wheel | [Arrival](before-wheel-arrival.jpg) | [Arrival](after-wheel-arrival.jpg) | 0 → 0 |
| Journal | [Original](before-wheel-journal.jpg) | [Full row](after-wheel-journal.jpg) | 8 → 0 |
| Journal and message | [Original](before-wheel-message.jpg) | [Full row](after-wheel-message.jpg) | 14 → 0 |
| Same message with 125% clue | [Original](before-wheel-enlarged.jpg) | [Full row](after-wheel-enlarged.jpg) | 36 → 0 |
| Hidden tray | [Arrival](before-tray-arrival.jpg) | [Arrival](after-tray-arrival.jpg) | 0 → 0 |
| Journal | [Original](before-tray-journal.jpg) | [Full row](after-tray-journal.jpg) | 20 → 0 |
| Journal and message | [Original](before-tray-message.jpg) | [Full row](after-tray-message.jpg) | 29 → 0 |
| Same message with 125% clue | [Original](before-tray-enlarged.jpg) | [Full row](after-tray-enlarged.jpg) | 42 → 0 |

To visit Market wheel, open Explore in Frostwheel, visit the first outpost, choose the crew mark and open Field journal. For Hidden tray in Rain Gardens, visit the first crew mark and switch to the other sign. At Opal Viaduct the [crew view](before-inset-crew.jpg) gains [41.55 px of scene height](after-inset-crew.jpg) and the [open journal](before-inset-journal.jpg) keeps [its own scrolling list](after-inset-journal.jpg).

## Coverage

The sweep follows the public controls on both sides of 24 maps, including both directions of ten crossing circuits. The 248 visits include return steps and 168 distinct clues. The verifier compares every 1× position, facing and clue against [the Ripcord route records](../../ripcord/layout/samples.json.gz). Each visit samples the closed journal, the open journal and the journal with an announcement, first at 14 px and again at 17.5 px. The announcement is temporary test text. The larger font applies to the clue alone.

| Sample | Ripcord panels needing a scroll | Plimsoll panels needing a scroll |
|---|---:|---:|
| 14 px · closed / open / message | 0 / 2 / 2 | 0 / 0 / 0 |
| 17.5 px · closed / open / message | 83 / 214 / 214 | 0 / 0 / 0 |

All 1,488 Plimsoll observations have at least 44 × 44 px controls, a scene at least 64 px high, visible outer control centres, and no overlapping buttons or clipped button labels. The ↑ compass and original camera poses are retained. The 320 × 568 Frostwheel view without the journal grows from 78.27 to 122.47 px in height. The visible list itself still scrolls. A touch swipe moved it 45 px and left the panel at zero. All places, Walks and Landmarks each reached the last entry and returned to the top.

Two additional checks are kept separate from the sweep.

- 204 paired portrait observations at Frostwheel, Rime Ferry and Opal Viaduct cover 320 × 568, 340 × 640, 360 × 640 and 390 × 844. They include 0, 24 and 44 px top insets, two announcement regions, the second sign and return. The 390 px control stays unchanged.
- 18 paired interactions at Market wheel and Hidden tray include dismissal, the opposite sign and return. With the journal and message visible at **21 px (150%)**, Market wheel still needs 37 px of outer scrolling, down from 111. Hidden tray drops from 82 to zero. The check centres each outer control by scrolling as necessary and confirms a hit at its centre. It does not require every control to fit simultaneously at 150%.

The archived comparison uses Ripcord on port 5081 and the first Plimsoll publication on port 7274, with stylesheet hash `55745db2…`. These are muted Chrome captures with emulated touch and insets. Physical handsets, system-wide text scaling and other browser engines need separate checks. The pictures include the space reserved through CSS. Chrome does not draw a physical cutout. The scope here is the 1× survey. The later Glass dome camera change on port 7275 applies only at 2× and is outside this comparison.

## Repeat

From the repository root with Python 3.10 or newer, run the offline verifier. It checks the paired measurements in [samples.json.gz](samples.json.gz), validates all 20 photographs and rebuilds [report.json](report.json) in memory.

```sh
python -B game/qa/plimsoll_layout.py verify
```

With Chrome and Python Playwright installed, replay the 18 focused interactions on one running Plimsoll publication. The live check uses temporary files.

```sh
python -B game/qa/plimsoll_layout.py live --url http://127.0.0.1:5081
```

To repeat all visits use separate Ripcord and Plimsoll publications and a fresh scratch folder. Capture resumes completed visits in that folder. Seal replaces the archived evidence. The verifier pins the stylesheet hashes and expects a revised map only at Cloudbell Conservatory.

```sh
python -B game/qa/plimsoll_layout.py capture --before http://127.0.0.1:5081 --url http://127.0.0.1:7274 --scratch .local-check/plimsoll-repeat
python -B game/qa/plimsoll_layout.py seal --scratch .local-check/plimsoll-repeat
```

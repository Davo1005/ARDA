# Shutter · Market wheel at 150% clue size

At 320 × 568, a large clue and an open journal used to push the walking controls down. With a message visible, the Frostwheel panel needed 37 px of scrolling. The new journal puts the same buttons in two rows. The full clue, message, view and controls fit together. Swiping still scrolls the journal.

| Stop | View | Plimsoll | Shutter |
|---|---|---|---|
| Frostwheel · Market wheel | 150%, message | [37 px overflow](before-wheel-notice.jpg) | [Fits](after-wheel-notice.jpg) |
| | 150%, journal | [3 px overflow](before-wheel-open.jpg) | [Fits](after-wheel-open.jpg) |
| | 100%, journal | [Before](before-wheel-regular.jpg) | [After](after-wheel-regular.jpg) |
| Rain Gardens · Hidden tray | 150%, message | [Before](before-tray-notice.jpg) | [After](after-tray-notice.jpg) |
| | 150%, journal | [Before](before-tray-open.jpg) | [After](after-tray-open.jpg) |
| | 100%, journal | [Before](before-tray-regular.jpg) | [After](after-tray-regular.jpg) |
| Opal Viaduct · Broken span | Journal open | [Before](before-inset-journal.jpg) | [After](after-inset-journal.jpg) |
| | Journal closed | [Before](before-inset-crew.jpg) | [After](after-inset-crew.jpg) |

In Explore, visit the first outpost in Frostwheel, choose the crew mark and open Field journal. For Hidden tray, choose the crew mark in Rain Gardens, switch to the second sign, then open Field journal. The check sets the clue to 21 CSS px, up from 14 px, and temporarily supplies a two-line announcement. The visible journal at Market wheel grows from 60 to 71.11 px even with both active. Each measured control has at least 44 × 44 px and the view keeps at least 64 px of height.

## Evidence

The rule covers portrait touch screens 320–360 px wide and up to 650 px high, with an outpost sign and the journal open. It leaves expanded mode alone. The captures use muted Chrome and simulated insets of 44 px above and 21 px below the screen content.

- **24 maps, 168 distinct clues.** The catalog follows the crew and machine controls and crosses ten circuits in both directions. The 248 visits include return stops. The driver activates public controls through the DOM. At 14 and 21 px it checks the journal closed, open, and open with a message. Of these 1,488 paired observations, the original large text needed panel scrolling in 57 open journals and 208 with a message. All measured Shutter states fit. The filter list intentionally scrolls inside the panel.
- **Private trial.** Before editing the stylesheet, we added the candidate rules to isolated Plimsoll tabs at 320 × 568. All 1,488 measurements fit with the original clues. The shipped rule adds a 320 px lower width bound. On the published build all measured camera poses agree with [the earlier survey](../../plimsoll/layout/samples.json.gz). The only changed survey clue and map revision belong to Kestrel Cableway. Rescue gondola now directs the player to Rescue watch. That shorter text changes wrapping even with the journal closed.
- **Portrait controls.** At Frostwheel, Opal Viaduct and Rime Ferry the 204 paired visits include 320 × 568, 340 × 640, 360 × 640 and 390 × 844, with simulated top and bottom inset pairs of (0, 0), (24, 21) and (44, 21). The 390 px control keeps its original layout. A separate repeat at 100%, 125% and 150% clue sizes gives 324 paired observations. The nine original overflows fall to zero.
- **Touch.** The 22 focused pairs at Market wheel and Hidden tray include a swipe, the All places, Walks and Landmarks filters, closing the journal and returning from the opposite sign. At each stop the swipe moved the list 45 px and the outer panel stayed at zero. The checks also compare control labels, the ↑ compass and centre hits.

These measurements cover enlarged clue text in emulated Chrome. Hardware cutouts, other browser engines and system-wide font scaling remain separate device checks.

## Repeat

From the repository root with Python 3.10 or newer, check [the compressed records](samples.json.gz), all photo hashes and [the report](report.json) offline.

```sh
python -B game/qa/shutter_layout.py verify
```

With Chrome and Python Playwright, check the two focused touch routes on one running Shutter build. This command uses temporary captures.

```sh
python -B game/qa/shutter_layout.py live --url http://127.0.0.1:5081
```

For all observations, serve Plimsoll and Shutter separately. The archived pair used ports 5081 and 7276. Use a fresh folder because the catalog resumes completed cases. Capture includes the private trial in separate browser tabs. Seal replaces the evidence for these stylesheet hashes.

```sh
python -B game/qa/shutter_layout.py capture --before http://127.0.0.1:5081 --url http://127.0.0.1:7276 --scratch .local-check/shutter-repeat
python -B game/qa/shutter_layout.py seal --scratch .local-check/shutter-repeat
```

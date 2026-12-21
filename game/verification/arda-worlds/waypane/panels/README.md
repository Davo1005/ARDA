# The movement guide at all 24 entrances

Open a sector from the lobby and find the movement keys below the picture. Start the first story, change zoom and choose **Return to start**. The entrance and its saved camera scale return with the guide in view.

| Entrance at 1120 × 790 | Kilnrest | Waypane |
| --- | --- | --- |
| Switchyard | [Before](before-switchyard.jpg) | [After](after-switchyard.jpg) |
| Breakwater | [Before](before-breakwater.jpg) | [After](after-breakwater.jpg) |
| Cinder Library | [Before](before-cinder-library.jpg) | [After](after-cinder-library.jpg) |
| Glaze Circuit | [Before](before-glaze-circuit.jpg) | [After](after-glaze-circuit.jpg) |
| Rosevault | [Before](before-rosevault.jpg) | [After](after-rosevault.jpg) |

All [24 pairs](manifest.json) show the first 1× view at the same size using the public controls. File names and album captions use the fictional sectors. Each screenshot retains the title displayed in that build of the game.

## Layouts and controls

Chrome ran with reduced motion at 1120 × 790 and 900 × 700 using the keyboard, plus emulated touch at 320 × 568. Each of the 72 sessions tested both 1× and 2×, entered the first story from both scales and checked its two zoom levels. The comparison used 1,248 pairs.

| View | Pairs | Guide clipped in Kilnrest | Guide clipped in Waypane |
| --- | ---: | ---: | ---: |
| Entrance | 144 | 96 | 0 |
| First story stop | 288 | 0 | 0 |
| Return to start | 144 | 96 | 0 |
| Desktop journal | 576 | 398 | 0 |
| Journal closed | 96 | 96 | 0 |
| Total | 1,248 | 686 | 0 |

The desktop entrance previously needed 57 px of scrolling at 1120. At 900 it needed 51 px in 17 sectors and 101 px in seven. The longer row affected Cinder Library, Cloudbell Conservatory, Frostwheel, Opal Viaduct, Rain Gardens, Reedline Conservatory and Saffron Tideworks. The same overflow returned after a story or journal visit.

The [driver](../../../../qa/waypane_panels.py) checked the midpoint of every hint line, the dialog scroll range, named controls and the active story clue. It compared camera position, stance, zoom, heading, button text and journal counts across releases. All six journal filters ran at both desktop sizes and zooms. Entries inside the journal can scroll independently. Focus reached the canvas on arrival and story return, the journal during filtering, the journal button after closing the list and the lobby control on exit.

## Crew signs and short windows

Each entrance has a distinct crew message and a two-path icon. In 864 desktop observations the fictional name, message and existing location title were readable, including on every return and filter change. The icon paths remained within the SVG bounds including the wider stroke. The sign disappeared during every story and stayed hidden on compact touch screens. All 288 story frames and all 192 mobile frames retained their original dimensions.

At 1120 the entrance pictures now measure 1044 × 562, or 1044 × 517 in Frostwheel and Opal Viaduct. At 900 the pictures measure 831 × 433, or 831 × 478 in Switchyard. The narrowest desktop journal layouts still leave 143 px of height for the picture.

A further 120 Waypane observations covered Cinder Library, Cloudbell Conservatory, Frostwheel, Glaze Circuit, Kestrel Cableway, Opal Viaduct, Reedline Conservatory and Saffron Tideworks. The sign was visible at 850 × 600 on entry, after closing the expanded view and with the guided walks filter selected. It stayed hidden at 849 × 600 and 850 × 599, and in all 48 expanded views at both zooms. The guide is intentionally hidden when expanded. None of the dialogs overflowed.

## Movement and postcards

The first input on 33 more fresh pages was W or the forward touch button. All 24 sectors ran at 900 with WebGL. Breakwater, Cinder Library and Glaze Circuit added WebGL touch and both keyboard and touch with WebGL disabled. A separate movement check ended each full tour. These checks pressed forward for 250 ms and confirmed motion stopped after release.

The [first sampling pass](early.json) read the canvas as soon as a camera appeared. In Cinder Library with Canvas at 320, it caught a 288 × 217 frame on Kilnrest and a 288 × 147 frame on Waypane. Both had visible guides, moved and stopped. The desktop and touch movement runs were repeated after the story control appeared, fonts loaded and two animation frames passed. Both Canvas builds then measured 288 × 147, matching the settled WebGL frame. The early measurement depends on timing. The **--early** option writes another sample in scratch and keeps the original observation here.

After returning to the 2× entrance and closing the journal at 1120, the driver downloaded a PNG in each sector. It compared the image with the canvas read on the save click, then checked the title, footer, dimensions and camera pose. The [measurements](measurements.json) retain both sets of hashes. Frame sizes can change when space is allocated to the guide.

Touch coverage uses Chrome emulation. Story checks cover the first stop of the main story in each sector. Breakwater's **Water tug** still has only 288 × 69 px for the picture on a 320 × 568 screen. Its controls and guide fit. Keep that camera and its hourglass in view if the compact toolbar is revised.

## Repeat

Use Python 3.10 or later, Pillow, Playwright and Chrome. From the repository root the final command alone checks the archive. For a fresh comparison, serve Kilnrest on 5081 and Waypane on 7304, or supply their URLs. Only the seal step updates this folder.

```powershell
python -B game/qa/waypane_panels.py before --url http://127.0.0.1:5081
python -B game/qa/waypane_panels.py before --first --url http://127.0.0.1:5081
python -B game/qa/waypane_panels.py after --url http://127.0.0.1:7304
python -B game/qa/waypane_panels.py after --first --url http://127.0.0.1:7304
python -B game/qa/waypane_panels.py after --boundary --url http://127.0.0.1:7304
python -B game/qa/waypane_panels.py seal
python -B game/qa/waypane_panels.py verify
```

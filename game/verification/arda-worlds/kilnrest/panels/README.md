# Story controls outside Glaze Circuit

In Switchyard, choose **Call the tram**. The lower frame now ends above the keyboard guide. The torn ticket stays beside the tram badge. At Cinder Library, choose **Fold moth → Left**. The moon seal, two stars, crossed-out moth and **Retry** button all remain visible above the guide.

| Stop and viewport | Wakebend | Kilnrest |
| --- | --- | --- |
| Switchyard · Last tram, 1120 × 790 | [Before](before-switchyard-1120.jpg) | [After](after-switchyard-1120.jpg) |
| Cinder Library · Moon seal, 1120 × 790 | [Before](before-cinder-library-1120.jpg) | [After](after-cinder-library-1120.jpg) |
| Breakwater · Battery feed, 1120 × 790 | [Before](before-breakwater-1120.jpg) | [After](after-breakwater-1120.jpg) |
| Switchyard · Last tram, 320 × 568 | [Before](before-switchyard-320.jpg) | [After](after-switchyard-320.jpg) |
| Cinder Library · Moon seal, 320 × 568 | [Before](before-cinder-library-320.jpg) | [After](after-cinder-library-320.jpg) |

## Coverage

The [browser check](../../../../qa/kilnrest_panels.py) visited all 23 other sectors through the public lobby. Chrome used reduced motion, a keyboard at 1120 × 790 and emulated touch at 320 × 568. WebGL ran everywhere. Switchyard and Cinder Library also ran with WebGL disabled to exercise Canvas. The driver checked representative stops, including side stories in Cinder Library, Saffron Tideworks and Salt Archive. It did not exhaust every branch or use a physical phone.

Across 196 paired story views at 1× and 2×, all 76 single-choice, 100 two-choice and 20 three-choice layouts fit without scrolling in Kilnrest. Before the change, 32 desktop views across 13 sectors needed extra scrolling for the movement hint. Ten needed 57 px, fourteen needed 76 px and eight needed 95 px. In each case the canvas gave up exactly that height. The camera, frame width, clue and button texts matched. Every clue line and button centre passed the visibility test.

- Breakwater’s **Signal tug** occupies the second button slot alone. Its existing fit and the two- and three-choice frame sizes stayed unchanged.
- All 24 expanded views matched and 12 returns to the standard frame showed the guide. Opening the journal in 12 cases no longer left the guide below the dialog. Entries beyond the journal’s own scroll area were excluded from the toolbar hit requirement.
- Four additional Dyer’s Cut views rotated the phone to 568 × 320. At both zooms **Jar carving** kept its 554 × 97 picture with the journal closed and 303 × 137 picture with the journal open.
- All 58 story exits restored the saved pose and zoom. All 50 initial visits and 58 returns kept the old exploration layout. On desktop that layout still needs 57 px of scrolling for the guide outside a story. No page errors were recorded.

At **Taped lens** and **Moon seal** the check triggered a PNG download during the arrival click, before another frame could run. All eight pairs matched their respective first canvas and expected place captions. Six PNG pairs were byte-identical. Moon seal changed from 1044 × 628 to 1044 × 571 on desktop in both renderers.

The [measurements](panels.json) contain 356 paired observations including the landscape checks. Each visit records the route, stop, number of actions, zoom and the two canvas heights. The first route character opens the main story (0) or second story (T). Later digits select button slots counting from zero.

## Repeat

Use Python 3.10 or later with Pillow, Playwright and Chrome. From the repository root, check the archive with the final command. To regenerate it, serve Wakebend on 5081 and Kilnrest on 7302, or supply the appropriate URLs. Only the seal step replaces archived evidence.

```powershell
python -B game/qa/kilnrest_panels.py before --url http://127.0.0.1:5081
python -B game/qa/kilnrest_panels.py after --url http://127.0.0.1:7302
python -B game/qa/kilnrest_panels.py seal
python -B game/qa/kilnrest_panels.py verify
```

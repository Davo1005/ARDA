# Chartfold · Story clues after an atlas trip

At Water tug, open Field journal → Sector atlas → Switchyard → Visit view. Use Back to return to Breakwater. In Moorleaf the camera and choices returned but all four lines above the tug disappeared on the 320 × 568 screen. The canvas grew from 288 × 173 to 288 × 251 and the player lost the hourglass instruction. Chartfold brings back the four lines, the 288 × 173 frame and the two original options. Both builds let the player continue to Transfer hose.

## First stop in every sector

All 24 first stops were tested twice per build in disposable Chrome profiles. The WebGL run used emulated touch at 320 × 568. The Canvas run used keyboard activation at 1120 × 790, with WebGL context requests declined to exercise the fallback. These rounds used reduced motion. Each opened a story, visited Switchyard through the atlas, returned through the journal, tried the first available choice, returned to the entrance and exited to the lobby. The trip from Switchyard used Breakwater as its destination.

| Check on return | Moorleaf | Chartfold |
| --- | ---: | ---: |
| Visible original clue, all lines readable | 0/48 | 48/48 |
| Matching camera, stance, zoom and options | 48/48 | 48/48 |
| Added canvas height on the small screen | 55–78 px | 0 px |
| First choice followed, then original entrance restored | 48/48 | 48/48 |

The probe records the rendered pose, backing dimensions, button IDs, visible labels, focus, overflow and journal state. It checks text rectangles against the viewport and tests the centre of each line and each visible control with elementFromPoint. The pose comparison allows a yaw difference below 1e-10 radians after angle normalization. Frame size checks refer to the first stop, after the journal closes. The old and new intermediate atlas layouts differ.

## Motion, puzzles and detours

The extra runs switch inputs between renderers. WebGL uses keyboard at 1120 × 790 and Canvas uses touch at 320 × 568. Both allow motion. The garden uses the public number keys in both cases. Six extra image pairs are in [detail](detail/).

- Water tug at 1×, dismissed at 2×, and the same-sector atlas shortcut all preserve their original intent. The scenic clue stays hidden after dismissal and after moving more than 1.25 m from the mark. The chain Breakwater → Switchyard → Parallax returns to Last tram. Back is consumed once.
- The forward and reverse platform loops now both offer Brass key. The next sign leads toward Patrol eye or Water run according to the direction of travel.
- Rain Gardens resumes at two of three flowers, keeps the cloth raised with Bed 9 available, and continues the lock at pin one. Entering the remaining pins opens Ninth bed. The earlier build requires lifting the cloth again.
- Ink Junction and Kestrel Cableway advance while the player visits Switchyard. After waiting 4.3 or 6.2 seconds respectively, the new clue says Sunbird print or Safe landing. The earlier build computed the new text but left it hidden. Both replay buttons still work.

An inherited issue remains after leaving the platform sequence via Back to route. The ensuing crossing panel has 76 px of vertical scroll at 1120 × 790 and a 69 px high canvas at 320 × 568. The text and control centres remained reachable on both builds. The uninterrupted first-story returns and the restored platform panels fit on both sizes. These measurements use local Chrome and emulated touch. They do not cover physical phones or all possible window sizes.

## Reproduce

Run from the repository root with Chrome, Playwright and Pillow installed. Supply the matching running builds via --url if the local addresses have changed. The two drivers write only to .local-check/chartfold-clue by default. The archive command checks the captures and copies the chosen photos. Use --out with a scratch path to keep the checked-in evidence untouched.

~~~powershell
python -B game/qa/chartfold_clue.py before --url http://127.0.0.1:5081
python -B game/qa/chartfold_clue_edges.py before --url http://127.0.0.1:5081
python -B game/qa/chartfold_clue.py after --url http://127.0.0.1:7305
python -B game/qa/chartfold_clue_edges.py after --url http://127.0.0.1:7305
python -B game/qa/chartfold_clue_check.py archive --out .local-check/chartfold-clue/replay
python -B game/qa/chartfold_clue_check.py verify
~~~

The offline command verifies the paired states and the SHA-256 hashes of all 60 photographs stored in [report.json](report.json). Its photos and detailPhotos entries map each image name to before and after digests. With game/qa on the Python path, chartfold_clue_check.live(url, touch, folder) replays Water tug in WebGL against an installed build and returns the restored clue, pose, choices, frame, map revision and photograph digest. Use a distinct folder for each run.

# Bridgeview · Desktop crossing controls

The [Breakwater comparison](before-breakwater.jpg) shows the original problem on the reverse crossing. From the lighthouse side, the movement guide was 59 px below the panel edge. In [the same view after the change](after-breakwater.jpg), both lines of keyboard help fit with 17 px to spare. The image is shorter and the deck occupies a smaller part of the screen. The player still stands at the same point facing the same direction.

## Results

The comparison covers all 24 sectors in desktop Chrome. Each crossing was viewed from both approaches at 1× and 2× with the journal closed and open, across three window sizes. WebGL ran with ordinary motion. The second run declined WebGL context requests to use Canvas with reduced motion. The 1,152 states per build each include the movement hint, the route clue, the rendered pose and the visible controls.

| Window | Journal | Largest panel overflow in Chartfold | Bridgeview camera height | Movement hint visible in Bridgeview |
| --- | --- | ---: | ---: | ---: |
| 1120 × 790 | Closed | 126 px | 502–552 px | 192/192 |
| 1120 × 790 | Open | 128 px | 223–273 px | 192/192 |
| 900 × 640 | Closed | 153 px | 413–457 px | 192/192 |
| 900 × 640 | Open | 157 px | 223–254 px | 192/192 |
| 800 × 500 | Closed | 150 px | 258–277 px | 192/192 |
| 800 × 500 | Open | 155 px | 114–133 px | 192/192 |

In Chartfold none of the 1,152 crossing views showed the entire movement hint before scrolling. In Bridgeview the entire canvas and hint fit in every case, without outer panel scrolling. The field journal can still scroll independently. On all 96 returns from cover, the camera, direction, zoom, route clue and controls matched the starting crossing. This includes 40 returns via a platform sign in the ten sectors that offer one, including Water run at Breakwater. All 48 journeys in each build continued to the far stop and returned to the original entrance.

A separate Canvas pass checked the first approach, cover view and far stop in every sector at all three sizes with the journal open and closed. The full guide was visible on 50 of 432 views in Chartfold and all 432 in Bridgeview.

## How the checks work

- The driver enters through the lobby and uses the public keyboard controls. It observes the actual camera passed to the renderer. It checks the route, focus, help text, control IDs, labels and tab eligibility. It tests whether the centre of each movement hint and clue line is visible within the panel, and whether each visible control is inside the panel and receives a centre hit. The scrollable list of individual journal entries is excluded. These measurements cover Chrome's keyboard interface, without a screen reader audit.
- On the 800 × 500 Breakwater route, each renderer was exercised with C, J, Shift + W, right arrow, N, Z, F, Esc and P. A browser hook made one PNG encode return null and immediately restored the native encoder. The public error stayed visible with the journal open and closed. In Bridgeview the image was 106 px high with the error and journal together. On retry the exported pixels matched the current camera, and the error cleared.
- The six journal filters remained usable. Guided walks and Landmarks intentionally hide the route clue. Expanded view hides the guide. Escape restored the ordinary view, its camera and its help. Motion checks verify crouching, lift off, a sprint step, turning and north alignment. They do not measure physical frame rate.

The 24 photo pairs capture the ordinary 1× reverse crossing at 1120 × 790 with the journal closed. Weather and animation phases can vary between captures. [report.json](report.json) lists the scores, the SHA-256 digest of each photo and the per-sector reverse measurements. [observations.json.gz](observations.json.gz) contains the original measurements and is checked by the offline verifier. In the report, hintEdge is the distance from the bottom of the hint to the inside bottom edge of the panel. A negative value means the player would need to scroll.

## Replay

Use Chrome, Playwright and Pillow from the repository root. Supply running Chartfold and Bridgeview addresses with --url. The drivers write to .local-check/bridgeview-keys by default. The archive example uses a separate output path. The last command verifies the checked-in evidence without a running game.

~~~powershell
python -B game/qa/bridgeview_keys.py before --url http://127.0.0.1:5081
python -B game/qa/bridgeview_keys_extra.py before --url http://127.0.0.1:5081
python -B game/qa/bridgeview_keys.py after --url http://127.0.0.1:7306
python -B game/qa/bridgeview_keys_extra.py after --url http://127.0.0.1:7306
python -B game/qa/bridgeview_keys_check.py archive --out .local-check/bridgeview-keys/replay
python -B game/qa/bridgeview_keys_check.py verify
~~~

With game/qa on the Python search path, bridgeview_keys_check.live(url, folder, mode='webgl') checks all 24 Breakwater crossing states on a single installed build. Give each replay its own folder.

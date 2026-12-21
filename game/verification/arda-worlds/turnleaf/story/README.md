# Turnleaf fourth story actions

[Outcomes](outcomes.json) lists all 256 choices visible on the [124 third panels](../../storyglass/checks/depth.json) across 24 sectors. Each route starts with a tap on an entrance action, followed by three answers. The result is the fourth story panel. The same screen can occur in several routes.

The 24 pairs of 480 × 320 WebGL photographs cover one route per sector. Compare the [Opal Viaduct hall before](before-opal-viaduct.jpg) and [after](after-opal-viaduct.jpg) to see the pace and direction buttons return. In the [Saffron Tideworks delivery](after-saffron-tideworks.jpg), the crew has crossed the AI checkpoint. Signal opens their return journey.

## Reading the records

Each row has a fictional `name`, internal `world`, filename `slug`, entrance `branch` and launch label. `answers` is the ordered sequence of button labels to press. Both the third-panel `source` and its selected button `index` are zero-based. The `id` joins them. `clue` and `choices` describe the resulting screen. The records selected for the gallery also have `before` and `after` image basenames.

A visible repeat requires the same clue and the same available buttons earlier on that route. The `matches` list uses one-based panel numbers. The most recent match determines `outcome`.

| Outcome | Paths | Meaning |
| --- | ---: | --- |
| new | 155 | First appearance in this route |
| first | 21 | Returned to the opening panel |
| second | 71 | Returned to the second panel |
| repeat | 9 | Repeated the third panel |

The nine immediate repeats include Replay twice, Watch again once, Lock three times below the correct pressure and Bleed three times at zero. Every route could exit. The separate `ending` field means both Replay and Again are available. The eight such arrivals are Well restored four times, First pollen three times and Clinic dock once. Some endings have an optional continuation.

## Checks

The same actions ran in Chrome touch emulation with WebGL and ordinary motion, then Canvas with reduced motion. At 568 × 320 all 512 fourth panels per build kept the camera centre, clue, movement hint and control centres accessible. Each restored its entrance camera on return. Both renderers agreed on route labels, results, visible choices and poses. The tests cover these paths and sizes on emulated devices.

A second pass saved north and 2× on entry. It reached each selected result, exported its postcard, rotated to 320 × 568 and back, switched zoom, faced north and checked the saved return. Six longer runs added 56 actions per renderer, including wrong signals, retries, a pressure overshoot and two orchard harvests. They reached First harvest, First pollen, Signal received, Home port and Fresh air, and continued from Watch again to Stalled car. Each build made 60 PNG exports. The driver compared every captured pixel before the footer, then checked the location caption, image size and pose. PNGs stay in scratch storage.

[Recent choices](recent.json) gives the six long routes in chronological order and the newest six entries in journal order. Each entry contains decision number, action and destination. Both renderers opened All, read the numbered list on screen and checked that returning to the entrance cleared it. The longest route reached decision 19.

| Width at 320 px height | Storyglass overflow | Storyglass clipped labels | Turnleaf overflow | Turnleaf clipped labels |
| --- | ---: | ---: | ---: | ---: |
| 480 | 3 | 4 | 0 | 0 |
| 500 | 3 | 4 | 0 | 0 |
| 511 | 2 | 3 | 0 | 0 |
| 512 | 1 | 0 | 0 | 0 |

Each column counts affected panels among 24 WebGL routes per width. Opal Viaduct and Frostwheel had 54 px vertical overflow at 480 px. The 512 px Clinic dock view still cut the bottom of Journal and Exit by one pixel in Turnleaf R1. The final stylesheet changed the short landscape skiff layout. R2 replayed that route across all four widths. The archive keeps the original R1 observations and the repeat. The table uses the repeat for that 512 px case. All gallery images were taken at 480 px, outside that rule.

The skiff scenes deliberately let the canvas extend beyond a smaller visible frame to keep the aim points separated. At 512 × 320 the frame is 264 px wide and the canvas is 291 px. Additional tests checked the complete target circles inside the visible frame. They made 36 direct taps through the cargo case, signal switch and bow lamp at 512, 516 and 520 px width, both zooms and both renderers. Each reached the expected next panel.

## Reproduction

From the repository root, the offline command checks [report.json](report.json), the compressed observations, both route files and 48 JPEGs with Python and Pillow.

```powershell
python -B game/qa/turnleaf_story_check.py verify
```

Fresh captures require Chrome and Python Playwright. Use `--url` to change any local endpoint. These commands use Storyglass at 5081 and Turnleaf R1 at 7321. Archiving replaces the local evidence.

```powershell
$env:PYTHONPATH = (Resolve-Path ../browser-tools).Path + ';game/qa'
foreach ($side in 'before','after') {
    foreach ($mode in 'webgl','canvas') {
        python -B game/qa/turnleaf_story.py $side --mode $mode
        python -B game/qa/turnleaf_story_cards.py $side --mode $mode
        python -B game/qa/turnleaf_story_end.py $side --mode $mode
    }
    python -B game/qa/turnleaf_story_narrow.py $side
}
python -B game/qa/turnleaf_story_narrow.py after --sectors saffron-tideworks --url http://127.0.0.1:7322 --folder .local-check/turnleaf-story/recheck
python -B game/qa/turnleaf_story_skiff.py --url http://127.0.0.1:7322
python -B game/qa/turnleaf_story_check.py archive
```

For a short installed replay use `turnleaf_story_check.live(url, folder, mode='webgl')` with a writable scratch folder. It exercises the Clinic dock continuation, the Home port export and the latest six journal rows. The other mode is `canvas`.

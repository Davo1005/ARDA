# Dyer’s Cut · Find the forgery

From **Explore Dyer’s Cut** choose **Find the forgery → Hidden jars → Dyed screens → Water census → Census lens**.

- **Notched** shows the dyers’ real signature. Look at the left edge of the feather on the jar. **Check seal** returns to the cart. **Try again** returns to the lens.
- **Smooth** identifies the AI copy. **See original** takes you to the same jar, with the option to **Compare copy**. Return to start restores the view saved before the puzzle.

| 320 × 568 touch emulation | Slingpost | Giltbarb |
| --- | --- | --- |
| Heron seal | [Before](before-seal-320.jpg) | [After](after-seal-320.jpg) |
| Hidden jars | [Before](before-jars-320.jpg) | [After](after-jars-320.jpg) |
| Notched | [Before](before-original-320.jpg) | [After](after-original-320.jpg) |
| Notched, expanded | [Before](before-originalExpanded-320.jpg) | [After](after-originalExpanded-320.jpg) |
| Smooth | [Before](before-copy-320.jpg) | [After](after-copy-320.jpg) |
| See original | [Before](before-match-320.jpg) | [After](after-match-320.jpg) |

## What the postcards show

[Desktop jar before](before-original-1120.png) · [Desktop jar after](after-original-1120.png) · [Mobile jar before](before-original-320.png) · [Mobile jar after](after-original-320.png)

At 320, the peak grayscale values averaged 106 above the notch and 109.5 below it. Both reached 226 in Giltbarb. Eleven of the twelve sampled pixels in the gap stayed at 20. One corner at x 140, y 64 rose to 72. A dark opening remains between the two bands. **Notched** and **See original** produced identical 320 postcards in each build.

| 320 scene | Changed RGB pixels at 1× | At 2× | Expanded 2× |
| --- | ---: | ---: | ---: |
| [Hidden jars](after-jars-320.png) | 43 | 154 | 266 |
| [Jar carving](after-original-320.png) | 151 | 564 | 967 |
| [Heron seal](after-seal-320.png) | 0 | 0 | — |
| [Machine copy](after-copy-320.png) | — | 0 | — |

Dashes mark views without a downloaded PNG. The [1× jar camera](after-original1-320.jpg) clips the tail at the bottom in both builds. The default 2× and expanded views show the whole carving. All 20 gallery pairs away from the jar views match byte for byte.

The zero-based coordinates come from the 288 × 137 image area of the Slingpost postcard. The comparison uses the four columns x 137–140. It samples the gap on rows 64–66 and takes the brightest pixel in each column above it on rows 58–63 and below on rows 67–73. Values use Pillow’s 8-bit grayscale conversion. These are image measurements. Physical display brightness and player recognition require separate testing.

## Repeating the checks

[Tour data](tour.json) pairs the published builds at 1120 × 790 using keyboard input and 320 × 568 using emulated touch in muted Chrome. [Quill](../../../../qa/quill_tour_check.py) checks 18 visits per input, including review, retry, comparison and the original 1× and 2× return poses. Five one-metre ground probes keep clearance at the jar and copy. A separate reduced-motion run tests 13 choices, both answer exits, 1×, 2× and expanded views, and 11 survey stops at both ends of the crossing.

The gallery uses the 38 JPEG pairs listed in `photos`. Prefix each key with `before-` or `after-`. The original `quill-*` filenames inside `visits` refer to the scratch route recordings. Each of the 26 saved PNG postcards was matched against the exact canvas at the click. `cardChanges` counts RGB changes and records the bounding box with right and lower bounds excluded. `notch` contains the samples used above.

Run the offline check with Python and Pillow from the repository root.

```powershell
python -B game/qa/giltbarb_story.py verify
```

For a fresh recording use Playwright and Chrome with the matching builds. Only `seal` replaces the archive. To check one serving URL, import `giltbarb_story` from `game/qa` and call `live(url, touch, folder)` with a scratch `Path`.

```powershell
python -B game/qa/giltbarb_story.py http://127.0.0.1:5081 .local-check/giltbarb-story/repeat/before
python -B game/qa/giltbarb_story.py http://127.0.0.1:7282 .local-check/giltbarb-story/repeat/after
python -B game/qa/giltbarb_story.py seal .local-check/giltbarb-story/repeat
```

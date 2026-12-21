# Echofoil · Fifth story decisions

Starting with [Turnleaf’s 256 fourth decisions](../../turnleaf/story/outcomes.json), we played all 528 visible follow-ups in each build and each renderer. The sequence includes the launch button. A retry at zero pressure therefore reads **Pump air → Bleed → Bleed → Bleed → Bleed**.

## What changed

The latest matching choice now carries a small tick. On the fifth panel, 231 routes showed 251 ticks. We reconstructed the expected result from the public story definitions, keeping the branch, source step, button label and destination step separate. The number on each button must match its latest entry in the crew log. The hover title and accessible description must agree, including the destination.

| Cloudbell route after Pump air | Reading | Turnleaf | Echofoil |
| --- | --- | --- | --- |
| Bleed four times | Pressure 0/5, choice 5 marked | [Before](before-bleed.jpg) | [After](after-bleed.jpg) |
| Lock four times | Loose catch, choice 5 marked | [Before](before-lock.jpg) | [After](after-lock.jpg) |
| Pump four times | Pressure 4/5, a different source step each time, no tick | [Before](before-pump.jpg) | [After](after-pump.jpg) |
| Pump three times, then Lock | Fresh air, level 3 | [Before](before-cloudbell-conservatory.jpg) | [After](after-cloudbell-conservatory.jpg) |

At 480 × 320, nine paths had wrapped marked labels. Six ticks touched a letter edge and three touched a letter diagonally. For coarse pointers through 559 px wide, the final CSS places the tick at the lower right. In those nine controls, the shortest text-to-tick distance rose from 1–1.41 px to 4.47–7.81 px. The comparison uses screenshot pixel centres after the browser tap highlight fades. A second capture hides just the tick to isolate its ink. Pixels with a channel change of at least 64 count as tick pixels. Text has at least one channel at or above 128 in the hidden-tick image. Five keyboard controls also retained separation. The tiny PNG pairs are embedded in the observations.

The full comparison used candidate R2. R3 changed only the narrow-screen tick position. We replayed every marked path on R3, checking all 231 panels at 480, 559, 560 and 568 px wide. The wider keyboard results, unmarked branches and 568 px gallery remain from R2.

## Coverage

- Chrome WebGL used emulated touch at 568 × 320 with motion enabled. Each fifth result was also measured at 480 × 320 before returning to 568. Chrome Canvas used keyboard focus and Enter at 1120 × 720 with reduced motion. Keyboard checks used programmatic focus on the intended control. The 44 px target test applies to touch only.
- Each run started at the entrance facing north. We checked the clue, choices, camera including magnification, visible controls, focus, canvas coverage, object stages and the five numbered choices in the All journal. Return to start restored that entrance pose and cleared the log. The measurements check control bounds and text visibility. Real phone performance and sixth-button activation are outside this sweep.
- The renderer observer records discrete fields such as stage, slot and level. The rising clinic sling can be partway through its animation on WebGL, so the checker compares its stage and bounds the animated level. The Cloudbell test computes the level and result independently on all 81 four-stroke sequences.
- Of the 528 fifth actions, 312 began on a new fourth panel. Matching the clue and ordered buttons within each path gives 286 new results, 22 returns to the first panel, 55 to the second, 137 to the third and 28 direct repeats. A repeated panel need not have the same internal state. Nineteen results offer both Replay and Again. The next sweep has 1,168 visible sixth choices, 598 from the new results.

[Outcomes](outcomes.json) records every path. The [24-world gallery](manifest.json) and [three repeated actions](repeats.json) identify 27 pairs of 568 × 320 JPEGs by their exact button sequences. [Report](report.json) records counts and SHA-256 digests. [Observations](observations.json.gz) contains the underlying measurements. The three repeat pictures on Turnleaf came from a dedicated pass at the same revision.

## Reproduce

Run from the repository root with Python, Pillow, Playwright and Chrome. The example uses Turnleaf on port 5081, Echofoil R2 on 7332 and R3 on 7333. Use a fresh scratch directory when recording a different build.

```sh
python -B game/qa/echofoil_story.py before --mode webgl --url http://127.0.0.1:5081
python -B game/qa/echofoil_story.py before --mode canvas --url http://127.0.0.1:5081
python -B game/qa/echofoil_story.py after --mode webgl --url http://127.0.0.1:7332
python -B game/qa/echofoil_story.py after --mode canvas --url http://127.0.0.1:7332
python -B game/qa/echofoil_story_clearance.py --folder .local-check/echofoil-story/centre --url http://127.0.0.1:7332
python -B game/qa/echofoil_story.py after --boundary 0 --url http://127.0.0.1:7333
python -B game/qa/echofoil_story.py after --boundary 1 --url http://127.0.0.1:7333
python -B game/qa/echofoil_story_clearance.py --folder .local-check/echofoil-story/r3 --url http://127.0.0.1:7333
python -B game/qa/echofoil_story_check.py archive --out .local-check/echofoil-story/rebuilt
python -B game/qa/echofoil_story_check.py verify
```

The last command checks the committed archive offline. With `game/qa` on the Python module path, `echofoil_story_check.live(url, folder, mode='webgl')` replays the four Cloudbell rows above on a locally installed build. Use separate output folders per site and renderer.

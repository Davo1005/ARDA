# Storyglass route checks

[Main stops](manifest.json) cover 35 story entrances in 24 sectors, each followed by the first option. [Other outcomes](alternates.json) add all 31 remaining first choices. Together they contain 101 pairs of live 568 × 320 WebGL screenshots at 1×. Compare [Opal Viaduct before](before-opal-viaduct-story-1.jpg) and [after](after-opal-viaduct-story-1.jpg), then see where [Map](after-opal-viaduct-story-2.jpg) and [Gate](after-opal-viaduct-story-2-alt1.jpg) lead.

Each record has a fictional `name`, internal `world`, filename `slug`, launch `branch`, button `label`, integer `stage`, full `clue`, visible `choices` in button order and two image basenames. The first choice has index 0 and leads to stage 2 in the main list. Each alternate has a zero-based `choiceIndex`, `choiceLabel` and `sequence` containing the launch and answer labels. [The report](report.json) includes SHA-256 values by image stem and side.

## Findings

The album compares Gatefold and Storyglass with the journal closed. Both Chrome touch tests gave the same layout results using WebGL with regular motion and Canvas with reduced motion. The smaller targets and missed centres in Gatefold were measured before the automated tap could scroll a control into view.

| At 568 × 320 | Gatefold | Storyglass |
| --- | ---: | ---: |
| Main stops with overflow at 1× | 65/70 | 0/70 |
| Main stops with overflow at 2× | 65/70 | 0/70 |
| Alternate outcomes with overflow at 1× | 28/31 | 0/31 |
| Album views with an unobstructed canvas centre | 10/101 | 101/101 |
| Album views with movement instructions fully visible | 8/101 | 101/101 |
| Largest vertical overflow | 176 px | 0 px |

Each run faces north, picks a branch, checks both lens settings on the opening and first result, and returns to the saved entrance. It then restarts that branch for each remaining choice. The alternate photo run selects 1× even when the route opens at 2×. The verifier compares each result with the corresponding control run. It checks character position, yaw, crouch, magnification, clue, control order, focus, control centres, bounds, overlap, text fit and a touch target minimum of 44 CSS px with a half-pixel tolerance. Some 2× views adjust eye height or crouch. Each such pose is compared with the same lens in the previous build. Only the initial headings in Salt Archive and Reedline Conservatory changed.

Three complete runs per build restored the saved entrance after all 198 choices. The WebGL keyboard run used Enter at 1120 × 720. At 900 × 640 in Canvas, the four openings that advertise keys 1–3 gave the same 12 outcomes as their buttons. These probes use N, F, Z and Escape, with F to exit expansion on the second and third visits. An exploratory Gatefold trial using rapid repeated Escape across restarts sometimes closed the entire viewer. [The R3 keyboard check](../README.md#keyboard-restarts) reproduces and fixes this sequence. The automated browser tests cover the first decision and its result on emulated devices.

## Release check

The full closed-journal checks and album use Storyglass R1 on port 7311. R2 on 7312 changed only rules for the open journal and its latest card. The served client and landmark scripts matched byte for byte. The archive includes their digests and the stylesheet diff. All 42 closed-journal states in Cloudbell Conservatory and Saffron Tideworks were replayed on R2. Every measured field matched R1, including both zooms, alternate choices and returns. Animated photo bytes are excluded from this last comparison. The closed-journal comparison applies to R2. R3 changed only keyboard and dialog cancellation handling in `client.js`. See the [keyboard runs](../checks/escape/after.json) for the additional checks.

## Replay

From the repository root, run the offline checks with Python and Pillow.

```powershell
python -B game/qa/storyglass_story_check.py verify
```

Fresh captures also require Python Playwright and Chrome. The commands below assume Gatefold on 5081, R1 on 7311 and R2 on 7312. Use `--url` for other game endpoints and `--first` and `--second` for the release comparison. Archiving replaces the local evidence.

```powershell
$env:PYTHONPATH = (Resolve-Path ../browser-tools).Path + ';game/qa'
foreach ($side in 'before','after') {
    foreach ($layout in 'touch','desktop','fallback') {
        python -B game/qa/storyglass_story.py $side --layout $layout
    }
    python -B game/qa/storyglass_story_alternate.py $side
    python -B game/qa/storyglass_story_keys.py $side
}
python -B game/qa/storyglass_story.py after --layout touch --sectors cloudbell-conservatory saffron-tideworks --url http://127.0.0.1:7312 --folder .local-check/storyglass-story/recheck
python -B game/qa/storyglass_story_patch.py
python -B game/qa/storyglass_story_check.py archive
```

For a shorter installed replay, call `storyglass_story_check.live(url, folder, layout='touch')` with a writable scratch folder. It exercises all six initial decisions in Opal Viaduct. The other layouts are `desktop` and `fallback`.

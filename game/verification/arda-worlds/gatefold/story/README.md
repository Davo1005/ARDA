# Gatefold entrance and return checks

Each of the 24 paired `before-<sector>.jpg` and `after-<sector>.jpg` views shows the first public entrance at 1120 × 720 with WebGL and keyboard controls. Compare [Frostwheel before](before-frostwheel.jpg) and [after](after-frostwheel.jpg) for the change from a blocked view to the medic route. [Rime Ferry](after-rime-ferry.jpg) now opens on the quay beside the channel. The other 22 entrance poses match Wayfinder.

## Route evidence

The driver opens the journal and closes it, faces north, selects 2× and takes every visible story action. It follows one choice per branch before returning, then visits the crossing from each direction and restores the saved entrance each time. Opal Viaduct includes Find the kite, Fly signal and Light span. The final step selects 1× and checks focus on return to the lobby. Saved state means the in-session camera, including height, heading, crouch and zoom.

Each build ran 24 sectors in each of three layouts. The keyboard run used Enter in desktop Chrome. Touch runs used Chrome device emulation with WebGL and regular motion, then Canvas with reduced motion. Rotation covered 320 × 568, 568 × 320 and 844 × 390. Each layout exercised 35 story branches and 48 crossing returns. All 249 returns per build restored the saved pose. Story and crossing poses, labels, clues, frame sizes and control lists matched across builds.

Both touch renderers gave the same results at 568 × 320.

| Observation | Wayfinder | Gatefold |
| --- | ---: | ---: |
| Visible crew signs on arrival | 0/24 | 24/24 |
| Fully visible movement hints | 0/24 | 24/24 |
| Entrances with a missed control centre | 15/24 | 0/24 |
| Entrances with a missed centre while the journal was open | 24/24 | 0/24 |
| Entrance frame height in pixels | 62 | 243 |
| Journal frame height in pixels | 62 | 142–147 |
| Restored entrances with panel overflow | 83/83 | 0/83 |

The visible landscape crew names and messages match the 24 desktop signs. The field journal replaces those signs when open. The verifier checks target centres, bounds, overlap, text overflow, keyboard access, movement hint, canvas and a 44 CSS pixel touch minimum with a half-pixel tolerance. The independently scrolling journal collection is excluded from control counts.

The eight Canvas rotation cases cycle through seven sizes twice with the journal closed and open. Landscape uses 44 px on both sides and 21 px at the bottom. Portrait uses 44 px at the top and 21 px at the bottom. Of 112 samples, 72 had controls outside the safe bounds in Wayfinder and zero in Gatefold. Expanding the view at 568 × 320 previously left the postcard button below 44 px in all eight cases. All eight now pass. The driver also zooms and rotates the expanded view to portrait before returning.

## Remaining issues

The entrance layout ends when the story begins. At 568 × 320, 65 of the 70 sampled story stops in each touch renderer overflow in both builds. All 65 lose the pace button and four direction buttons, and 63 also lose Expand. The five unaffected stops are the first Water tug stop in Breakwater, the first two Glaze Circuit stops and the first two Deliver case stops in Saffron Tideworks.

The clue text is readable. Playwright can scroll a control into view before tapping it, so successful progression alone cannot show that the whole layout fits. Fourteen existing desktop Explore titles retain legacy map labels alongside the fictional crew names. These captures cover Chrome emulation and two stops per story branch.

## Replay

Use the repository root. The offline verification uses Python with Pillow. It reads [report.json](report.json), checks all 48 JPEG digests and the compressed observations, then repeats the comparisons.

```powershell
python -B game/qa/gatefold_story_check.py verify
```

For a fresh recording, use Chrome and Python Playwright. Point each stage to its own published build with `--url` if ports differ. The commands below expect Wayfinder on 5081 and Gatefold on 7310. The archive command replaces the local evidence.

```powershell
$env:PYTHONPATH = (Resolve-Path ../browser-tools).Path + ';game/qa'
foreach ($side in 'before','after') {
    foreach ($layout in 'desktop','touch','fallback') {
        python -B game/qa/gatefold_story.py $side --layout $layout
    }
    python -B game/qa/gatefold_story_rotate.py $side
}
python -B game/qa/gatefold_story_check.py archive
```

For a single Opal Viaduct replay after installation, call `gatefold_story_check.live(url, folder, layout='touch')` with a writable scratch folder. The alternatives are `desktop` and `fallback`.

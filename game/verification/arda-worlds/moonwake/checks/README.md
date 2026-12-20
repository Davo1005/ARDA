# Moonwake regression checks

These checks compare the published Bookcloth and Moonwake builds on the existing routes. The new Explore chapter has its own story checks.

* [Regression results](regression.json) record both server and Reedline revision hashes. Both teams reached cover and traversed the ramps from all 16 seats in each of 24 worlds. All 2,368 bot visits matched down to the tick. The side, mark and opening summaries matched across 3,072 races after counting each world once. All 286 directed paths and 22 guided walks retained their recorded frames.
* [Reedline routes](reedline.json) cover 34,968 samples on 32 approaches. Both teams had their own cover and 53 patrol legs each. Comparing the moving and held views gave no changes across 13,020 actor masks at 640 and 360 pixels wide. The additional 92,160 sight checks cover native torso rays. Visible edges of an opponent can coexist with a blocked torso ray.
* The original bloom story retained text and camera positions for all 44 steps and retries per screen size. At 320 × 568 the image gained 48 CSS pixels of height on 40 checks. Both input modes retained the walk, checkpoint reload, restart and outpost returns. The atlas passed all 72 controls at each size. Both builds started with ambience and steps off and retained user selections.
* [Six inspection cameras](inspection.json) at 1× and 2× measured 288 frames per build at 800 × 450 High. The median rose from 5.9 to 6.3 ms, with p95 at 8.3 ms on both builds.
* [Match replay](replay.json) used the [Dewpoint capture](../../dewpoint/reedline-conservatory.json.gz) with its [layout proof](../../dewpoint/performance.json). Actor IDs matched on all 143 frames. At 16 checkpoints, no world colour, static colour or actor depth masks changed. Across 131 timed frames in three alternating rounds, p95 of the per-frame medians went from 0.90 to 0.95 ms. This measures CPU wall time through WebGL finish. GPU pass timings are separate.

Chrome ran on desktop Intel UHD Graphics 770. Touch used browser emulation. The measurements include scheduling variation and give no physical handset timing. Four additional 90-second Reedline rooms per edition each had two bots using devices. Both editions yielded 57 bot-to-bot impacts in total. The encounter rooms are independent simulations, so repeat counts can vary.

## Reproduce

From the repository root, serve both isolated published packages. The original Bookcloth and Moonwake URLs used ports 5081 and 6898. Use the published builds matching the hashes in the report. The runner takes replacement package paths and URLs. It needs the .NET SDK, Node, Python 3.10+, Playwright, Pillow, NumPy and local Chrome. Keep other graphics work idle during the last two checks.

```powershell
./game/qa/moonwake_regression.ps1 -Before .local-check/bookcloth-release -After .local-check/moonwake-release -Old http://127.0.0.1:5081 -New http://127.0.0.1:6898
```

The [runner](../../../../qa/moonwake_regression.ps1) serializes the commands used for these checks and copies the matching release DLL into the scratch bot runner before testing each package. Logs, comparison images and native records stay under `.local-check/moonwake-regression`. To recheck those inputs and regenerate the four compact reports without playing the tests again, run

```powershell
python -B game/qa/moonwake_regression.py .local-check/moonwake-regression .local-check/moonwake-regression/verified
```

The [validator](../../../../qa/moonwake_regression.py) hashes compact JSON with sorted object keys for route, visit and race summaries. The original checks ran in parallel where independent, then ran timings separately. The sequential wrapper was syntax-checked and its argument expansion tested.

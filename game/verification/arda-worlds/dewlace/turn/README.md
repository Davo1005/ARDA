# Water tug · walking out of the close-up

The public Breakwater camera remains unchanged. [The first trial](../../cobaltshift/framing/README.md) aimed the image independently of the walking camera. On **Face north**, the camera faced north while the rendered view was 9.37° west of north. Both bearings put the compass in its N sector. The next step dropped the correction and rotated the image. Manual zoom after a free turn could also change the displayed heading.

## Two private builds

The first copy uses the original offset. The adjusted copy sets the actual story camera angle at entry and keeps the standard renderer and compass. When the player keeps the initial bearing and zooms, it switches between the two preset views. After a turn, zoom preserves the player's bearing. The eye rises from 0.99 m to 1.33 m over 1.2 m of horizontal distance from the story position using a smooth cubic curve.

| After pressing Face north | Shipped | Original trial | Adjusted |
|---|---:|---:|---:|
| Heading before walking | 0° | −9.37° | 0° |
| Heading on first step | 0° | 0° | 0° |
| Eye height before walking | 0.95 m | 0.99 m | 0.99 m |
| Eye height on first keyboard step | 1.33 m | 1.33 m | 0.9974 m |

These are [measured poses](visits.json) from Chrome at 1120 × 790 with a keyboard and 320 × 568 with emulated touch. The first recorded step covered 0.105 m on the adjusted keyboard run. Step length depends on timing. The adjusted touch reading was 0.9976 m. The first step kept the bearing on both. Both runs restored the starting camera on exit.

| Shipped | Original trial | Adjusted |
|---|---|---|
| ![Shipped postcard](shipped-320-entry.png) | ![First trial](trial-320-entry.png) | ![Adjusted posture](adjusted-320-entry.png) |
| [After walking](shipped-1120-walk.png) | [After walking](trial-1120-walk.png) | [After walking](adjusted-1120-walk.png) |

The test captured 18 actual PNG postcards across entry, free turn and first movement. In each, the image above the footer matched the public canvas pixels at the instant of saving. Turns ended on different frames in the independent runs. Compare the heading before and after zoom within each run.

## Stationary controls

Both copies also repeated the [eight layouts](fixed-poses.json.gz) through both signal entrances. Each matched the 144 recorded story frames, 272 choices and 32 regular crew or atlas poses of the earlier trial. Pose yaw is compared to 14 decimal places to accommodate the final binary digit of the old offset calculation. The projected bounds and control positions matched exactly. The smallest margin was 2.18 CSS px. No rendered script overrides were used in either copy.

## Before adoption

Keep the adjusted build private. Test crouching and jumping while the eye is lowered, a full departure and return through 1.2 m, held movement across zoom changes, and deliberate turns back to the initial angle. Verify collision and compass behaviour at the dock edge. Check the pilot flag on a physical phone and retest the older Water tug camera expectations.

## Repeat

Run the [builder](../../../../qa/dewlace_turn_build.py) from a Dewlace checkout with new scratch directories. Use the usual player server on port 5081. Launch the two copies in separate terminals.

```text
python -B game/qa/dewlace_turn_build.py .local-check/tug-relative
python -B game/qa/dewlace_turn_build.py .local-check/tug-direct --fixed
python .local-check/tug-relative/tools/run_local.py --port 7278 --data-dir .local-check/tug-relative/data
python .local-check/tug-direct/tools/run_local.py --port 7279 --data-dir .local-check/tug-direct/data
```

Run the [check](../../../../qa/dewlace_turn.py) in a separate terminal with Chrome, Pillow and Playwright. The first command records into scratch. Use the second only in a disposable checkout to replace this archive. The last checks the current archive offline.

```text
python -B game/qa/dewlace_turn.py --before http://127.0.0.1:5081 --trial http://127.0.0.1:7278 --adjusted http://127.0.0.1:7279 --sweep --scratch .local-check/tug-repeat/turn-out
python -B game/qa/dewlace_turn.py --seal --scratch .local-check/tug-repeat/turn-out
python -B game/qa/dewlace_turn.py
```

# Breakwater · Water tug close-up

**Use this framing for the next Explore trial.** The shipped 2× view cuts into the cream gauge on all eight screens. The [browser-only lens](lens-1120-tank-ready.jpg) keeps the gauge, paint, two glasses and fish inside the canvas through both paths. The smallest measured margin is 2.18 CSS px. The 44 × 44 expand button remains usable. The regular crew and sector atlas cameras retain their original poses at both zooms.

[Shipped 320 × 568](shipped-320-direct-start.jpg) · [Trial](lens-320-direct-start.jpg) · [Ready](lens-320-tank-ready.jpg) · [Expanded](lens-320-tank-expanded.jpg)

[Shipped 844 × 390](shipped-844-direct-start.jpg) · [Trial](lens-844-direct-start.jpg) · [Ready](lens-844-tank-ready.jpg) · [Expanded](lens-844-tank-expanded.jpg)

## What the browser exercised

The [recorded visits](visits.json.gz) cover five touch layouts and three keyboard layouts in Chrome. The direct route starts with normal motion and a saved 1× view. It selects 1× before Signal tug. The Battery feed entrance uses reduced motion and a saved 2× view. Each route tries Hook and Tank glass, checks both ways back to the timers, raises and lowers the flag twice, uses Replay, selects See timers and returns to the saved pose and zoom. The second trip changes to 1× while the fish is ready. The trial expands and restores the ready view at each size. Ordinary Crew mark and a trip through the journal's sector atlas follow both routes.

The [comparison](comparison.json) covers 96 close-ups, 48 manual wide views, 272 signal choices, 16 exits to the saved view and 32 unchanged crew or atlas controls. The zoom correction applies only to the story camera. The eight starting and eight ready close-ups reproduce the [Brineglass framing trial](../../brineglass/framing/comparison.json) while the manual wide pose retains the original yaw of 0.18952 radians. The browser checks the actual renderer heading, screen bounds of the five sets of vertices and clearance from the expand and grid buttons. The photographs show three sizes. Neither WebGL performance nor physical phone legibility was measured.

## Integration for the next release

This cycle leaves the published game unchanged. The [test driver](../../../../qa/cobaltshift_frames.py) contains the exact edits in `PATCH` and `OUTPUT`. To apply the same behavior to the game later, make these changes together.

1. In the harbor branch of `fieldStory` in `frontline-tour.js`, copy the function's local crew argument immediately before the pump is constructed. Use this single object consistently for the view list, ready flag and See timers link because the choices use object identity. Preserve its regular yaw.

```js
crew = { ...crew, detailHeight: -.34, detailYaw: .026 };
```

2. In `client.js`, inside the existing magnified, stationary detail branch of `renderPose`, add this after the height and crouch choice. Apply the difference between the story angle and the normal crew angle to the rendered pose. At the initial heading this gives 0.026 radians with an eye height of 0.99 m.

```js
if (detail.detailYaw != null) {
  view = { ...view, yaw: pose.yaw + (detail.detailYaw - detail.yaw) };
}
```

3. At the draw call, pass the same heading to the renderer and compass. The third render argument determines the actual view. A rejected pilot changed only the player object, producing plausible projection measurements while the image still clipped the gauge. Retain the original `renderedPose` for the next manual zoom.

```js
const heading = detail?.detailYaw != null ? view.yaw : pose.yaw;
inspectionArena.render(view, [own], heading, now, false);
renderedPose = pose;
renderedAt = now;
updateInspectionHeading(heading);
```

4. Update `sounding_tour_check.py` for the magnified pump pose. The trial's pump renders standing at y = −0.34. Keep its wide value at zero, the Hook error crouched at 2× and the diverted tank at y = 3.13 when magnified. The ordinary Crew mark still crouches in detail. Review the earlier `tuglight_tour.py` camera comparison before reusing it for this intentional change.

## Limits and checks

The bounds exclude the decorative outer bezel. The narrowest starting scene is 71.16 CSS px tall and its dial is only 28.17 px wide. The expanded view helps read the marks. Manual zoom, retries and route exits were exercised at the prescribed story positions. Walking away from the detail point will release the heading offset with the height offset. Check that transition, free turning and postcards on the candidate before adopting it.

The first command checks the archive offline with standard Python. The second repeats the private test on an unmodified Brineglass server using Playwright and Chrome. It rewrites responses only in the test browser. Run the final command once a candidate containing the changes exists, substituting the candidate server address. It checks the actual publication with no request overrides and writes its captures to scratch.

```text
python -B game/qa/cobaltshift_frames.py
python -B game/qa/cobaltshift_frames.py --url http://127.0.0.1:5081
python -B game/qa/cobaltshift_frames.py --candidate http://127.0.0.1:PORT
```

# Breakwater · walking away from the tug

The adjusted camera remains a private trial. Both inputs reproduce the abrupt jump in the public close-up. The trial smooths the walk and jump while keeping the view aligned with the physical camera. It still changes eye height immediately when zoom switches partway through the walk. At the tug it also lowers the crouching eye to **0.61 m**, hiding much of the gauge in portrait.

| Position | Current camera | Private trial |
| --- | --- | --- |
| North at the tug | [320](shipped-320-start.jpg) · [1120](shipped-1120-start.jpg) | [320](trial-320-start.jpg) · [1120](trial-1120-start.jpg) |
| After 1.44 m | [320](shipped-320-away.jpg) · [1120](shipped-1120-away.jpg) | Identical files |
| Crouching at the tug | [320](shipped-320-low.jpg) · [1120](shipped-1120-start.jpg) | [320](trial-320-low.jpg) · [1120](trial-1120-low.jpg) |
| Jump, frame 16 | [1120](shipped-1120-jump.jpg) | [1120](trial-1120-jump.jpg) |
| Turned, 0.768 m out at 2× | [320](shipped-320-mid.jpg) · [1120](shipped-1120-mid.jpg) | [320](trial-320-mid.jpg) · [1120](trial-1120-mid.jpg) |
| Same position at 1× | [320](shipped-320-wide.jpg) · [1120](shipped-1120-wide.jpg) | Identical files |

## Results

The [measurements](walk.json) use metres for positions and millimetres for eye changes. The walk data agree for 1120 × 790 keyboard and 320 × 568 emulated touch.

| Measurement | Current | Trial |
| --- | ---: | ---: |
| First 96 mm step, eye rise | 380 mm | 6.18 mm |
| Maximum standing eye change per 16 ms step | 380 mm | 40.65 mm |
| Final step back to the tug | −380 mm | −6.18 mm |
| Crouched eye at the tug | 950 mm | 610 mm |
| First jump step, keyboard | 426.46 mm | 46.46 mm |
| Change at 0.768 m when switching to 1× | 0 mm | +100.47 mm |
| Change on the way back to 2× | 0 mm | −100.47 mm |

At 2× the trial subtracts up to 340 mm from the physical eye in every stance. The offset fades with a cubic curve over 1.2 m. The jump rises 374.78 mm at its highest sample on both builds. Its eye keeps the full trial offset. The public camera removes the 380 mm framing drop on the first airborne frame. The yaw, heading and compass follow the real SoloCamera in both builds, including the turn and zoom controls.

## Method and limits

The [driver](../../../../qa/copperband_walk.py) records the unmodified SoloCamera and renderer inputs under a Playwright clock in muted Chrome with reduced motion. **Explore Breakwater → Follow the sand** opens Water tug. **Face north** aligns the different entry bearings. The player walks out and back 1.44 m, crouches, walks out and back 1.248 m and stands. Keyboard also uses J to jump. The last pass turns right 0.2944 radians, travels 1.536 m and returns. Zoom is switched at a brief stop 0.768 m along each leg, using Z or the touch button. Each directional hold lasts at least 128 ms to exceed the 125 ms minimum touch step. The saved pose is restored on exit.

[The paired traces](frames.json.gz) contain script hashes and 614 controlled render frames across both builds. All horizontal positions, foot heights and bearings agree after facing north. The 26 photo references share 19 distinct JPEG files. The viewport is emulated. Simultaneous multi-touch during zoom, physical phones, the dock collision edge and re-entering the original preset angle remain outside this test. Before adoption, test a crouch-aware eye offset and a continuous transition across zoom changes.

## Repeat

Run the offline check from the repository root. For a fresh run use Playwright and Chrome with a Copperband publication carrying the original Water tug camera and a separate [adjusted build](../../dewlace/turn/README.md) from the same source using `dewlace_turn_build.py --fixed`. The `shipped` key denotes the original Breakwater behaviour. The captures used the Copperband Salt preview on 7267 and its private camera experiment on 7279. The final Salt knob adjustment is unrelated to this harbour route. Only `seal` replaces the archive.

```sh
python -B game/qa/copperband_walk.py verify
python -B game/qa/copperband_walk.py capture --shipped http://127.0.0.1:7267 --trial http://127.0.0.1:7279 --scratch .local-check/copperband-walk
python -B game/qa/copperband_walk.py seal --scratch .local-check/copperband-walk
```

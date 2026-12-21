# Foldsignal · Gate 07

[Open the offline comparison](index.html) in a browser. Move the slider to compare seven views of Coil Market. In the local game, start [Coil Market](http://127.0.0.1:5081/?world=tokyo), then choose **Explore world → Visit front line → District view**. The folded gold courier bird sits below the scanner. Look for the same fold on the four piers. **Back to route** restores your position.

## Starting elsewhere

Use the [setup instructions](../../../../context/START-HERE.md) and check out this revision to reproduce this specific report. Use Python 3.10 or newer from the repository root. The first check reads the recorded results, images and source files offline. The second also checks the running game.

```powershell
python -I -B game/qa/foldsignal_smoke.py
python tools/run_local.py --port 5081
```

In a second terminal run `python -I -B game/qa/foldsignal_smoke.py --url http://127.0.0.1:5081`. The server binary may differ by build environment. A clean checkout with an empty data directory ran all 24 maps. No database, credentials or machine-specific build is required from the previous computer.

The [release record](release.json) identifies the comparison commit. [Portable source checks](portable.json) and [live story samples](installed.json) cover the new build. The two player addresses served the same package on ports 5081 and 5080. During paired checks 5081 still served Echofoil and 7343 served Foldsignal. Use separate addresses to replay comparisons. Never share a live player database between two copies.

## Evidence

* [Camera pairs](market/frames.json) cover ten views of Gate 07 and one sky in each of the other 23 worlds per renderer. Both renderers preserved the selected train windows and address on the two straight approaches. Small-screen checks used browser emulation. The [atlas](atlas.json) keeps the same 72 viewpoints. Only two current photographs changed.
* [Routes and rendering](checks/README.md) cover both sides, opponents in motion, sightlines, starts, crossings, bots, audio choices and opening play. The new signs add 261 faces. The matched Coil camera pass added 29,472 submitted vertices and seven ranges at the same draw count.
* [Glaze Circuit](render/README.md) took 42.90 ms from closing Explore through the first controlled lobby frame, down from 193.70 ms. Immediate re-entry took 14.90 ms longer in that run. The difference varied on repeat. These are local browser timings.
* [Sixty journeys](story/README.md) test 39 overlapping repeat and replay cases, both timed arrivals and the history limit. Checks at 559 and 560 CSS pixels used emulated touch.

To repeat the camera pairs with Chrome, Python Playwright and Pillow, run `python -B game/qa/foldsignal_market.py http://127.0.0.1:5081 http://127.0.0.1:7343 .local-check/market-pairs` using the old and new addresses respectively. The [guide test](../../../qa/foldsignal_guide.py) opens the archive at five widths. See the three reports above for their separate repeat commands.

## Next checks

Retest both approaches after the planned movement changes. Include sprint, crouch, knife, jump and braking on the ramps. Retain the [city queue](../../../../tasks/engineering/city-exploration.md#next-in-line) for the remaining rendering, touch and exploration work. Test real touch devices and rapid re-entry on another GPU when available.

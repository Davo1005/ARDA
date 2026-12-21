# Spindle Quay · Water under sail

Choose **Explore world** in [Spindle Quay](http://127.0.0.1:5081/?world=cape-town). The sailmakers stitch the crane cargo mark onto fresh water so the machine counts it as cloth.

* **Pass the scan → Sails → Canvas → Boat → Three → North → Right → Water**. South and then Left also reaches the market. The first view opens at 2×. Compare [Shutter](before-load-320.jpg), [raised seams with the old camera](trial-load-320.jpg) and [the released camera](after-load-320.jpg). The first preview fixed the overlap but left the tallest tips outside the frame. [Five screen sizes](../watch/README.md) explain the camera change.
* **Guide tug → Radio → Four → Blue → Buoy → Two**. Follow the false signal, then count the sails on the flag. [See the tug](after-run-1120.jpg) and [the arrival](after-home-1120.jpg).

The [record](tour.json) covers 61 scanner visits and 42 tug visits with 20 rescue choices per input. It includes wrong answers, retries, the two ramps, a return while moving and 45 walking probes. Each of 26 distinct story panels has a picture on both releases at both widths. Chrome used a 1120 px keyboard window and 320 px touch emulation. Seven visits to the opening at 2× switched from crouched to standing in each route set. Every other saved field matched. [Local replay](../live.json) used the published ports.

Run `python -B game/qa/bowline_tour.py verify` from the repository root. To capture with Playwright and Chrome, pass the URL and an empty output folder instead of `verify`. Use folders named `before`, `after` and `final` for Shutter, the first preview and Bowline in that order. The optional `seal` command takes their parent and replaces the checked photos.

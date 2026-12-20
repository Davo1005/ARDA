# Sunletter · From the listening dish to the reply

[Return to the Armenian viewer](../index.html) · [Controls and photo hashes](tour.json) · [All decisions and poses](steps.json.gz)

**Explore world → Send a letter → Follow trail → Find mirrors**. The new sign is on the cabinet end. All three icons are equal. To solve the next step, inspect the wax on the actual mirrors. The sealed letter is on the centre mirror. Start at ten, turn through eleven and twelve to one and send the signal. The radio reports the outcome.

| Screen | Keyboard 1120 × 790 | Touch 320 × 568 |
|---|---|---|
| Mirror lane | [Before](before-sunletter-1120-lane.jpg) · [After](after-sunletter-1120-lane.jpg) | [Before](before-sunletter-320-lane.jpg) · [After](after-sunletter-320-lane.jpg) |
| Mirror crates | [Before](before-sunletter-1120-wax.jpg) · [After](after-sunletter-1120-wax.jpg) | [Before](before-sunletter-320-wax.jpg) · [After](after-sunletter-320-wax.jpg) |
| Mirror at one | [Before](before-sunletter-1120-aim1.jpg) · [After](after-sunletter-1120-aim1.jpg) | [Before](before-sunletter-320-aim1.jpg) · [After](after-sunletter-320-aim1.jpg) |
| Reply | [Before](before-sunletter-1120-clear.jpg) · [After](after-sunletter-1120-clear.jpg) | [Before](before-sunletter-320-clear.jpg) · [After](after-sunletter-320-clear.jpg) |

Each run covers 56 actions. These include the wrong mirror and retry, all twelve hours, all eleven blocked orientations, a successful send, the reply, a reduced-motion run, a manual change of zoom, and exit and re-entry. Comparisons check clues, available controls, badge and stage, position, zoom, crouch status, aim and walking clearance. The largest heading difference between publications was less than 6 × 10⁻¹⁷ radians. The saved viewports use ordinary motion, so snow and focus highlights can vary.

For a new comparison run [sunletter_tour_check.py](../../../../qa/sunletter_tour_check.py) against each server. Pass the two output directories to [goldtrace_tour.py](../../../../qa/goldtrace_tour.py) with `--before`, `--after` and a fresh `--out`. Running the latter without arguments verifies this archive locally.

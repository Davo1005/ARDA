# The lighthouse turn

Compare [step 149 before](before-webgl-149.webp) with [step 149 after](after-webgl-149.webp). At 148 both shoulders point the same way. On the next step the original body turns 87.1° while the new one turns 6°. By [step 164](after-webgl-164.webp) the headings agree again.

The [native replay](../../../../qa/wakebend_turn.cs) follows 32 solo approaches at 60 Hz. For each step [the tape](records.json.gz) holds x, y, z, authoritative yaw, visible yaw in radians, distance travelled and wall contact sequence. Only visible yaw can differ. The test also samples 6,845 angle and time combinations. The [actual room checks](../checks/README.md) cover acquisition, repeated reads, mode changes between fixtures and respawns.

The camera stands at (−13.8, 6.3) and tracks A6 on mark A. Each pair uses the same time, player location, camera and game renderer. The [18 pairs](turns.json) use WebGL and Canvas at 640 × 360. The empty background matches at every step. The complete frames match at 148 and 164 in both renderers. These are staged views of recorded movement, without an opponent in the walking simulation.

Run `python -B game/qa/wakebend_turn.py verify` from the root. To regenerate in a disposable checkout, publish Claylight and Wakebend to separate folders and serve each on a distinct port. Install Playwright, Pillow and Chrome. Supply both publication folders and their corresponding URLs to [the capture driver](../../../../qa/wakebend_turn.py).

```powershell
python -B game/qa/wakebend_turn.py capture --before .local-check/claylight-live --after .local-check/wakebend-live --old http://127.0.0.1:7288 --new http://127.0.0.1:7299
```

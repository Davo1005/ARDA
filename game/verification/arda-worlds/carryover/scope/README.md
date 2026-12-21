# Rosevault · 3× scope and weapon transitions

[WebGL observations](result.json) · [Software observations](software/result.json)

| Chrome rendering path | Motion preference | Sniper | Right mouse held | First accepted shot | Switch to rifle |
|---|---|---|---|---|---|
| WebGL | Normal | [Open](normal-open.jpg) | [3×](normal-aim.jpg) | [Shot](normal-shot.jpg) | [Rifle](normal-switched.jpg) |
| WebGL | Reduced | [Open](reduced-open.jpg) | [3×](reduced-aim.jpg) | [Shot](reduced-shot.jpg) | [Rifle](reduced-switched.jpg) |
| Software | Normal | [Open](software/normal-open.jpg) | [3×](software/normal-aim.jpg) | [Shot](software/normal-shot.jpg) | [Rifle](software/normal-switched.jpg) |
| Software | Reduced | [Open](software/reduced-open.jpg) | [3×](software/reduced-aim.jpg) | [Shot](software/reduced-shot.jpg) | [Rifle](software/reduced-switched.jpg) |

Each run opened two isolated Chrome profiles on the [private server ZIP](../../dispatchcheck/package/verification.json). A local SMTP listener received the account confirmations. No public service or physical GPU measurement was involved.

* Both players observed the sniper selection in slot 27. Holding the right mouse button changed focal length from 630 to 1,890 pixels at unchanged yaw. The scope crosshair met at (588, 252) on a 1,176 × 504 canvas. No weapon sprite drew over the scope.
* Releasing the mouse, switching to slot 19, pressing Escape and returning to play all restored the original projection. Closing the active socket while scoped left a reserved seat. Reclaiming it preserved the match, team and weapon with the scope closed.
* A Space press while aiming cost exactly one cartridge in each pass. Both clients observed five to four remaining, then four to three. The first frame of the accepted shot had a 0.294 motion offset in normal mode and zero with reduced motion. The first rifle frame after switching showed a −0.12 radian tilt in normal mode and zero with reduced motion.
* The test observes actual projection arguments, canvas strokes, transforms and accepted WebSocket state. The pictures come from those rendered frames. Chrome emulates the CSS motion preference and uses a muted audio output.

## Repeat

Check the saved report offline from the repository root with Python 3.10 or newer. To play both runs, install Chrome, Playwright for Python and ASP.NET Core Runtime 10. Use the directory containing the internal ZIP and verification.json. Choose new output folders for each run.

~~~powershell
python -I -B game/qa/carryover_scope.py
$server = '../ARDA-Verified-6a44cd7/internal-server'
python -B game/qa/carryover_scope.py --server $server --out .local-check/carry-scope/webgl
python -B game/qa/carryover_scope.py --server $server --out .local-check/carry-scope/software --software
~~~

# Stride · movement and handling

[Open Coil Market](http://127.0.0.1:5081/?world=tokyo). In a live match try **Shift + W**, tap **K** and then hold **C**. Crouching takes priority. Jump with **J**. If a system reserves Ctrl shortcuts, use C. Press **1** for the default rifle, **Space** to fire and **R** to reload. Switch away to cancel and revisit that magazine. The aim and hit calculation stays on the server. The camera takes 100 ms to change stance.

[Two Chrome profiles](match/match.json) saw the same live sprint, crouch, jump, one landing, interruption, completed reload and released controls over local WebSockets. A second jump during flight gave no extra landing. One shot and one completed reload changed the reserve from 24 to 23. The temporary test profiles used isolated local mail.

| Crouching | Reloading |
|---|---|
| ![Crouching](match/crouch.png) | ![Reloading](match/reload.png) |

* [Native and map tests](movement/README.md) cover all 24 maps. The six pre-existing pursuit contacts still need review. The travel fraction at a drop uses the swept axis distance. The measured exact agreement at a constant speed does not guarantee exact correspondence for every accelerating diagonal crossing.
* [Handling comparison](handling/README.md) covers six recoil curves, all 17 firearms, four knives, reduced motion, invalidation across slots, audio and the scope. The foreground grip moves as a unit. Detailed finger, magazine and third-person animation are separate work.
* [Package checks](release.json) cover a fresh 1,324-file input export, 1,242 web assets and 1,150 HTTP comparisons per local port. The 24 map revisions matched Foldsignal. There is no public deployment in this checkpoint.

## Reproduce this revision

From the root of the matching Git checkout run the commands below with Python 3.10+, Node 22+ and the .NET 10 SDK. The optional HTTP check requires a running copy. An HTTP check alone cannot identify the running DLL. The archived native report records the assembly tested here.

```powershell
python -I -B game/qa/stride_smoke.py
node game/qa/stride_camera.mjs
python -I -B game/qa/stride_smoke.py --url http://127.0.0.1:5081
python -I -B game/qa/verify_web_package.py --commit HEAD --checkpoint stride
```

To replay the match, use two fresh profiles with Playwright and Chrome on a disposable server, for example `python tools/run_local.py --port 7351 --data-dir .local-check/stride-test-data`, then `python -B game/qa/stride_match.py http://127.0.0.1:7351 .local-check/stride-match`. The script registers temporary users on that server. See the [release tracker](../../../../tasks/engineering/release-dec24.md) for remaining work.

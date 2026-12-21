# Two seats after a broken connection

[Before disconnection](before.jpg) · [After both players returned](after.jpg) · [Recorded checks](result.json)

Two isolated Chrome profiles joined the same Rosevault 1v1 room on the [internal server ZIP](../../dispatchcheck/package/verification.json). A disposable loopback SMTP listener accepted the two signups. No mail left the test machine. The opening was absent in both profiles.

* The first player left the mix at 65% with ambience and footsteps off. Walking produced no environmental sources or steps. The second player opted into both at 40%. A Web Audio analyser detected a signal after each return. Each player received one shot cue at their own gain. Chrome output was muted for this test. Physical speakers and external network conditions remain untested.
* The second player lost the socket while holding Shift and W, then returned without releasing either key. The other client saw a reserved seat and the same player on return. The `braking` rows pair elapsed server milliseconds with displacement in micrometres from the first returned snapshot. Ground braking from 8.4 units/s at 60 units/s² allows up to 0.588 m before weapon scaling. Displacement reached 0.154 m at 83 ms in the saved run and stayed at that value through 1,037 ms. No sprint, crouch or shot was replayed.
* The second player crouched and fired, then reloaded the page during weapon reload. The first player also reloaded the page while that seat was reserved. Both players returned in reverse order using keyboard and pointer. Their teams, match and round persisted. The interrupted reload left 11/24. An explicit reload reached 12/23 and the second player sprinted with the knife.

The `checks` rows list volume, mute, ambience and steps in host and guest order. The `mixes` rows give gain percent, ambient source count and whether the environment graph was active. Account, proof and seat identifiers are omitted. The WebSocket observer forwards normal traffic. The audio observer captures the object during its own activation and restores the original method.

## Repeat from the repository root

Use Python 3.10+ to check saved evidence. For the browser test use Chrome, Playwright for Python, ASP.NET Core Runtime 10 and a fresh output directory. Pass the trusted directory containing the ZIP and its verification.json.

~~~powershell
python -I -B game/qa/lastseat_browser.py
python -B game/qa/lastseat_browser.py --server ../ARDA-Verified-6a44cd7/internal-server --out .local-check/lastseat-browser/fresh
~~~

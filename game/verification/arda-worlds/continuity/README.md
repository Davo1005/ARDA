# Continuity · December 21

[Compare the views offline](index.html) · [Release plan](../../../../tasks/engineering/release-dec24.md) · [Previous preview](../roundtrip/README.md)

| Reserved seat | After the player returns |
| --- | --- |
| ![Waiting for return](interval/after-reserved.jpg) | ![Next round enabled](interval/after-restored.jpg) |

A player lost their connection between rounds. Previously, pressing Enter could erase the score and start a different match. The server now keeps an unfinished series during the 30-second reservation and rejects early restart requests. The result card tells the other players when they can proceed. On expiry the remaining player can start over. Completed matches and voluntary departures keep their existing rules.

* [Two-browser comparison](interval/README.md) includes a natural 90-second Zone Control draw and a separate expiry. The same assembly also handled eight mid-reload returns across two 8v8 rooms. No stored account data was used.
* [Ranked 5v5](ranked/README.md) covered three matches, a final draw that decided the series, a return between rounds and direct early restart attempts. Both teams saw all results. Ten profiles retained the correct ratings and 75 XP across the three completed series.
* [Reload visibility](pose/README.md) now covers all 17 firearms. The two hands holding a rifle rotate together about the shoulder line. A sidearm uses the firing arm. Reduced motion and obstruction controls stayed stable. This is a visual cue only. The paired microtest recorded a small CPU increase during the pose. Physical GPU and handset timing remain open.
* [Repeat results](regression.json) cover the 17-checkpoint Casual and Gun Game sequence and reverse switch after the changes. [Movement](../stride/movement/movement.json) and [chase](../roundtrip/chase/chase.json) results matched after checking the candidate assembly and binding each record to its own map version. The shared renderer participates in the 11 city revisions. The 13 archive identifiers stayed fixed. No geometry, saved walk, story, audio setting or weapon rule changed.

Across 24 sectors we checked both teams' 384 starts, 3,840 jumps, 1,920 ramp crossings, 150 cover positions, 3,072 opening races, 2,368 bot visits, 384 pursuits and 2,211,840 moving visibility samples. All 22 walks kept their 76 stops and 98 saved states. In 30 room simulations the same four brief contacts cleared. Details of the prior trials are linked above.

## Windows preview

[Archive, account rollback and replay tests](distribution/README.md) refer to the private December 21 build. Check the original archive from the updated checkout with `python -I -B game/qa/continuity_smoke.py --archive PATH/ARDA-local-web-140e57604df5.zip`.

## Reproduce

From the repository root run the first three checks offline with Python 3.10 or newer. To compare live versions start the game using `python tools/run_local.py --port 5081` in another terminal. See [the clean checkout record](portable.json), [assembly, map and evidence hashes](release.json) and the individual reports for full browser requirements.

```text
python -I -B game/qa/continuity_smoke.py
python -I -B game/qa/continuity_ranked_verify.py
python -I -B game/qa/continuity_pose.py
python -I -B game/qa/continuity_smoke.py --url http://127.0.0.1:5081
```

For the native tests use clean Windows publications and the .NET 10 SDK. The first command takes the Foldsignal baseline and the new build. The second takes Roundtrip and the same candidate. Keep publications and test outputs in separate folders.

```text
python -B game/qa/stride_movement.py FOLDSIGNAL AFTER scratch/movement --candidate-release game/verification/arda-worlds/continuity/release.json
python -B game/qa/continuity_routes.py ROUNDTRIP AFTER scratch/pursuit
```

Windows loopback only. A server outage or internet packet loss can exceed the reservation window. Public delivery remains pending [content evidence](../roundtrip/distribution/permissions.md), hosting, mail and external checks.

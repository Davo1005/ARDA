# Roundtrip · December 21 local build

[Compare five views offline](index.html) · [Reproduce movement](../stride/movement/README.md) · [Prior gun tests](../trigger/README.md) · [Release tracker](../../../../tasks/engineering/release-dec24.md)

| Before · Rosevault | After · same shot at 105 ms |
| --- | --- |
| ![Large flash across the sight](effects/before-rosevault-scope.jpg) | ![Fine trace leaving the crosshair visible](effects/after-rosevault-scope.jpg) |

* [Two players](series/README.md) completed a 90-second Casual game, played again, finished Gun Game, replayed and returned to Casual. The HUD shows the current stage in Gun Game and offers **Play again** on completion. Starting a match clears the last shot delay. Reload, switching equipment and respawning preserve the existing rules.
* [Shot feedback](effects/README.md) keeps nearby traces and rings small in both renderers. A confirmed shot plays one matching contact cue. Default ambience and footsteps remained silent. Browser events verified the saved choices. No speaker listening test was performed.
* [Network measurements](network/README.md) cover a full game with 16 independent loopback connections, three shorter trials, mixed compression support and a separate Chrome run with 15 bots. A 90.1% reduction in transferred bytes cost 81.4% more server CPU time in this timed sample.
* [Bot checks](chase/README.md) covered 384 pursuits and 30 simulated rounds across all 24 maps. All six earlier contacts cleared. Geometry and map revisions stayed fixed.
* [Repeated checks](movement.json) matched the earlier [movement results](../stride/movement/movement.json) and [firearm matrix](../trigger/combat/combat.json) apart from the candidate assembly. Both teams passed 3,840 spawn jumps and 1,920 ramp crossings in total. The [clean build](portable.json) and [manifest](release.json) record the sources and files tested.

* [Ranked 5v5](ranked/README.md) completed three natural draws before replay and a return to Casual. [Zone Control and Relay Run](distribution/modes.md) passed twelve native rounds on the development build and again on the extracted package.
* [Private Windows ZIP](distribution/README.md) includes the local trailer. [Public distribution evidence](distribution/permissions.md) remains open.

## Reproduce

From a clean checkout, run the first command with Python 3.10 or newer. For the live comparison, start the game with the .NET 10 SDK in another terminal using `python tools/run_local.py --port 5081`. The browser experiments and native simulations have separate requirements in the linked reports.

```text
python -I -B game/qa/roundtrip_smoke.py
python -I -B game/qa/roundtrip_smoke.py --url http://127.0.0.1:5081
python -I -B game/qa/roundtrip_series.py verify
python -I -B game/qa/roundtrip_ranked_verify.py
python -B game/qa/roundtrip_effects.py verify
python -I -B game/qa/verify_web_package.py --commit HEAD --checkpoint roundtrip
```

Windows loopback testing only. Public distribution remains on hold pending content review, configuration and external checks. Test all modes on the final frozen build. Keep the local account store private.

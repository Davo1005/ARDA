# ARDA · Lobby and match entry · 21 December 2026

[Compare 12 pairs of screenshots](index.html) · [Before](old/results.json) · [After](new/results.json) · [Versioned assets](release.json)

## What changed

A guest choosing 2v2 in Casual could visit Ranked, open the account page and return to find Casual set to 5v5. Relay Run and Zone Control could replace Coil Market with Opal Viaduct. An existing room could replace the guest's own setup. The account draft now saves personal settings and the archive toggle. On return the lobby looks up the room and applies its current restrictions. Ranked still requires 5v5. Guests without a wallet see the starter weapon's base finish. Phone controls have larger tap targets.

## Rehearsal

* Chrome ran all five mode returns at 1280 × 800 with a keyboard and at 390 × 844 and 320 × 640 with touch emulation. All 15 recovered the original settings. The test uses native select controls via Playwright. The [previous build](../gunmetal/player.json) lost a size, world or archive choice in every case.
* Two verified browser accounts alternated hosting with keyboard and touch. Casual, Zone Control, Relay Run and Gun Game started 1v1. Eight additional verified socket clients filled Ranked to 5v5. Every client reported the active match with equal teams. Clearing the Zone Control code after an account visit restored a guest's 8v8 Gun Game in Coalclay.
* [Audio](audio.json) covered 24 states on the candidate client in isolated profiles, including fresh silent ambience and steps, independent toggles, saved volume, mute and return. Browser output was muted. These checks measure game state and cues.
* [Weapon switches](switches.json) exercised all 420 distinct ordered pairs of 21 slots for three models on two teams. The renderer produced identical results for both builds over 2,520 returns and 22,680 samples. [Third-person views](baseline/poses.json) and [pose cache](baseline/cache.json) ran on the preceding player package, including 84 visible, 68 reduced-motion and eight blocked cases, 50 timelines and 2,772 combinations of model, team, slot, finish and mark.
* [Movement, cover and bots](baseline/worlds.json) ran on the preceding package before the lobby edit. Both teams on 24 maps had 384 unexposed starts. The run covered 150 cover checks, 3,072 opening races, 2,211,840 moving visibility samples, ten schedules, 384 pursuits and 30 bot rounds. First-second travel from rest was 5.40 m walking, 7.224 m sprinting, 2.85 m crouched and 8.524 m sprinting with a knife. Coalclay had 49 cyan arrivals first on deck, 78 amber and one tie. Review that difference on the frozen build.
* Only `wwwroot/client.js` and `wwwroot/assets/arda/main-menu/panorama.css` changed in the game since `b485f705bfde`. C# and renderer sources match. Repeat combat, near-wall views, performance and device checks on the release candidate.

## Windows builds

The [local player](player.json) served all 1,249 assets. Both live loopback ports matched the full inventory. The [internal server](internal-server.json) served 1,244 assets, omitting five film files. Its separate loopback mail and two-player Yerevan trial covered code and link verification, sign-in, crouch, fire, reload and knife sprint. The .NET workload advisory did not prevent either build. The ZIP files stay outside Git. Public hosting, real mail, external players and physical phones remain unverified.

Run from the repository root with Python 3.10 or later. Omit the port for an offline source check. The earlier `safestop_smoke.py` checks a pinned client digest and passes in the previous `b485f705bfde` checkout.

```powershell
python -I -B game/qa/frontdoor_check.py --port 5081
```

Use the .NET 10 SDK, Git, Node 24, Chrome and Python Playwright for a full rehearsal. Use fresh output directories. Extract the local player ZIP into `.local-check/frontdoor-player` so it directly contains `wwwroot`. For the comparison run, use the preceding player with `--reference` and a separate output folder.

```powershell
python -I -B game/qa/verify_web_package.py --commit 710417af70436207ff861a99e417a807d7df3d49 --checkpoint frontdoor --out .local-check/frontdoor-rebuild
python -B game/qa/dispatch_stage.py --commit 710417af70436207ff861a99e417a807d7df3d49 --checkpoint frontdoor --out .local-check/frontdoor-private
python -B game/qa/frontdoor_lobby.py .local-check/frontdoor-player .local-check/frontdoor-browser
node game/qa/frontdoor_switches.mjs .local-check/frontdoor-player .local-check/frontdoor-switches.json
```

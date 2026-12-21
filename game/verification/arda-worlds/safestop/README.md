# Safestop · December 21 private preview

[Explore a measured crossing and compare the controls](index.html) · [Two-room performance](rooms/README.md) · [Audio checks](audio/README.md) · [Release plan](../../../../tasks/engineering/release-dec24.md)

## The player's controls

Two independent Chrome profiles played Casual in Switchyard. A test observer held messages in order on one client. The other client continued to read the server normally. We ran the same gestures on [Continuity](controls/before.json) and [Safestop](controls/after.json).

| Event | Before | After |
| --- | --- | --- |
| Key releases, jump and fire delayed by 1.19 s | Sprint persisted, then the old jump and shot ran | Sprint stopped, jump and shot ignored |
| Incoming state held for 1.13 s | Motion stayed active | Held controls cleared and a delay hint appeared |
| First 760 ms after delivery resumed | Three extra rounds fired | No additional shots |
| Normal 100 ms inbound delay | Crouch and automatic fire worked | Crouch and automatic fire worked |

| While waiting | After the change |
| --- | --- |
| ![Prior control hint](controls/before-pause.jpg) | ![Delayed connection warning](controls/after-pause.jpg) |

The web player echoes the room's own time with movement, jump and pulse commands. It refreshes held movement or crouch every 160 ms. After 500 ms without a state it clears movement, trigger and scope. Press again after updates resume. The server accepts inputs up to and including 650 ms old. It rejects late actions from a prior round, future timestamps and older samples. A held action expires from the **sample time**, even if a packet reached the server later. Existing clients that send no time field keep the earlier behaviour. [Both teams on all 24 maps](controls/clock.json) exercised the time boundary, continuous renewal and a restart using a controlled room clock.

## Remote movement

An interrupted feed can hide an entire turn. After at least 500 ms between observations, the view places the remote character at the received position for the first 50 ms of updates. Ordinary movement still blends across a 50 ms tick. A long gap can cause a visible position correction. Server hit detection and collision geometry are unchanged.

The replay covers both spawn orders, 16 positions and 24 sectors at 20 Hz. We sampled horizontal interpolation at quarter, half and three-quarter distance for every eligible pair. A crossing here means a sampled centre lay over 2 mm inside a block taller than both endpoints. This is a visual test, independent of the server's player radius. It does not measure all possible routes.

| Missing updates | Segments | Prior crossings | Current crossings |
| --- | ---: | ---: | ---: |
| None | 91,392 | 0 | 0 |
| 250 ms | 87,552 | 0 | 0 |
| 650 ms | 81,408 | 0 | 0 |
| 1,200 ms | 72,960 | 278 in 11 sectors | 0 |

[Before](controls/motion-before.json) · [After](controls/motion-after.json) · [One measured turn](controls/corner.json). For both long gaps we also delivered the missing states in a 1 ms batch and checked the final position at the end of that batch.

## Other release checks

* [Saved sound settings](audio/README.md) apply to the current browser profile. Clicking Return to game, Resume controls or Return to play activates audio for the saved choices. Fresh profiles keep the background and steps silent. Monitoring used the Web Audio graph on isolated Chrome instances.
* [Regression record](regression.json) includes 17 Casual and Gun Game checkpoints, a held burst, reload interruptions and the earlier 8v8 reconnect test. The [Ranked return](controls/ranked.json) retained the lead when a player rejoined and recorded one final result for the ten original seats. Movement, pursuit, cover, visibility and walk records matched [the previous release](../continuity/README.md) on all 24 maps.
* Candidate R2 added the audio gestures. R3 restored the five-argument movement method used by older compiled tests. This corrected a failed baseline run. R4 added the remote position correction only. R3 and R4 have byte-identical server assemblies and client.js. The final browser interruption checks and motion replays use R4. The clean export used 1,326 tracked inputs and checked 1,243 original web assets.
* [Simultaneous room load](rooms/README.md) includes one-room and two-room trials. The [eight interleaved windows](rooms/order/README.md) delivered all 2,560 accepted shots. With two 8v8 rooms, Safestop averaged 3.14 logical cores and Continuity 3.19. The initial CPU difference did not recur. The 95th percentile for the final observer to see a shot was 35.0 ms on Safestop and 34.8 ms on Continuity. Profile the intended host under sustained load before deciding its room capacity. No external WSS, mobile hardware or production email checks were performed. [Public distribution evidence](../roundtrip/distribution/permissions.md) remains open.

## Windows local preview

See the [archive digest, backup and replay checks](distribution/README.md). Verify an original copy with `python -I -B game/qa/safestop_smoke.py --archive PATH/ARDA-local-web-004126bc74cd.zip`. The package is for local testing only.

## Repeat

From this release checkout run the following commands with Python 3.10 or newer. For the last command start `python tools/run_local.py --port 5081` in another terminal with the .NET 10 SDK available.

```text
python -I -B game/qa/safestop_smoke.py
python -I -B game/qa/safestop_rooms_verify.py
python -I -B game/qa/safestop_order_verify.py
python -B game/qa/safestop_audio.py
python -I -B game/qa/safestop_smoke.py --url http://127.0.0.1:5081
```

Use separate Windows publications, the .NET 10 SDK, Node with ES modules and fetch, Python Playwright, Chrome, psutil and websockets 15.0.1 for fresh measurements. BEFORE is Continuity and AFTER is Safestop. Keep all temporary profiles separate from player accounts.

```text
python -B game/qa/safestop_browser.py BEFORE scratch/browser before
python -B game/qa/safestop_browser.py AFTER scratch/browser after
python -B game/qa/stride_movement.py FOLDSIGNAL AFTER scratch/moves --candidate-release game/verification/arda-worlds/safestop/release.json
python -B game/qa/roundtrip_chase.py BEFORE AFTER scratch/chases
node game/qa/safestop_interpolation.mjs AFTER scratch/moves/after-directions.json scratch/motion.json http://127.0.0.1:5081 after
```

Repeat the movement command with BEFORE, the Continuity release manifest and a separate output folder to produce the earlier tape. Use that build's recording and the word `before` in the replay command. Both versions share all 24 map revisions. For the clock test, point the first line at the current publication.

```powershell
$pub = (Resolve-Path -LiteralPath '.local-check/safestop-r4').Path
$out = Join-Path $PWD '.local-check/safestop-clock'
dotnet build game/qa/SafestopChecks/SafestopChecks.csproj -c Release --artifacts-path "$out/art" -o "$out/bin" "-p:GameDir=$pub"
if ($LASTEXITCODE -ne 0) { throw 'Could not build input checks' }
dotnet "$out/bin/BotNavigationChecks.dll" $pub "$out/clock.json"
```

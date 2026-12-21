# Safestop · Sound after returning to a match

**The saved choices survived. The sounds did not start again.** In Continuity R3 the player could select **Return to game** after a reload and see both sound options checked. The browser had no game audio context until the next arena input. Safestop R2 uses the return gesture to activate the game audio. The same applies to **Resume controls** and the field manual’s **Return to play**.

| 1v1 in Coil Market | Continuity R3 | Safestop R2 |
| --- | --- | --- |
| First return after reloading, before any input in the arena | ![Earlier returned view](before-seat.jpg) | ![New returned view](after-seat.jpg) |
| First remote shot at 40% volume | No cue | One cue at 40% |
| Environment sources and master signal | 0, silent | 3, nonzero |
| Resume controls after a suspended context | Suspended, no cue | Running, one cue |
| Return to play after a suspended context | Suspended, no cue | Running, one cue |
| Keyboard return with footsteps only | No cue | One cue at 30%, no background sources |

These are live camera frames without the room and account overlays. Each run includes a short walk. The camera positions can differ slightly. The table reports the audio checks separately.

## Player choices

| First visit | After choosing 40% and enabling both options, then reloading |
| --- | --- |
| ![Initial settings](before-initial.jpg) | ![Saved choices restored](after-restored.jpg) |

- Fresh browser profiles started at 65% with weather and personal footsteps disabled. In separate profiles the peer kept those defaults throughout the test.
- The lobby controls, field manual and actual audio object agreed. Muting at 70% survived a reload. Both mute and zero volume suppressed the next remote pulse and kept the master signal silent.
- With footsteps alone, walking advanced the step counter with no background sources. With weather alone, walking produced no steps. A socket interruption and an explicit leave both removed all environment nodes. An ordinary return in the same document already worked.
- Signing out and creating another temporary account in the same browser profile retained its last mix, 50% with weather on and steps off. Storage is local to the browser profile and origin. Cross-device account sync was outside this check.

## Reproduction and limits

The comparison used Continuity R3 and Safestop R2 packages in separate loopback servers with disposable accounts and local verification mail. Safestop R3 has matching SHA-256 values for `client.js`, `game-audio.js` and `sector-audio.js`. R2 was the tested package.

Chrome ran with process audio muted. The harness exposes a reference to the actual game audio instance in the browser response and observes the room state. It sends real UI inputs and waits for both clients to receive a shot. A passive Web Audio analyser samples the game's master gain in the return, mute, zero and weather-only checks. No device settings or microphone are involved. The suspended-context cases deliberately suspend only the test page’s AudioContext. A socket interruption uses an empty WebSocket close. No physical audio-device failure or operating-system lock was tested.

[Scrubbed checkpoints and digests](checks.json) list the column order in `fields`. Pulse values give the selected game volume in percent for the observed remote cue. An empty array means a shot was received without a cue. Null means no shot comparison at that checkpoint. `stride` is a counter within an environment session and may reset on interruption.

Run the first command from the repository root for offline verification. The remaining commands repeat the live comparison and regenerate this evidence using .NET 10, Chrome and the existing Python browser tools.

```powershell
python -B game/qa/safestop_audio.py
$env:PYTHONPATH = (Resolve-Path ../browser-tools).Path
python -B game/qa/safestop_audio.py --pair .local-check/continuity-r3 .local-check/safestop-r2
```

# Salt Archive • live emitter calls

Two new 8v8 Gun Game rooms repeated [Springseal's route](../../springseal/README.md) with one keyboard player and 15 bots. Their earlier seven between-frame builds had no stack traces. These two fresh tabs recorded **eight** and identified the same path on every miss.

`applyState → LongEmitterFeedback.update → acceptShot → tipAt → longEmitterTip → rigFor`

The shot effect asks for the muzzle position. On the first such request for each team and loadout the game built the rig synchronously, even for players who contributed no measurable pixels in that interval. Each room built both slot 19 rigs during frame zero and both teams' slots 18 and 33 between renders. The 73 other accepted shots recorded no builds.

| Probe | Calls | Median ms | Range ms |
|---|---:|---:|---:|
| Build outside render | 8 | 1.65 | 0.9–4.6 |
| Compilation within those builds | 8 | 1.25 | 0.7–3.5 |
| Tip lookup with a build | 8 | 1.9 | 1.0–5.0 |
| Tip lookup without a build | 73 | 0.1 | 0–0.3 |
| Feedback update with a build | 8 | 2.05 | 1.1–5.3 |

These timings overlap. Compilation accounted for 11.6 of 15.3 ms spent building. Lookup and enclosing calls include stack capture overhead. The timers measure JavaScript submission, with no GPU wait. Compare a cheaper tip lookup against the current animated muzzle position before changing the shot effect.

## First pixels under the player's weapon

Of 22 remote slot changes, 15 reached the character draw list. Three produced measurable pixels before another switch or the end of capture. Replaying the held overlay preserved each first exposure and count in these rooms.

| Room • actor | New slot | Switch frame | First submitted | Body frame • pixels | Carried item frame • pixels |
|---|---:|---:|---:|---:|---:|
| 1 • 1 | 18 | 297 | 321 | 466 • 88 | 472 • 3 |
| 2 • 0 | 33 | 262 | 262 | 405 • 19 | 410 • 9 |
| 2 • 3 | 18 | 482 | 482 | 482 • 1,878 | 482 • 18 |

For each submitted actor we replayed the recorded world and local held-device draw commands. One comparison omitted the actor's body and vest, the other omitted only the attached hand prop. Both retained boot shadows. We counted RGB differences of at least two levels in any channel, then repeated each positive full draw to check stability. This isolates the weapon overlay. Weather and HUD layers were excluded. A handful of pixels cannot establish whether a player could identify the weapon.

## Repeat and check

Chrome 159 ran muted and headless with SwiftShader enabled, at 800 × 450 in both rooms. The tabs delivered 672 and 600 active full-room frames. Capture uses a private loopback server, temporary data and page-local instrumentation. Bot outcomes vary. Physical hardware and later slots beyond 33 still need coverage.

Run from the repository root with Python, Playwright and the QA modules on the import path. Capture requires a local Windows publication and Chrome. Verification reads the archive alone.

```powershell
python -B game/qa/foilmark_emitter.py verify
python -B game/qa/foilmark_emitter.py capture --package .local-check/foilmark-live
```

[Summary](summary.json) combines [room 1](room-1.json.gz) and [room 2](room-2.json.gz). All indices start at zero. A build points to its next frame, shot and feedback update. Shot rows hold slot, elapsed ms, tip ms and build count. Feedback rows hold elapsed ms and build count. Each change runs from `at` through `end` exclusive. For body or item, `i` is the first positive frame, `n` its pixel count, `before` the same frame without the overlay and `delay` milliseconds since the switch. The corresponding `World` field gives the first positive world-only frame.

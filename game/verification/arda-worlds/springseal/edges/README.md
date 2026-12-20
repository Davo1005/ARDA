# Springseal · Who can you see past shelf 18?

At **tick 312 after release**, A2 sees twice as much of C5 as C7 in WebGL. The shot still goes to C7. The shelf blocks the lower line to C5's torso, while the shallower line to the more distant C7 passes above it. One tick later the line to C5 clears. Compare [312](photos/after/release-a2-312-webgl.webp) and [313](photos/after/release-a2-313-webgl.webp) with the [room controls](../routes/exclusions.json).

## The second exchange

From A2 the first body pixels reappear at tick **227 for C7** and **230 for C5**. C5 first sees A2 again at **233**. Both renderers agree. A2 reaches the deck on tick 239. What A2 does next determines when the shot to C5 clears. Each cell below counts visible body pixels from the named viewpoint in WebGL at 640 × 360. The last two columns come from the occupied room.

| Movement after 239 | Tick | A2 sees C5 | A2 sees C7 | C5 sees A2 | A2 hits | C5 hits |
|---|---:|---:|---:|---:|---|---|
| Keep moving | [267](photos/after/contact-c5-267-webgl.webp) | 322 | 212 | 352 | — | — |
| Keep moving | [268](photos/after/contact-a2-268-webgl.webp) | 405 | 214 | 391 | C5 | A2 |
| Release | [312](photos/after/release-a2-312-webgl.webp) | 286 | 144 | 152 | C7 | — |
| Release | [313](photos/after/release-c5-313-webgl.webp) | 342 | 110 | 368 | C5 | A2 |
| Freeze | [313](photos/after/parked-a2-313-webgl.webp) | 279 | 97 | 226 | C7 | — |
| Freeze | [314](photos/after/parked-c5-314-webgl.webp) | 362 | 95 | 406 | C5 | A2 |

C7 receives A2's shot on 311–312 after release and 310–313 when frozen. With continued movement A2 hits neither player until 268. C5's view shows the new water stripe at the exposed end of the shelf. Compare [Gatefoil](photos/before/release-c5-313-canvas.webp) and [Springseal](photos/after/release-c5-313-canvas.webp) in Canvas. The artwork changes the scene in all 24 matched photo pairs. The rival counts and bounds in those photographs agree across both builds.

## Earlier on the same route

At spawn the first visible body pixels in A2's view belong to C7 at tick 6 and C5 at tick 10. C5 sees A2 from tick 6. On ticks 12–14 A2's shot toward C5 goes to **C2**, a nearer player beside shelf 20. C2 is inside the server's 450 mm target radius while the body and equipped geometry produce **zero** visible samples in both renderers. Removing C2 changes 0, 2 and 5 WebGL pixels and 0, 0 and 1 Canvas pixels respectively, outside the measured geometry. The first body samples arrive at 15, with 26 in WebGL and 23 in Canvas. The shot now goes to C5. The [room results and distances](../routes/README.md) explain the switch. This separate opening merits a shelf 20 review.

## How to read the measurements

- Both publications use the [same 16 Fitter poses per tick](../routes/poses.json.gz), slot 19 and the BA assignment. The observer aims toward the other moving player. The shooter keeps the first-person weapon. We retained the recorded player positions and headings, sampling gait from the game's 20 Hz motion tracker at 60 Hz. Network lag and player recognition are outside this test.
- Each renderer measures body coverage from spawn through each later reopening, sharing the identical approach through 229. The C2 check spans ticks 0–19. WebGL draws the target against retained world and player depth after clearing colour. Canvas compares depth with and without that target and counts unique covered pixels. The body test omits only the rival's attached weapon geometry. A first nonzero sample can be too small to identify.
- The [receipt](receipt.json) pairs full, lossless first-person WebPs with the room recipient, stance-independent sight margins and actor measurements. `seat` is the observer. `body` and `full` count body and equipped coverage. `rgb` counts any colour change after removing that actor, including effects such as boot shadows. `bbox` and `bodyBox` enclose equipped and body coverage as left, top, width and height in pixels from the upper left. The diagnostic page must reproduce the untouched frame exactly before its measurements are accepted.
- The [traces](traces.json.gz) contain inclusive visibility windows, body counts, the four detailed C2 controls and per-tick native outcomes. Keys use `contact` for continued movement, `release` for normal braking and `parked` for frozen input. The common opening uses `contact` through 229. Damage comes directly from the [approach](../routes/approach.json), [deck approach](../routes/early.json) and [reopening](../routes/reopening.json) ledgers.

## Reproduce

Start the two unmodified publications and install Chrome, Python, Playwright and Pillow. Run from the repository root.

```powershell
python -B game/qa/springseal_edges.py before http://127.0.0.1:5081
python -B game/qa/springseal_edges.py after http://127.0.0.1:7194
python -B game/qa/springseal_edges.py seal
```

The default destination is `.local-check/springseal-edges/verified`. Use `--nav .local-check/springseal-nav/sealed` on all three commands to compare newly captured room ledgers. Without that option the script uses the shared archived poses plus publication identities in [comparison.json](../routes/comparison.json). Browser and GPU versions can affect absolute pixel counts.

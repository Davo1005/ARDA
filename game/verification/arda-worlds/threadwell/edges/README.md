# Threadwell · The first recipient at shelf 20

A2 aims at C5. The occupied room awards the hit to **C2 on ticks 12–14**, even though C2's body and weapon are completely hidden in the original Fitter pose. On tick 15 a sliver of C2 finally appears, just as the shot starts reaching C5 instead. The new markings show the shelf edge. They cannot make the target and silhouette coincide.

Compare [the original opening](photos/before/a2-c5-12-webgl.webp), [the new marking](photos/after/a2-c5-12-webgl.webp), [the first exposed pose](photos/after/a2-c5-15-webgl.webp) and [the reverse view](photos/after/c5-a2-12-canvas.webp).

| Tick | Occupied recipient | Recipient without C2 | C2 body pixels, WebGL / Canvas | C2 shadow pixels, WebGL / Canvas | Torso relative to shelf 20 |
|---|---|---|---|---|---|
| 12 | C2 | C5 | 0 / 0 | 0 / 0 | 62.24 mm inside |
| 13 | C2 | C5 | 0 / 0 | 2 / 0 | 33.06 mm inside |
| 14 | C2 | C5 | 0 / 0 | 5 / 1 | 3.91 mm inside |
| 15 | C5 | C5 | 26 / 23 | 8 / 3 | 25.21 mm outside |

## Why the shot arrives before the figure

The [room trace](../routes/impact.json.gz) places C2 about 12 m from A2, with C5 about 21 m away. The shot aimed at C5 passes 276, 335 and 398 mm from C2's centre on ticks 12–14. The 450 mm target radius includes all three. At 15 the offset reaches 466 mm. Shooting directly at C2 instead hits shelf 19 on 10–13 and shelf 20 on 14–16. From C2, shelf 20 blocks the direct return throughout. From C5, shots reach A2 from 12 on.

For the 3D check we posed the full equipped model with the game's joint matrices and terrain support. We projected every face vertex from A2's eye through the south plane of shelf 20 at z −3.385 m. The shelf ends at x 22.325 m and rises 1.85 m. Every vertex was farther away than the plane. The projection stayed above the floor, below the top and east of the west edge. The table measures perpendicular distances in plan from the limiting line through the southeast corner to the nearest projected silhouette, using the original vertices at their actual depths.

At tick 12 the nearest part of C2 is the torso, 62.24 mm behind that line. The 450 mm radius reaches 201.73 mm beyond it. At tick 14 the torso is still 3.91 mm behind while the radius reaches 257.60 mm beyond. A cosmetic cut into the real blocker could show an opening where players cannot stand or fire. Keep the shelf outline and treat any change to shot selection as a separate gameplay decision.

## What changes a visible pixel

- The table uses standing Fitter players. In the affected three frames, selectively removing C2's boot shadows eliminates every measured colour difference from removing C2. Removing the held weapon changes no pixels. The [reverse camera](photos/after/c2-a2-14-canvas.webp) shows the marked end where the line closes.
- With a crouched observer and standing Fitter target, WebGL has a one-pixel trace on 14 and Canvas first registers the body on 15. With both crouched the first body pixels occur on 16. For both standing, Wayfinder shows 3 WebGL and 4 Canvas body pixels on tick 12. Signal first shows 4 and 2 on tick 14. A few samples are insufficient to establish player recognition.
- In the recorded walk C2 stays at spawn. Setting only C2's stride to full amplitude at four quarter-cycle phases tests a different silhouette at the same position. In every standing trial a boot is the nearest part and visible samples appear even at 12. Crouching keeps both feet behind the torso at phases 0 and π. These 32 diagnostic poses make no claim about a new movement path.

## Evidence

The [receipt](receipt.json) covers 32 matched 640 × 360 photo pairs, with local equipment and all 16 seats. Each filename starts with observer, aim and tick. The `victim` field is the actual recipient. The [measurement archive](traces.json.gz) records 259 camera variants plus 32 imposed stride controls in each renderer, for each build. It uses the [Springseal roster](../../springseal/routes/poses.json.gz) at ticks 10–16, real 60 Hz positions and the 20 Hz gait tracker. The original model is Fitter. The `still` control holds gait at rest. The two stance letters describe observer and measured subject in that order, S standing and C crouching. A2 aiming at C5 measures C2, keeping C5 standing.

Each clean photograph matched its diagnostic replay exactly. WebGL counts covered pixels with the other participants' depth retained. Canvas compares distinct depth samples. `body` omits the weapon, `full` includes it. `bbox` and `bodyBox` give left, top, width and height from the upper left, or null for zero coverage. `rgb` counts changes when removing the subject. `shadowRgb` compares against the same scene without that player's boot shadows. `gearRgb` toggles the weapon with that player's shadows disabled. These colour comparisons can overlap.

The markings change all 32 photo pairs. The actor counts, bounds and first-visible ticks agree across builds. Three Canvas comparisons differ by one level in peak colour contrast. The recorded shot outcomes agree in all 672 [room controls](../routes/impact.json.gz).

## Reproduce

Use Python, Playwright, Chrome and Pillow. With the corresponding publications running, execute from the repository root.

```powershell
python -B game/qa/threadwell_edges.py before http://127.0.0.1:5081
python -B game/qa/threadwell_edges.py after http://127.0.0.1:7195
python -B game/qa/threadwell_edges.py seal
```

Output defaults to `.local-check/threadwell-edges/verified`. To check independent per-build native feeds, add `--nav .local-check/threadwell-nav/sealed` to the seal command. The archived input uses identical shot rows and the separate publication IDs. Absolute pixel counts can vary between browsers and graphics drivers.

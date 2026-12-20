# Breakwater • leaving the tug and entering a match

[Tuglight comparison](comparison.json) · [Goldtrace live room](before-live.json) · [Tuglight live room](after-live.json)

Tuglight drew 20 faces on the delivered-water visit. **No active frame retained the signal or a paint face** in either live room.

## From the story to 8v8

We followed *Signal tug → Fish → Tug glass → Raise flag* and exited Explore directly while the delivery message was visible. We then joined a real Gun Game room in the same tab with 15 bots. We kept the flag raised until exit and never reloaded the page.

| Release | Active frames with 16 players | Observed interval | Active scene callbacks | Paint faces in active play |
|---|---:|---:|---:|---:|
| Goldtrace | 295 | 5.295 s | 0 | 0 |
| Tuglight | 294 | 5.228 s | 294 | 0 |

The observer counted every active render and forwarded the original scene callback without modifying any player. Each private server used separate temporary data. The rooms ran independently, with keyboard movement and live bot decisions. Recorded intervals cover the first to last position samples. These runs check that the Explore state clears. They are unsuitable for comparing frame rates.

## Can the signal show through the back?

[West approach](port.webp) · [East approach](starboard.webp) · [Rear control](rear.webp) · [Baseline](before-angles.json) · [Candidate](after-angles.json)

We tested four cameras, two stances, Explore and active mode, and both renderers at 640 × 360. Each test repeated the same frame without, with and again without the delivery tag using a local copy of the camera. The tag was supplied deliberately even in the synthetic active frames. All 32 untagged controls matched across releases. None drifted on replay.

| Standing camera | WebGL pixels changed in Explore | Canvas pixels changed in Explore | Pixels changed in active mode |
|---|---:|---:|---:|
| West at (−13.6, −10.8) | 3,492 | 3,304 | 0 |
| East at (−5.65, −10.8) | 3,017 | 2,835 | 0 |
| Transfer hose at (−9.1, −5) | 1,480 | 1,350 | 0 |
| Rear at (−9.962, −25) | 0 | 0 | 0 |

The rear camera is a test viewpoint beyond the 15 m play boundary. The wheelhouse pane is at Z −16.9765. The three landward cameras face its centre. In standing and crouched views, every changed pixel fell inside the projected glass. All 16 synthetic active controls excluded the mark.

## Cover and traffic

[Goldtrace shots](before-native.json.gz) · [Tuglight shots](after-native.json.gz) · [Goldtrace routes](before-paths.json.gz) · [Tuglight routes](after-paths.json.gz)

C1 and A2 walked to the sight lines with 14 other players at spawn. The two racers fired in both directions with all four standing and crouching combinations. All 440 outcomes matched.

- Around block 17, the salvage cabinet at (−3.5, −5), 192 shots reached the target and 200 struck the cabinet. The four edges used offsets of 4, 10, 50, 110, 200 and 300 mm on either side. Eight additional shots crossed the centre.
- Six approaches align the two players with the wheelhouse pane, including Transfer hose and Life ring locker. The second player stands near Z −12.1, inside the playable area. Of the 48 shots, 40 reached the intended rival. On eight reverse shots from A2, parked C4 intercepted the line to C1. The same happened in both builds.

The [native movement replay](../../../../qa/BreakwaterArrivals/README.md) matched [Sounding](../../sounding/README.md) across 13,140 positions, 32 walks, 128 assignments, four team and stance circuits and two 21-leg patrols. Each release repeated 7,808 accepted shots in duels, occupied rooms and omission controls, plus 122 shots directly at parked C1.

Each equipment pass covered 532 observations per renderer. These include the 440 intended targets, eight additional views of the intercepting C4 and 84 moving-race views. All **3,192 paired readings** matched in WebGL at 800 × 450 and 360 × 204 with smoothing off, and Canvas at 640 × 360. The second pass hid only the held item mesh. All 192 clear cabinet shots retained at least 2,193, 472 and 1,347 visible target pixels respectively.

## Why A3 hits an invisible C1 at tick 5

[Tick 5](edge-5.png) · [Tick 6](edge-6.png) · [Signed cabinet geometry](../../sounding/after-breakwater-cabinet.json) · [Baseline controls](before-edge.json.gz) · [Candidate controls](after-edge.json.gz)

The existing interception occurs 83 ms into the opening, at **cabinet 23** near (2.36, 4.6). A3 aims at moving C2. The centre line clears the cabinet's west edge by 16.936 mm along X, then cuts 26.395 mm into the radius of parked C1’s 450 mm collision disk. It reaches C1 at 18.143 m and would reach C2 at 21.015 m. Removing C1 in the native room sends the hit to C2. Aiming at C1's centre instead strikes the cabinet 110.600 mm inside its west edge.

In the smoothed 360 × 204 view, C2 contributes 140 colour pixels at tick 5 while C1 contributes none. The two photos show native positions. The original Sounding test uses the client’s 20 Hz presentation. In that presentation the cabinet controls give these C1 colour counts.

| Tick | Real cabinet | Exact collision box | Cabinet removed |
|---|---:|---:|---:|
| 5 | 0 | 0 | 199 |
| 6 | 7 | 0 | 190 |

The tick 6 native-position photo has six C1 colour pixels. Both presentations give zero at tick 5. The box and removal controls modify only the isolated rendering test. The native recipient and signed clearances match before and after the tug artwork.

## Reproduce

From the repository root with Python, Pillow and Playwright available, run `python -B game/qa/tuglight_routes.py verify`. The verifier reconstructs the paired masks and rehashes shared movement and cabinet records. For a fresh comparison with Chrome and .NET 10, run the [driver](../../../../qa/tuglight_routes.py) with `before`, `after` and `compare` in that order. The defaults use Goldtrace on 5081 and Tuglight on 7252. The private live checks start temporary servers on 7280 and 7281. Use `--publication`, `--url` and `--port` to choose alternative local publications and ports.

[Room driver](../../../../qa/tuglight_routes.cs) · [Live handoff](../../../../qa/tuglight_routes_live.py) · [Angle checks](../../../../qa/tuglight_routes_angles.py) · [Equipped](before-masks.json.gz) · [Equipped changes](after-masks.json.gz) · [Held item hidden](before-bare.json.gz) · [Hidden-item changes](after-bare.json.gz)

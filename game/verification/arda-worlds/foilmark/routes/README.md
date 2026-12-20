# Salt Archive · Cover and traffic at cabinet 19

[Foilmark comparison](comparison.json) · [Latchmark native samples](before-native.json.gz) · [Foilmark native samples](after-native.json.gz)

All 296 shot outcomes agree. In 16-player rooms the intended rival receives 144 shots and cabinet 19 stops the remaining 152. No other player takes damage. The two A1/A2 crossings preserve both their trajectories and their time below 90 cm in both planning orders.

## Three edges and a centre control

C1 and A2 walk to each endpoint using the published movement code. Fourteen other players remain at their initial seats. The two players exchange stationary centre shots while standing and crouching in all four combinations. Each side therefore gets four shots at each position. The server's visibility check, the trace to the target cylinder and actual room damage agree in every case.

| Line across the cabinet | Hits | Blocked | Closest blocked line inside | Closest open line outside |
|---|---:|---:|---:|---:|
| End at Z 4.35 | 48 | 48 | 2.078–2.095 mm | 5.896–5.903 mm |
| West at X 21.625 | 48 | 48 | 2.279–3.103 mm | 4.802–5.642 mm |
| East at X 22.375 | 48 | 48 | 2.408–3.127 mm | 4.778–5.585 mm |
| Centre across Z 2.7 | 0 | 8 | — | — |

Requested offsets run 4, 10, 50, 110, 200 and 300 mm to each side of an edge. The walker stops within 2 mm of each destination. The table uses actual lines sampled at both ends of each cabinet face. The baseline and candidate share the same 0.75 × 4.2 × 1.85 m block.

## A1 and A2 at the end panel

A1 reverses at 2,250 ms and resumes the shelf order at 2,800 ms. A2 heads towards (16, 5). The published planner steers both players before either moves. Reversing planning order reproduces the same paths for these two departures. The original [Latchmark controls](../../latchmark/salt/focus.json.gz) match in every archived prefix sample.

| A2 departure | Time below 90 cm | Duration | Closest after restoration | A1 contact steps | A1 arrival |
|---:|---|---:|---:|---|---:|
| 2,100 ms | 2,645.428–2,909.535 ms | 264.107 ms | 770.442 mm | 47 and 172 | 10,813 ms |
| 2,200 ms | 2,815.918–2,997.457 ms | 181.538 ms | 767.703 mm | 47 and 171 | 10,802 ms |

These are existing close passes. A1 still touches the cabinet twice, and A2 records no wall contact. The study estimates threshold times from copies of the movement state using the [Latchmark prefix check](../../../../qa/latchmark_salt.cs). Neither player receives an experimental steering input.

## Actor visibility

Each renderer checks all 296 occupied lines and 96 moving observations. For each departure, crouching and standing observers at (20.9, 7.96) and (24.8, 6.2) each follow A1 and A2 over 12 sampled steps around the turn. The client samples the gait from the beginning of each recording. All other players remain present.

All **2,352 paired masks** keep the same depth hash and count of pixels distinguishable from the scene without the target. The first count below includes held equipment. The second hides only the equipment mesh. The minimum covers all clear shots or all moving observations in that pass.

| Renderer | Minimum clear shot pixels | Minimum moving pixels |
|---|---:|---:|
| WebGL 800 × 450 | 1,511 / 1,511 | 5,833 / 5,775 |
| WebGL 360 × 204 | 328 / 328 | 1,259 / 1,240 |
| Canvas 640 × 360 | 916 / 916 | 3,577 / 3,570 |

A blocked shot can leave part of the rival visible. On each pass 84 of 152 blocked lines retain visible pixels and 68 fully hide the rival. WebGL also measures changes in the colour contrast against the cabinet. Summed channel differences over the actor mask decrease by at most 0.126% in these samples and increase by up to 18.30%. These values describe rendered pixels. They do not establish recognition on a phone.

[Equipped baseline](before-masks.json.gz) · [Equipped candidate](after-masks.json.gz) · [Equipment hidden before](before-bare.json.gz) · [Equipment hidden after](after-bare.json.gz)

## Reproduce

Run `python -B game/qa/foilmark_routes.py verify` from the repository root with Pillow and Playwright installed. For a fresh capture with Chrome and .NET 10, run the same [Python script](../../../../qa/foilmark_routes.py) with `before`, `after` and `compare` in order. The [room driver](../../../../qa/foilmark_routes.cs) loads each publication's server assembly. Defaults use Latchmark on 5081 and Foilmark on 7250. Use `--publication` and `--url` to override these paths.

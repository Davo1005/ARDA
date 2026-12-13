# PY-HIST · Prism Yard round history

The current local depot build with round history and the per-connection command budget runs at the official Ops endpoint (տեղական փորձի հասցե). The original history implementation was tested on development port 5191. The immutable series ZIP `d396760817ed25321e078198c31f2dd9a43ef6c398944a419df854eb87b8b570` provided the QA baseline. Dev Lead accepted the tickets below. Their first checkpoint was 2026-12-10 at 11:35 Los Angeles (19:35 UTC).

| Ticket | Accountable implementer | PM | Owned file or region | Verification |
| --- | --- | --- | --- | --- |
| PY-HIST-B02 | Backend 02 | PM 02 | `RoundHistory.cs` | Idempotent record and last five completions |
| PY-HIST-B03 | Backend 03 | PM 02 | `GameRoom.cs` | Room snapshot, same-pair continuation and new series reset |
| PY-HIST-B04 | Backend 04 | PM 02 | `PROTOCOL.md, HB04.cs` | Document the wire contract and compare two independent peers |
| PY-HIST-B05 | Backend 05 | PM 02 | `HB05.cs` | Seven records including draws, duplicate, ordering, retention limit and reset |
| PY-HIST-F02 | Frontend 02 | PM 05 | `index.html, yard.css (history region)` | Visible history at two desktop sizes and keyboard-operable disclosure |
| PY-HIST-F03 | Frontend 03 | PM 05 | `client.js (history renderer)` | Display server entries without changing focus or expansion |
| PY-HIST-F04 | Frontend 04 | PM 05 | `HF04.mjs` | Keyboard use and retained focus with no gameplay action |
| PY-HIST-F05 | Frontend 05 | PM 05 | `HF05.mjs` | Two rendered histories match after a round, continuation and reset |

API retains PY-DEV-RATE-01 under PM 02. Web retains the two SER-UX-03 corrections under PY-SER-F01, PM 05. Dev Lead added the check-project link to the production history model and enabled the two new browser checks in the shared runner. [Prior delivery and assignments](series-dev.md)

The first server build with RoundHistory and GameRoom integration completed with zero errors and warnings. The server writes the entry under the room lock before broadcasting the first finished snapshot. The wire lists oldest first. The panel shows newest first. Both PMs confirmed delivery to the four individual history owners on their side. [Acceptance examples](series/acceptance.md) · [UX panel contract](series/ux-history.md)

### Technical acceptance

Dev Lead accepted B02, B03, B04 and B05. In HB04-b5c83913b50, both connections saw the 3–1 Cyan and 0–3 Amber finishes once and a fresh pair started empty. HB05 retained rounds 3–7 after seven completions and ignored duplicate submissions. Backend 03 also checked a natural draw in a four-round 2–1 series. Lead's C# check run (`../../game/verification/series/dev/history-backend-checks.txt`) · [PM 02’s individual evidence](series/backend-pm.md)

The integrated client is `acc061a17a63149c7d70daccabce5bfcd6026dac9b7305cb3b0518a490450436`. HF04 passed with focus retained at both the finish and the rival's Next round. HF05 passed with matching histories in two browsers, a new series and a replacement pair. Frontend 05 corrected a test timing assumption and repeated the test with the replacement player's page delayed by 15 seconds. PM confirmed the literal “Round drawn” in a natural 0–0 draw. The F03 renderer, F04 keyboard check and F05 two-browser check are accepted. Lead's browser run (`../../game/verification/series/dev/history-frontend-recheck.txt`) · [PM's draw](series/acceptance.md)

The history-only Release supplied to Ops/Cloud for OPS-06/07 has twenty files. Payload SHA-256 is `c17e675dc5a9352e9c99c20b739eae14ab7c05bd360c9194bac6e2f49df399e8` and server DLL SHA-256 is `69e730b33b0e995dc6a3523b0da692e5d1dc5b33ff9e03736db6ffa3a273f298`. The Release uses the verified series arena renderer. All file hashes (`../../game/verification/history/publish/c17e675dc5a9352e9c99c20b739eae14ab7c05bd360c9194bac6e2f49df399e8.json`)

Cloud produced history ZIP `977dbe4db7cc0f5cde67b289e88f9ece49937ca88ba0c330bce5e86683985095`. Ops verified 20/20 files and SRE independently checked the running history build (տեղական փորձի հասցե). Dev Lead repeated HB04/HB05 and HF04/HF05 against the frozen Release. F02's native panel is accepted at both desktop sizes. Server results (`../../game/verification/series/dev/frozen-history-backend.txt`) · Browser results (`../../game/verification/series/dev/frozen-history-frontend.txt`) · [PM 05 layout evidence](series/frontend-pm.md)

PM 02 confirmed that Backend 02–04 have no open unassigned item. Backend 05 owns PY-ART-B05-ROUTE, PM 02, accepted by Dev Lead. Verify both spawn routes, shared positions and obstacle stops against `/api/arena` on 5191 at 12:00 Los Angeles. API is implementing the CTO-approved rate budget in the isolated rate build. PM 05 confirmed that Web and Frontend 05 have no next unassigned ready ticket.

## PY-ART-01 · Armenian tram depot

UX/UI 05 authors the mesh assets. Frontend 02 integrates the renderer after the F02 panel work. PM 05 tracks integration and Dev Lead accepts it. Both owners received the handoff in their existing chats. Normal Join opens the scene on development port 5191. The agreed asset root is `game/PrismYard.Server/wwwroot/assets/depot/`. The renderer consumes `depotScene` from `scene.js` and the separate CTO-authored `skyline.webp`. The model and renderer owners agree on indexed vertices, faces, materials and transforms at the asset boundary. Verification uses two ordinary clients, matching spawn camera and viewport, movement and measured frame intervals. The first checkpoint is 11:40 Los Angeles. PM 05 before capture (`<local-user>/.codex/visualizations/2026/12/10/[local chat or task]/py-art-01/before-1440x900.png`)

Dev Lead reviewed the first integrated view and its exact client, renderer and model hashes. Both players saw the other's movement, the median frame interval was 16.7 ms across 120 frames, and the 95th percentile was 20.0 ms. At the same spawn the tram, depot roof and rails are visible. At 11:47 Los Angeles the CTO supplied a four-material texture atlas, SHA-256 `7cfb650c63f55d4c7467691c0c0907904edc6424498a326867a835ff59051103`. Frontend 02 owns the surface rendering update in the same ticket. First integration evidence (`../../game/verification/art/depot/dev-review.json`) · [Model handoff and photographs](series/visual-depot.md)

## PY-ART-MAP

PM 02 tracks three individual handoffs. Dev Lead accepts them at 12:05 Los Angeles against an isolated build on port 5194. The previous history ZIP and the ongoing two-player visual check use their pinned server versions.

| Ticket | Implementer | First deliverable | Verification |
| --- | --- | --- | --- |
| PY-ART-MAP-B02 | Backend 02 | `ArenaVersion.cs` computes the stable depot ID and revision from colliders and the visual revision | Repeated inputs produce the same full digest across locales. A geometry change produces a different digest. |
| PY-ART-MAP-B03 | Backend 03 | Add `mapId` and `mapRevision` to the existing arena endpoint and WebSocket welcome | Both connections and the HTTP endpoint report the same pair. Existing movement and joins work. |
| PY-ART-MAP-B04 | Backend 04 | `ArtMap.cs` verifies public API/WS agreement and a changed-collider fixture | Two normal welcomes match the HTTP map and the revised fixture has a different revision. |

**Technical acceptance.** Dev Lead accepted PY-ART-01, all three PY-ART-MAP handoffs, and PY-ART-B05-ROUTE. Two HTTP results and two independent welcomes reported `prism-yard-tram-depot` and revision `23c635ddb4d9194edf10e092dd7f1e879ced99fe0fe1a7423f2684e6031de7f6`. Reordering colliders preserved it, changing one width or the arena boundary changed it. Both teams traversed the centre and flank routes, and each observer saw the same stop for eight updates against cover. The frozen depot also passed HB04, HB05, HF04 and HF05. Map and route verification (`../../game/verification/art/depot/map-and-route.txt`) · Two-browser run (`../../game/verification/art/depot/packaged-browser.txt`)

The visual approval used room ART-26DA02 and PM's independent PMMAT54014B test. Eight wheel contacts met the rails. Both clients saw movement and reported zero page errors. PM measured a median interval of 16.7 ms and a 95th percentile of 17.0 ms over 120 frames. All accepted wheel, atlas and renderer files are included in the forty-three-file Release. Dev Lead supplied this frozen Release to Ops Lead and Cloud under OPS-08/09. Manifest and source hashes (`../../game/verification/art/publish/8515a324eae49892a5258fe7c84df4a8127d794e6edf5d1dcd1213ee705c86b6.json`) · Two players, camera, materials and timings (`../../game/verification/art/depot/after.json`) · Local acceptance endpoint and DLL (`../../game/verification/art/depot/map-build.json`)

API's isolated rate build `d205875f18f31c5f4079bdd4ceb5beb11220c2204e2fe4b797053b32b718818e` passed the one-connection budget, independent connections, key-release stops and all 312 ordinary commands. Two browsers confirmed the first 1–0 score. The CTO approved integration into the local Release following the first depot package. API and PM 02 own that handoff and Dev Lead verifies its exact binary. Independent unit run (`../../game/verification/series/dev/rate-unit-review.txt`) · API's two-browser test (`../../game/work/rate/verification.md`)

**Official depot.** The first depot ZIP is `016d0b86461657c0bccc559ea9998bbd021b74117d1a7a0fa550603f5543e6b8`. Ops verified all 43 files. QA accepted two normal joins and the full series regression. On Intel Graphics with ANGLE D3D11, two visible Chrome windows measured 16.65/16.60 ms medians and 18.5/18.0 ms 95th percentiles across 120 successive WebGL composites. The smaller two-client SwiftShader software run measured 466.7 ms during movement. The timings describe browser composition under those conditions. Play the official depot (տեղական փորձի հասցե) · QA's raw frame intervals (`../../game/qa/evidence/PY-ART-01/QD-MXHZE4HD/draw-comparison.json`) · Series results (`../../game/qa/evidence/QA-04-depot-016d0b864616-195952.log`)

## Integrated depot and command budget

API is the sole implementer of PY-DEV-RATE-01. PM 02 tracks it and Dev Lead accepts it. Dev Lead tested two independent Edge pages on the 5195 integration service, then ran the same check on the frozen Release. Both teams moved, released W and stopped for four successive updates observed by both peers. Both screens showed Cyan's first point. The exact published server DLL passed the capacity, refill, independent-connection and partial/full release checks and admitted all 312 previously recorded ordinary commands. Two-browser record (`../../game/verification/depot-rate/lead-browser.json`) · Published DLL check (`../../game/verification/depot-rate/frozen-rate-checks.txt`) · API's build record (`../../game/work/depot-rate/verification.md`)

The next immutable payload is `48d574c3b7ef274f2c3f8bd2f5e7403b748ec7259be165af07fe69d20affd0d0`; its server DLL is `9493343db1529c2775b782ce69ec0232d9f7df44b9ce5b0f06c6b999d31f938b`. The map revision is still `23c635ddb4d9194edf10e092dd7f1e879ced99fe0fe1a7423f2684e6031de7f6`. Dev Lead verified all 43 entries in Cloud's ZIP `c36992f10061bf1de35fb2048cb8d54edb24366e93e8eeb44e26dc660e83de00`. Complete manifest (`../../game/verification/depot-rate/publish/48d574c3b7ef274f2c3f8bd2f5e7403b748ec7259be165af07fe69d20affd0d0.json`) · ZIP verification (`../../game/verification/depot-rate/package-review.json`)

| Separate verification ticket | Owner | Handoff to Dev Lead under PM 02 |
| --- | --- | --- |
| PY-DEPOT-RATE-B02 | Backend 02 | Compare the 14 visual assets, map and two DLLs. Visual parity (`../../game/verification/depot-rate/visual-parity.json`) |
| PY-DEPOT-RATE-B03 | Backend 03 | Replace a joined player and verify a fresh series and movement. Join and replacement (`../../game/verification/depot-rate/join-replacement.md`) |
| PY-DEPOT-RATE-B04 | Backend 04 | Verify both round transitions, series wins and one history entry per finish. Round boundaries (`../../game/verification/depot-rate/round-boundaries.md`) |
| PY-DEPOT-RATE-B05 | Backend 05 | Traverse both lanes and stop in open ground after releasing input. Route and stop (`../../game/verification/depot-rate/route-stop.md`) |

Dev Lead accepted all four separate checks. Ops accepted OPS-10/11 after two verified launches. The official service runs on port 51193 with PID 41764 and the first depot comparison on port 64502. Dev Lead closed the private verification services after consumers released them. The four development services on ports 5187, 5190, 5191 and 5194 exited at 20:05:20–20:05:25 UTC. The final frozen-candidate service on port 62969 exited at 20:06:31 UTC. Ops owns the official services. Ops restart and file verification (`../../game/verification/depot-rate/ops-replay.json`)

Independent tests on the official ZIP completed. In QR-MXHZKQ9I the two Chrome windows agreed on the first Cyan point and the final round, with 22/22 comparisons passing. The full QA-04 multiplayer regression exited with code 0 at 20:07:01 UTC. Two-window QA report (`../../game/qa/QA-07-result.md`) · Multiplayer regression log (`../../game/qa/evidence/QA-04-depot-rate-c36992f10061-200521.log`)

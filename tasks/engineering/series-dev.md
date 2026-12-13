# Prism Yard · Series development

Dev Lead accepts all ten tickets. Each assignee received the founder's instruction in their existing chat. First checkpoint for every ticket is 2026-12-10 at 11:10 Los Angeles (19:10 UTC). [Product acceptance example](series/README.md) · [Integration and packaging handoff](series/handoff.md)

| Ticket | Implementer | PM | Owned code or check | Acceptance result required |
| --- | --- | --- | --- | --- |
| PY-SER-B01 | API | PM 02 | `game/PrismYard.Server/GameRoom.cs` | Room lifecycle, one award, replay and new pair |
| PY-SER-B02 | Backend 02 | PM 02 | `game/PrismYard.Server/MatchSeries.cs` | Idempotent series state and first-to-two rule |
| PY-SER-B03 | Backend 03 | PM 02 | `game/checks/development/backend/SB03.cs` | Two wins and restart across two sockets |
| PY-SER-B04 | Backend 04 | PM 02 | `game/checks/development/backend/SB04.cs` | Timed draw preserves the nonzero series score |
| PY-SER-B05 | Backend 05 | PM 02 | `game/checks/development/backend/SB05.cs` | Replacement starts both counters from zero |
| PY-SER-F01 | Web | PM 05 | `game/PrismYard.Server/wwwroot/{index.html,client.js}` | Join fixes and series integration in the browser |
| PY-SER-F02 | Frontend 02 | PM 05 | `game/PrismYard.Server/wwwroot/yard.css (series selectors)` | Readable series score at two desktop sizes |
| PY-SER-F03 | Frontend 03 | PM 05 | `game/PrismYard.Server/wwwroot/client.js (updateSeries only)` | Display round, wins and winner from the snapshot |
| PY-SER-F04 | Frontend 04 | PM 05 | `game/checks/development/frontend/SF04.mjs` | Two browsers complete a series and start another |
| PY-SER-F05 | Frontend 05 | PM 05 | `game/checks/development/frontend/SF05.mjs` | New pair sees matching zeroed scores |

PY-UX-JOIN-01 is a separate ticket owned by Web and tracked by the main PM. Verify form focus while joining, one room connection from repeated Enter, and a visible round-start notice on both screens. Its prior reference build uses client SHA-256 `80b6e530c76cf1a6fe93a01e84637931e0827708439d29ff9fdc1ff9866d7931`. PY-UX-P1-01 remains accepted on its recorded build.

## Contract

All ten specialists began their assigned work. B01 integrated round completion in GameRoom, B02 created the series state, and B03–B05 inspected the existing WebSocket checks for score carry-over, timed draws and replacement. F01 reproduced and fixed the join issue in two Chrome sessions. F02 checked layout anchors, F03 checked the snapshot and announcement update paths, and F04–F05 traced normal player input and room joins for the new browser checks. Individual work chats are linked above.

state.series = {round:1,wins:{cyan:0,amber:0},target:2,winner:null}. Existing state.scores / winner / phase are ROUND values. No snapshot may award a completed round twice. Draw increments neither team. restart after nonfinal round continues with next round and preserved wins; after second win restart opens round 1, series 0–0. New pair resets series and round immediately; an unpaired player completing solo replay still sees waiting with visible focus. Reuse current WS and restart command.

## Release handoff

**Ready for OPS-04.** Immutable integrated Release publish directory (`../../game/verification/series/publish/3247252bfa1a1f7e0cf1a42ff6323f60191f57f37a832c23920f45fa503af217`) and complete 20-file SHA-256 manifest (`../../game/verification/series/publish/3247252bfa1a1f7e0cf1a42ff6323f60191f57f37a832c23920f45fa503af217.json`). Payload ID `3247252bfa1a1f7e0cf1a42ff6323f60191f57f37a832c23920f45fa503af217`. The server DLL is `e72ed024e8bd02e7d79e0ef28e231064d775b7953fbb200352032557ed93e877`. The approved client containing the SER-UX-04 round and series status text is `d199ecf3a48fb2bf19ff5e068eb0f4d7ea832b9fd140807c5748a1523bdf7ba8`. Dev Lead compared every published file to the manifest and all five raw browser assets to their source. Cloud packages this exact directory for OPS-04. The a55a04d5… preflight predates the announcement fix.

## Technical review and next work

The receiving lead is Dev Lead for each row. PM 02 and PM 05 checked their queues after the series implementation. The next checkpoint for active follow-up work is 11:25 Los Angeles (19:25 UTC).

| Specialist | Reviewed delivery | Next ready action and verification |
| --- | --- | --- |
| API | B01 accepted. Both peers agree on completed rounds, series wins, the new series and replacement. | PY-DEV-RATE-01 assigned through PM 02. Measure normal per-connection commands during ordinary play, report the observed rates and short bursts, and propose a limit for later review. |
| Backend 02 | B02 accepted. Re-recording a finished round did not award a second win. A draw left both counters unchanged. | PM 02 confirmed no ready unassigned backend ticket. |
| Backend 03 | B03 accepted. SB03 passed on 5187 with two wins and a fresh series. | PM 02 confirmed no ready unassigned backend ticket. |
| Backend 04 | B04 accepted. SB04 naturally timed out at 90 seconds and preserved the preceding 1–0. | PM 02 confirmed no ready unassigned backend ticket. |
| Backend 05 | B05 accepted. SB05 observed a different ID and zeroed round and series for replacements during play and after a finish. | PM 02 confirmed no ready unassigned backend ticket. |
| Web | JOIN focus, double Enter and both visible start notices passed. F01 game integration passed. | Complete SER-UX-04's result announcement on wins and draws. Include both named teams' series scores once per finish. PM 05 and Dev Lead verify the corrected published client hash. |
| Frontend 02 | F02 accepted. 1024×768 and 1440×900 score regions were readable, with distinct round and series labels. | PM 05 confirmed no ready unassigned frontend ticket. |
| Frontend 03 | F03 accepted. Both browsers displayed the server's round, team wins and series winner. | PM 05 confirmed no ready unassigned frontend ticket. |
| Frontend 04 | F04 accepted. SF04 verified a series victory and replay on both displays. | Maintain F08 under PM 05. Verify Next round on the candidate, Play again on the prior version, and the corresponding round and series resets. |
| Frontend 05 | F05 accepted. SF05 verified a fresh pair, zeroed HUDs and movement seen by the remaining player. | PM 05 confirmed no ready unassigned frontend ticket. |

**PY-UX-JOIN-01 and F01 accepted.** Dev Lead held the arena request open and pressed Enter twice in each of two independent Edge sessions. Both presses retained visible focus in the form. Each session made one map request, opened one game socket and received one welcome. Both screens displayed the round-start notice. At each of four subsequent round endings, each browser announced the result, the round points, and Cyan and Amber series wins once. The natural draw held the series at 1–0. The fourth round ended 2–1, and replay returned both scores to zero. The corrected client SHA-256 is `d199ecf3a48fb2bf19ff5e068eb0f4d7ea832b9fd140807c5748a1523bdf7ba8`. Two-browser observations, all announcements and five UI hashes (`../../game/verification/series/dev/status-check/series-rounds.json`)

**F08 compatibility follow-up.** Frontend 04 ran the revised check on the 5179 comparison server and the 5187 series integration server. Both passed. The comparison service offered Play again, and the series candidate offered Next round while preserving the first series win. Check (`../../game/checks/development/frontend/F08.mjs`)

[Backend PM evidence](series/backend-pm.md) · [Frontend PM evidence](series/frontend-pm.md) · Developer four-round browser record (`../../game/verification/series/dev/series-rounds.json`)

### 11:10 Los Angeles checkpoint

All ten assignments reached their active owners. The server and C# check projects built with zero warnings and errors. PM 02 independently ran SB03–SB05 on the 5187 integration server, whose DLL hash was `00ce85848294daed461ca0271c87367edf7a25b6db3138f8855a5c3379cd6ffb`. The 90.04-second draw preserved the 1–0 series score. Web observed both score headings and the four-round 1–0, 1–0, 1–1, 2–1 sequence in two browsers. Integrated publish verification is in progress. [PM 02 results](series/backend-pm.md)

Ops baseline recovery: all five original 5179 static files were recovered into baseline wwwroot (`../../game/verification/development/baseline-07a00b123eef/wwwroot`) and matched by SHA-256 against the accepted 07a00b… manifest (`../../game/verification/development/build.json`). Dev Lead's prior isolated build cache supplied the compressed client.js and index.html. The existing commercial ZIP supplied the three other byte-identical files. The new integration process uses port 5187. Its initial Release build completed with zero warnings and errors.

After Ops pins the comparison service, reproduce its manifest from the repository root with `& ./game/checks/development/Get-DemoFingerprint.ps1 -Port 5179 -StaticRoot game/verification/development/baseline-07a00b123eef/wwwroot`.

Dev Lead supplies an integrated Release publish directory and complete SHA-256 manifest. Integration uses `127.0.0.1:5187`. Ops owns the comparison demo on port 5179. Cloud is the sole ZIP producer for OPS-04, tracked by PM 03 and accepted by Ops Lead. The immutable package location is `game/verification/series/packages/<full ZIP SHA-256>/PrismYard.zip`. QA, SRE, Security and Data record that full hash with their package results. The existing comparison ZIP is `b75ce7d4271c48832afd8b2f50c2248705f0519bd44dc7816be2ac46e3fd5d7a`.

### Published series and keyboard follow-up

The Dev Lead matched all 20 files in Cloud's ZIP `d396760817ed25321e078198c31f2dd9a43ef6c398944a419df854eb87b8b570` to Release payload `3247252bfa1a1f7e0cf1a42ff6323f60191f57f37a832c23920f45fa503af217`. Twelve C# scenarios and eleven Edge scenarios passed against that immutable publish. F08 is accepted for both the earlier Play again action and the new Next round action. QA independently reproduced two further keyboard problems on the packaged client. PY-SER-F01 reopened for Web under PM 05. The dedicated correction source is `game/work/series-focus/PrismYard.Server`. Dev integration uses port 5190. File verification (`../../game/verification/series/dev/package-match.json`) · C# results (`../../game/verification/series/dev/publish-backend-checks.txt`) · Browser results (`../../game/verification/series/dev/publish-frontend-checks.txt`) · QA reproduction (`../../game/qa/evidence/QA-03/QS-MXHY1YY6/observations.json`)

Dev Lead accepted API's ordinary-client rate measurement. The three sessions produced 312 commands. The observed maxima were 23 in one second and eight in 250 milliseconds. Both players saw the first point. API proposed a replenishment rate of 30 commands per second with capacity eight, with zero discarded commands in the sample replay. PM 02 tracks implementation separately. Measurements and timestamps (`../../game/verification/series/dev/rate-observation.md`)

**Corrected Release accepted and handed to Ops and Cloud.** In room K3-MXHYF68A, each client sent one restart for two rapid Enter presses while its server response was held. Additional Enter presses on the visible waiting heading kept the connection open. Tab reached Leave room and an intentional Enter closed it. UX/UI 03 independently reproduced both corrected paths. The static-only Release uses the verified series DLL `e72ed024e8bd02e7d79e0ef28e231064d775b7953fbb200352032557ed93e877`. The twenty-file payload is `8f13cb9318c7ae3e3a2c5914275bda05dc9d52d995fcd25eed42b166ac7f2f93`; its client is `39a4a916efe07732640ec2ad30eaedb03b85b56d4fac877732fadf6002a5a423`. PM 05 accepts the product tracking update. QA-03 checks the new ZIP when Cloud and Ops supply its package identity. Release manifest (`../../game/verification/series/publish/8f13cb9318c7ae3e3a2c5914275bda05dc9d52d995fcd25eed42b166ac7f2f93.json`) · Web's results and screenshots (`../../game/verification/series/web/ser-ux-03-39a4a916/result.json`) · [Independent UX result](series/ux-controls.md)

# Prism Yard · Development

[Current production tickets, owners, first checkpoint and Release handoff](series-dev.md)

[Accepted depot, round history, command budget, individual tickets and official local build](history-dev.md)

Dev Lead assigns and reviews each ticket. The PM named on each row tracks acceptance. Server and browser share the game protocol (`../../game/PROTOCOL.md`). The live demo uses port 5179.

SEC-01 · API implemented the 16 UTF-16 unit name limit and removed request identifiers from ordinary logs. Dev Lead accepts the 16-unit upgrade, 17-unit HTTP 400 and blank-name fallback. API observed zero matches for the trial names and room codes across 36 log lines. Ops verified the refreshed 5179 listener with the same logging behavior. Security checks (`security.md`) · Demo verification (`operations.md`)

PY-UX-P1-01 · **Accepted by Dev Lead** for the local demo. PM owns the ticket and Web implemented all three fixes. Web verified Chrome, and Dev Lead independently verified Edge against the same five served assets. Tab released pointer lock and focused Leave room. Resume controls returned focus to the arena without scoring. After a disconnect the health indicator returned to Server online before the next action. Solo replay put visible focus on Leave room. [Ticket](pm/PM-10.md) · Web results (`../../game/verification/acceptance/py-ux-p1-01/result.json`) · Dev Lead results and hashes (`../../game/verification/development/ux-p1.json`)

[Confirmed staffing and handoffs](dev-handoff.md). Each ticket retains its original author and links to its current owner. Dev Lead reviews all changes.

| Ticket | Current PM | Original implementer | Current owner | Deliverable and verification | Artifact | Delivery state |
| --- | --- | --- | --- | --- | --- | --- |
| PY-DEV-B01 | [PM 02](pm/PM-02.md) | API | API | սերվերի միջուկ և խաղային WebSocket | Program.cs (`../../game/PrismYard.Server/Program.cs`) | Accepted · two-browser live round and replay |
| PY-DEV-B02 | [PM 02](pm/PM-02.md) | Backend 02 | Backend 02 | HTTP health և քարտեզի ձևաչափ | B02.cs (`../../game/checks/development/backend/B02.cs`) | Accepted · Dev Lead suite PASS B02 |
| PY-DEV-B03 | [PM 02](pm/PM-02.md) | Backend 03 | Backend 03 | տարբեր սենյակների մեկուսացում և կոդի նորմալացում | B03.cs (`../../game/checks/development/backend/B03.cs`) | Accepted · Dev Lead suite PASS B03 |
| PY-DEV-B04 | [PM 02](pm/PM-02.md) | Backend 04 | Backend 04 | շարժման ուղղություն և կանգ | B04.cs (`../../game/checks/development/backend/B04.cs`) | Accepted · Dev Lead suite PASS B04 |
| PY-DEV-B05 | [PM 03](pm/PM-03.md) | Backend 05 | Backend 05 | արենի արտաքին սահմանի բախում | B05.cs (`../../game/checks/development/backend/B05.cs`) | Accepted · Dev Lead suite PASS B05 |
| PY-DEV-B06 | [PM 03](pm/PM-03.md) | Backend 06 | Backend 05 | քարտեզի խոչընդոտի բախում | B06.cs (`../../game/checks/development/backend/B06.cs`) | Accepted · Dev Lead suite PASS B06 |
| PY-DEV-B07 | [PM 03](pm/PM-03.md) | Backend 07 | Backend 04 | գունավոր իմպուլս և միավորի համաժամացում | B07.cs (`../../game/checks/development/backend/B07.cs`) | Accepted · Dev Lead suite PASS B07 |
| PY-DEV-B08 | [PM 04](pm/PM-04.md) | Backend 08 | Backend 03 | ավարտից հետո վերախաղարկում և միավորների զրոյացում | B08.cs (`../../game/checks/development/backend/B08.cs`) | Accepted · Dev Lead suite PASS B08 |
| PY-DEV-B09 | [PM 04](pm/PM-04.md) | Backend 09 | Backend 04 | կապի փակում և ներկա խաղացողների ցուցակ | B09.cs (`../../game/checks/development/backend/B09.cs`) | Accepted · Dev Lead suite PASS B09 |
| PY-DEV-B10 | [PM 04](pm/PM-04.md) | Backend 10 | Backend 02 | ժամանակի սպառում և ոչ-ոքի | B10.cs (`../../game/checks/development/backend/B10.cs`) | Accepted · Dev Lead suite PASS B10 |
| PY-DEV-F01 | [PM 05](pm/PM-05.md) | Web | Web | առաջին դեմքից խաղային հաճախորդ | index.html (`../../game/PrismYard.Server/wwwroot/index.html`) | Accepted · two-browser live round and replay |
| PY-DEV-F02 | [PM 05](pm/PM-05.md) | Frontend 02 | Frontend 02 | սենյակի միացման ձևի հասանելի անվանումներ և ստեղնաշարով մուտք | F02.mjs (`../../game/checks/development/frontend/F02.mjs`) | Accepted · Dev Lead suite PASS F02 |
| PY-DEV-F03 | [PM 05](pm/PM-05.md) | Frontend 03 | Frontend 03 | երկու տարբեր սենյակների տեսանելի սպասման վիճակ | F03.mjs (`../../game/checks/development/frontend/F03.mjs`) | Accepted · Dev Lead suite PASS F03 |
| PY-DEV-F04 | [PM 05](pm/PM-05.md) | Frontend 04 | Frontend 04 | հիմնական խաղային ստեղները և շարժման դադարեցումը | F04.mjs (`../../game/checks/development/frontend/F04.mjs`) | Accepted · Dev Lead full suite PASS F04 after fix |
| PY-DEV-F05 | [PM 05](pm/PM-05.md) | Frontend 05 | Frontend 05 | ստեղնաշարով շրջադարձի և դիտման ուղղության ստուգում | F05.mjs (`../../game/checks/development/frontend/F05.mjs`) | Accepted · Dev Lead suite PASS F05 |
| PY-DEV-F06 | [PM 05](pm/PM-05.md) | Frontend 06 | Frontend 05 | գույներով տարբերակվող հակառակորդի և թիմի ցուցադրման ստուգում | F06.mjs (`../../game/checks/development/frontend/F06.mjs`) | Accepted · Dev Lead suite PASS F06 |
| PY-DEV-F07 | [PM 05](pm/PM-05.md) | Frontend 07 | Frontend 02 | գնահատված իմպուլսից հետո երկու էկրանների հաշվի ստուգում | F07.mjs (`../../game/checks/development/frontend/F07.mjs`) | Accepted · Dev Lead suite PASS F07 |
| PY-DEV-F08 | [PM 05](pm/PM-05.md) | Frontend 08 | Frontend 04 | ավարտված ռաունդի արդյունքի և վերախաղարկման նորմալ ուղի | F08.mjs (`../../game/checks/development/frontend/F08.mjs`) | Accepted · Dev Lead suite PASS F08 |
| PY-DEV-F09 | [PM 05](pm/PM-05.md) | Frontend 09 | Frontend 02 | desktop էկրանի երկու չափերով մուտքի և HUD-ի ընթեռնելիություն | F09.mjs (`../../game/checks/development/frontend/F09.mjs`) | Accepted · Dev Lead suite PASS F09 |
| PY-DEV-F10 | [PM 05](pm/PM-05.md) | Frontend 10 | Frontend 03 | ծառայության կապի կորստից հետո հասկանալի վիճակ և վերադարձ | F10.mjs (`../../game/checks/development/frontend/F10.mjs`) | Accepted · Dev Lead full suite PASS F10 after fix |

## Live round acceptance

The Release build of the server and the C# checks each completed with zero warnings and errors. All nine server checks (B02–B10) and all nine Edge browser checks (F02–F10) passed on the final local demo. B10 ended in a 0–0 draw after 90 seconds. F04 was corrected to wait for three stable positions after key release. F10 observed connection loss and successful entry back into the same room. Backend run and DLL hash (`../../game/verification/development/backend-checks.txt`) · Browser run and build ID (`../../game/verification/development/frontend-checks.txt`)

PY-DEV-RATE-01 · API explicitly acknowledged sole ownership. PM 02 tracks the public-release backlog and Dev Lead reviews. The first step before public deployment is measuring command frequency during ordinary play. [PM 02 backlog](pm/PM-02.md) · API acknowledgement

## GAME-LEGAL-01 · Canonical local demo

The canonical demo is the loopback listener on port 5179. The manifest (`../../game/verification/development/build.json`) identifies the active server DLL and the five files fetched from the running browser origin. Get-DemoFingerprint.ps1 (`../../game/checks/development/Get-DemoFingerprint.ps1`) computes SHA-256 for each file, sorts by ordinal relative path, concatenates `digest`, two spaces, relative path and LF, and computes SHA-256 over those UTF-8 bytes. The script also compares the served assets to `wwwroot`. Run it from the repository with `& ./game/checks/development/Get-DemoFingerprint.ps1`. Ops service identity and logs (`operations.md`)

API authored the C# service, room simulation, collision rules and ten-block arena geometry for Prism Yard. The server project uses the .NET and ASP.NET Core shared frameworks. Its project file declares no additional NuGet package. API author confirmation · Project (`../../game/PrismYard.Server/PrismYard.Server.csproj`) · [Runtime license](https://github.com/dotnet/runtime/blob/main/LICENSE.TXT) · [ASP.NET Core license](https://github.com/dotnet/aspnetcore/blob/main/LICENSE.txt)

Web authored the HTML, CSS, browser logic, first-person Canvas renderer and procedural lobby artwork. The distributed client contains five local source files. It loads its geometry and game state from the same server. CSS selects fonts installed on the player's computer. Web observed Arial Black, Segoe UI, Consolas and Cambria Math on Windows. No font, texture, audio file, external JavaScript library or third-party artwork is bundled in the client. Web author confirmation · Client files (`../../game/PrismYard.Server/wwwroot`)

Ops confirmed PID 24760 at acceptance. The canonical demo build ID is `sha256-07a00b123eefb1b5cd8868f18dbffe967589e4cde4bd46aaca5ece074f804ed5`. Its DLL is `eb67d85abe193bfddd9c5d98e5da6f9f22067378655dc7676acddfc6d4d0b4df`. Complete per-file hashes are in the canonical manifest (`../../game/verification/development/build.json`).

### GAME-LEGAL-01-TECH · CRO-selected ZIP

Dev Lead reopened the selected ZIP and hashed its 18 entries. Archive SHA-256 is `b75ce7d4271c48832afd8b2f50c2248705f0519bd44dc7816be2ac46e3fd5d7a`. Its DLL is `bd8b03ca781a9bea68d7f0ced451dba4cae6c0b3a518ce8f3a78a2b46e4fa518`, byte-identical to this project's retained Release assembly. Its dependency list identifies only the project library. Its runtime configuration calls for the installed Microsoft.NETCore.App and Microsoft.AspNetCore.App 10 shared frameworks. ZIP hashes and comparison results (`../../game/verification/development/commercial-zip.json`) · PM technical ticket (`../company/GAME-LEGAL-01-TECH.md`)

Each of the five uncompressed client assets matches Web's earlier hash list for the project-authored renderer, poster, interface and styles. Dev Lead decompressed all ten Brotli and gzip representations and matched each SHA-256 to its corresponding source. The archive contains application code, configuration and authored assets. Its CSS names operating-system fonts for local rendering. Dev Lead accepts the technical provenance record for this archive. The Legal Lead owns the human invitation decision. Ops and Sec record log behavior for this ZIP's exact DLL in their respective tickets. Commercial preflight (`../commercial/evidence/b75ce7d4271c/preflight.json`) · Source declarations

## Browser evidence

Dev Lead played a complete round using two independent Edge browser contexts on port 5179. Each participant moved using the keyboard. The other browser received the new position. Three Space presses produced scores of 1, 2 and 3 on both screens. Both clients displayed `Cyan wins!`. Clicking **Play again** returned both to `playing` at 0–0. The layout served ten cover blocks. Neither page reported a JavaScript error. Round observations (`../../game/verification/development/round.json`) · Lobby (`../../game/verification/development/lobby.png`) · Arena (`../../game/verification/development/arena.png`) · Result (`../../game/verification/development/finished.png`)

## Խաղի հաջորդ թողարկումներ

[Մեխանիկներ և տեղական դիտում](mechanics-dev.md) · [Ընտրելի աշխարհներ, հանդերձանք և 1v1, 2v2, 3v3 սենյակներ](worlds-dev.md)

# Running and reviewing ARDA

The canonical project is [PrismYard.Server](../game/work/full-game/PrismYard.Server/PrismYard.Server.csproj), an ASP.NET Core .NET 10 application. ASP.NET serves the browser UI, game WebSocket and world files on one origin. The browser renders the scene; C# decides movement, collisions, team membership, round state and progression. The pricing table under [finance](../finance/shop-usd-v1.json) is embedded in the build.

| Change area | Start here |
|---|---|
| Routes, health and world catalog | [Program.cs](../game/work/full-game/PrismYard.Server/Program.cs), [WorldCatalog.cs](../game/work/full-game/PrismYard.Server/WorldCatalog.cs) |
| Match rules and motion | [RoomDirectory.cs](../game/work/full-game/PrismYard.Server/RoomDirectory.cs), [GameRoom.cs](../game/work/full-game/PrismYard.Server/GameRoom.cs), [Arena.cs](../game/work/full-game/PrismYard.Server/Arena.cs), adjacent GameRoom partial classes |
| Ranked, Pass and shop | [Ranked](../game/work/full-game/PrismYard.Server/Ranked), [Pass](../game/work/full-game/PrismYard.Server/Pass), [Economy](../game/work/full-game/PrismYard.Server/Economy) |
| Identity and communication | [Identity](../game/work/full-game/PrismYard.Server/Identity), [Social](../game/work/full-game/PrismYard.Server/Social), [Moderation](../game/work/full-game/PrismYard.Server/Moderation) |
| Lobby, renderer and inputs | [wwwroot](../game/work/full-game/PrismYard.Server/wwwroot), [city maps](../game/work/full-game/PrismYard.Server/wwwroot/assets/maps), [world art](../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds) |

### Verify a checkout

Use the repository root containing `AGENTS.md`, `finance`, `game` and `tools`. The [new computer guide](START-HERE.md) uses 5081 so the saved links open the right server. The launcher defaults to 5080 when the port is omitted.

```text
dotnet --list-sdks
dotnet build game/work/full-game/PrismYard.Server
python tools/run_local.py --check-drafts
python tools/run_local.py --port 5081
```

Wait for the server to listen. Open [health](http://127.0.0.1:5081/health) and check for `"status":"ok"`. [Worlds](http://127.0.0.1:5081/api/worlds) should list 24 maps. Open [Breakwater](http://127.0.0.1:5081/?world=harbor), skip the film and select **Explore world → Visit front line**. Choose **Crew mark → Transfer hose → 2×** to see the hose repairs. Use **Water tug → Back to route** to restore the route. The [comparison page](../game/verification/arda-worlds/fenders/index.html) also works offline when opened from disk. Walk, turn and return with Escape. For multiplayer, use two browser profiles, verify separate test accounts from the local mailbox and join the same room. Check movement from both screens.

Windows supplies SQLite. On Linux, install the system SQLite 3 library and run the launcher with `python3`. The launcher sets loopback mail and uses `ARDA/local-game` beneath the user's local application data directory. Use `--data-dir .local-check/test-profile` to isolate the local game stores. All local launcher starts drop inherited hosting, mail restrictions and owner settings. The OS user profile, SDK cache and key storage remain available. An ordinary source launch also honors custom Ranked and moderation store paths. An explicit directory isolates those stores too. Use a distinct directory for each test profile and reuse its path to reopen it. Direct Windows starts without path overrides use `PrismYard/full-game` instead. Browser preferences and journals depend on the browser profile and origin, including the port. Keep private data outside Git.

To inspect a saved residential variant in an isolated game copy, run `python tools/run_local.py --city-draft tokyo --port 5082 --data-dir .local-check/preview-profile` in a Git checkout. The launcher verifies the draft files and prints the preview URL. Normal play includes the ten selected houses.

### Local player · 22 December 2026

[Clean Git transfer](../game/verification/arda-worlds/transit/README.md) verified default startup, separate game stores, the saved Lisbon house and two Yerevan players on the same Windows computer. The [comparison](../game/verification/arda-worlds/transit/index.html) includes a fixed camera on both balconies. For verification from a full checkout, run `python -I -B game/qa/transit_check.py --port 5081`. The sparse checkout in the new computer guide is sufficient for play and saved previews.

[Reload interruptions and city previews](../game/verification/arda-worlds/reloadcut/README.md) use the same Map retry packages. Run `python -I -B game/qa/reloadcut_check.py --port 5081`. The [six Chrome comparisons](../game/verification/arda-worlds/reloadcut/index.html) complement 4,896 exact timing cases per package. Run `python tools/run_local.py --check-drafts` after city edits. The temporary preview keeps the original scene as saved-house.js where newer shared geometry needs extra materials. Check the result with `python -B game/qa/city_draft_previews.py .local-check/preview-test` using a new folder.

[Respawns and round changes](../game/verification/arda-worlds/newlife/README.md) cover the same installed Map retry pair. Run `python -I -B game/qa/newlife_check.py --port 5081` for this and the preceding checks. [Review the 36 captures](../game/verification/arda-worlds/newlife/index.html). The packaged assembly preserved weapon cadence through a defeat and cleared it for a new round. When measuring drift, record the position before the first new shot. M4A4 recoil alone moved the player 175 mm after that shot.

[Delayed state recovery](../game/verification/arda-worlds/gapreset/README.md) checks the same player archive. Run `python -I -B game/qa/gapreset_check.py --port 5081` for the package, peer exit and stale control checks. [Review the 36 captures](../game/verification/arda-worlds/gapreset/index.html). In Harbor, use the open lane with Shift + D or the right half of the stick so cover cannot mask a failed movement timeout. The knife trial also pauses frame callbacks. Keep the 500 ms client guard and the 650 ms server lifetime separate.

[Peer exit and held fire](../game/verification/arda-worlds/exitclock/README.md) adds timing checks for the same Map retry binaries. Run `python -I -B game/qa/exitclock_check.py --port 5081` for both checks. [Compare all twelve exits](../game/verification/arda-worlds/exitclock/index.html). Record the peer action, network arrival and delivery to the client separately when investigating intermittent fire. Preserve the two-shot baseline and both input age guards.

[MP7 and map changes](../game/verification/arda-worlds/linewatch/README.md) covers runtime `a84a0ad0c485`. In a full checkout run `python -I -S -B game/qa/linewatch_check.py --port 5081`. ES module imports keep most scene keys alive. The one-entry WeakMap now shares the light grid during setup and drops the old entry on the next build. Each active renderer retains its own lookup. Two passes through all maps left 217 MiB of used JS heap after collection, previously 379 MiB. The grid spacing stays at one metre. Measure short returns on real hardware and correlate upload latency with heap collection. Slot 28 now uses its own reload path, a wider glove crop and the same model in the reload worker. The AWP queue replay and 92 ms native contact replay explain ways the earlier samples can diverge. Keep the original observations. Check visible shot feedback across long frames and keep expired effects suppressed. The older Drawclock sampler now waits for both weaponReady and the rendered Ready label. It previously captured the Fired frame when the server advanced first. Check line/current/start and line/isolated for normal buffer stalls on cold starts.

[UMP-45, map lighting and multiplayer](../game/verification/arda-worlds/lightpass/README.md) covers runtime `16d06c8c4d63`. In a full checkout run `python -I -S -B game/qa/lightpass_check.py --port 5081`. The UMP-45 keeps its existing hand and muzzle anchors. Six models matched 792 reload layers. The renderer reuses visibility within each triangle fan. Numeric one-metre cells shorten the search for shadows. All 4,159,905 generated vertices, normals, batches and 912,600 sampled lighting values matched the earlier renderer. Median geometry time summed over 24 maps fell from 3,569 to 1,889 ms in a paired test. Measure heap cost before changing the index again. It stores 4,554,496 face references across the separate maps, up from 1,833,503. Profile normal uploads separately. Keep the initial Melbourne capture and retry as independent evidence. Repeat cover, delayed touch and both sides of the AWP reload at controlled load.

[MP5-SD, startup and first shots](../game/verification/arda-worlds/entryfire/README.md) covers game `07f96022763a`. From a full checkout run `python -I -S -B game/qa/entryfire_check.py --port 5081`. HeldDeviceView keeps an in-flight render only for the same first key and replaces the rest of the queue. No frame waits for a worker. All eight on-time matching replies were used, with 16 stale or late controls and 24 pixel checks. The MP5-SD retains its muzzle and grip. All 660 worker layers and 3,900 moving frames passed. Yerevan profiling points to setScene before the first static upload. Split worldTriangles, its lighting samples and cameraBatches next, preserving triangle order, shadows, skin IDs and prior tray behavior. The separate run measured 633–731 ms before static upload. Also split upload calls from subsequent uniform setup. The interval before baking was 13–18 ms prepared and 364–455 ms cold or blocked. Compare normal and saturated runs separately. Keep the loaded Melbourne short stop and touch retries in the freeze checklist.

[Galil AR, observer time and swap latency](../game/verification/arda-worlds/drawclock/README.md) covers game `b795192420ac`. Run `python -I -S -B game/qa/drawclock_check.py --port 5081` from a full checkout. A socket event can run between a frame's timestamp and the actual callback. The client now chooses the latest of frame time, last state arrival and preceding presentation for posing and shooting. Preserve the browser timestamp separately in tests. Four formerly negative ages now match the visible trace clock. All 528 reload layers and 3,120 edge samples passed. Keep input, send, receipt and first draw timestamps separate. Compare unprepared hands on first selection and repeat under the same CPU profile. Retest simultaneous map startup, the 285 ms ordered-delivery gap and physical devices at freeze.

[FAMAS, immediate reloads and rapid swaps](../game/verification/arda-worlds/firstdraw/README.md) covers game `ea4a13c7266b`. Verify a full checkout with `python -I -S -B game/qa/firstdraw_check.py --port 5081`. Slot 29 uses its own magazine path and shares the rear crop with slot 22. The reload worker and local renderer matched on 396 layers. The client keeps Reload disabled after sending it through an intervening shot receipt. Confirmation, an authoritative round, spawn or equip change, or a fresh update after 500 ms ends the pending guard. Ammo stays authoritative. A pair of deliberately discarded commands recovered on new touches. Preserve the [initial timing observations](../game/verification/arda-worlds/firstdraw/initial-observations.json) alongside the passing runs. Distinguish four-switch sequence duration from render latency. Compare raw frame time with the clamped trace age on return. Real device, distribution and deployment checks remain open.

[AUG, reload gestures and rendering](../game/verification/arda-worlds/lockstep/README.md) covers game `a31ef522edcc`. From a full checkout run `python -I -S -B game/qa/lockstep_check.py --port 5081`. Reload rejects gestures that began while disabled. A newer reload cancels outstanding presses on that button. Scope and keyboard activation remain independent. The reload worker now resolves slots 22 and 27. A missing AWP handler had stopped the queue for later weapons. All 264 layer comparisons passed. Keep the initial heavy-load samples and the lighter repeat in the freeze matrix. Run timing-sensitive browser groups in small batches. Preserve real pointer holds and the existing 340 ms minimum in the drive test.

[AWP, scope and delayed input](../game/verification/arda-worlds/glassrun/README.md) covers game `49f80679db25`. In a full checkout run `python -I -S -B game/qa/glassrun_check.py --port 5081`. The 24 moving faces use the slot 27 path in `long-emitter-view.js`. When input goes stale the HUD sets its status immediately because the render loop skips weapon hints. The action row takes the scope width from the reload control. All 48 swaps held position. The Melbourne brake probe now records send times and distances in 18 rooms per build. Keep the original contact requirement. Review the unsuccessful double tap under CPU load alongside four passing repeats.

[M4A4 and weapon changes on the move](../game/verification/arda-worlds/marchline/README.md) covers `a52b0945287a`. Run `python -I -S -B game/qa/marchline_check.py --port 5081` from a full checkout. The action grid reserves the magazine slot for a passive knife label. The longer firing hint reserves space during weapon changes and delayed connections. M4A4 now uses a rounded stock and darker steel across all 11 finishes. The internal packaging tool checks a new film-free lobby digest. Keep the loaded Melbourne 8v8 brake contact miss and third-shot timeout on the freeze list. Original strict repeats passed. The sound probe now waits for a confirmed second shot before sending the third.

[AK-47 and delayed magazine feedback](../game/verification/arda-worlds/mixedfire/README.md) covers `165bee1ceda5`. From a full checkout run `python -I -S -B game/qa/mixedfire_check.py --port 5081`. The AK mesh retains its grip, muzzle and magazine alignment across 11 finishes. Both hand renderers agreed 44 times. The client now advances the hand on a stale emptySequence even when pulseSequence is unchanged. Test the next change during movement and reload. Keep the single missed Harbor sample under load on the freeze list alongside restricted storage and slow verification setup. Three unchanged repeats passed.

[Shot effects and the final Gun Game round](../game/verification/arda-worlds/lastshot/README.md) cover game revision `ffaa6249d136`. Run `python -I -S -B game/qa/lastshot_check.py --port 5081` from a full checkout. An expired packet now updates the weapon counters without replaying local recoil, the trace or the hit reticle. The 500 ms cutoff is an estimate on return to a visible tab. The server still owns shots and ammo. The Harbor return test now compares the displayed ammo with the packet actually processed. Eight lost sockets, two tab wins, two touch wins and two consecutive verified account matches passed on both versions. Keep the restricted-storage sign-in path and slow verification setup on the freeze list.

[Gun Game promotion checks](../game/verification/arda-worlds/shiftfire/README.md) cover game revision `18f2386180ef`. Use `python -I -S -B game/qa/shiftfire_check.py --port 5081` from a full checkout. During a pause the hint preserves the original wrapping. On visibility return the client estimates room time from the last snapshot plus local elapsed time. Earlier events outside the 500 ms window update the counters silently. Continuous visible delivery keeps its sounds. Both teams passed real desktop visibility changes, touch focus changes, interrupted promotions and fresh actions. Before freeze repeat the tracer and layout checks under load, and test delayed round endings separately.

[Weapon controls during delayed updates](../game/verification/arda-worlds/stillaim/README.md) covers game revision `5be4d56632c1`. Use `python -I -S -B game/qa/stillaim_check.py --port 5081` from a full checkout. The client checks the existing 500 ms threshold before sending equip and ping. Rejected selections leave the rack available and the wheel ready. The first state after a pause clears unfinished touches. Yerevan 2v2 went from six unintended weapon changes and two teammate markers to zero. Harbor went from four late touch actions to zero. Focus changes while scoped, crouching and firing passed for mouse and emulated touch on both teams. The test delays incoming state events on one local client. Check actual hardware and external WSS separately. No model, map, balance or server rule changed.

[Returning from another tab](../game/verification/arda-worlds/playagain/README.md) covers game revision `bd8c0217bf86`. Run `python -I -S -B game/qa/playagain_check.py --port 5081` from a full checkout. After a rejected Return, leaveRoom opens the panel containing the next action before focusing it. The duplicate tab keeps no stale return and cannot take an occupied seat. Chrome focused Play in all six Settings, Friends and Loadout cases across both teams, up from zero. A temporary identity failure kept Return on the same panel at 320 px. Two client modules changed. The SDK rebuilt their compressed forms. No game rule, sound or model changed.

[Movement and fire on reconnect](../game/verification/arda-worlds/returnrace/README.md) covers game revision `32edc758cd87`. Run `python -I -S -B game/qa/returnrace_check.py --port 5081` from a full checkout. On hold, Player.SuspendMovement clears horizontal movement while retaining vertical motion. Before the first returned state, Player.ResumeAfterHold ages shot feedback and sets the earliest acceptable input timestamp to the current room millisecond. Equal timestamps and commands without a timestamp retain the existing rules. In Chrome, drift after an interrupted sprint and two M4A4 shots fell from 602.0 and 603.9 mm to zero. All 16 new full-room WSS trials admitted one contender. Keep the 100 ms recoil case, 29,999 and 30,000 ms seat boundaries, ownership after repeated disconnects and the previous session checks.

[Reconnect timing](../game/verification/arda-worlds/seatclock/README.md) covers `9f1d82a454b6`. Run `python -I -S -B game/qa/seatclock_check.py --port 5081` from a full checkout. RoomDirectory.CheckSessions now uses one short-lived VerifiedPlaySession.Sweep per pass. It reuses a successful identity read only for that store. Each binding checks its own profile, session, expiry and revocation. Joins, commands and exits still read current data. With 16 active seats and 160 holds, 33 samples gave a median of 0.394 ms, down from 48.019 ms. All 3,145 player web files matched. Keep the 30 s expiry and fresh-command tests when checking concurrent returns.

[Action order and reconnect timing](../game/verification/arda-worlds/tickorder/README.md) cover the unchanged `e85cd5d17d88` package. From a full checkout run `python -I -S -B game/qa/tickorder_check.py --port 5081`. Use stream order for actions that share inputTimeMs. The test reader counts identical candidate states once. All 4,992 ordered deliveries matched on local WSS. With 16 active seats and 160 holds, a direct RoomDirectory.CheckSessions sweep took 47–50 ms at the median across three runs. Compare the [native profile](../game/qa/TickOrderChecks/README.md) and the four explicit/empty close runs after any change. Keep the identity check on each command.

[Walk, brake and crouch transitions](../game/verification/arda-worlds/cornerrun/README.md) cover the player and internal server at `e85cd5d17d88`. From a full checkout run `python -I -S -B game/qa/cornerrun_check.py --port 5081` and compare the installed DLL to the [player receipt](../game/verification/arda-worlds/cornerrun/player.json). Only Player.cs changed in the game. All 80 fixed cases and 1,332 input times agree on contact under five schedules. The 20 Hz loop can emit two snapshots with the same millisecond stamp. Preserve both and verify their order during the freeze run.

[Sprint contacts and moving reloads](../game/verification/arda-worlds/runningfire/README.md) covers the player and internal server at `2cc82dbc1045`. Run `python -I -S -B game/qa/runningfire_check.py --port 5081` from a full checkout. The previous and current web assets are identical. To distinguish a running build, also compare the installed PrismYard.Server.dll against the [player receipt](../game/verification/arda-worlds/runningfire/player.json). Both teams passed Chrome movement, delayed reload, jump and 3× checks. The first implementation also split walking steps and changed one bot room. The selected build retains the original bot and walking traces.

[All 17 weapons in Chrome](../game/verification/arda-worlds/chamberline/README.md) extends the checks on `c38933ac76b2`. From a full checkout run `python -I -S -B game/qa/chamberline_check.py --port 5081`. The [gallery](../game/verification/arda-worlds/chamberline/index.html) links each weapon to its local 3D model. The shooter held incoming packets until both browsers recorded the matching spent round. The earlier build needed a second press in all 34 team and weapon combinations. The current build accepted the first press in all 34. The gallery and tests live outside the player and internal ZIPs.

[First-shot reload](../game/verification/arda-worlds/volleydelay/README.md) is the verified pair at `c38933ac76b2`. Build both variants with `--checkpoint volleydelay`. The build machine keeps them in `../ARDA-Verified-c38933a/` and runs `.local-check/volleydelay/live` on ports 5080 and 5081. From a full checkout use `python -I -S -B game/qa/volleydelay_check.py --port 5081`. [Compare the controls](../game/verification/arda-worlds/volleydelay/index.html). Only the browser changed. The existing 500 ms stale-input limit now covers mouse and touch reload. An explicit R or tap can follow the first shot on the same socket before local ammo updates. The server alone commits the ammo change.

[Held Fire and room return](../game/verification/arda-worlds/focusreturn/README.md) is the preceding pair at `ec49cc5e5da0`. The build machine retains `../ARDA-Verified-ec49cc5/`. The transition button test keeps that candidate digest by default. Use `--candidate-sha256` with the pinned client.js digest for a later candidate.

[Local launchers and rollback](../game/verification/arda-worlds/harborseal/README.md) cover the previous verified pair at `a60262055980`. The build machine keeps both archives under `../ARDA-Verified-a602620/`. Use `--checkpoint harborseal` with this revision. Run `python -I -B game/qa/harborseal_check.py --port 5081` from that revision to verify its recorded trials and running assets. The ZIP uses 5083. Its Windows entry point calls Windows PowerShell without loading the shell profile. Local profile paths are unchanged. The Linux launcher has simulated coverage only.

[Map retry](../game/verification/arda-worlds/mapretry/README.md) at `fefb406afd9c` remains available for rollback under `../ARDA-Verified-fefb406/`. Its earlier installation is under `.local-check/mapretry/live`. Preserve local profiles. Follow START-HERE on another computer.

[Compare the focused buttons and the two arenas](../game/verification/arda-worlds/mapretry/index.html). When loading the arena fails after welcome, the browser already has a reservation for the player. Focus the visible Return to game action after disconnect so Enter includes the latest proof. Preserve the ordinary Join fallback when the player has no reservation. The original 30 second window applies after each disconnect.

[Switchyard](../game/verification/arda-worlds/switchyard/README.md) was the previous verified pair at `728fa6ade146`.

[See the new room and the late map response](../game/verification/arda-worlds/switchyard/index.html). An open socket can have a server seat before the client processes its welcome. On Leave or the 10 second timeout, send the explicit normal close and clear only an attempted return or a joined seat. Before upgrade, a timeout preserves a prior reservation. Verify that an old room cannot reclaim focus or replay a shot. Real disconnects retain the existing hold policy.

[Respite](../game/verification/arda-worlds/respite/README.md) was the previous verified pair at `8ba28d5f7e31`.

[Compare return controls and seat deadlines](../game/verification/arda-worlds/respite/index.html). While checking a return before opening its socket, Cancel return aborts the attempt, invalidates delayed callbacks and retains the local seat proof. Keep the server's original 30 second deadline. After expiry the server can issue a fresh seat on the original team. With both browser stores denied, the live document remembers its seat, but navigating to sign-in loses the lobby draft.

[Changeover](../game/verification/arda-worlds/changeover/README.md) was the previous verified pair at `c35b855981c6`.

[Compare both journeys](../game/verification/arda-worlds/changeover/index.html). A failed identity check before socket creation now releases the attempt through failConnection. A retained seat can be claimed again in the same tab. On expiry the returning player follows the sign-in link and recovers the lobby draft. A replacement process requires a new match. Reload old documents to pick up the client change.

[Halfturn](../game/verification/arda-worlds/halfturn/README.md) was the previous verified pair at `fc2404a5fbaa`.

[See the first turn](../game/verification/arda-worlds/halfturn/index.html). The shared renderer shrinks a canvas before growing its other dimension. Every map revision incorporates depot-renderer.js. Both catalogues and their 24 revision pairs are recorded in [catalog.json](../game/verification/arda-worlds/halfturn/catalog.json). Keep prior evidence tied to its own build. When the matching hand is resident at the other scale, an idle worker can warm its layers during a reload. This is disabled for reduced motion and devices reporting at most 2 GiB. Unknown memory allows preparation. No other hand is inserted.

[Pivot](../game/verification/arda-worlds/pivot/README.md) was the previous verified pair at `f020edaab717`.

[Reload and scope comparisons](../game/verification/arda-worlds/pivot/index.html). On a 512 ↔ 720 change the renderer retains the active team, slot and finish at the previous size before the next insertion. Scoped frames skip the hand, so the resize handler does this too. The 21-entry cache can still evict it under pressure. Dropping a queued reload leaves an in-flight job paired with its reply. An evicted job discards its reply without allocating layer canvases. Neither readiness nor the weapon's timing depends on these canvases.

[Crossfade](../game/verification/arda-worlds/crossfade/README.md) was the previous verified pair at `dbd8768a3e7d`.

[Compare switches](../game/verification/arda-worlds/crossfade/index.html). The client checks the rendered canvas after each waiting or playing frame. Only a change between the two surface sizes restarts preparation. While a request is in flight, the latest equip moves to the next available position. Index zero stays paired with the current worker response. The server still determines the active weapon and readiness. Check the first frame after rotation and rapid repeated orientation changes under pressure. The cache holds at most 21 surfaces.

[Cold Frame](../game/verification/arda-worlds/coldframe/README.md) was the previous verified pair at `57f172e74750`.

[Compare all 17 guns](../game/verification/arda-worlds/coldframe/index.html). The ordinary queue retains the first nine choices, then sends remaining firearms in catalogue order to the existing worker, one at a time. Gun Game uses the server's three slots. Matching surfaces move to the end of the bounded cache before requests start. An early draw still renders synchronously and wins over late responses. Background completion took about a second at the larger size in this run. Check direct entry under CPU and memory pressure next.

[Lens Return](../game/verification/arda-worlds/lensreturn/README.md) was the previous verified pair at `d4ffac68db1a`.

[Compare AWP motion](../game/verification/arda-worlds/lensreturn/index.html). In `client.js`, `turnView` divides horizontal input by three only while the scope is active. The old touch calculation already scaled its input. Pointer lock and arrow keys now use the same rule. The renderer participates in map versioning. All 24 revisions stayed fixed by keeping the adjustment in the input handler.

[Relay Keys](../game/verification/arda-worlds/relaykeys/README.md) was the previous verified pair at `3472ff8c5161`.

[Compare the first-person views and input results](../game/verification/arda-worlds/relaykeys/index.html). Choosing with a number or with the wheel over the arena returns keyboard focus when the loadout owns it. Wheel events over the arena while controls are released no longer equip an item. Tab, Escape inside the picker, touch actions and the 180 ms wheel interval keep their prior behavior.

[Trigger Window](../game/verification/arda-worlds/triggerwindow/README.md) was the previous verified pair at `8cd93d88064b`.

[Compare the picker](../game/verification/arda-worlds/triggerwindow/index.html). While the rack has focus, residual sprint updates no longer dismiss it. Returning focus to the arena still dismisses it. Only `loadout-hud.js` changed in the game.

[Selvedge sidearms](../game/verification/arda-worlds/selvedge/sidearms/README.md) was the previous verified pair at `3cf1d6c85b82`.

[Compare the pistols](../game/verification/arda-worlds/selvedge/sidearms/index.html). The reload angle for slots 18 and 31 is 0.245 radians. Slot 25 keeps its split magazine and 0.29 radians. The four build manifests are in `selvedge/`. Use `selvedge/sidearms/` for the new combat checks and viewer. The older [Spindle Quay material](../game/verification/arda-worlds/selvedge/index.html) remains at its original paths.

[Filament](../game/verification/arda-worlds/filament/README.md) was the preceding build at `0922bdae7987`.

[Compare cropped and full-camera materials](../game/verification/arda-worlds/filament/index.html). Crops pass their origin to the finish stage. Continue to index the pixel and depth buffers locally. The 792 cropped layers match the reference before compositing. All 96 moving Chrome samples match after compositing. Use `--all` with pendulum_layers.mjs. The wider movement test exposed an old sleeve cut on two pistols that do not use split layers. The later sidearm pass applied the tested angle.

[Pendulum](../game/verification/arda-worlds/pendulum/README.md) was the previous game build at `abfeb47bd2e5`.

[Compare the two new movements](../game/verification/arda-worlds/pendulum/index.html). Slots 19, 24, 25, 26, 30 and 33 have separate reload layers. Slot 25 keeps its short camera, with an independent origin for the magazine. For the six-slot checks use `--pendulum` on breech_views.py and bridle_worker.py. The sprint sweep caught a cropped Tec-9 cuff in 48 old samples. All 1,560 current moving samples pass. The cropped geometry matches the full-canvas masks. At that checkpoint, the studio sampled grain in cropped coordinates.

[Escapement](../game/verification/arda-worlds/escapement/README.md) was the preceding game build at `26e9bd996542`.

The first five equip jobs keep their priority. The worker now also queues slots 24, 26, 30 and 25. Use `--expanded` on quickdraw_cache.py and prepared quickdraw_matrix.py runs. [First-draw timings](../game/verification/arda-worlds/escapement/index.html) exclude the background wait. Heavy parallel testing reproduced long frame gaps in all three builds. None of the eight gaps over 50 ms intersected a reported long task. The cause remains open.

[Bridle](../game/verification/arda-worlds/bridle/README.md) was the preceding game build at `9f188f0a080e`.

The two compact models now move the magazine separately with the support hand. Compare [eight poses on each team](../game/verification/arda-worlds/bridle/index.html). At that checkpoint four slots used split reloads. If a worker import fails, the foreground renderer draws the same poses. The server still owns the transfer.

### Earlier checks · 21–22 December 2026

[Remainder](../game/verification/arda-worlds/remainder/README.md) adds an [offline 3D viewer](../game/verification/arda-worlds/remainder/index.html) of all 187 firearm variants. It reads meshes from a verified extraction during generation. Opening the HTML uses only the checkout. Two independent 17-room runs checked magazine state across equipment changes and 68 returns, including both sides of the last transfer. Actual AK-47 and AWP captures are separate browser tests. This viewer used the Anchor archives.

[Anchor](../game/verification/arda-worlds/anchor/README.md) was the preceding game build at `ec8e059ea8d0`.

Only client.js changed in the game. Resume ignores repeated Space and Enter keydowns. Review [native tab changes](../game/verification/arda-worlds/anchor/index.html), [private reload timing](../game/verification/arda-worlds/anchor/https.json), [synthetic stall](../game/verification/arda-worlds/anchor/stall.json) and [isolated backup recovery](../game/verification/arda-worlds/anchor/recovery.json) separately. A full room timed out waiting for a common state under concurrent load. The five further Chrome trials passed. [Beacon](../game/verification/arda-worlds/beacon/README.md) reproduced the same timeout at the third M4A4 reload with the archived driver. The historical log has no counters. The corrected driver checks ammunition conservation on all seats with the existing deadline. Use `handback_wss.py --checkpoint anchor --exhaust` with the internal package to check all 36 shots. [Review the separate WSS and two-player browser captures](../game/verification/arda-worlds/beacon/index.html). Both clean rebuilds reproduced the original ZIP bytes. No game files or ports changed.

The [Ratchet build](../game/verification/arda-worlds/ratchet/README.md) at `4eaf3a94bb38` is the previous player in `.local-check/ratchet-final/player`.

The [catalog](../game/verification/arda-worlds/ratchet/index.html) is an offline QA page. It uses the extracted package's renderer for all 187 side views and the live browser captures for the 17 base models. The trigger survives selecting the same slot. A real change cancels pending taps and fire. Hidden pages still consume audio events. Gain and active voices are silenced until visibility returns. Both background tests use disposable Chrome profiles. Check rapid tab changes and visible reload progress at freeze.

[Tumbler](../game/verification/arda-worlds/tumbler/README.md) at `6f1d3865e62c` supplies the comparison from `.local-check/tumbler-final/player`.

The two P90 and XM1014 portraits use the updated mesh geometry. Switching focus invalidates the pending 80 ms touch fallback. Audio preference writes propagate through browser storage to other tabs on the same origin. Check the gain, active sources and both settings panels after a mute toggle. Seat returns suppress the start badge only on the first restored playing state. The tests include simultaneous reloads and delayed equipment changes.

The earlier [Keyslot pair](../game/verification/arda-worlds/keyslot/README.md) at `a4dd1a9ae992` supplies the comparison. Its extracted player directory on this machine is `.local-check/detent-final/player`.

The server increments `equipSequence` only when the active slot changes and starts at zero on respawn. The client echoes `seenEquip` on Fire and Reload alongside slot and spawn. This distinguishes an old press when the same weapon is selected twice. Old clients can omit the counter and retain their earlier checks. Refresh them to get the new protection. The 3× and Reload buttons now share the short tap fallback. Check both the pointer events and actual state when testing on phones. A native click can be absent. Dragging either finger beyond 10 pixels cancels a selection.

[Hinge](../game/verification/arda-worlds/hinge/README.md) was verified at `3a95ad48739a`. Use `--checkpoint hinge` and `python -I -B game/qa/hinge_check.py --port 5081`. Local archives are in `../ARDA-Verified-3a95ad4/`. Both loopback ports serve the player build in `.local-check/hinge-final/live`. Keep the existing profile and use START-HERE on a fresh machine. Current clients echo the visible weapon slot for shots and reloads. The server discards either command if that slot differs. Older clients can omit this field. The loadout button and tiles can recover a short tap after 80 ms if Chrome omits its click. Drags, cancelled touches, stale presses and a primary tap during another button press are excluded. Check the separate 3× scope button next.

[Sable](../game/verification/arda-worlds/sable/README.md) was verified at `f6df8255d09d`. Use `--checkpoint sable` and `python -I -B game/qa/sable_check.py --port 5081`. Local archives are in `../ARDA-Verified-f6df825/`. Both ports serve the new DLL and 1,253 matching web files from `.local-check/sable-final/live`. On another computer use the source launcher in START-HERE. Keep the existing local profile. Commands echo the last observed spawn. The server ignores stale actions and checks older timestamped input against the individual player’s last defeat. Keep the original one-argument Respawn method for compiled and reflection-based map tests. An intermittent rack tap after a swipe remains open under concurrent browser load. The isolated test and six repeats passed.

[Lockback](../game/verification/arda-worlds/lockback/README.md) was verified at `07e8d23bccb3`. Use `--checkpoint lockback` and `python -I -B game/qa/lockback_check.py --port 5081`. Both archives are in `../ARDA-Verified-07e8d23/`. Both loopback ports served all 1,253 expected web files. Server source and player profiles remain unchanged. [Compare the AUG and FAMAS](../game/verification/arda-worlds/lockback/index.html). The magazine bar reads the authoritative remaining time. Fire on empty requests a reload when there is reserve. Clear pending touch releases and compatibility clicks with the rest of the controls.

[Sidestep](../game/verification/arda-worlds/sidestep/README.md) was verified at `80b61a2702a2`. Use `--checkpoint sidestep` and `python -I -B game/qa/sidestep_check.py --port 5081`. Both archives are in `../ARDA-Verified-80b61a2/`. Both loopback ports served all 1,253 matching assets after the refresh. The running profile and unchanged server code remain in place. Compare the [AK-47 and M4A4](../game/verification/arda-worlds/sidestep/index.html) with the same camera, colors and pose in Gyumri. For future rifle revisions regenerate the no-worker reload baseline and pass the matching finish report to the cache test.

[Eyepiece](../game/verification/arda-worlds/eyepiece/README.md) was verified at `349c090e930c`. Use `--checkpoint eyepiece` and `python -I -B game/qa/eyepiece_check.py --port 5081`. The player and internal ZIPs are in `../ARDA-Verified-349c090/`. Both local ports served 1,253 matching assets. Runtime retains the earlier binary from identical server source and the existing profile. Scope decoration stays in the client HUD to preserve all map revisions. The internal build pins a separate reviewed lobby digest for the same touch controls without the films.

[Deckview](../game/verification/arda-worlds/deckview/README.md) was verified at `eef320bff482`. Use `--checkpoint deckview` and `python -I -B game/qa/deckview_check.py --port 5081`. The player and internal ZIPs are under `../ARDA-Verified-eef320b/`. Both loopback ports served all 1,253 matching web files after refreshing client.js, yard.css and compressed copies. The local process retains the earlier binary from identical server source and the same profile. See the [21 weapon views and HUD comparisons](../game/verification/arda-worlds/deckview/index.html).

[Steadydraw](../game/verification/arda-worlds/steadydraw/README.md) was verified at `b85355b59d15`. Use `--checkpoint steadydraw` and `python -I -B game/qa/steadydraw_check.py --port 5081`. The player and internal ZIPs are under `../ARDA-Verified-b85355b/`. The running loopback game retains its profile and earlier server binary from identical server source. Both ports served all 1,253 matching web files after refreshing three client files and compressed copies.

The local reload pose holds at its furthest displayed point while a delayed sample catches up. Changes of player, spawn, slot, duration or reload sequence clear this limit. Cancellation, disconnect and completion clear it too. On small displays the playing phase brings the match into view once and reserves space for the action bar. Check [touch and packet delay captures](../game/verification/arda-worlds/steadydraw/index.html) before changing either behavior.

[Foyer](../game/verification/arda-worlds/foyer/README.md) was verified at `e4ff7d940d72`. Use `--checkpoint foyer` and `python -I -B game/qa/foyer_check.py --port 5081`. Both local ports served 1,253 matching web files after refreshing five scripts and their compressed copies in `.local-check/parallax/live`. This preserves the running profile and prior server binary built from the same server source. The clean pair lives in `../ARDA-Verified-e4ff7d9/`. Use the player ZIP for local play. The server ZIP is internal.

The lobby prepares the return slot, finish and size from a tab-local hint or starts with the default rifle for both teams. The reconnect request strips this hint. Only an exact match on team, slot, finish and size skips drawing the weapon from scratch. See the [first frame comparison](../game/verification/arda-worlds/foyer/index.html).

[Turnstile](../game/verification/arda-worlds/turnstile/README.md) was checked at `d51b5e2229e5`. Use `--checkpoint turnstile` and `python -I -B game/qa/turnstile_check.py --port 5081`. Both local ports served the complete 1,253-file web inventory from this revision. The existing process in `.local-check/parallax/live` retains the earlier server binary, the same server source and profile. The two model modules, compressed variants and four portraits were updated there. For a clean start use the unmodified player ZIP under `../ARDA-Verified-d51b5e2/`.

Run `node game/qa/firearm_portraits.mjs` after any model or studio edit. Use its `--write` option to refresh the HUD, then inspect the diff and rerun without that flag. [Galil AR and R8](../game/verification/arda-worlds/turnstile/index.html) keep the same projected muzzle locations in Gyumri. The next performance pass should preserve all 210 painted portraits and four sets of foreground pixels.

The two-player TLS checks now run on asyncio. The old threaded check could time out after a successful TLS handshake before the game endpoint ran. The [timing control](../game/qa/turnstile_wss.py) retains that client only behind `--diagnose`. Keep local test certificates inside the fixture. Before launch, repeat HTTPS and same-origin WSS through the founder's actual host with two external players.

[Quickdraw](../game/verification/arda-worlds/quickdraw/README.md) records the earlier pair at `6dead67f26f2`. At that revision use `--checkpoint quickdraw` and `python -I -B game/qa/quickdraw_check.py --port 5081`. The Quickdraw loopback process in `.local-check/parallax/live` had the previous server binary with six updated client modules and compressed variants. Both ports served all 1,253 matching assets. The separate unmodified player and internal server ZIPs are under `../ARDA-Verified-6dead67/`. Use the current player ZIP for a clean start.

Keep equip-worker.js and reload-worker.js with their modules. The first prepares up to five common views in order. It skips the active slot on direct entry into play. The second prepares moving reload layers. Reduced motion skips reload preparation. A selection made before a worker replies renders immediately on the main thread. Verify stale and blocked workers with quickdraw_cache.py. The live rejoin replay delays incoming messages only. Turnstile records the HTTP/1.1 timing comparison above.

[Parallax](../game/verification/arda-worlds/parallax/README.md) records the previous pair at `51bc0ed86928`. At that revision use `--checkpoint parallax` and `python -I -B game/qa/parallax_check.py --port 5081` for the two receipts, 56 pinned assets and comparisons. The previous local instance used `.local-check/parallax/live` copied from the verified player, with loopback mail and the existing direct Windows profile. Ports 5080 and 5081 each returned 1,252 current client files. Keep the two extracted players unmodified for before and after tests.

Mouse down and up handle the scope and trigger independently, including overlapping presses. Keep the non-mouse pointer handlers and cancellation paths. The 3× replay requires both button orders with pointer lock. The shared camera in firearm-studio.js keeps worker pixels identical to the local fallback. Package reload-worker.js with the finish modules. Check the 1-second preparation interval separately from an immediate reload. In Parallax reduced motion skipped reload jobs and first equip ran synchronously. Start with [the cold profile](../game/verification/arda-worlds/parallax/after/equip.json). The raster and finish functions in studio.js accounted for 61.2% of the non-idle main-thread samples.

[Breech](../game/verification/arda-worlds/breech/README.md) records the previous pair at `56f3baa47ddf`. At `be4dd53bc`, use `--checkpoint breech` and `python -I -B game/qa/breech_check.py --port 5081`. After a desktop restart both local ports ran the verified player from `.local-check/breech/player` with loopback mail and the existing direct Windows profile. Each served 1,250 matching assets.

The receiver, magazine and supporting glove on slots 19 and 33 share a projection. Breech rendered their layers on first reload for each cached sprite. The room clock drives the reach, removal and return. Normal carry and reduced motion use the depth-tested composite. Check both teams during simultaneous sprint and reload before trimming the off-screen margin. The top and left offsets also determine the muzzle origin.

[Gauntlet](../game/verification/arda-worlds/gauntlet/README.md) records the previous pair at `074d2be3c5f1`. At `c12f9c3f8`, use `--checkpoint gauntlet`. Run `python -I -B game/qa/gauntlet_check.py --port 5081` for both receipts, 53 pinned files and the latest comparisons. Both running HTTP ports served 1,250 client assets. Fresh Chrome profiles tested registration and restoration via the real UI over private HTTPS on the extracted internal package.

Loadout-view uses handSprites for the 21 equipped weapons. The new held-blade module projects a close-up mesh through the firearm studio, using the selected finish faces and a dedicated closed palm. Deploy gloves.js and held-blade.js before loadout-view.js when refreshing an existing local copy. A 145 ms cosmetic draw cancels on the next blade pulse. Coalesced firearm receipts no longer trigger a false second reticle pulse. The stride fixture compares interrupted and clean draws at matching times and confirms the settled pose after 145 ms.

[Handback](../game/verification/arda-worlds/handback/README.md) records the prior local pair at `a84f1bb0001b`. At `aa15cc385`, use `--checkpoint handback` for both packages. Run `python -I -B game/qa/handback_check.py --port 5081` for both receipts, client files, revisions and evidence. The running HTTP process serves the updated client. Fresh isolated instances tested the new server routes with TLS.

The two WebSocket endpoints accept GET and extended CONNECT. Chrome on an HTTP/2 origin previously got 405 after a successful login. Both endpoints retain GameConnection validation. The authenticated Chrome socket fixture reconnects both teams in turn and then pairs them in the queue. Next use the full game UI on HTTPS and repeat on the actual proxy after provisioning. Keep the intermittent threaded HTTP/1.1 timeout as a separate issue.

LongEmitterFeedback accepts a switch only with a complete matching firearm receipt. For a manual switch the muzzle uses the last known aim for the previous gun when available. Gun Game uses current aim because progression occurs on the scoring shot. The server still supplies the endpoint.

[Shoulder](../game/verification/arda-worlds/shoulder/README.md) records the prior local pair from `f7f74ce3f851`. At `3362429b`, use `--checkpoint shoulder` for both packages. Run `python -I -B game/qa/shoulder_check.py --port 5081` to check the receipts, world revisions and 52 client files. Omit the port for offline use. The two running ports served all 1,249 player assets. Both fresh packages ran separately.

The main client connects `MovementView.onPeers` to `LongEmitterFeedback.presentPeers`. This supplies horizontal and vertical interpolation before the first trace draw. Resolve once against the same spawn, slot and pulse, then leave the world origin fixed. When combining an equip with a previous shot, use the original gun and skin for the fallback. Verify the first-seen gun-to-knife receipt separately. Signal's two slightly overextended support poses now translate both hands together before solving the elbows.

The first local WSS run failed during the Yerevan two-player exercise. The retained output omitted the failing assertion. Eight complete reruns passed. The WSS fixture now records the failed stage, seats and frame counts. Recheck reconnects alongside full rooms before freeze and retain complete local logs without accounts or tokens.

[Sightline](../game/verification/arda-worlds/sightline/README.md) records the prior local pair from `5ca5b6c84df3`. At `646e4f8a5`, use `--checkpoint sightline` for both builds and `python -I -B game/qa/sightline_check.py --port 5081` to check the records and current client. Omit the port for offline use. The only runtime change is in `loadout-view.js`. It samples carry from server stance and ground transitions. The hand pivot controls both the local draw and the projected shot origin. Keep rotation and projection together. The new client served on 5080 and 5081 uses the existing local server process. Both newly packaged servers were tested separately.

[First contact](../game/verification/arda-worlds/sightline/coalclay/summary.json) matched across 560 physical pairs when switching team labels. In the scripted push, the second moving shot caught a pottery corner. Changing the trigger timing changed the lead. Leave the collision and spawn data intact. Recheck distant hands and interrupted equipment transitions under network delay before freeze.

[Crossing](../game/verification/arda-worlds/crossing/README.md) verified the previous Threshold packages. At `e96066493`, run `python -I -B game/qa/crossing_check.py --port 5081` for this evidence. The local test server now takes an optional TLS context. It still uses HTTP by default. The TLS runner generates one temporary loopback certificate per start and uses isolated in-memory mail. Both live HTTP ports matched all 1,249 player assets.

The scripted Coalclay tests retain missed ranks as unobserved. Use the delayed 17-second control for third and fifth arrivals. Keep normal and rotated spawn results separate. The 32 rotated cases only modify the test fixture in memory.

### Shots against close cover · 21 December 2026

[Threshold](../game/verification/arda-worlds/threshold/README.md) records the previous local pair from `971f76aab44f`. For that revision pass `--checkpoint threshold` to both package builders. Run `python -I -B game/qa/threshold_check.py --port 5081` or omit the port for local source verification. Earlier checks refer to their own packages.

Only `wwwroot/long-emitter-feedback.js` changed in the game since Frontdoor. The local shooter keeps a visible muzzle alignment for unscoped near misses. Adjusting the depth of the effect preserves the camera projection over facade trim. Keep the server endpoint, remote cues, scoped shots and hit marker independent. The [media comparison](../game/verification/arda-worlds/threshold/media.json) confirms the internal package still includes the Tokyo radio performance even with the intro files excluded.

### Lobby and match entry · 21 December 2026

[Frontdoor](../game/verification/arda-worlds/frontdoor/README.md) records the previous Windows pair from `710417af7043`. Use `--checkpoint frontdoor` for both package builders. Run `python -I -B game/qa/frontdoor_check.py --port 5081` for the running game or omit the port to check source files. `gunmetal_check.py` still covers 46 art assets. Run the historical `safestop_smoke.py` on `b485f705bfde` for its matching client digest.

Keep preferred world, mode, size, access and archive state separate from temporary host and mode overrides when saving the account draft. Look up the room again on return. A 401 wallet response is normal for a confirmed guest. The lobby then shows the base finish. The new client and menu stylesheet are the only runtime changes since the firearm build.

### Firearm art · 21 December 2026

[Gunmetal](../game/verification/arda-worlds/gunmetal/README.md) records player and internal server builds from `b485f705bfde`. The local ZIP retains the intro. The internal server omits it. Earlier distribution evidence remains pinned to the builds it tested. The 24 world revisions still match Safestop.

The 17 firearm meshes live under `wwwroot/assets/arda/devices/bases`. Keep their slot, hand contact and finish IDs stable. `studio.js` shades the shared artwork for the shop, HUD and cached gloved view. `held-firearm.js` projects the muzzle together with the model. `loadout-view.js` applies motion and stores up to 20 views across the two display resolutions. After art changes, run `node game/qa/firearm_portraits.mjs --write`, then repeat without `--write` to verify the icons. [Compare the 17 shots](../game/verification/arda-worlds/gunmetal/index.html) offline. Run the browser test against a fresh extraction using the linked instructions.

### Carryover · 21 December 2026

[Completed-match recovery and scope](../game/verification/arda-worlds/carryover/README.md) passed on isolated data. Run `python -I -B game/qa/carryover_verify.py` to verify the saved results. The game did not change. The shared QA launcher creates a fresh profile by default. Its explicit reuse option opens the complete copy inside the test work directory. The Ranked setup callback now supports either disposable registration or a fresh sign-in. Both paths ran in Chrome.

Restore a consistent set of stores with the process stopped. A separate [service rehearsal](../game/verification/arda-worlds/carryover/native/README.md) verified replay following interrupted writes. Last results, rating history and Pass XP persisted. Active sockets, in-flight rounds, real provider recovery and host-specific storage were outside this test. Keep the two Dispatchcheck archive hashes as the December 21 preview references.

### Lastseat · 21 December 2026

[Server and player checks](../game/verification/arda-worlds/lastseat/README.md) use the Dispatchcheck ZIP digests. Run `python -I -B game/qa/lastseat_verify.py` offline. With each archive two concurrent 8v8 rooms exercised four groups of lost connections, plain and compressed peers, explicit departures, new arrivals and late returns after 30 seconds. Every observed ping belonged to a current member of the recipient's team. The original client test helper now skips the film only when its button exists. The game and release inputs are unchanged.

[Two Chrome profiles](../game/verification/arda-worlds/lastseat/browser/README.md) preserved their separate audio choices through transport loss and page reload. [Five modes](../game/verification/arda-worlds/lastseat/modes/README.md) passed on the internal server. The Ranked score, ratings and XP survived a browser refresh. Check process restart and restoration of an isolated backup separately. Keep physical device, external network, rights and provider checks open.

### Dispatchcheck · 21 December 2026

[Internal archive checks](../game/verification/arda-worlds/dispatchcheck/README.md) use two pinned Git inputs with unchanged gameplay. Run `python -I -B game/qa/dispatch_checks.py` and `python -I -B game/qa/dispatch_verify.py` to check failure cases and saved evidence. The publish helper writes the Git time into generated HTTP modification dates before recording the inventory. The new player manifest differs from the original in ZIP length, digest and inventory digest. Keep earlier evidence bound to the original ZIP.

The internal export requires the reviewed opening inventory and stripped lobby digest. It excludes the three films, two companion files and both local launchers. A disposable local SMTP double covered failed delivery and both verification paths. External delivery, public permissions and live host tests remain open. [Per-room costs](../game/verification/arda-worlds/dispatchcheck/state/README.md) and [per-frame costs](../game/verification/arda-worlds/dispatchcheck/frames/README.md) use the private Safestop assembly. Keep private frames uncompressed. Measure session turnover next.

### Relaybench checks · 21 December 2026

Use [the archive checks](../game/verification/arda-worlds/relaybench/README.md#reproduce) after the input-freshness changes. The original ZIP was tested with 32 disposable players in pairs of simultaneous 8v8 matches. Development and archive assemblies have different digests. Both ran the 24-sector checks. RelayCounters is a QA-only .NET startup hook passed to one disposable child process. Do not include it in the launcher. Keep the current compression and queue limits while profiling the shared state serialization and per-socket sends. Use real WSS and independent devices to assess host capacity.

### Safestop checks · 21 December 2026

The historical Safestop package is `.local-check/safestop-r4`. [Reproduce the tests](../game/verification/arda-worlds/safestop/README.md#repeat). Room snapshots include monotonic inputTimeMs, which the browser echoes as seenTimeMs. Refresh held movement and crouch every 160 ms. Stop held actions on a 500 ms gap. The 650 ms server deadline uses the time of the sample. Older clients and native actors omit the echo. After an interruption the observer uses the current remote location through one 50 ms tick to avoid blending through cover. Check browser-profile preferences after returning from a session or manual.

### Continuity checks · 21 December 2026

Continuity used `.local-check/continuity-r3`. [Reproduce the checks](../game/verification/arda-worlds/continuity/README.md#reproduce). Preserve a held seat in unfinished series. Handle changes to the held and active counts even when phase and round ID stay fixed. The shared renderer participates in 11 city map versions. Check each release manifest before comparing routes. Keep fresh archive data and saved profiles separate.

### Roundtrip checks · 21 December 2026

Roundtrip used `.local-check/roundtrip-r2`. [Run the snapshot check](../game/verification/arda-worlds/roundtrip/README.md#reproduce). Round reset clears old shot deadlines. Keep spawn and equipment transitions gated. Check that the HUD reads the server's series result. The negotiated state filter in GameConnection defaults to uncompressed sends. When changing the state envelope, repeat the [16-seat mixed-client test](../game/verification/arda-worlds/roundtrip/network/README.md). Profile server CPU before increasing room count.

### Trigger checks · 21 December 2026

Trigger used `.local-check/trigger-r1`. [Reproduce the session](../game/verification/arda-worlds/trigger/README.md#reproduce). Each firearm has a [server profile](../game/work/full-game/PrismYard.Server/FirearmProfile.cs). The shooter sees the accepted magazine state, fire mode, accuracy and cooldown. The chosen item at the time of firing determines the next legal shot time. A held trigger needs a new receipt or recovery from initial cooldown. Firing stops on empty, reload, equipment change and loss of controls. Player and bot hit tests share the shot direction and falloff. Do not infer current gun balance from older fixed-capacity reports.

### Stride checks · 21 December 2026

Stride used `.local-check/stride-r1`. [QA recipes](../game/verification/arda-worlds/stride/README.md) use isolated accounts. The simulation keeps the ground acceleration shared with bots. Air braking and steering use 2.4 and 9 game units per second squared. The launch multiplier lasts until landing. The server samples air at most 1/120 s apart and splits the landing interval. [Verification](../game/qa/verify_web_package.py) builds from committed files with separate local data. The local ZIP needs ASP.NET Core Runtime 10. Keep local mail out of production.

### Foldsignal checks · 21 December 2026

Foldsignal used `.local-check/foldsignal-r3`. Rebuild from source on a second machine. See [the repeatable checks](../game/verification/arda-worlds/foldsignal/README.md#starting-elsewhere). The four changed JS files and two updated atlas images affect one map revision. The client can reuse prepared Canvas geometry on the pending first preview when leaving Explore. It creates fresh projection and depth state and rejects mismatched scenes, revisions, lighting and detail. [Lifecycle and performance checks](../game/verification/arda-worlds/foldsignal/render/README.md) include resize, rapid return and WebGL.

[Gate images](../game/verification/arda-worlds/foldsignal/index.html) show existing dispatch geometry extended on both faces. Camera samples compare the address and train windows separately. The signs have no new collision or hit surfaces. See [paths and sightlines](../game/verification/arda-worlds/foldsignal/checks/regression.json) and [story history](../game/verification/arda-worlds/foldsignal/story/README.md).

### Echofoil checks · 21 December 2026

The Echofoil package was `.local-check/echofoil-r3`. Follow [START-HERE](START-HERE.md) on a different computer. The new checkout needs no local publication folder. Use [the offline and live checks](../game/verification/arda-worlds/echofoil/README.md#starting-elsewhere).

The comparison starts at Turnleaf `b92f578`. All 24 visuals have new revisions. [The atlas](../game/verification/arda-worlds/echofoil/atlas.json) keeps the original historical photographs and records Turnleaf and Echofoil revisions in each sector. The old `then` images predate Turnleaf. Use the new [sky pairs](../game/verification/arda-worlds/echofoil/sky/sightings.json) to isolate this release. The shared sky pass paints the craft before buildings and players. Paths are constructed on demand and reused.

Keep both browser tabs at the same material readiness before comparing draw counts. A decoded duplicate image can precede the renderer's onload callback. The Rosevault test records that callback. In the controlled Canvas trial the median interval from activation to the callback after the first draw fell from 389.35 to 219.75 ms. The deferred preview took 180.65 ms on return. Ordinary repeat visits went from 81.55 to 94.20 ms. Measure first entry, scene draw and return separately. [Results](../game/verification/arda-worlds/echofoil/render/README.md) cover foreground Chrome on this computer.

The second and third Echofoil packages share the same server assembly, map revisions and JavaScript. Only the stylesheet, compressed copies and static endpoint manifest differ. Narrow touch controls with a tried mark use the corner below 560 CSS pixels. [The game checks](../game/verification/arda-worlds/echofoil/checks/README.md) and [story cases](../game/verification/arda-worlds/echofoil/story/README.md) detail the repeated runs.

### Turnleaf checks · 21 December 2026

The Turnleaf package was `.local-check/turnleaf-r3`. Follow [START-HERE](START-HERE.md) to launch a clean copy and run `python -I -B game/qa/turnleaf_smoke.py --url http://127.0.0.1:5081`. The standard-library check can run offline without the URL. [The fresh build](../game/verification/arda-worlds/turnleaf/portable.json) used 1,322 staged files. Ports 5080 and 5081 each served 1,148 verified assets.

The only runtime files are `client.js`, `crew-log.js` and `yard.css`. The log stores a bounded list on the active tour and draws each local print when the journal is visible. Both filters and atlas navigation use existing visit state. [Story evidence](../game/verification/arda-worlds/turnleaf/story/README.md) covers all 256 fourth actions in two renderers. [Touch evidence](../game/verification/arda-worlds/turnleaf/touch/README.md) covers the 124 third screens and R3 retests. The [dock test](../game/qa/turnleaf_dock.py) samples every width from 511 through 560 px at 320 px high. The skiff camera intentionally crops the outer edge of its canvas.

All 24 map revisions and 144 atlas photos stayed fixed. [Regression results](../game/verification/arda-worlds/turnleaf/checks/README.md) cover both teams, 384 starts, 150 cover positions, bot paths, 2,211,840 sight samples, 22 guided walks, sound settings and performance. The paired simulation medians were 1,814.25 and 1,785.70 ms locally. Rosevault matched within each pair but recorded different submission totals between runs. Phone testing used Chrome emulation.

### Storyglass checks · 21 December 2026

The Storyglass package was `.local-check/storyglass-r3`. Follow [START-HERE](START-HERE.md) on a fresh machine. From the repository root run `python -I -B game/qa/storyglass_smoke.py` with Python 3.10+ and repeat with `--url http://127.0.0.1:5081` after startup. [Release checks](../game/verification/arda-worlds/storyglass/README.md) separate the album, open-journal fixes and the final Escape handler. The clean start used 1,321 files from the index. Both local ports served 1,147 verified assets.

The only runtime edits are `client.js`, `yard.css` and `assets/lobby-look/landmark-poses.js`. Clear `data-story` with the other visit flags. Preserve the dedicated layouts for the tug, skiff, imprint, jar and repair actions. On the third expanded visit Chrome sent a non-cancelable dialog event. The [keyboard replay](../game/qa/storyglass_escape.py) checks focus, clue, pose, held Escape and six answer cycles per story on two renderers. The [124 next decisions](../game/verification/arda-worlds/storyglass/checks/depth.json) produced identical records in Canvas and WebGL.

All 24 map revisions and 144 atlas pictures stayed fixed. The two new bearings kept the original 72 path traces and all 22 guided walks. [Play checks](../game/verification/arda-worlds/storyglass/checks/README.md) include both teams, 384 starts, 150 cover positions, 2,368 fixed bot visits, 2,211,840 sight samples and all four saved sound combinations. Local median simulation time changed from 1,844.17 to 1,847.93 ms. Touch results use Chrome emulation.

### Gatefold checks · 21 December 2026

The Gatefold package was `.local-check/gatefold-r2`. On another machine use the [fresh checkout instructions](START-HERE.md). Run `python -I -B game/qa/gatefold_smoke.py` from the repository root, then repeat with `--url http://127.0.0.1:5081` after startup. These checks need only the Python standard library. [Detailed evidence](../game/verification/arda-worlds/gatefold/README.md) includes the offline guide, the 48 paired views and the local replays on 5080 and 5081.

Only `yard.css` and `assets/lobby-look/landmark-poses.js` changed in the client. Enter through the lobby Explore button to use the new poses. The lobby illustration and tour poses still use their own cameras. No map revisions changed. The two standing positions now clear the aid station and canal by 825 mm and 1,475 mm after expanding each collision bound by 450 mm. The [path replay](../game/qa/gatefold_paths.mjs) covers 112,957 steps, separate from the 22 guided walks. Four pairs of local simulations took 1,848.08 and 1,870.73 ms at the median. The Chrome touch checks use emulation.

### Wayfinder checks · 21 December 2026

The Wayfinder package was `.local-check/wayfinder-r2`. Both ports 5081 and 5080 use the same publisher output. A fresh checkout only needs the [startup steps](START-HERE.md) and `python -I -B game/qa/wayfinder_smoke.py`. Pass `--url http://127.0.0.1:5081` after starting the game. The smoke test compares the saved records, server sources, album, game images and client hashes. A fresh publish can have a different binary hash because the build embeds Git metadata.

[Wayfinder](../game/verification/arda-worlds/wayfinder/README.md) changed the tour CSS and journal filter handler. At 568 × 320 the target was visible at 72/72 stops, up from 3/72. Map revisions, bot routes, cover checks, 22 walks and all 144 atlas images stayed stable. Emulated phone tests found a 1 px text overhang at Frostwheel with a pinned card at 512 × 320. The entrance trial in `game/qa/wayfinder_entrance.py` runs on a test page only. Preserve the original entrance shots before changing that rule.

### Bridgeview checks · 21 December 2026

The Bridgeview package was `.local-check/bridgeview-live`. [Start on another computer](START-HERE.md) and run the [smoke check](../game/qa/bridgeview_smoke.py). Only yard.css changed in the game. The visible reverse button identifies a crossing. The district button also covers neighboring tour stops on desktop. The keyboard layout keeps the movement hint inside the panel. Touch users get separate journal and picture panes on short landscape screens.

The [guide](../game/verification/arda-worlds/bridgeview/README.md) uses seven WebGL views sampled along each of 48 walks. Heights are checked against the server walk surfaces. Both local addresses served 1,147 matching assets and passed Breakwater checks. The [next survey](../game/verification/arda-worlds/bridgeview/neighbours/survey.json) records the neighboring stops at 320 × 568 and 568 × 320.

### Chartfold checks · 21 December 2026

The Chartfold package was `.local-check/chartfold-r2`. A new machine can use [the launcher](START-HERE.md) and [standard-library smoke check](../game/qa/chartfold_smoke.py). The [release](../game/verification/arda-worlds/chartfold/release.json) changes only client.js, exhibit-switch.js and yard.css in the game. The same-revision atlas snapshot carries the visible clue and cloth state. A fresh first frame can then advance a timed story. Check the [ten return cases](../game/verification/arda-worlds/chartfold/checks/README.md) when changing loading, revision handling or the journal.

Both ports served 1,147 matching assets and passed Water tug, including the installed atlas round trip. The [browser report](../game/verification/arda-worlds/chartfold/clue/README.md) distinguishes WebGL touch from Canvas keyboard for first stops and switches inputs for longer detours. The [next survey](../game/verification/arda-worlds/chartfold/crossing/survey.json) measures ordinary front-line crossings separately.

### Moorleaf checks · 21 December 2026

The Moorleaf package was `.local-check/moorleaf-live`. [Start on another machine](START-HERE.md) and run the [Moorleaf smoke test](../game/verification/arda-worlds/moorleaf/README.md#starting-elsewhere). Five web files changed. The SDK embeds the source commit in the server version. [QA](../game/verification/arda-worlds/moorleaf/checks/README.md) matched 3,994 method bodies and 37 player fields. HTTP verifies client files, health and revisions.

`postcard-marks.js` supplies 24 drawings. The pin in `pinned-postcards.js` follows the saved image’s world even across atlas travel. The stored pixels stay in IndexedDB for that browser origin. `field-journal.js` resets Postcards on selection and reopen. Keep the return from an enlarged image on its previous list entry. Verify a full store, removal and reload as well as a successful pin.

`rival-motion.js` uses consecutive same-life stationary snapshots and the server’s walking and targeting flags. The first turn can take 75 ms. Rounding noise in a repeated heading must not restart it. Check regular delivery, a fixed delay and all eight shifted queues. Network delivery and touch were simulated.

The [atlas experiment](../game/verification/arda-worlds/moorleaf/trial/toolbar.css) runs inside a test page only. Narrow its scope to atlas arrivals before integrating it. Preserve the field journal controls, clue, camera, pin status and return button.

### Towline checks · 21 December 2026

The Towline package was `.local-check/towline-live`. [Start on another machine](START-HERE.md) and use the [Towline smoke check](../game/verification/arda-worlds/towline/README.md#starting-elsewhere). Rebuild the server and reload the page. Verify the three client files over HTTP. Server hashes refer to local inputs and the tested package.

`GameRoom.SnapshotPlayer` computes the public heading and `walkYaw` from the same current controller. The 36 previous fields matched in 53,260 player records. In `rival-motion.js` the 1,080°/s limit applies to the shortest displayed turn during continuous walking. A missing flag falls back to the old blend. Test 30, 60 and 120 Hz with queued and orderly arrivals. Keep `snapYaw` immediate even when two packets have the same heading.

`client.js` marks the main story opening and Water tug. `yard.css` arranges controls at 320–420 px in portrait and borrows the side toolbar for the tug in landscape. [Width tests](../game/verification/arda-worlds/towline/widths.json) compare the next choice, return and camera at five widths. [Keyboard records](../game/verification/arda-worlds/towline/keyboard.json) agree with Waypane. Four older Brineglass scene heights differ in both current builds. Use the immediate predecessor when comparing desktop layout.

### Waypane checks · 21 December 2026

The Waypane package was `.local-check/waypane-live`. [Start on another machine](START-HERE.md) with the tracked launcher and the [Waypane checks](../game/verification/arda-worlds/waypane/README.md#starting-elsewhere). Rebuild the server and reload the client together. HTTP checks cover the five changed web files and the 24 revisions. The smoke test checks the server sources locally. It cannot authenticate the running binary over HTTP.

The entrance sign is defined in `sector-brief.js`. Keep `client.js`, `index.html` and `yard.css` in sync when adjusting the dialog. Measure after fonts and two animation frames, and test immediate saves separately. [First-frame measurements](../game/verification/arda-worlds/waypane/panels/README.md) caught a transient Cinder Library height difference on Canvas. Both releases settled at 288 × 147.

`GameRoom.Bots.cs` and `GameRoom.cs` supply `snapYaw` for fresh Breakwater bot targets. `rival-motion.js` uses it on receipt. A missing flag retains the prior behavior. [48 room comparisons](../game/verification/arda-worlds/waypane/checks/README.md) matched the previous 35 player fields. Browser delivery schedules and touch input were simulated. Repeat on a real network and phone when available.

### Kilnrest checks · 21 December 2026

The Kilnrest package was `.local-check/kilnrest-release`. [Start on another machine](START-HERE.md) from tracked sources. The smoke check verifies both changed assets over HTTP, all 24 revision IDs and local server hashes. Preserve the fresh fetch and the stale response guards in `openInspection`. Test silent keyboard and touch gestures followed by a join, and each saved combination on its own.

[Release evidence](../game/verification/arda-worlds/kilnrest/README.md) includes 112 opening traces and a second 112 under concurrent load. A Glaze single-choice desktop image can be shorter. Verify each downloaded PNG against the rendered frame of that visit. The tray geometry, lighting, mesh lifetime and fixed poses match Claylight.

### Wakebend checks · 21 December 2026

The Wakebend package was `.local-check/wakebend-live`. [Start on another machine](START-HERE.md) with a fresh server build. The client, atlas and map revisions all match Claylight. The [portable check](../game/qa/wakebend_smoke.py) checks local server source and recorded assemblies. Its optional HTTP check verifies health, maps and client samples. The HTTP results alone cannot identify the running binary.

`PrepareBotMovement` stores the latest walk heading per life. `TurnOnFoot` takes the short arc with elapsed time clamped to 100 ms. `SnapshotHeading` falls back to actual yaw on a missing or old controller, during aim or rest, outside play and outside Breakwater. It never advances on a read. [Actual room snapshots](../game/verification/arda-worlds/wakebend/checks/README.md) stayed within 19.8° on schedules up to 55 ms. The [60 Hz replay](../game/verification/arda-worlds/wakebend/turns/README.md) capped the same type of turn at 6°. Neither figure bounds the interval between packets received by a remote client.

### Claylight checks · 21 December 2026

The Claylight package was `.local-check/claylight-live`. [Start on another machine](START-HERE.md) from the tracked source. All 24 map revisions changed with the shared renderer. [Layout and movement checks](../game/verification/arda-worlds/claylight/checks/README.md) matched Goldrim. Validate the [four changed asset hashes](../game/verification/arda-worlds/claylight/release.json) and every revision.

Glaze inspection makes 65,066 lighting queries instead of 97,980. The bitset is now 8,136 bytes. ArenaView releases its WeakMap at tray close. Surface, depth, frame and lens data belong to the current canvas. [Image and resource tests](../game/verification/arda-worlds/claylight/glaze/README.md) include context recovery and weak-reference checks. [Timing](../game/verification/arda-worlds/claylight/README.md#glaze-circuit-timing) distinguishes first openings, first draws, reopens and sowing. Keep the 708 ms opening in the data and retest the delay outside rendering. The direction of Canvas reopen changes differed between runs.

### Goldrim checks · 21 December 2026

The Goldrim package was `.local-check/goldrim-ready`. [Fresh checkout instructions](START-HERE.md) use the tracked runtime inputs only. The [release](../game/verification/arda-worlds/goldrim/release.json) changes client.js and yard.css. No revisions, server sources or atlas plates changed. Validate both client hashes even when all map revisions match.

The [marked carving](../game/verification/arda-worlds/goldrim/story/README.md) uses the existing aspect ramp from 1.53 to a maximum 55 mm eye drop. The new two-pane layout applies to coarse landscape input at 470–699 CSS px wide, up to 440 px high, with the walk hidden and the frame unexpanded. It reserves screen insets. [Performance and replay](../game/verification/arda-worlds/goldrim/README.md) distinguish fixed-size drawing from layout. The [native comparisons](../game/verification/arda-worlds/goldrim/checks/README.md) used identical clocks to control for differing live snapshots.

### Amberfold checks · 21 December 2026

The Amberfold package was `.local-check/amberfold-live`. For another computer see [START-HERE](START-HERE.md). [Four files changed](../game/verification/arda-worlds/amberfold/release.json) in the game. Rosevault alone changed revision. Its two start X coordinates changed together, the detached petal uses the sorter’s lamp material and the two [visible atlas plates](../game/verification/arda-worlds/amberfold/plates.json) were regenerated. The staged launch reproduced 1,319 inputs and 1,237 web files. Both local ports matched the preview on 1,145 HTTP files.

Use `python -I -B game/qa/amberfold_starts.py` for the paired room and deck evidence. All [12,354 old movement samples](../game/verification/arda-worlds/amberfold/opening/README.md) remain clear. Expect four changed deck approaches, two extra ticks at A3 and three at A7. The [moving checks](../game/verification/arda-worlds/amberfold/checks/README.md) record different pursuit times at C3, C7, A3 and A7. Keep both the original and current timings when testing control of the deck.

### Raincurl checks · 21 December 2026

The Raincurl package was `.local-check/raincurl-live`. Use [START-HERE](START-HERE.md) for a clean checkout. The [three changed modules](../game/verification/arda-worlds/raincurl/release.json) affect the delivery animation in Coil Market and inspection setup in Glaze Circuit. Shared renderer changes update all 24 revision identifiers. All 814 combat meshes, 966 placements and 144 atlas files matched Quaymark. The fresh launch used 1,319 inputs and 1,237 web files. Both ports matched 1,145 served files.

The [lighting replay](../game/verification/arda-worlds/raincurl/glaze/README.md) relies on the same immutable scene, revision, sample order and a single non-unit shade. The bitset occupies 12,248 bytes on this scene. Keep the full bake as fallback. Check context recovery, both renderers, same-click saves and return from another world. Local median reopen times fell from 230 to 76.9 ms in WebGL and from 262.3 to 123.4 ms in Canvas. Isolated Canvas cold entry rose from 230.15 to 242.20 ms. The [occupied opening test](../game/verification/arda-worlds/raincurl/openings/README.md) at Rosevault requires checking the actual victim of a shot as well as the two endpoints of the sight ray.

### Quaymark checks · 21 December 2026

The Quaymark package was `.local-check/quaymark-ready`. Use [START-HERE](START-HERE.md) on another computer. Shared renderer changes updated all 24 [revision identifiers](../game/verification/arda-worlds/quaymark/release.json). The one altered combat mesh is `rime-ferry`, from 892 to 918 faces. All 144 [atlas files](../game/verification/arda-worlds/quaymark/atlas.json) stayed fixed. The clean launch checked 1,319 inputs and 1,237 packaged web files. Both player ports matched the final preview across 1,145 HTTP assets.

[The bowl](../game/verification/arda-worlds/quaymark/glaze/README.md) marks shoot faces by identity, omits their triangles from each material and updates the lighting of exposed vertices. Keep vertex order, normals, batch metadata, GPU recovery, software rendering and release on every exit. WebGL 800 median transition time fell from 194.4 to 17.5 ms. Reopening deliberately starts fresh. All 32 bowl cards and 198 trolley visits matched the [earlier controls](../game/verification/arda-worlds/quaymark/returns.json).

### Seedrise checks · 21 December 2026

The Seedrise package was `.local-check/sprout-live`. Use [START-HERE](START-HERE.md) on another computer. The [release](../game/verification/arda-worlds/seedrise/release.json) changes only `seed-trays.js`, `client.js` and `yard.css`. Glaze Circuit is `a2014da659bd`. All 144 [atlas pictures](../game/verification/arda-worlds/seedrise/atlas.json) stayed fixed. The clean launch used 1,319 inputs and matched 1,237 web files. Both game ports and the preview matched the server assembly, all 24 arena revisions and 1,145 HTTP assets.

The inspection client restores the ordinary scene on leaving the joined step, closing or failure. Exercise both the [bowl](../game/verification/arda-worlds/seedrise/views/README.md) and the [rescue trolley](../game/verification/arda-worlds/seedrise/cableway/README.md) after changing scene selection. All 814 combat meshes stayed fixed. The first callback interval at a bowl transition reached 195–199 ms median. [Preparing both geometries](../game/verification/arda-worlds/seedrise/README.md#drawing-times) before measurement brought it to 18.6 ms WebGL and 40.05 ms Canvas. The trial retained 16 MB of typed arrays and excluded preparation. The regular build still prepares the geometry at the transition.

### Pinroll checks · 21 December 2026

The Pinroll package was `.local-check/pinroll-live`. Use [START-HERE](START-HERE.md) on another computer. The [release](../game/verification/arda-worlds/pinroll/release.json) covers the radio mesh, the **Five beats** atlas image and one CSS selector. Resonance changed to `92003f525f87`. The other 23 revisions stayed fixed. Use the [Pinroll atlas](../game/verification/arda-worlds/pinroll/atlas.json) as the baseline. The [clean launch](../game/verification/arda-worlds/pinroll/portable.json) checked 1,319 inputs and 1,237 package assets. Both local game ports matched the preview across the server assembly, 24 arenas and 1,145 HTTP assets.

The [radio](../game/verification/arda-worlds/pinroll/heads/README.md) grew from 740 to 806 faces. The five pin centres and heights match the previous build. At 288 × 136 and 1× each front head contributes 15–16 strong pixels, previously 6–8. Isolate the head and handle masks in both renderers. Background pixels in a full 1× WebGL tour postcard can vary on successive saves. [Local measurements](../game/verification/arda-worlds/pinroll/README.md#local-drawing-times) compare the two releases and a second copy of Waystitch. WebGL paired medians changed by 0.00 ms and Canvas by +0.15 ms. Waiting for a pixel on every frame was slow in all three Canvas pages. The separate [432-frame test](../game/verification/arda-worlds/pinroll/pacing.json) had a 19.8 ms median callback interval without forced pixel reads.

In the [jar view](../game/verification/arda-worlds/pinroll/jar/README.md), match the closed-journal panel at both zoom levels. The existing 1× eye adjustment stays in place. At 1120 × 790 the corrected 2× canvas is 1044 × 552. With the journal open the panel still scrolls by 78 px. Test the separate selector trial with filters, saved cards, compact screens and both exits before extending it.

### Waystitch checks · 21 December 2026

The Waystitch package was `.local-check/waystitch-final-live`. Use [START-HERE](START-HERE.md) on another computer. The [release](../game/verification/arda-worlds/waystitch/release.json) has five changed game files. Frostwheel changed to `c11f2a2bdda5`. The updated prompts in `frontline-tour.js` affect eleven revision identifiers including Frostwheel. Only its mural mesh changed. Use [the new atlas](../game/verification/arda-worlds/waystitch/atlas.json) for the next comparison. All 144 atlas images stayed identical. A clean build checked 1,319 tracked inputs, 1,237 packaged assets and 1,145 served assets per port.

The [mural checks](../game/verification/arda-worlds/waystitch/checks/README.md) retain all 376 existing faces and add 49. Shutter rays sit between the horizontal blue stripe and the disk. The 240 paired story visits include both renderers and both inputs. The [colour-independent shape test](../game/verification/arda-worlds/waystitch/arrow/README.md) isolates two white arrow faces. Local paired finish times changed by 0.00 ms on WebGL 800, +0.05 ms on narrow WebGL and +0.10 ms on Canvas. The Canvas control also moved +0.10 ms.

The [jar fix](../game/verification/arda-worlds/waystitch/jar/README.md) supplies a rendered eye drop of up to 55 mm on the wide, motionless, standing 1× fine-pointer stop. It never changes the visitor’s feet or saved pose. Measure the actual camera ray for WebGL and Canvas. The older helper projects from the player position. Its checks still apply to controls, camera state and restoration.

### Presswell checks · 21 December 2026

The Presswell package was `.local-check/presswell-live`. Use [START-HERE](START-HERE.md) on another computer. The [release record](../game/verification/arda-worlds/presswell/release.json) covers four production files and both local ports. Only the existing van mesh contributes to the Ink Junction revision `c3cab534b890`. Use [this atlas](../game/verification/arda-worlds/presswell/atlas.json) as the next baseline. The new Last edition WebP replaces one image. The clean build used 1,319 tracked inputs, matched 1,237 packaged assets and verified 1,145 HTTP files per port.

The [QA guide](../game/verification/arda-worlds/presswell/README.md) covers 284 image pairs, the two entrance sequences and both releases. Paired local finish times changed by +0.05 ms on WebGL 800, 0.00 ms on narrow WebGL and +0.10 ms on Canvas. Three blended edge samples differed with unchanged silhouettes. The independent room clocks varied. The 64 matched schedules agreed. See [room and sight checks](../game/verification/arda-worlds/presswell/checks/README.md).

The toolbar follows the current inspection state. Preserve the ink canvas minimum while keeping the handle clear of Expand. The 320 px print postcard captures the full 334 × 205 canvas. Compact jar controls apply only to the ordinary portrait touch view, 1×, up to 420 × 660 with the journal closed. Verify retry, restore, reopen and the 2× and expanded controls after any change.

### Giltbarb checks

The Giltbarb package was `.local-check/giltbarb-inset-live`. Rebuild elsewhere from [START-HERE](START-HERE.md) and run the [portable check](../game/verification/arda-worlds/giltbarb/README.md#starting-elsewhere). Of the two [changed files](../game/verification/arda-worlds/giltbarb/release.json), only `assets/worlds/marrakesh/quill.js` contributes to the world revision. Dyer’s Cut moved to `97e4633fbb86`. Use the [Giltbarb atlas](../game/verification/arda-worlds/giltbarb/atlas.json) as the next baseline. All 144 pictures match Slingpost. Clean startup used 1,319 staged inputs and matched 1,237 packaged files. Each port served all 1,145 checked HTTP assets.

The [jar fit](../game/verification/arda-worlds/giltbarb/checks/README.md) covers all 253 vertices, including the mounting plate. Retain both slope breaks, the 1.8271 mm minimum lateral clearance and the open notch. Paired median changes were zero on this computer, with Canvas p95 at 20.8 ms. The final CSS adjustment at 416–421 px content width affects the skiff only. The game assembly matched the first package. Layout tests and both player routes ran on the final package. Touch was emulated in Chrome.

For the [next press trial](../game/qa/giltbarb_ink.py), use `choiceSite` in `client.js` and `imprintSites` in the Ink Junction scene. Measure actual taps before changing the camera. A 568 × 320 screen leaves a 504 × 64 ordinary canvas. Even at 2× the wells are only 27.248 CSS px apart.

### Slingpost checks

The Slingpost package was `.local-check/slingpost-live`. On a fresh checkout use [START-HERE](START-HERE.md) and the [portable check](../game/verification/arda-worlds/slingpost/README.md#starting-elsewhere). The [release](../game/verification/arda-worlds/slingpost/release.json) changes four files. Cerulean Lift alone changed revision to `38897772decb`. Use the [current atlas](../game/verification/arda-worlds/slingpost/atlas.json) as the next baseline. The clean build used 1,319 staged inputs and matched 1,237 packaged assets. Ports 5080 and 5081 each served 1,145 checked HTTP assets.

[Handline](../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/lisbon/handline.js) interpolates from the current fractional level over 640 ms. It caches the last mesh for each canvas. Pass numeric RGB triples to the dynamic renderer. The prepared sky and fallback both use the same inspection callback. The [mesh test](../game/qa/slingpost_motion.mjs) covers 316 reversals. The [game checks](../game/verification/arda-worlds/slingpost/checks/README.md) retain 814 static meshes and all 144 atlas frames. Local paired block medians rose by 0.25 ms and 0.05 ms on WebGL and 0.20 ms on Canvas. Canvas remains over 16.7 ms. Keep hardware timing separate from Chrome touch emulation.

### Quillmark checks

The Quillmark package was `.local-check/quillmark-touch-live`. Use [START-HERE](START-HERE.md) and [the Quillmark smoke test](../game/verification/arda-worlds/quillmark/README.md#starting-elsewhere) elsewhere. A clean launch used 1,319 staged inputs, matched 1,237 packaged web assets and checked 1,145 HTTP assets per port. [Four source files](../game/verification/arda-worlds/quillmark/release.json) changed. Only Coalclay changed revision to `cee78a617c3c`. Start the next [atlas](../game/verification/arda-worlds/quillmark/atlas.json) refresh from this ledger.

[Paired checks](../game/verification/arda-worlds/quillmark/checks/README.md) cover 24 layouts, 3,987 compiled methods, 384 starts, 150 cover locations, 2,368 route visits and 22 guided walks. All 64 fixed-clock tapes matched. The first footsteps-only toggle timed out and passed when repeated alone. The initial low-return colour difference cleared in four fresh runs. [GPU evidence](../game/verification/arda-worlds/quillmark/colour/README.md) keeps the 2,176 Kestrel hashes and 3,264 mask pairs. On NVIDIA the additional difference at frame 73 is one colour level in a single pixel. Keep the hardware and readback order with each comparison.

### Bowline checks

The Bowline package was `.local-check/bowline-loft-live`. Rebuild using [START-HERE](START-HERE.md) and run the [Bowline smoke test](../game/verification/arda-worlds/bowline/README.md#starting-elsewhere). The clean build covered 1,319 staged inputs, 1,237 packaged web files and 1,145 HTTP assets per port. Compare [all five source hashes](../game/verification/arda-worlds/bowline/release.json), including the shared client, CSS and tour module. Spindle alone changed revision to `bb2f4f2829c9`. Use [this atlas ledger](../game/verification/arda-worlds/bowline/atlas.json) for the next capture.

The [paired checks](../game/verification/arda-worlds/bowline/checks/README.md) preserve all 24 layouts, 3,987 compiled bodies, 384 starts, 2,368 route visits and 22 walks. All 28 fixed silhouette pairs match in both engines. Two partial WebGL edge colours differed. Narrow WebGL p95 rose from 2.70 to 2.90 ms. Canvas median measured 24.80 ms. The [live route replay](../game/verification/arda-worlds/bowline/live.json) includes 61 scanner visits and 42 tug visits per input.

### Shutter checks

The Shutter package was `.local-check/shutter-live`. For a new machine follow [START-HERE](START-HERE.md) and run [the Shutter smoke check](../game/verification/arda-worlds/shutter/README.md#starting-elsewhere). A clean build used 1,319 staged files. All 1,237 packaged web assets matched and both ports served 1,145 checked assets. Kestrel alone changed revision to `269c8df579a0`. Verify the shared tour, stylesheet and atlas views module along with the lantern art and two WebP pictures.

[The suite](../game/verification/arda-worlds/shutter/checks/README.md) matched 3,987 compiled methods, 720 masks, 128 Kestrel routes, 192 door returns, 18,472 arrival samples and 245,904 accepted shots per build including repeats. Paired median changes were 0.000, −0.050 and −0.375 ms. Seven first Kestrel colour samples differed. Two controlled repeats reproduced the references. [Holding back the skyline](../game/verification/arda-worlds/shutter/checks/sky.json) did not reproduce the differing hashes. Keep the initial records and investigate the sky rendering path separately.

### Plimsoll checks

The Plimsoll package was `.local-check/plimsoll-crown-live`. For another computer use [START-HERE](START-HERE.md) and the [standard library verification](../game/verification/arda-worlds/plimsoll/README.md#starting-elsewhere). A clean build from 1,319 staged inputs matched all 1,237 packaged web assets. Both player ports served 1,145 checked assets each. Only Cloudbell changed revision to `d234cbf7f524`. Verify the shared CSS, client and tour as well as the mesh and two updated atlas images.

[Regression results](../game/verification/arda-worlds/plimsoll/checks/README.md) cover 3,987 compiled methods, 720 actor masks, both teams, 128 Cloudbell paths, 45,044 timing samples, 181,376 shots, silent defaults and saved audio choices. One half-covered WebGL edge changed a single green level. Live bot counts varied across independent clocks. Paired render changes were −0.050, 0.000 and +0.050 ms. [The results](../game/verification/arda-worlds/plimsoll/README.md) distinguish fixed views, guided cameras, simulated phones and outstanding hardware tests.

### Ripcord checks

The Ripcord package was `.local-check/ripcord-live`. Follow [START-HERE](START-HERE.md) for a fresh checkout and run `python -B game/qa/ripcord_smoke.py --url http://127.0.0.1:5081`. [Ripcord](../game/verification/arda-worlds/ripcord/README.md) follows Hemline at `456a197b`. Start the next comparison from [this atlas](../game/verification/arda-worlds/ripcord/atlas.json). Aid station and Clinic case changed. Saffron Tideworks is now `f34f8c5a38ff`. For Cinder check [the served scripts](../game/verification/arda-worlds/ripcord/release.json) because the camera feature leaves the map revision unchanged.

Only Send sets detailYaw. At 2× the renderer and compass use this angle until the visitor takes control. Keep the native walking camera separate. Retest immediate postcards and toggles, compass, manual turns and movement. [The field checks](../game/verification/arda-worlds/ripcord/checks/README.md) cover 3,987 compiled methods, 163,960 controlled shots per build, 720 masks and six existing pursuit contacts. Two full repeats matched after a Parallax colour variation. In three modes the median paired render changes were 0.000, 0.000 and +0.100 ms.

### Hemline checks

The Hemline package was `.local-check/hemline-final-live`. On another computer follow [START-HERE](START-HERE.md), then run `python -B game/qa/hemline_smoke.py --url http://127.0.0.1:5081`. [Hemline](../game/verification/arda-worlds/hemline/README.md) follows Rivetmark at `505f1b07`. Cinder Library changed to `6376e44de51f`. [Compare three assets](../game/verification/arda-worlds/hemline/release.json), including yard.css even if the current sector revision is unchanged. Use [the refreshed atlas](../game/verification/arda-worlds/hemline/atlas.json) for the next sector. Only 10-crew-now.webp changed.

The compact portrait rule requires a coarse pointer, width up to 360 px, height up to 650 px and both extra controls. Landscape requires coarse input, width at least 700 px and height up to 440 px. Verify the compass arrow, field journal filters, inner swiping and postcard pixels. [Regression results](../game/verification/arda-worlds/hemline/checks/README.md) cover all 3,987 compiled methods, 384 starts, 150 cover sites and 720 actor masks. Six existing pursuit contacts across the catalog remain. Paired median completed render times changed by +0.025, 0.000 and +0.050 ms. [The ports](../game/verification/arda-worlds/hemline/live.json) repeated 43 book visits, 34 Night watch steps and 12 circuit stops each.

### Rivetmark checks

The Rivetmark package was `.local-check/rivetmark-live`. From another checkout use [START-HERE](START-HERE.md) and `python -B game/qa/rivetmark_smoke.py --url http://127.0.0.1:5081`. [The new baseline](../game/verification/arda-worlds/rivetmark/release.json) follows Potsherd at `489de278`. Only Opal Viaduct changed map revision, to `3f52c65e2d64`. The [van](../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/opal-viaduct/trestle.js) gained 96 faces. Its two atlas updates are `09-front-now.webp` and `09-crew-now.webp`. Check the [fourth file](../game/work/full-game/PrismYard.Server/wwwroot/yard.css) by hash as well as testing map revisions. The shared rule takes effect on fine pointers when the platform action is available outside expanded mode.

[Both player ports](../game/verification/arda-worlds/rivetmark/live.json) served all 1,145 checked files and passed the [layout replay](../game/verification/arda-worlds/rivetmark/layout/live.json). All 3,987 compiled method bodies matched. [Movement, cover and rendering](../game/verification/arda-worlds/rivetmark/checks/README.md) retained six pursuit contacts across all worlds. Three WebGL edge pixels at Survey van changed colour without any change in the silhouette. Median paired render cost changes were 0.000 ms in all three modes. The portrait and landscape trials are browser overrides. Recheck both on real touch hardware.

### Potsherd checks

The Potsherd package was `.local-check/potsherd-final-live`. On a fresh checkout use [the startup guide](START-HERE.md) and `python -B game/qa/potsherd_smoke.py --url http://127.0.0.1:5081`. The [release](../game/verification/arda-worlds/potsherd/release.json) follows fitted Waxmark at `60d3b60c`. Only Reedline Conservatory changed revision, to `0654c4a38414`. The [reed bed](../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/reedline-conservatory/power.js) gained 48 faces and 180 triangles. Only `08-crew-now.webp` changed in the atlas.

The [match tests](../game/verification/arda-worlds/potsherd/checks/README.md) used `.local-check/potsherd-live`. The [final package](../game/verification/arda-worlds/potsherd/final.json) has the identical assembly, world revisions and uncompressed assets apart from `client.js`. The new `data-upper-detail` condition requires Reedline, the active story and its crew stop. Compare the [layout traces](../game/verification/arda-worlds/potsherd/layout/README.md) before changing the normal Visit outpost frame. Use the final package as the next baseline. Both player ports passed the corrected tour and verified 1,145 HTTP assets apiece. The three paired median frame deltas were 0.000 ms on this machine.

### Waxmark desktop follow-up

The Waxmark package was `.local-check/waxmark-fit-live`. [The desktop check](../game/verification/arda-worlds/waxmark/fit/README.md) covers the final `yard.css` change after the artwork below. Use `python -B game/qa/waxmark_frame.py verify` for the five layouts. The same smoke command checks the final stylesheet as well as the three art assets. The game and map revisions remain unchanged by the style fix.

### Waxmark checks

For the [Waxmark checkout](../game/verification/arda-worlds/waxmark/README.md) use `python -B game/qa/waxmark_smoke.py --url http://127.0.0.1:5081`. Local package `.local-check/waxmark-live` follows `.local-check/copperband-final-live`. Only Tideglass Works changed revision, to prefix `f022f607eb2f`. The public source changes are [flask.js](../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/tideglass-works/flask.js), `07-front-now.webp` and `07-crew-now.webp`. [The mesh](../game/verification/arda-worlds/waxmark/fit.json) gained 54 faces and 108 triangles. Paired median changes in WebGL and Canvas stayed within 0.025 ms. [Team checks](../game/verification/arda-worlds/waxmark/checks/README.md) matched 720 actor masks, 720 depth controls and all 3,987 compiled methods. Physical phone testing remains open.

### Copperband checks

Use `python -B game/qa/copperband_smoke.py --url http://127.0.0.1:5081` from [this release](../game/verification/arda-worlds/copperband/README.md). The Windows package is `.local-check/copperband-final-live`. The previous package is `.local-check/dewlace-live`. For another PC run `python tools/run_local.py --port 5081` from a fresh checkout. Only `salt-archive` changed revision, to `bc595f34ad73` (prefix). The changed files are [ledger.js](../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/salt-archive/ledger.js), `06-crew-now.webp` and `06-machine-now.webp`. [The fit check](../game/qa/copperband_fit.mjs) validates 30 extra faces and 138 triangles on both sides of the radio, with original drum caps in a separate mesh.

[The renderer comparison](../game/verification/arda-worlds/copperband/timing.json) measured no paired median change on either WebGL size. The 800 × 450 p95 rose from 5.70 to 6.00 ms. Canvas cost increased by 0.125 ms at the paired median. Recheck on a real handset. [The public tour](../game/verification/arda-worlds/copperband/story/README.md) verifies the indicators inside the raw octagons. [Team tests](../game/verification/arda-worlds/copperband/checks/README.md) matched the existing 896 angled hits, 720 actor masks, 720 depth controls and all 3,987 compiled method bodies. [The screen](../game/verification/arda-worlds/copperband/kiln/README.md) and [the camera](../game/verification/arda-worlds/copperband/walk/README.md) run on separate fixtures. Their results describe experiments.

### Dewlace checks

Run `python -B game/qa/dewlace_smoke.py --url http://127.0.0.1:5081` on the [Dewlace checkout](../game/verification/arda-worlds/dewlace/README.md). The local Windows package is `.local-check/dewlace-live`. Rain Gardens uses `rain-gardens` with revision prefix `ac789b7402dc`. Only [rill.js](../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/rain-gardens/rill.js), `05-front-now.webp` and `05-crew-now.webp` changed in the player source. [Geometry checks](../game/qa/dewlace_fit.mjs) verify that the new facets fill the original triangles exactly in both tray states. The planter gained 208 faces and 364 triangles. [Paired timings](../game/verification/arda-worlds/dewlace/timing.json) rose 0.05 ms for narrow WebGL and 0.20 ms for Canvas. WebGL 800 stayed level.

[Room and path checks](../game/verification/arda-worlds/dewlace/checks/README.md) matched 112 routes, 78 patrol legs, 116,412 shots and 92,160 sight samples. The same 1,608 angled hits remain, strongest between A4 and C4. All 720 actor masks matched. [The public story](../game/verification/arda-worlds/dewlace/story/README.md) retains 24 choices and two cover cycles per input. [The camera study](../game/verification/arda-worlds/dewlace/turn/README.md) and [private Kiln cover](../game/verification/arda-worlds/dewlace/kiln/README.md) include repeat instructions.

### Cobaltshift checks

Run `python -B game/qa/cobaltshift_smoke.py --url http://127.0.0.1:5081` at this revision. [The release](../game/verification/arda-worlds/cobaltshift/README.md) changes `kiln-arcade` to `246a3e7b0e74`. Only [foundry.js](../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/kiln-arcade/foundry.js), the Night furnaces atlas image and [the opening story pose](../game/work/full-game/PrismYard.Server/wwwroot/frontline-tour.js) changed. The story script hash starts with `a14a6a929b09`. Check its bytes separately because the world revision alone cannot distinguish the interim low shot. The local Windows package is `.local-check/cobaltshift-player`. The earlier scratch package ending in `-live` omits the lens fix.

The [mesh test](../game/qa/cobaltshift_fit.mjs) recovers all original faces after removing 18 enamel faces and 96 vertices. [Eight screen sizes](../game/verification/arda-worlds/cobaltshift/lens/comparison.json) check the actual render heading, the 1.64 m starting eye height, expansion, 1× and zoom restoration. The [timing comparison](../game/verification/arda-worlds/cobaltshift/timing.json) has a 0.00 ms paired median change at all three settings. The [movement and occupied-room report](../game/verification/arda-worlds/cobaltshift/checks/README.md) compares 136 routes, 82 bot legs and 137,776 shots per build. The [separate Water tug trial](../game/verification/arda-worlds/cobaltshift/framing/README.md) used Brineglass as its input. Keep its heading change out of the client pending motion checks.

### Brineglass checks

From [this release](../game/verification/arda-worlds/brineglass/README.md) run `python -B game/qa/brineglass_smoke.py --url http://127.0.0.1:5081`. Breakwater has key `harbor` and revision prefix `e85d85b0c7cf`. Only [drawdown.js](../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/harbor/drawdown.js) and two plate images changed in the player source. The gauge adds 54 faces and 132 triangles to `frontline-salvage`. [The model test](../game/qa/brineglass_fit.mjs) removes each new face and recovers the previous mesh. Both water views change in the atlas. Only the ordinary crew view changes in the separate 144 station backgrounds.

[Occupied tests](../game/verification/arda-worlds/brineglass/checks/README.md) preserve 120 routes, 120,336 shots and all 92,160 moving sight samples. Three WebGL pixels at the actor edge changed at Water point. The target mask matched. [Desktop timing](../game/verification/arda-worlds/brineglass/timing.json) gives paired medians of 0.00 ms for WebGL 800 and +0.05 ms for both WebGL 360 and Canvas. The Canvas pass was repeated in isolation. [The tour](../game/qa/brineglass_tour.py) checks the two Signal tug entry points, wrong flags and timers, successful delivery, replay and zoom restoration. The optional camera trial only intercepts the tour script within its test page.

### Daypost checks

Use `python -B game/qa/daypost_smoke.py --url http://127.0.0.1:5081` for [Daypost](../game/verification/arda-worlds/daypost/README.md). All arena revisions match Crestmail. Check the served hash of `frontline-tour.js` to identify the camera update. [The two overview stops](../game/work/full-game/PrismYard.Server/wwwroot/frontline-tour.js) share the regular crew coordinates. The client saves the current magnification on entering an overview, updates it on manual zoom and restores it at the next ordinary stop. The same choice survives consecutive overviews.

[The original mirror driver](../game/qa/sunletter_tour_check.py) expects the wide radio in its CLI. Use `--close-radio` with earlier binaries. Imported historical tests keep their original default. [Daypost](../game/qa/daypost_tour.py) explicitly requests the new framing for live replays. Six of 112 visits changed lens and stance. The two control runs retain their walk, turn, retry and receipt results. [Screen bounds](../game/verification/arda-worlds/daypost/frames.json) include the actual canvas and expand button. [Desktop timing](../game/verification/arda-worlds/daypost/timing.json) shows a 0.10 ms higher paired median on narrow WebGL and a 2.00 ms higher p95 on Canvas. Physical device testing remains open.

### Crestmail checks

Run `python -B game/qa/crestmail_smoke.py --url http://127.0.0.1:5081` from the [Crestmail checkout](../game/verification/arda-worlds/crestmail/README.md). Omit the URL to check the archive alone. Parallax uses the key `observatory`. Its revision begins `3591fa4f0d3a`. Only [aperture.js](../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/observatory/aperture.js) and the Listening dish still changed in the player package. The two badges add 124 faces to `frontline-salvage` with 23.7 mm of clearance to either strap.

[Room replays](../game/verification/arda-worlds/crestmail/checks/README.md) crossed both server builds with both sets of web assets. In Classic and Gun Game the hit counts varied on a live timer. Every one of 64 schedules per mode gave identical results across all four combinations. The live timer intervals were unavailable. The [occupied radio test](../game/verification/arda-worlds/crestmail/routes/README.md) compares 432 actual shots and 6,656 paired silhouettes. Retain the 54 visually open stops as a baseline.

The [tour check](../game/qa/crestmail_tour.py) records the existing crouched 2× entry and a separate visit at 1×. It checks 56 states per input with yaw tolerance below 1e−10 radians. A framing change must update the expected entry and prove that mirror selection, saved choices and exit still work. [Completed desktop draws](../game/verification/arda-worlds/crestmail/timing.json) show median paired changes of +0.05 ms for WebGL 800 and zero for narrow WebGL and Canvas.

### Stitchrail checks

Start with `python -B game/qa/stitchrail_smoke.py` at the repository root. Add `--url http://127.0.0.1:5081` once the local server is ready. The [release guide](../game/verification/arda-worlds/stitchrail/README.md) covers the separate geometry, route, performance and story comparisons. The [Armenian viewer](../game/verification/arda-worlds/stitchrail/index.html) needs the shared stylesheet in the neighbouring Quilltip folder.

[Marbling](../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/cinder-library/marbling.js) retains the vat, paper, pegs and north stamp in the first 15,822 faces. Inlays sit over the north timber. The west rack adds 166 faces. The [fit check](../game/qa/stitchrail_fit.mjs) recreates the inlay-only source, checks the previous mesh prefix and samples 15,680 millimetre bins per build at two torso heights. The [room test](../game/verification/arda-worlds/stitchrail/routes/README.md) compares 216 distinct west shots with 216 north trials covering 208 distinct shots. Reuse the original 10 mm inset only for the old west rack. The new boards reach both z boundaries of the 380 mm frame.

Use [paired timing blocks](../game/verification/arda-worlds/stitchrail/README.md#frame-times) for comparisons. With both changes Canvas saved 0.25 ms in the north group and took 0.65 ms more in the west group. The largest increase was 0.825 ms beside the west panel. Keep this camera for future profiling. A phone-sized desktop canvas does not measure physical handset speed or recognition. Keep the [selective Salt Archive experiment](../game/verification/arda-worlds/stitchrail/salt/README.md) under QA.

### Boundleaf checks

Run `python -B game/qa/boundleaf_smoke.py` from the checkout. Add `--url http://127.0.0.1:5081` after starting the server. The [guide](../game/verification/arda-worlds/boundleaf/README.md) describes the clean launch, isolated captures and comparison with Airwave. The [Armenian viewer](../game/verification/arda-worlds/boundleaf/index.html) reads 192 court comparisons and 32 paired story pictures locally. Keep the adjacent Quilltip stylesheet.

The [north rack](../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/cinder-library/marbling.js) now ends with two additions to the marbling mesh. The [fit check](../game/qa/boundleaf_fit.mjs) verifies the previous vertices and faces in order, separates the centre by its distance from x 4.1 and replays the recorded shots with each addition in isolation. [Occupied-room tests](../game/verification/arda-worlds/boundleaf/routes/README.md) cover both directions and all four stance combinations. The 216 trials have 208 distinct shots because the two offsets of 180 mm reach the same centre. The [full span scan](../game/verification/arda-worlds/boundleaf/span.json) samples the two torso heights across each rack. Use actual room tests to decide whether a geometric gap affects a shot.

[Paired block medians](../game/verification/arda-worlds/boundleaf/timing.json) rose 0.10 ms in WebGL 800, 0.05 ms in WebGL 360 and 0.925 ms in Canvas. Before reusing these pieces on the west rack, compare fewer hidden surfaces from both directions and the yard entry. The phone-sized measurements used desktop Chrome. Check a physical phone separately. The [Salt Archive replay](../game/verification/arda-worlds/boundleaf/salt/README.md) uses the previous build and separate QA code.

### Airwave checks

Run `python -B game/qa/airwave_smoke.py` from the checkout. Add `--url http://127.0.0.1:5081` after startup. The [guide](../game/verification/arda-worlds/airwave/README.md) covers reproduction and the [Armenian viewer](../game/verification/arda-worlds/airwave/index.html) works from disk. The 192 comparisons comprise 96 views of the north face, 64 unchanged court views and 32 paired moth pictures. Keep the neighbouring Quilltip stylesheet when copying the viewer.

The new [radio mark](../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/cinder-library/marbling.js) uses the north sheet’s surface coordinates. Clipping the artwork into strips and rows keeps it above the curved paper. The [mesh test](../game/qa/airwave_ink.mjs) checks that every triangle faces outward and that removing only the added faces and vertices restores the original mesh. The first trial exposed a reversed triangle near the page edge. Lower relief and the revised page profile reduced the largest open-line coverage loss from 0.873% to 0.372%. All 216 authoritative outcomes stayed fixed.

[Measured paired increases](../game/verification/arda-worlds/airwave/timing.json) were 0.10 and 0.05 ms in WebGL at 800 and 360, and 0.45 ms in Canvas. The close Canvas view rose 0.925 ms. Before adding detail to the seam, test a flatter join or fewer hidden layers with the same cameras. Retain the [72 gap controls](../game/verification/arda-worlds/airwave/routes/README.md) and the two rack approaches. Salt Archive changes remain in the [standalone replay](../game/verification/arda-worlds/airwave/salt/README.md).

### Nightpost checks

Run `python -B game/qa/nightpost_smoke.py` from the repository root. Add `--url http://127.0.0.1:5081` after startup. The [release guide](../game/verification/arda-worlds/nightpost/README.md) covers the offline gallery, movement controls and a fresh capture. [Nightpost](../game/verification/arda-worlds/nightpost/index.html) adds two pairs of rooftop cameras along the walking line and 36 cm farther back. The first screen lets the player switch between the two ends of the same wall. The comparison includes 160 game views, 26 story visits and five enlarged details.

The shelter mesh has 396 faces. The shared measurement code still expects 260 on both Quilltip builds by default. Nightpost supplies 396 for the new build alone and checks both release identifiers. On this desktop [paired changes](../game/verification/arda-worlds/nightpost/timing.json) were 0.00 ms and +0.05 ms for WebGL 800 and 360. Canvas added 0.20 ms with a +0.05 ms control. The east and west wall views added 0.30 and 0.275 ms on Canvas. Preserve the paper silhouettes and verify both approaches when testing any reduction in paint cost.

The [private A6 trial](../game/verification/arda-worlds/nightpost/salt/README.md) compares projected stopping distances along the route with a radial estimate. Keep the forecast fallback and record untriggered overlaps separately from activated ones. Map, bot code, collisions, saved settings and routes remain unchanged outside the Coil Market artwork.

### Quilltip checks

From the checkout run `python -B game/qa/quilltip_smoke.py`. After starting the game, append `--url http://127.0.0.1:5081` to check the running catalog and the delivered wall art. The [release guide](../game/verification/arda-worlds/quilltip/README.md) covers the clean launch and the [local viewer](../game/verification/arda-worlds/quilltip/index.html). Its second tab compares 34 gate angles and 180 walking views. Each diagram uses pixels that change by at least 32 channel levels when the ink is removed. Its before and after grids share a bounding box.

The [visibility check](../game/verification/arda-worlds/quilltip/routes/README.md) covers both directions, equipment on and off and four rendering settings. All 4,448 projected footprints match. Twenty-two smoothed readings differ by one contrasting pixel. [Classic replay](../game/verification/arda-worlds/quilltip/checks/rooms.md) holds the clock fixed for 188 server and web combinations. Live room hit counts varied. The [frame measurements](../game/verification/arda-worlds/quilltip/timing.json) give a median paired change of 0.00 ms for both WebGL sizes and −0.05 ms for Canvas. The Canvas median remains 24.7 ms on this desktop. The [bot timing experiments](../game/verification/arda-worlds/quilltip/salt/README.md) only exercise isolated copies.

### Sealcut checks

Run `python -B game/qa/sealcut_smoke.py` from a clean checkout. Add `--url http://127.0.0.1:5081` after startup to verify all map revisions and the Coil Market module. The [release guide](../game/verification/arda-worlds/sealcut/README.md) lists capture and replay commands. [The viewer](../game/verification/arda-worlds/sealcut/index.html) works from disk. Its second tab distinguishes the fixed gate bearing from the camera turning toward the wall at the same starting position. Select step 475 to reproduce the smoothed exception.

The [paired rooms](../game/verification/arda-worlds/sealcut/checks/rooms.md) held the clock fixed in 47 schedules across four server and artwork combinations. The two-user Classic sample reproduced with 15 impacts. The 13-hit live result remains unconfirmed. The [movement controls](../game/verification/arda-worlds/sealcut/routes/README.md) compare actual recipients separately from projected silhouettes. Canvas still takes 24.8 ms at the median on the recording desktop.

### Reedwax checks

For the [Coalclay release](../game/verification/arda-worlds/reedwax/README.md) run `python -B game/qa/reedwax_smoke.py` from the checkout. Add `--url http://127.0.0.1:5081` after starting the game. The standard-library test verifies the catalog, published script, pictures, actor checks, camera stops, controls and release evidence. Open [the comparison](../game/verification/arda-worlds/reedwax/index.html) from disk. The toolbar changes the in-game stance and zoom. The 5× control enlarges the saved raster.

[Room timing](../game/verification/arda-worlds/reedwax/checks/rooms.md) is sensitive to the host clock. Use the same interval sequence before comparing Gun Game impacts. All 46 schedules agreed across the four server and web combinations. The [sign timing](../game/verification/arda-worlds/reedwax/gate/README.md) separates each sign from an identical scene rebuild and reverses the load order. At 640 × 360 the Canvas median is still 25.10 ms. Repeat direction recognition and frame pacing on physical hardware.

### Loomshade checks

Run `python -B game/qa/loomshade_smoke.py` in this release with Python alone. Add `--url http://127.0.0.1:5081` to compare the running server. [Replay instructions](../game/verification/arda-worlds/loomshade/README.md) include the two publications and detailed checks. Only `assets/worlds/opal-viaduct/kitewire.js` changed in the game. Opal revision `9e06b4059aeb99192e3001b2380a887905df6d7c54c91d6580ac994bf7b76c80` leaves all static geometry and all 144 atlas pictures intact.

The 24 Hz flight clock drives the iris on safe steps 1–17. Glints begin at 9, 14 and 19 and finish opening by 25. The held endpoint matches step 120. [Two full rooms](../game/verification/arda-worlds/loomshade/routes/README.md) kept the same 108 permanent survey faces on each live frame. All 484 active checks suppress the signal. The matched six-frame median difference was 0.00 ms at 800 × 450 and 360 × 204 WebGL and 640 × 360 Canvas. The narrow views were captured on a desktop.

For C3, `routes/before-edge.json.gz` is the native 42-row shot series. The separately saved `edge/records.json.gz` holds camera crops and colour changes across the room, removals and wall test. Replays labelled −7/16 shift only the camera. The original shot still belongs to the recorded centre aim.

### Twinfoil checks

Run `python -B game/qa/twinfoil_smoke.py` from the root with the standard library. Add `--url http://127.0.0.1:5081` to compare the served marker and all 24 map revisions. [Reproduction](../game/verification/arda-worlds/twinfoil/README.md) lists the browser checks. Published Opal revision `9e5b3c0448a77aa2037c21c767090c87b942ae79c8d09c9e17caf40319860fc4` changes just `assets/worlds/opal-viaduct/waypost.js`. Its decoration gains four faces and keeps its placement, materials and all occupied geometry.

The shape check compares both assembled planes for filled area, winding, overlap and identical ring vertices. The [fixed and turning cameras](../game/verification/arda-worlds/twinfoil/posts/comparison.json) preserve colour and hole samples. [Live handoffs](../game/verification/arda-worlds/twinfoil/routes/README.md) keep 108 permanent lights and remove both flags once 16 players enter. The compressed mask records include some new colour deltas under smoothing. Reconstruct them on the saved baseline before comparing hashes. The paired block median changed by 0.00 ms on each of the three tested surfaces. Keep the p95s and duplicate baseline with those local results.

### Sealwake checks

[Verify the checkout](../game/verification/arda-worlds/sealwake/README.md#starting-elsewhere) with sealwake_smoke.py. The Explore client passes checkedSeal only on ferry poses and sets it true at safe. At progress 1, water-run.js adds two opaque faces on the near side of the centre flask. The [pixel test](../game/qa/sealwake_glass.js) projects the existing twelve-sided surround at the actual lens height, then checks both renderers and 61 progress samples. The 1× phone view changes eight pixels. Physical recognition remains untested.

The [Opal trial](../game/qa/sealwake_post.py) changes the width of the centre stripe only above and below the two punches. Keep the complete 18-pose sequence and mode order when comparing anti-aliased frames. The [turn sweep](../game/qa/sealwake_yaw.py) varies yaw by up to half a pixel around each original aim. The [Salt comparison](../game/verification/arda-worlds/sealwake/salt/comparison.json) stores the A6 near approach under closestUnchanged. Reproduce step 432 before changing the shared-cell policy.

### Tuglight checks

Run [the clean-checkout test](../game/verification/arda-worlds/tuglight/README.md#starting-elsewhere). The Breakwater scene adds a viewFaces callback for the copied Explore pose. The paint is lazy, restricted to the front of pane 459 and absent whenever active is true. Compare at identical time and size. Rain moves at 1× and some screens reflow after Raise flag. [The live transition](../game/verification/arda-worlds/tuglight/routes/README.md) exited straight from the delivered view and recorded 294 active frames without the tag. The cabinet interception at tick 5 predates this change.

For [Tideglass Works](../game/verification/arda-worlds/tuglight/ferry/README.md), flaskTravel reaches 1 both during tow and at safe. Reduced motion also sets it to 1 immediately. Use the explicit story step when testing the centre seal. Preserve the static net. [Salt Archive](../game/verification/arda-worlds/tuglight/salt/residual.json) has one trace per order at 2,533 ms for testing A2's change in direction on the same update.

### Goldtrace checks

[Start from a clean checkout](../game/verification/arda-worlds/goldtrace/README.md#starting-elsewhere) and run goldtrace_smoke.py. Only the Parallax revision changed. Sunletter fits both ends of block 7. The old steel and rubber surfaces overlapped. The [area and winding checks](../game/qa/goldtrace_views.py) retain 598 faces on the rack and seven snow markers. The [sweep](../game/qa/goldtrace_sweep.py) isolates the wax and the three markers in separate passes because the tinted channels have different thresholds. The [native comparison](../game/verification/arda-worlds/goldtrace/routes/README.md) keeps the original openings and 3,696 masks.

For [Breakwater](../game/verification/arda-worlds/goldtrace/water/README.md) the UI can resize the canvas after raising the flag. Compare the same delivered camera, dimensions and timestamp with and without paint. Use the existing client-side Explore state and keep the glass behind the fish clear. In [Salt Archive](../game/verification/arda-worlds/goldtrace/salt/README.md) compare time, minimum separation and contacts independently.

### Foilmark checks

Use [foilmark_smoke.py](../game/qa/foilmark_smoke.py) after a [clean start](../game/verification/arda-worlds/foilmark/README.md#starting-elsewhere). The shared frontline-art.js call advances all 24 revisions. Only Salt Archive block 19 gains artwork. The [scene comparison](../game/verification/arda-worlds/foilmark/checks/README.md) matches every other assembled mesh, placement and material. Only 06-machine-now.webp changed in the atlas. [Spindle Quay controls](../game/qa/foilmark_controls.py) check each native recording against its own catalog and compare every remaining field to the historical trace.

At [Parallax](../game/verification/arda-worlds/foilmark/parallax/README.md), block 7 has two end surfaces in the same plane at Z −3.6675. [The private fitting](../game/qa/foilmark_mirror.py) splits the steel around the rubber and adds a bevel in Sunletter. Keep this change local to the mirror rack. In Salt Archive the [between-frame builds](../game/verification/arda-worlds/foilmark/emitter/README.md) all originate in the shot effect’s tip lookup. The [close-pass test](../game/verification/arda-worlds/foilmark/salt/README.md) counts time and minimum separation separately.

### Latchmark checks

[Start from a fresh checkout](../game/verification/arda-worlds/latchmark/README.md#starting-elsewhere) and compare the running icewire.js with latchmark_smoke.py. The Rime Ferry revision alone changes. The 60 decorative faces leave 10,020 target masks and 4,872 floor readings unchanged. [Opening times](../game/verification/arda-worlds/latchmark/routes/README.md) remain 321 while moving and 322 while waiting at 60 Hz. [Render times](../game/verification/arda-worlds/latchmark/README.md#local-rendering) include synchronous readback.

For the [cabinet study](../game/verification/arda-worlds/latchmark/slip/README.md), block 19 is cover index 7 at (22, 2.25) with the end at Z 4.35. The existing rubber reaches the collision box. Isolate its instance before replacing the face. In the [traffic recording](../game/verification/arda-worlds/latchmark/salt/README.md), count elapsed time below 90 cm. Step counts alone missed five of the seven longer passes.

### Chalkline checks

[Rebuild and verify](../game/verification/arda-worlds/chalkline/README.md#starting-elsewhere) the two updated assets in Cerulean Lift. Only its map revision changes. The [native comparison](../game/verification/arda-worlds/chalkline/routes.json) replays 27,519 positions and preserves 224 nearby hits. The [lamp check](../game/verification/arda-worlds/chalkline/lamp/README.md) compares 5,824 depth masks and the native four-pixel reverse view at step 125. The 20 Hz sample at the same step has three pixels. Across 11 signal instants in each renderer there is no overlap between the changed surface colours and the active light.

Use chalkline_records.py after the lamp, street and Salt Archive captures. The viewer reads local measurements and 66 pairs. The [timing table](../game/verification/arda-worlds/chalkline/README.md#local-draw-cost) reports synchronous draws. The largest paired median difference is 0.05 ms in magnitude. Physical phone performance is open.

### Fairlead checks

[Publish from a clean checkout](../game/verification/arda-worlds/fairlead/README.md#starting-elsewhere) and use fairlead_smoke.py with --build. The map catalog cannot distinguish the two assemblies. BotRoute.NeedsTurnBrake now accounts for lateral drift in the inside-edge test. The projected stop uses the braking rate and must pass CanWalk and the existing 75 mm arrival test.

[Step 209](../game/verification/arda-worlds/fairlead/views/README.md) at 97 ms and phase 2 clears rail 40 by 78.156 and 65.741 mm with 38 and 63 ms at step 196. The 37 and 64 ms controls match throughout. The [24-world comparison](../game/verification/arda-worlds/fairlead/regression/README.md) includes 384 starts, 150 cover positions, 2,368 clear fixed visits, 384 pursuits with six existing contacts, 2,211,840 sight decisions, 22 walks and saved audio settings. Local steering cost rose by up to 5.874 ns per call across the measured medians. Browser tests used keyboard and emulated touch.

### Undertow checks

Both local ports run [Undertow](../game/verification/arda-worlds/undertow/release.json). Only `BotRoute.cs` changed in the player. Follow [Starting elsewhere](../game/verification/arda-worlds/undertow/README.md#starting-elsewhere) and pass a fresh Release publication to `game/qa/undertow_smoke.py --build`. The 24 catalog revisions also match Glasswing. Use the native run to distinguish the two builds.

[Movement checks](../game/verification/arda-worlds/undertow/regression/README.md) cover both teams, opening races, visibility, saved sound and the 22 guided walks. The [Salt Archive driver](../game/verification/arda-worlds/undertow/routes/README.md#repeat) runs only in a private test assembly. The [boundary frames](../game/verification/arda-worlds/undertow/boundary.json) are zero-based like the Quay sweep. Salt Archive witness steps start at one.

### Glasswing checks

[Glasswing](../game/verification/arda-worlds/glasswing/README.md#starting-elsewhere) changes the clinic lamp module and one atlas image. The existing sector key `lisbon` now resolves to `74997de1`. Both player ports matched the [release manifest](../game/verification/arda-worlds/glasswing/release.json). Use `python -B game/qa/glasswing_smoke.py` for the archive. Append `--url http://127.0.0.1:5081` to check the running game at this revision. All other sector versions and both server navigation files match Keelson.

Review [the six alternatives](../game/verification/arda-worlds/glasswing/lamp/README.md#six-private-trials) alongside [the native crossings](../game/verification/arda-worlds/glasswing/routes/README.md) and [the 24-world checks](../game/verification/arda-worlds/glasswing/checks/README.md). The viewer reads its images from disk. For camera replays use distinct URLs for the earlier and current builds. Both public ports here serve Glasswing.

### Keelson checks

Both local ports served [Keelson](../game/verification/arda-worlds/keelson/release.json). The 24 sector revisions stayed unchanged. Follow the [Release build instructions](../game/verification/arda-worlds/keelson/README.md#starting-elsewhere) and run `python -B game/qa/keelson_smoke.py --build .local-check/keelson-repeat --url http://127.0.0.1:5081` for all 1,457 C5 frames. With no arguments the script verifies the saved evidence offline.

[The two clocks](../game/verification/arda-worlds/keelson/traces/comparison.json) replace step 199 with 16 ms on the 100 ms clock and step 207 with 70 ms on the 99 ms clock at phase 2. The latter is reference 209 minus phase 2. The original control remains 20,839 ms. Run `python -B game/qa/keelson_sweep.py verify` to restore the larger sets.

Run `python -B game/qa/keelson_glass.py --build .local-check/keelson-repeat` for [2,376 archived lamp crossings](../game/verification/arda-worlds/keelson/glass.json). The visitor calls the server’s TracePulse from both sides. Some older blocks stop rays across their footprint even when the torso segment lies above the visible top. The replay uses recorded positions and checks the first blocking faces.

### Fallboard checks

[Both local ports](../game/verification/arda-worlds/fallboard/release.json) served Fallboard with the same 24 sector revisions as Windlass. Use a fresh [Release build](../game/verification/arda-worlds/fallboard/README.md#starting-elsewhere), then run `python -B game/qa/fallboard_smoke.py --build .local-check/fallboard-repeat --url http://127.0.0.1:5081`. With no arguments the script checks archived evidence offline. Compare the actual movement records when checking the server version.

[Amber 2](../game/verification/arda-worlds/fallboard/traces/comparison.json) first changes direction at step 147. The replay repeats 43, 2, 63, 3, 71, 36, 100 and 5 ms. Steps start at zero. Turns use the beginning of an update and arrivals include the final update. The reference times on 94/60, 99/54 and 100/63 are 10,993, 11,169 and 10,877 ms. The controls for Cyan 2 are 13,711, 13,673 and 13,566 ms.

Verify [the lamp measurements](../game/verification/arda-worlds/fallboard/lamp/README.md) with `python -B game/qa/fallboard_lamp.py verify`. Use Pillow for image comparisons. A and B use the published geometry. C omits the strip in memory. Compare the three directions in both load orders. The 216 blocks gave a median paired difference of 0.000 ms, with a 0.750 ms median absolute difference between the identical controls.

### Windlass checks

Both local player ports serve [Windlass](../game/verification/arda-worlds/windlass/release.json). The server changed while all 24 sector revisions stayed fixed. Run `python -B game/qa/windlass_smoke.py --build .local-check/windlass-repeat --url http://127.0.0.1:5081` after the [Release publish](../game/verification/arda-worlds/windlass/README.md#starting-elsewhere). All 483 C5 frames must match. The archive also verifies offline without arguments.

[Crossing times](../game/verification/arda-worlds/windlass/traces/comparison.json) use linear interpolation between observed samples. Exact arrival is 20,839 ms on 3, 100, 36, 100, 5, 43, 2, 56 ms. Recheck both the 25,600 complete clocks and 8,640 single changes with [windlass_sweep.py](../game/qa/windlass_sweep.py). The latter exposes contacts absent from the full clocks.

### Eyelet checks

The current Spindle Quay revision starts with `f4ffd444e6bc`. Ports 5081 and 5080 serve [Eyelet](../game/verification/arda-worlds/eyelet/release.json). Run `python -B game/qa/eyelet_smoke.py --url http://127.0.0.1:5081` to check the module hash, all world revisions and archived evidence. The [layer check](../game/verification/arda-worlds/eyelet/layers.json) compares directed boundaries and convexity, then reconstructs the illustrations from the served faces.

The [paired benchmark](../game/verification/arda-worlds/eyelet/cost/README.md) compares two independently loaded Runout pages with one Eyelet page. The balanced total contains 1,728 draws per page. Repeating the boat at the end of each order brings the total to 2,016 per page. [Replay C5](../game/verification/arda-worlds/eyelet/README.md#next-route) with `python -B game/qa/eyelet_approach.py --build .local-check/eyelet-repeat` after a Release publish to that directory.

### Runout checks

Use the [portable build steps](../game/verification/arda-worlds/runout/README.md#starting-elsewhere) for the 24-sector smoke test. The local Release on ports 5081 and 5080 is Runout. The [manifest](../game/verification/arda-worlds/runout/release.json) records server source and assembly hashes. All map revisions and web assets match Tiller. Comparing the sector list alone cannot identify this change.

Run `python -B game/qa/runout_smoke.py --build .local-check/runout-repeat` against a new publication. Both Frostwheel clocks must match every A2 and C2 frame. At 94/60 the first input difference is step 278. A2 enters the 75 mm circle at 279, arrives at 280 and rests at 281. Use the first arrival for timing. Extra frames up to 285 exist for [paired photographs](../game/verification/arda-worlds/runout/views/README.md). Recheck the [interval comparison](../game/verification/arda-worlds/runout/sweep/README.md) and [all-world controls](../game/verification/arda-worlds/runout/checks/README.md) for future steering edits.

### Tiller checks

[New computer](../game/verification/arda-worlds/tiller/README.md#starting-elsewhere) · [Controls](../game/verification/arda-worlds/tiller/checks/README.md) · [Movement comparison](../game/verification/arda-worlds/tiller/index.html)

`python -B game/qa/tiller_smoke.py` reads the offline evidence. Add `--build .local-check/tiller-repeat` after publishing the server there to exercise its actual steering. The optional `--url` checks sector data. All sector revisions match Starboard, so use the native visit to distinguish server behaviour. The publication changes only `BotRoute.cs`.

`tiller_trace.py verify` checks matched C5 frames from three builds. Its `ms` is elapsed time at the end of the update. `tiller_sweep.py verify` includes both lofts, the 5,052 clear times and CPU batches. `tiller_clocks.py verify` compares all 100 integral substitutions in the east. The samples overlap. `tiller_return.py verify` covers the separate [Frostwheel comparison](../game/verification/arda-worlds/tiller/return/comparison.json). That tape records the start as `ms` and the end as `elapsedMs`.

### Starboard checks

[Release and reproduction](../game/verification/arda-worlds/starboard/README.md) · [Market ramp](../game/verification/arda-worlds/starboard/index.html#motion) · [All worlds](../game/verification/arda-worlds/starboard/checks/README.md)

Use `python -B game/qa/starboard_smoke.py` offline, or append `--url http://127.0.0.1:5081` to check the 24 revisions and the served market module. The old and new Spindle Quay prefixes are `8cc41466af44` and `11178f71309a`. Only the market vertices of `quay-tide-guards` moved, on Y. The 566 triangles, palette, other 32 meshes and three current atlas pictures match.

`starboard_routes.py verify` covers the finite segments and 24 trial sizes. `starboard_sight.py verify` replays the evidence for 1,360 poses, 368 moving views and a 17-position approach at two zooms. `starboard_cadence.py verify` recomputes the 360 × 204 callback report. Keep those uninstrumented sweeps separate from the WebGL completion and rain tests. For exact timing and limitations see the release report.

### Filigree checks

Use `python -B game/qa/filigree_smoke.py` with Python 3.10+ for the [saved evidence](../game/verification/arda-worlds/filigree/README.md). Add `--url http://127.0.0.1:5081` for a running Filigree player. The [viewer](../game/verification/arda-worlds/filigree/index.html) runs from the checkout. Its four 61-frame paths use the same 160 × 112 crop in each renderer. The water-side views share identical frames.

The final package on this workstation is `.local-check/filigree-sealed`. Its DLL matches the tested `.local-check/filigree-live` build. The final atlas export only changed `assets/sector-atlas/16-front-now.webp` and the generated asset manifest between those packages. See [the three uncompressed comparisons](../game/verification/arda-worlds/filigree/plates.json) and [final file digests](../game/verification/arda-worlds/filigree/release.json). The prior player is Spoke. Rebuild from tracked sources on a new machine.

### Spoke checks

From the repository root run `python -B game/qa/spoke_smoke.py` with Python 3.10+ and .NET 10 SDK. The optional argument points to a published game directory. The temporary .NET visitor checks 4,736 main records and 25,344 additional ones, including the previous 2,992 variations. Use `--verify` for the saved interval grid and `python -B game/qa/spoke_trace.py verify` for the [four-build comparison](../game/verification/arda-worlds/spoke/traces/README.md). All times use zero-based step numbers. A turn is selected at the start of a step and the photograph shows its end.

The [installed server](../game/verification/arda-worlds/spoke/release.json) differs from Caprail in BotRoute alone. Map revisions cannot identify the assembly. Compare the DLL hash when checking the recorded publication. The [42 photo pairs](../game/verification/arda-worlds/spoke/views/README.md) use the same cameras with two renderers. The [24-world checks](../game/verification/arda-worlds/spoke/checks/README.md) include live matches, both player stances, guides and audio preferences.

### Caprail checks

Run `python -B game/qa/caprail_smoke.py` with Python 3.10+ and .NET 10 SDK. To reuse a published game, pass its directory as an argument. The driver compiles a temporary visitor against the server assembly and checks the [step schedules](../game/verification/arda-worlds/caprail/traces/README.md) and [16-clock sweep](../game/verification/arda-worlds/caprail/sweep/comparison.json). No running server, browser or real account is required. Use `--verify` for the archived sweep and `python -B game/qa/caprail_trace.py verify` for the original schedules and steering times.

The [release](../game/verification/arda-worlds/caprail/release.json) changes BotRoute, Player and MovementPhysics. Check the running assembly separately from map revisions because all 24 revisions match Sailframe. The [other-world tests](../game/verification/arda-worlds/caprail/checks/README.md) include the two near-threshold turns, the fixed cover and pursuit routes and both audio switches. The [viewer](../game/verification/arda-worlds/caprail/index.html) opens directly from the checkout.

### Sailframe checks

[Release and measurements](../game/verification/arda-worlds/sailframe/README.md) · [Offline viewer](../game/verification/arda-worlds/sailframe/index.html) · [Camera checks](../game/verification/arda-worlds/sailframe/views/README.md) · [Gameplay checks](../game/verification/arda-worlds/sailframe/checks/README.md)

Use `node game/qa/sailframe_rays.mjs` and `node game/qa/prismline_coverage.mjs` for the renderer. From the project root, `python -B game/qa/sailframe_times.py`, `python -B game/qa/sailframe_control.py` and `python -B game/qa/sailframe_gallery.py --verify` verify the saved samples with Python 3.10+. Supply the two live URLs only when collecting fresh measurements. Avoid running other browser jobs during capture.

The packed ray cache is a Float64Array alongside depth in SoftwareWorld. It occupies 1,972,800 bytes at 640 × 360 and 629,136 bytes at 360 × 204. The same pixel offset inside a different aim plane has a different horizontal shift. Do not share its ray with the centre pixel. Lens changes clear the table and a new internal size replaces it. This update refreshes 11 layout hashes under ArenaVersion. The remaining 13 use the archived renderer digest. All 24 layout payloads agree after removing the revision field.

### Freewheel checks

[Release](../game/verification/arda-worlds/freewheel/README.md) · [Armenian viewer](../game/verification/arda-worlds/freewheel/index.html) · [CPU and turn traces](../game/verification/arda-worlds/freewheel/traces/README.md) · [World checks](../game/verification/arda-worlds/freewheel/checks/README.md)

Run `python -B game/qa/freewheel_smoke.py` from the project root with Python 3.10+ and the .NET 10 SDK. Optionally pass a published server directory. The test compares 4,736 Frostwheel visits and 2,992 variations of the opposing-spawn routes against Typebar. It checks original plans, footing, contact, arrival and the two phase-zero times. Run `python -B game/qa/freewheel_trace.py verify` to recompute the archived report offline. Restart the server when updating this change. Its web assets and all map revisions match Typebar.

At a ledge, check both legs of a step in player movement order. The target, the turn and the next cell must be reachable on the same floor. A diagonal to the far end can cross the rise on the reverse approach. Keep the parallel segment. At fixed rates all 640 Frostwheel trajectories matched. At varying intervals 34 of 4,736 main arrivals were earlier and none later. The separate interval sweep has 32 delays of up to 102 ms.

### Typebar checks

[Release](../game/verification/arda-worlds/typebar/README.md) · [Photographs and foot positions](../game/verification/arda-worlds/typebar/index.html) · [Native movement](../game/verification/arda-worlds/typebar/traces/README.md) · [Gameplay](../game/verification/arda-worlds/typebar/checks/README.md). Drydock `8e211587829f` and Typebar share the same 24 map revisions. The server assembly changed from `c8159a61bdad` to `1ee78278ad56` in the tested Windows publications.

[BotRoute](../game/work/full-game/PrismYard.Server/BotRoute.cs) checks the first combined run from a reused anchor when its transverse offset is exactly zero and another cell follows. [ClearTangent](../game/work/full-game/PrismYard.Server/BotNavigationMesh.cs) checks the same radius-expanded boundary as the contact test. Both ends have to lie beyond the wall. It skips cover beneath the floor and tests all three walks before setting a temporary target within the existing 75 mm arrival tolerance. A narrow opposing wall, an already clear line or an unfinished pass keeps the ordinary target.

Run `python game/qa/typebar_smoke.py` with the .NET 10 SDK and Python 3. The optional argument is a publication directory. It replays five fixed rates, four irregular schedules at eight phases, both headings and all 16 starting slots. Extra tests cover six lateral offsets, both movement axes, both travel directions, both wall sides and a narrow channel. The previous floor and stair tests remain relevant for changes to the shared cursor.

### Drydock checks

[Release and timings](../game/verification/arda-worlds/drydock/README.md) · [48 visual pairs](../game/verification/arda-worlds/drydock/index.html) · [1,352 weather comparisons](../game/verification/arda-worlds/drydock/rain/README.md) · [24-world regression](../game/verification/arda-worlds/drydock/checks/README.md). Start the player and run `python game/qa/drydock_smoke.py` with Chrome, Playwright and Pillow. The optional argument is a local game URL.

[ArenaView](../game/work/full-game/PrismYard.Server/wwwroot/arena.js) invokes the scene's optional drawRain hook after drawing the world and actors. The hook runs only for rain under the existing weather settings. [Spindle Quay](../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/cape-town/rain.js) projects the near and far door edges, clips against the eye plane and protects people on the same sheltered floor. Keep the window inset, eaves and door trim in sync with the meshes. World geometry, light lookup, audio shelter, airborne timing and server movement are unchanged. Shared renderer hashing refreshes 11 map revisions, while 13 historical hashes stay fixed. All 33 refreshed atlas shots were identical to their existing plates.

### Icebound checks

[Before and after](../game/verification/arda-worlds/icebound/index.html) · [Motion](../game/verification/arda-worlds/icebound/traces/README.md) · [Gameplay](../game/verification/arda-worlds/icebound/checks/README.md). Compare Breakwater `5bbc04256244` to Icebound. The Windows assembly changed from `7f4cccae1902` to `d3159d06cced` with the same 24 map revisions and 3,094 client files. Restart the game after pulling. The new `python game/qa/icebound_smoke.py` builds a visitor against a fresh publication or a directory passed on the command line.

[BotNavigationMesh.FollowsLedge](../game/work/full-game/PrismYard.Server/BotNavigationMesh.cs) checks a transverse floor sweep at the midpoint and open ends. [BotRoute](../game/work/full-game/PrismYard.Server/BotRoute.cs) remembers the combined run until the cursor changes or the bot replans. It reuses the quarter-speed exit limit and maintains the transverse position until the remaining distance along the run is at most 75 mm. The first run and the shared player physics are unchanged.

The motion harness checks the wall and floor sweeps separately. Its 4,736 visits replay all 16 starts to three rooms and the opposing spawn, with two headings, five fixed rates and 32 phase/schedule combinations. All 2,697,232 steps kept valid footing. Across all 24 maps, 26 of 2,368 fixed visits changed. One contact remains in Ink Junction, with six earlier pursuit contacts also retained. The story patrol took two extra ticks on its first leg. The 2,048 irregular Spindle Quay visits retained their original plans and times.

### Breakwater checks

[Replay and photographs](../game/verification/arda-worlds/breakwater/index.html) · [Native traces](../game/verification/arda-worlds/breakwater/traces/README.md) · [Cross-world comparison](../game/verification/arda-worlds/breakwater/checks/README.md). Baseline Bluewake `368a0e10b573`, Windows server DLL `f7249a8c98bb` → `7f4cccae1902`. All 3,094 published client files match. Revision strings alone cannot identify this steering change. Rebuild and restart the server after pulling.

[BotRoute.cs](../game/work/full-game/PrismYard.Server/BotRoute.cs) shares the perpendicular run and forward-clearance checks between approach and exit. TurnExit uses the signed incoming offset. SteeringSpeed applies the chosen limit until the bot travels one arrival radius along the new axis. Planning resets it. The new branch has no world, team, seat, tick or wall identifiers. The 2,048 stress runs kept their cell sequences and finish times. The 3,456 extra trials retain 906 contacts in 532 visits. The measured steering cost rose about 12 µs per east visit and 7 µs per west visit.

Use `python game/qa/breakwater_smoke.py` to replay the four irregular schedules, 160 fixed-rate loft visits and two street turns without a browser. Optionally pass a published game directory. For the independent interval variations and 24-world suite follow the [reproduction notes](../game/verification/arda-worlds/breakwater/README.md#repeat).

### Bluewake checks

[Photo comparison](../game/verification/arda-worlds/bluewake/index.html) · [Reproduction and timing](../game/verification/arda-worlds/bluewake/README.md) · [Checks](../game/verification/arda-worlds/bluewake/checks/README.md). Keelturn `fc338e025b72` is the baseline. Only the [clinic frame](../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/lisbon/fanlight.js) changed in the game. The south enamel tie spans 408 × 12 × 6 mm at (6.55, 1.212, −20.31) inside collider 78. The frame has 298 faces and 580 triangles. The map revision is now `fc4c832a2479`. Server source, paths, player physics, controls and 144 atlas images match the previous build.

Use `python game/qa/bluewake_smoke.py` for the offline records. Pass `--url http://127.0.0.1:5081` while this release is current to compare all 24 live revisions and the served module. On 360 × 204 both renderers keep at least five strong pixels at each of 61 positions per direction. The third tie marks 46 more stopped lines while 1,202 remain unmarked. All 3,616 successful pulses still reach the same recipients. The paired WebGL completion delta was +0.050 ms across 360 blocks. A second copy of the previous build measured +0.175 ms against the same reference.

### Keelturn checks

[Offline comparison and reproduction](../game/verification/arda-worlds/keelturn/README.md) · baseline 850fbfe3dd64 · server assembly 3b4d837ff3be on this Windows build. The browser package, all 24 world revisions, layout and navigation mesh match Tideguard. Map hashes cannot establish which steering code is running. Rebuild and restart the server after pulling. Run `python game/qa/keelturn_smoke.py` for a fresh publication and 162 checks without browser dependencies.

[BotRoute.cs](../game/work/full-game/PrismYard.Server/BotRoute.cs) tests 37.5 mm ahead of an upcoming right-angle turn into at least two consecutive cells. When the step is blocked, steering eases over the last 1.05 m. The bot requests at most one quarter of normal speed within the first 75 mm along the next run. Replanning resets both markers. The path cells, aiming direction logic and player acceleration limit stay intact.

[Fixed and irregular replay](../game/verification/arda-worlds/keelturn/traces/README.md) · the east visit takes 8–11 extra ticks at 60 Hz. The two targeted walls receive zero contacts at 20–60 Hz and in all four irregular schedules. The fourth schedule still produces 64 touches each at the stair divider and east wall. [Other changes](../game/verification/arda-worlds/keelturn/checks/README.md) include three street visits, one pursuit and three changed visibility samples at shared Rosevault ticks. The 3,072 opening races and 2,211,840 opening sight checks match.

### Tideguard checks

[Archive and commands](../game/verification/arda-worlds/tideguard/README.md) · baseline d2d25f53a38d · only Spindle Quay changed to 53e1a98c55bd. The single runtime change is `assets/worlds/cape-town/repair-loft.js`. The two windbreaks share a 0.16 rise per metre. The short market guard rises with the deck at 1 in 3. The outer returns meet both edges of each 120 mm rail footprint. The sill gauge uses one bay in the lane wall. Neither of the two new meshes is decoration culled by quality tier. They total 640 triangles. Sixteen packed corners on the original two entrance posts and collars end at Z −24. The other 30 meshes match.

[Navigation](../game/verification/arda-worlds/tideguard/routes/README.md) confirms the 112 clear and 1,248 stopped segments. A finer grid includes 2,368 open lines, clearing the 200 earlier post overlaps. Eight of 120,456 stopped lines need the coplanar end test in double precision. All hit the packed geometry. [Visibility](../game/verification/arda-worlds/tideguard/sight/README.md) retains every approved room shot and every moving target mask. Some partial silhouettes changed. Use the signed `north-11-1-SC` angle in follow-up work.

The [bot study](../game/verification/arda-worlds/tideguard/checks/README.md) holds 160 visits per release at five step rates. All 16 east visitors touch wall 20 and 13 subsequently touch 21 at every rate. Western visitors touch neither. Preserve the original travel plan when comparing steering trials.

### Sailcloth checks

[Archive and commands](../game/verification/arda-worlds/sailcloth/README.md) · baseline 1b1f2c69a798 · only cape-town changed to e3fa6aabbc20. The only runtime edit is assets/worlds/cape-town/repair-loft.js. All original 30 mesh fingerprints remain. The new decoration mesh quay-sailmakers adds 173 faces and 555 triangles. The patch follows the existing 18 cloth triangles. All 20 perimeter stitches stay clear. The SVGs derive from the captured mesh in views/print.json.

Both local ports matched 1,144 served assets each and the saved 24 revisions. The fresh launch used 1,318 tracked runtime files. The 144 existing atlas images stayed byte-identical. Both layouts preserved Harbour walk and the 1.6 m loft return. Desktop Chrome with simulated touch measured a +0.15 ms paired median difference at six viewpoints overall and +1.05 ms close to the central print. Test a non-overlapping border in isolation before altering the print. At the separate Coalclay return, the wall contributed +0.300 ms versus +0.175 ms on the same-build control. The released badge retained all 100 shaft readings. No Coalclay runtime change.

The western repair loft had zero contact from all 16 bot starts. The eastern loft has 16 contacts with wall 20 and 13 with wall 21. Second contacts occur 126 ticks after the first. The [rail photos](../game/verification/arda-worlds/sailcloth/sight/README.md) use actual room start positions. Reuse the same cameras, all 72 room shots and 112 clear controls.

### Northreed checks

[Review](../game/verification/arda-worlds/northreed/README.md) · Bluewire b7835c1a77d1 → Cerulean Lift 87f583dd0f2c. Only assets/worlds/lisbon/fanlight.js changes at runtime. The 4 mm pilot 853b0d614296 dropped three complete Canvas frames on the [return sweep](../game/verification/arda-worlds/northreed/return/README.md). The 8 mm version retains all 61 positions in both renderers, with as few as five strong pixels in Canvas. All 144 atlas photos match. Repeat on a physical phone if available. Desktop checks used emulated touch.

Both versions explain 82 extra lamp stops. The final 8 mm tie has 3.999987 mm minimum packed margin on those new lines. All 94,668 previously clear rays remain free. The additional 44-line south study is isolated. For 360 paired blocks of 800 × 450 WebGL draws, the median finish time went from 15.3 to 15.7 ms and p95 from 32.5 to 34.8 ms. The median paired difference was +0.2 ms overall, +0.2 ms on return and +0.45 ms northbound. Both loading and measurement orders were alternated. Two local ports matched all 24 revisions, 1,144 individual HTTP files each and the complete Bakery walk. The clean source launch used 1,318 Git files.

[Rosevault visibility](../game/verification/arda-worlds/northreed/glimpse/README.md) compares the earlier recorded 60 Hz positions with 20 Hz sample delivery using the same gait. At the workshop the reverse view reaches ten strong pixels two or three steps later with interpolation. The 24 original hidden hits remain open. The server simulation is unchanged.

### Bluewire checks

[Package and reproduction](../game/verification/arda-worlds/bluewire/README.md) · baseline 31adbfab9bf2 · only lisbon changes to 4f36591b3c25. The server and bot sources stay fixed. Rebuild from the Git checkout on a new machine. Both player ports matched all 24 revisions and 1,144 served assets each. Touch and keyboard completed Bakery walk, including resume and replay. The 144 atlas pictures keep their camera locations. Only 16-front-now.webp changed.

The added 12 triangles explain 1,046 of 2,376 lamp stops in total. The closest new contact has about 0.107 mm clearance after Float32 conversion. Keep the 94,668 free segments, both A3 interception orders and all signal settings. None of 11,178 broad samples lost the entire rival. At 800 × 450, median finish time changed from 16.5 to 16.2 ms and p95 from 33.4 to 33.0 ms. Paired block median difference was −0.10 ms overall and northbound. The return view was +0.25 ms. Repeat in both orders on a phone when available.

For Rosevault the optional Steps field lives in the QA fixture. Default runs still reproduce all 14,388 previous room outcomes. The [frame viewer](../game/verification/arda-worlds/bluewire/oblique/index.html) compares the first visible pixel with the first centre hit. It stores 52 standing views at 480 × 270. The [observations](../game/verification/arda-worlds/bluewire/oblique/comparison.json) include all four stance pairs and the 24 accepted hits with an empty silhouette.

### Gillmark checks

Skythread `8647242f` → [Gillmark](../game/verification/arda-worlds/gillmark/README.md). Only Coil Market changes revision, `01633c603edf` → `59d0ea6d8757`. The fish post in `umbrella-yard.js` loses 1.5 mm on the street side only. The gate transform reverses local depth, so the centre shifts inward 0.75 mm. Keep both jambs and the 2.04 m opening. The 310 mm recess belongs to the counter. [The return traces](../game/verification/arda-worlds/gillmark/routes/comparison.json) distinguish sloping shots from the level player camera.

The two prints in `gillmark.js` add 440 triangles to a decorative mesh over the fish entrance. Both faces start 2.30 m above the floor. Store the eight dyes as material objects with a `color` field. The view capture checks the frame bounds and both renderers. The offline gallery test checks all 30 top views against the saved world rays at two window widths. The atlas, collision map, camera path, sound settings and bot code stay fixed.

[Timing at 800 × 450](../game/verification/arda-worlds/gillmark/timing.json) gave 14.1 → 14.2 ms median and 17.7 → 18 ms p95 over 1,728 completed frames per version. Median paired block delta was +0.100 ms. The clean startup used 1,318 indexed paths. Both player ports match the release for 1,236 packaged web files on disk and 1,144 served assets over HTTP.

### Skythread checks

Reedtip `de0b8f22` → [Skythread](../game/verification/arda-worlds/skythread/README.md). Only the Rosevault world revision changes to `cf378b75b106`. One atlas image changes, `24-front-now.webp`. The release contains 1,235 web files. At both loopback ports, 1,143 HTTP assets agree with the package. A clean startup using 1,317 indexed paths passed all 24 arena revisions on this PC.

In `station-panorama.js`, paint the valley onto the 1,911 × 724 ring before duplicating the outer 32 pixels at either side. The resulting 1,975 px texture keeps the 1,911 px period and 1,086 px optical centre. Use a single sample across the wrap with an eight-pixel maximum destination strip. The top fill extends one pixel into the image in portrait. Keep the async bitmap cache and both canvas alternatives. [Adapter checks](../game/verification/arda-worlds/skythread/edges/README.md) include a draw without the kite or tower.

[Paired timings](../game/verification/arda-worlds/skythread/timing.json) cover 1,728 frames per version. Median completed frames took 5.5 → 5.6 ms, p95 12.8 → 12.4 ms, median paired block difference −0.1 ms. The [two-team test](../game/verification/arda-worlds/skythread/checks/README.md) retains 96 visible oblique hits of 120. Investigate the other 24 separately. The fish post trial remains offline.

### Reedtip checks

Coil Market’s kitchen is assembled in `assets/worlds/tokyo/lantern-court.js`. The end of the cedar and its cap are sloped above the original shoe. Both pairs of brass straps reach the old square edge. Keep the 450 mm native target radius, existing mantle, shop sign and 310 mm counter recess. The [38 doorway views](../game/verification/arda-worlds/reedtip/checks/README.md) measure visible body coverage. The [directional replay](../game/verification/arda-worlds/reedtip/routes/README.md) tests finite shot lines. Neither measure implies the other.

[Reedtip’s ledger](../game/verification/arda-worlds/reedtip/atlas.json) retained all 144 pictures. The Reedtip package was `.local-check/reedtip-brass-live`. Rebuild on another machine with the standard launcher. [Replay instructions](../game/verification/arda-worlds/reedtip/README.md) include the two rejected profiles, held equipment, crouching, the three model tests and the 56 offline gallery frames.

### Fanlight checks

Cerulean Lift builds one `fanlight-frame` decoration alongside `wickglass-marker`. Both the initial scene and the prepared river use the same assembly. The frame fits inside the original lamp footprint and ends below the illuminated glass. Room contact and rendering answer different questions. Use [the native replay](../game/verification/arda-worlds/fanlight/routes/README.md) for shot recipients and [the screen checks](../game/verification/arda-worlds/fanlight/edges/README.md) for partial occlusion.

Use [the new atlas ledger](../game/verification/arda-worlds/fanlight/atlas.json) as the input to the next refresh. Only `16-front-now.webp` changed. [Reproduction](../game/verification/arda-worlds/fanlight/README.md) covers both renderers, the two load orders and the independent approach replay. The 24-map clean startup used Git content and a temporary data directory. The two local player ports use the normal data location.

### Quillfire checks

Coalclay loads the nine `quillfire-inlays` panels from `drying-yard.js` and their glaze palette through `rekindle.js`. Their coordinates use the east-facing basis and 0.88 scale of `winterKilns`. Keep each panel within its recess. The broad ivory rib is local to `kilnBadge`. Keep the existing jar, rack and van die. Use the [raster checks](../game/verification/arda-worlds/quillfire/edges/README.md) at the original return yaw and the [deck lines](../game/verification/arda-worlds/quillfire/routes/README.md) before editing the mark.

[Reproduction](../game/verification/arda-worlds/quillfire/README.md) includes a Node export of nine tiles, the sheet and the local download data. Verify both SVG downloads in Chrome. Only Coalclay’s revision changes. A clean Git startup and both local ports were checked. The median GPU cost increased by 0.1 ms in the paired run.

### Pinwing checks

Coil Market supplies `marketMantle` as `scene.crewOutfit` on both the initial scene and the scene returned by `prepareBackground()`. WebGL and Canvas receive the same function from `worldTriangles`. The renderer caches each outfit separately by function identity. The market clones the torso mesh before loading the vest. Base rigs and the pulse calculation share their original joints. Check a market → Switchyard → market round trip in one tab with the same team, model, skin and slot. A rig probe outside the draw loop must pass the prepared scene’s outfit to `rigFor` when measuring these sleeves.

[Reproduction](../game/verification/arda-worlds/pinwing/README.md) covers both publications. Shared renderer hashes renew all 24 map revisions. Only Coil Market supplies an outfit. The 72 current atlas views agreed across both builds. The older Salt Archive machine plate differs from both recaptures and stays in the atlas. Body counts, contact with posed triangles and the native damage recipient are separate checks. See [door turns](../game/verification/arda-worlds/pinwing/motion/README.md) and [the real peak reaction](../game/verification/arda-worlds/pinwing/routes/README.md).

### Inkflight checks

Only the print workshop in Coil Market changes. `assets/worlds/tokyo/market-district-art.js` calls `inkflight.js` at the original press and wall anchors. Five old marks become individually registered illustrations. The long print projects less than 14 mm from the plaster below the south sill. All other static geometry, 200 retained workshop faces and the packed sun shadow match Leafpress. The 31 cm service gap remains.

Use [the room checks](../game/verification/arda-worlds/inkflight/checks/README.md) and [the paired timings](../game/verification/arda-worlds/inkflight/README.md) before changing the workshop. The 38 offset hits at `lane/0` and `return/0` precede the prints and lie outside the workshop. [The opening trial](../game/verification/arda-worlds/inkflight/routes/README.md) separates a missing grid connection from its neighbouring cell penalty.

### Leafpress checks

Rosevault keeps the same ring dimensions, 1,911 × 724, and projection in 8 px strips. Prepare an ImageBitmap once from the joined RGBA data to avoid sampling the source canvas for every strip on a read-heavy destination. The temporary buffer is about 5.28 MiB. Retain the existing canvas for missing bitmap support, read access errors or a rejected bitmap. A failed image decode still selects the mesh fallback.

Use [the frame replay](../game/verification/arda-worlds/leafpress/README.md) to separate active frames, synchronized reads, browser fallback and order effects. The 105-read sequence is a diagnostic workload. Never wait for a specific threshold in game code. [Salt's paired timing](../game/verification/arda-worlds/leafpress/edges/README.md) tests the front-first draw order against both the untouched file and a duplicate routed through the same browser override.

### Nightferry checks

Only Salt Archive changes from Wickflash. The new module attaches to Threadwell at shelf 20. The shelf has 2,310 triangles, up from 2,005. The other 26,982 triangles and light projection match. Twelve of 262,144 depth texels change in the fine channel. The paired shots, body and equipment masks and shadow controls match. [Evidence and replay commands](../game/verification/arda-worlds/nightferry/README.md).

The 640 late A1 schedules isolate the departure cell, velocity and planning cooldown. The 1,900 ms order needs a separate deadline control. Leave BotRoute and BotNavigationMesh unchanged. At Rosevault the synchronized pixel read can dominate test time. Preserve the first draw and the repeated draws separately when comparing the two identical processes.

### Wickflash checks

[Larkstamp at bab92048](../game/verification/arda-worlds/wickflash/../larkstamp/release.json) is the prior publication. Changes to [four client files](../game/verification/arda-worlds/wickflash/release.json) move the confirmation out of HeldDeviceView. LongEmitterFeedback uses the local player's pulse sequence, current round, spawn, firearm slot and accepted result. Its existing audio and world trace calls remain in place. ArenaView draws once after the scope or held weapon. The high-contrast strokes hold for 115 ms and fade over 60 ms. A duplicate snapshot cannot restart the clock.

[Signal checks](../game/verification/arda-worlds/wickflash/signal/signal.json) cover 34 event sequences. [Native checks](../game/verification/arda-worlds/wickflash/routes/comparison.json) repeat 2,400 shots including 494 misses with an earlier impact in the room snapshot. Use the current shot receipt. The historical impact list is insufficient to identify a new hit. [Both zooms](../game/verification/arda-worlds/wickflash/edges/README.md) use the real 1× rifle and 3× scope. The marker is identical even when the recipient moves behind cover.

[All 144 atlas images](../game/verification/arda-worlds/wickflash/atlas.json) retain their digests. ArenaVersion substitutes the historical arena.js input on 13 archived maps. The other 11 revisions follow the current arena.js. Compare [controls and global checks](../game/verification/arda-worlds/wickflash/checks/README.md) and [both local player walks](../game/verification/arda-worlds/wickflash/live.json) before attributing a revision change to an environment edit.

### Larkstamp checks

Use [Threadwell at 7f30d4c1](../game/verification/arda-worlds/larkstamp/../threadwell/release.json) for the baseline. The two files under `assets/worlds/yerevan/` are [listed by digest](../game/verification/arda-worlds/larkstamp/release.json). The placement uses the solid part of the workshop and the east pillar of the north gate. The matching post begins 4.5 mm behind each narrow end. Keep the end recess at 3.6 mm so that the original post cannot obscure the print. Broad panels use 14 mm. Blocks 70 and 72 still define cover.

[View replay](../game/verification/arda-worlds/larkstamp/views/comparison.json) checks the other 130,445 triangles, sunlight, revisions, the clock and the bench. [Timing](../game/verification/arda-worlds/larkstamp/timing.json) interleaves two load orders and two draw orders. Reproduce the corner checks at 60 Hz. Idle refers to the target only. The observer moves in both runs. Compare arm and torso removal separately with the body mask. Pixels can overlap.

[Clean launch](../game/verification/arda-worlds/larkstamp/portable.json) used 1,311 tracked runtime files, including the launcher, city manifest and shop data. It started a separate data directory and checked health, all 24 world revisions, the Rosevault arena and both asset digests. For play on another computer follow START-HERE. Gallery and test instructions are in [the release notes](../game/verification/arda-worlds/larkstamp/README.md).

For the pre-Wickflash HUD see `deviceStatus` and `lastPulse` in [client.js](../game/work/full-game/PrismYard.Server/wwwroot/client.js). The HUD label has a 180 ms window, and reload status takes priority. [LongEmitterFeedback](../game/work/full-game/PrismYard.Server/wwwroot/long-emitter-feedback.js) draws a world-space ring and already routes a sound event.

### Threadwell checks

[Springseal](../game/verification/arda-worlds/springseal/release.json) at `0095819b` is the reference. [Threadwell](../game/verification/arda-worlds/threadwell/release.json) changes four HTTP assets. The optional east post in `assets/frontline-art.js` is selected for Salt Archive only, at extra index 6, cover index 8, collision index 20. The shared file participates in all 24 revisions. Distinguish the revision list from the single art change. [All 98 persisted walk states](../game/verification/arda-worlds/threadwell/checks/README.md) were restored across builds.

The Salt post occupies x ≤ 22.325 m. The steel side prints and rubber end panel use 6 mm recesses in the same boxes. [Scene checks](../game/verification/arda-worlds/threadwell/views/comparison.json) compare the light, shadow extent, original bounds and every triangle outside this group. [The receipt](../game/verification/arda-worlds/threadwell/edges/receipt.json) separates body, equipment and boot shadows from the recipient. Tick indices start at zero at 60 Hz. Use [the repeat commands](../game/verification/arda-worlds/threadwell/README.md#repeat) and keep scratch changes outside the published build.

For bot navigation, start with the `settled` run in [the steering comparison](../game/verification/arda-worlds/threadwell/routes/tangent.json). The first trial changed 17 visits and three pursuits. Constraining the correction to a tangent eliminated the visit changes. Suppressing that correction on replacement plans with a different destination also eliminated the pursuit changes. Recheck moving targets, frequent replans, avoided cells and CPU cost.

### Springseal checks

Use Gatefoil `9c316579` as the baseline. [The release record](../game/verification/arda-worlds/springseal/release.json) identifies the shipped assets, server and 24 revisions. [Repeat instructions](../game/verification/arda-worlds/springseal/README.md) include the timing order, routes, room replays, WebGL and Canvas photos and cold room capture. For the same poses load [the 16-seat ledger](../game/verification/arda-worlds/springseal/routes/poses.json.gz). All tick numbers start at zero and use 60 Hz.

Match shelf 18 by its collision index. It is cover entry 6 and `frontline-screen-4` in the artwork. Its east end is x 32.287 m. The inset is 7 mm and each raised layer uses 0.59 mm. Only the binding changes. The previous 26,963 faces outside the edited group, sun and shadow projection match. Archive drawers and Missing record were the only two affected station backgrounds at 1×. Only `06-machine-now.webp` changes in the 144-file atlas. Its historical comparison still uses the original atlas baseline.

To investigate C2 read [the opening](../game/verification/arda-worlds/springseal/routes/approach.json) alongside [the paired actor measurements](../game/verification/arda-worlds/springseal/edges/README.md). For A1 use the tick 47 contact and tick 121 retry in [the shelf traversal](../game/verification/arda-worlds/springseal/routes/shelf.json).

### Gatefoil checks

[Gatefoil](../game/verification/arda-worlds/gatefoil/README.md) compares Coil Market `53aa8efc` with Nutfall `f6909a14`. Only `lantern-court.js` and `lantern-seal.js` changed in the game. [Paired scenes](../game/verification/arda-worlds/gatefoil/views/comparison.json) retain the light transform and all 110,955 prepared triangles outside the court, gate sign and new boat. Reproduce the [508 angle controls](../game/verification/arda-worlds/gatefoil/checks/README.md) using fixed Nutfall rays and the same first opaque triangle calculation on both scenes.

The [movement check](../game/qa/gatefoil_motion.py) needs NumPy and Pillow. It fixes the clock, shifts the camera and repeats every third pose in reverse. Two Canvas samples differed inside a locally uniform patch when a private page increased the layer spacing fourfold. [Project the sign](../game/qa/gatefoil_ribs.py) against the same checkout to locate the two pixel centres relative to the umbrella rib. [Both edge distances](../game/verification/arda-worlds/gatefoil/ribs.json) change sign with about 0.10 px displacement. The [screen profile](../game/verification/arda-worlds/gatefoil/screen.json) retains the full light bake in every browser-only variant.

### Nutfall checks

Compare [Nutfall](../game/verification/arda-worlds/nutfall/README.md) with Shutterfin on separate ports. Rosevault changes from `9c2b217e` to `39c35f9b` with three client modules. [The scene comparison](../game/verification/arda-worlds/nutfall/views/comparison.json) removes the room, pottery yard and plan before hashing 124,207 retained triangles. The room exposes four extra faces. The new plan and jamb relief use 223 decorative faces. The panorama and fallback each retain their own lighting transform. Use the [offline viewer check](../game/qa/nutfall_viewer.py) to verify the 256 scene files and 72 sightline frames against the two capture scripts.

For the [edge traces](../game/verification/arda-worlds/nutfall/edges/README.md), hold the original accepted yaw. Inspect the first solid, first visible triangle and target entry separately. The before and after masks use the same actor, clock and slot. The [all-world replay](../game/verification/arda-worlds/nutfall/checks/README.md) keeps the 120 yaw samples separate from the 6,144 centred mask tests. Coil Market has the same room and client assets in both packages. Its 860 visual cases are shared. Its room checks ran twice.

### Shutterfin checks

[Coil Market](../game/verification/arda-worlds/shutterfin/README.md) adds `shutterfin-counter` to the umbrella yard decoration list when `lantern-court-counter` exists. Its rear rail is at z −7.31, with a cap at y 1.715 and an east end at x 51.465. The original counter still ends at x 51.775. Keep the bench, pot, table and west wall intact. Check the [eastern lane](../game/verification/arda-worlds/shutterfin/checks/README.md) at x 52.095 in both crouched views. The narrowest sampled hit still exposes 14 WebGL pixels.

The [south test pocket](../game/verification/arda-worlds/shutterfin/routes/README.md) at z −8.09 has room for a stationary rig. All 16 bot routes assigned there stop on the north side. Check the final coordinates even if the path planner reports arrival. [Walnut pilot](../game/verification/arda-worlds/shutterfin/edges/receipt.json) records the exact browser change under `rose.browserOnly`. Repeat that trial with a published build before accepting it.

### Brassline checks

[Rosevault platform](../game/verification/arda-worlds/brassline/README.md) adds one decorative mesh through `withWaymarks`. Compute the centreline from cover entry 8, 0.915 m west of the cabinet face. Lay the floor at y 0.002 and print the upper compass over the west panel. Both use ordered decal faces. Keep them out of the depth buffer and the foot surface lookup. Compare the [60 platform pairs](../game/verification/arda-worlds/brassline/checks/README.md) before changing either renderer.

For the [manual turn](../game/verification/arda-worlds/brassline/routes/README.md) move from (−2, 12) via (−2.44, 13.2) and (−2.44, 15) to (−2, 17). The x −1.975 tangent passes. One millimetre farther east stops. Preserve the original 48 platform trials and check the new 7,456 offset samples separately. The [shot traces](../game/verification/arda-worlds/brassline/edges/README.md) include all sixteen seats. Recheck `relay/5/cyan` at the west jamb and cover 90 from both sides in Coil Market before moving trim.

### Claywing checks

[Rosevault](../game/verification/arda-worlds/claywing/README.md) attaches three decorative meshes to the existing yard when the plinths, curb and gates are present. Inner ground sits below the old flags. The outer rise ends at z 92. A test base ending at z 129 changed the shadow footprint and all three current sector photos. The [final light and extent](../game/verification/arda-worlds/claywing/platform/survey.json) match the baseline exactly. Keep this check on future background work. All 144 atlas photos match. The new revision is in the [atlas ledger](../game/verification/arda-worlds/claywing/atlas.json).

[Route tests](../game/verification/arda-worlds/claywing/routes/README.md) include the 30.90 m loop, platform tangent and both jar plinths. The 25 mm margin belongs to the original platform at x −2. [Visibility](../game/verification/arda-worlds/claywing/checks/README.md) changed on 115 of 4,224 local comparisons. Lost silhouette samples were confined to the bottom three rows. No actor disappeared. The 120 offset shots with hidden or almost hidden targets need separate follow-up.

[Rendering checks](../game/verification/arda-worlds/claywing/timing.json) measured a median 8.6 → 8.8 ms over 2,880 local draws per edition. The median paired changes were +0.45 ms overall and +0.80 ms at both the north gate and the jar. Keep those views in any cost comparison.

### Goldfold checks

[Coil Market](../game/verification/arda-worlds/goldfold/README.md) uses the same umbrella yard attachment point in both scene paths. Three static meshes add 968 triangles. The 120,677 prior triangles have the same digest. Keep the kitchen arrow above the foreground bowls and fit the second tip inside the right edge from the original lantern view. Compare all 52 cameras per renderer. The three sector photos are byte-identical. Use the new atlas ledger for the next release.

[Route evidence](../game/verification/arda-worlds/goldfold/routes/README.md) preserves 16,166 native player steps and 112 reciprocal shot tests. The rail blocks x 53.60. Follow x 53.075, then turn at z −11.36. See the [Glaze controls](../game/verification/arda-worlds/goldfold/turn/README.md) before changing any doorway or steering tolerance.

The [repeat](../game/verification/arda-worlds/goldfold/timing.json) took 10.2 → 10.9 ms median over 2,880 draws per version. Median paired block change was +0.20 ms overall and +0.80 ms at the mural. The [first run](../game/verification/arda-worlds/goldfold/timing-under-load.json) gave +0.10 and +0.40 ms respectively. Compare within each run. Neither run measures full match frame time.

[Rosevault survey](../game/verification/arda-worlds/goldfold/rose/README.md) includes the return at z 61.25 behind the signed gate. Check the outer ground in the prepared panorama and its fallback. Keep the work floor bounds, paving heights, collision and both open gates.

### Inkferry checks

[Release](../game/verification/arda-worlds/inkferry/release.json) follows Kilnmark `3ed128e5`. Rime Ferry `6dccfd2e` changes three modules and two current atlas images. All 1,126 served files match on both ports. [Reproduction](../game/verification/arda-worlds/inkferry/README.md) covers 46 paired cameras in two renderers. The original 42,691 triangles remain. Five decorative meshes add 934 triangles. A 2.5 mm offset between enamel layers keeps the distant sign clear. Rebuilding the original sunlight texture isolates the shadow on the right of the bench. The plates remain untouched. A local five-camera test at 800 × 450 measured 5.7 → 5.6 ms median and 8.8 ms p95 in both builds.

[The route data](../game/verification/arda-worlds/inkferry/routes/README.md) include 16,078 player steps and two tick rates. The replay checks 842 samples against the compressed native traces. [Match checks](../game/verification/arda-worlds/inkferry/checks/README.md) preserve 213,640 shot outcomes and 2,400 local actor masks. At C7 → A8 tick 320 the 0.10 m channel footprint stops the line despite 1,378 visible WebGL pixels. Leave collision policy intact.

For Glaze Circuit read `game/qa/BotNavigationChecks/GlazeReturn.cs` and the archived `studioTurns` in Kilnmark. The scripted walker stopped 0.25 m short, about 0.00000037 m inside the expanded jamb. The test recorded the first six retry points. A separate two-step 6 mm clearance control succeeded. Check production bot steering before changing it.

### Kilnmark checks

[Release](../game/verification/arda-worlds/kilnmark/release.json) follows Fifthnote `4574ced4`. Only Glaze Circuit `d20b92ca` and Resonance `25e168cf` changed. Both ports matched 1,124 served files each and both guided walks replayed after a reload on keyboard and portrait touch emulation. All 144 atlas images match the [pose manifest](../game/verification/arda-worlds/kilnmark/atlas.json).

[Reproduction](../game/verification/arda-worlds/kilnmark/README.md) uses `game/qa/kilnmark_*` with two isolated publications. The gate median moved from 6.7 to 6.4 ms in a local 800 × 450 draw test. The return view stayed at 7.3 ms and the studio stayed at 5.3 ms across four cameras. The gate comparison restores the order of two exchanged faces before hashing all 164 oriented polygons. Studio tests keep 60,207 triangles and identify 446 added triangles in three decorations.

[Navigation](../game/verification/arda-worlds/kilnmark/routes/README.md) retains the 34.38 mm minimum gap and both crouched corner retries. [Visibility](../game/verification/arda-worlds/kilnmark/checks/README.md) retains the interception on both assignments. At tick 29 the target A6 has 49 pixels and A2 has zero. Omitting the shuttle or clasp reveals 74 or six pixels respectively. Keep those diagnostic removals confined to the test. Check the frame before changing any geometry or aiming rule.

### Fifthnote checks

[Five scene modules](../game/verification/arda-worlds/fifthnote/release.json) add three decorative meshes to Resonance. The studio and street use the same local scene construction in both lighting paths. All earlier triangles, 24 gameplay layouts and the three atlas photographs for the changed sector matched their references. Use the [Fifthnote atlas](../game/verification/arda-worlds/fifthnote/atlas.json) for the next refresh.

The [comparison](../game/verification/arda-worlds/fifthnote/README.md) includes 128 photos and two interleaved timing runs. Use the four camera groups individually. The gate has the largest increase. The [separate bench test](../game/verification/arda-worlds/fifthnote/bench/occlusion.json) found an opaque wall between the two benches. From the rehearsal side the existing footprint rule caps the reported impact at 0.84 m. At both endpoints the other player was fully hidden in both renderers, while the same-room controls remained visible. No collision or damage rules changed.

### Rimshift checks

[BotNavigationMesh.EdgeEntry](../game/work/full-game/PrismYard.Server/BotNavigationMesh.cs) is consulted by BotRoute only after an empty plan. It checks a one-way obstruction across the nearest line and walks at most 15 links along the dominant goal axis. The entry requires clear parallel and lateral sweeps plus an early transverse and diagonal sweep at the 75 mm turn margin. The transverse check prevents early contact when the axes are exchanged. Planning resumes at the candidate cell. Steering walks to the corner first and resets it on each plan. The room still samples allied reservations at decision time.

[Five WebGL pairs](../game/verification/arda-worlds/rimshift/index.html) use the same cameras at each time. The old trace ends at tick 126. Its last pose is held for the comparison at 145. [Both server ports](../game/verification/arda-worlds/rimshift/release.json) match all 24 previous map revisions. See [the report](../game/verification/arda-worlds/rimshift/README.md) for offline verification and measurement limits.

### Wheeltrack checks

[Wheeltrack](../game/verification/arda-worlds/wheeltrack/README.md) changes only server steering. On a reused first anchor with a turn ahead, BotRoute checks the transverse step from the current position and follows a verified parallel segment while blocked. The cached segment expires on a new plan. Any lateral drift or motion outside the checked interval needs another sweep. Goal selection, cell plans, collision and the 75 mm arrival radius remain unchanged.

[Paired checks](../game/verification/arda-worlds/wheeltrack/checks/README.md) compare complete trajectories at 60 Hz and sight at 10 Hz plus arrival. The [route archive](../game/verification/arda-worlds/wheeltrack/routes/README.md) includes both server digests, transposed trials, movement perturbations, eleven Coalclay ledgers and two timing windows. Pinned departure steering rose from about 69 to 200 ns per call. Other legs differed by less than 2 ns in matched pairs. Unrestricted samples varied substantially.

Use the [publication record](../game/verification/arda-worlds/wheeltrack/release.json) for the server digest. All world revisions still match Ferrule. A new checkout builds the game from source using the startup instructions in [START-HERE](START-HERE.md). The 5080 and 5081 checks are local to the machine that produced this record.

### Ferrule checks

[The two changed game files](../game/verification/arda-worlds/ferrule/release.json) add a workshop mesh in Frostwheel. Spokeguard `ed95fa5f` is the comparison. Use the [same prerequisites](#goldspoke-checks). The first four commands use the repository archive. The last two need separate baseline and candidate URLs as described in [the publication instructions](#pinwheel-checks).

```powershell
$review = '.local-check/ferrule-review'
$proof = 'game/verification/arda-worlds/ferrule'
python -B -X utf8 tools/run_local.py --check-drafts
python -B -X utf8 game/qa/ferrule_nav_walk.py verify "$proof/routes"
python -B -X utf8 game/qa/ferrule_nav_results.py verify "$proof/routes/east"
python -B -X utf8 game/qa/ferrule_viewer.py "$review/gallery"
python -B -X utf8 game/qa/ferrule_views.py $oldUrl $url "$review/views"
python -B -X utf8 game/qa/ferrule_cost.py $oldUrl $url "$review/timing.json"
```

[The gallery](../game/verification/arda-worlds/ferrule/views/README.md) projects same-stance contacts using the 8 cm difference between camera and pulse height. Only regenerate its data after repeating the [native and browser checks](../game/verification/arda-worlds/ferrule/checks/README.md). The [east deck driver](../game/verification/arda-worlds/ferrule/routes/east/README.md) builds the experimental server in scratch. The [Resonance survey](../game/verification/arda-worlds/ferrule/resonance/README.md) records eight views for the next area.

### Spokeguard checks

Against Goldspoke `1f7cee1e` only the Frostwheel scene and the [decorative apron](../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/montreal/apron.js) changed in the shipped browser assets. The [release record](../game/verification/arda-worlds/spokeguard/release.json) lists all 24 revisions. Use the same prerequisites as [Goldspoke](#goldspoke-checks). From a local checkout run the first three checks offline. For the last two use separate publications of Goldspoke at $oldUrl and Spokeguard at $url.

```powershell
$review = '.local-check/spokeguard-review'
$proof = 'game/verification/arda-worlds/spokeguard'
python -B -X utf8 tools/run_local.py --check-drafts
python -B -X utf8 game/qa/spokeguard_nav.py verify "$proof/routes"
python -B -X utf8 game/qa/spokeguard_viewer.py "$review/gallery"
python -B -X utf8 game/qa/spokeguard_views.py $oldUrl $url "$review/views"
python -B -X utf8 game/qa/spokeguard_cost.py $oldUrl $url "$review/timing.json"
```

See [movement and geometry](../game/verification/arda-worlds/spokeguard/routes/README.md), [24-world and angular replay](../game/verification/arda-worlds/spokeguard/checks/README.md) and [the east deck fixture](../game/verification/arda-worlds/spokeguard/east/README.md). The last fixture ends at the first route reset. It does not measure recovery after a replan. The experimental steering code appears only in the test notes.

### Goldspoke checks

[Goldspoke](../game/verification/arda-worlds/goldspoke/README.md) changes the Frostwheel scene and two decorative meshes. The catalog key remains `montreal`. Only this map revision changed against Punchmark `2fbcf311`. The three refreshed atlas views and the generated view table matched the tracked bytes. The 24 current hashes are in the [release record](../game/verification/arda-worlds/goldspoke/release.json). On another machine compare the map revisions and source digests. Rebuilding embeds the Git revision into the server assembly.

Use Python 3.10+, Pillow, NumPy, Playwright and [Chrome](#glint-checks). The first three checks below read the local archive. For the last two use [isolated publications](#pinwheel-checks) of Punchmark at $oldUrl and Goldspoke at $url. Run the [native and browser route suite](../game/verification/arda-worlds/goldspoke/routes/README.md) and [combat and audio checks](../game/verification/arda-worlds/goldspoke/checks/README.md) with .NET 10 SDK, PowerShell and Node.

```powershell
$review = '.local-check/goldspoke-review'
$proof = 'game/verification/arda-worlds/goldspoke'
python -B -X utf8 tools/run_local.py --check-drafts
python -B -X utf8 game/qa/goldspoke_nav.py verify "$proof/routes"
python -B -X utf8 game/qa/goldspoke_viewer.py "$review/gallery"
python -B -X utf8 game/qa/goldspoke_views.py $oldUrl $url "$review/views"
python -B -X utf8 game/qa/goldspoke_cost.py $oldUrl $url "$review/timing.json"
```

Open [the offline gallery](../game/verification/arda-worlds/goldspoke/index.html). Its walls come from the physical layout, its line joins the keyboard driver's recorded stops, and its arrow follows each camera's position and yaw. If replacing the evidence, use the viewer's `--refresh` once after updating the route and the photos, then verify without that flag.

### Punchmark checks

[The release record](../game/verification/arda-worlds/punchmark/release.json) lists five browser files and three server source files. The browser changes include two renderers shared by every world, so compare all 24 current revisions. Gameplay sources outside the three movement files and all map data stay as in Quillbend (`3db59a94`). Use the [two-package instructions](#pinwheel-checks) with Quillbend in `$previous` at `$oldUrl` and Punchmark in `$current` at `$url`. Use distinct storage folders. The archived checks below work without the servers.

```powershell
$review = '.local-check/punchmark-review'
$proof = 'game/verification/arda-worlds/punchmark'
python -B -X utf8 tools/run_local.py --check-drafts
python -B -X utf8 game/qa/punchmark_nav.py verify "$proof/routes"
python -B -X utf8 game/qa/punchmark_viewer.py "$review/gallery"
```

Use .NET 10 SDK, Node, PowerShell, Python 3.10+, Pillow, NumPy, Playwright and [Chrome](#glint-checks). See the [navigation benchmarks](../game/verification/arda-worlds/punchmark/routes/README.md#repeat) and [two-build tests](../game/verification/arda-worlds/punchmark/checks/README.md#repeat). Save captures under the review directory. The poster tour uses the original Imprint visit and postcard controls. Allow the browser and GPU to settle before the final timing test.

```powershell
$keys = (Get-Content "$proof/release.json" -Raw | ConvertFrom-Json).changedWorlds
python -B -X utf8 game/qa/refresh_sector_atlas.py $url game/verification/arda-worlds/quillbend/atlas.json "$review/atlas" @keys
python -B -X utf8 game/qa/punchmark_views.py $oldUrl $url "$review/views"
python -B -X utf8 game/qa/punchmark_paint.py $oldUrl $url "$review/paint"
node game/qa/quillbend_nav.mjs "$current/wwwroot" "$review/book" after
python -B -X utf8 game/qa/station_walk_check.py $url --world melbourne --channel chrome --evidence "$review/direct"
python -B -X utf8 game/qa/register_tour_check.py $oldUrl "$review/before"
python -B -X utf8 game/qa/register_tour_check.py $url "$review/after"
python -B -X utf8 game/qa/imprint_tour.py "$review/press" --url $url
python -B -X utf8 game/qa/quillbend_story.py "$review/before" "$review/after" "$review/press" "$review/story.json"
python -B -X utf8 game/qa/punchmark_scout.py $url "$review/workshop"
python -B -X utf8 game/qa/station_walk_check.py $url --world montreal --channel chrome --evidence "$review/bicycle"
python -B -X utf8 game/qa/punchmark_cost.py $oldUrl $url "$review/cost.json"
```

The [offline comparison](../game/verification/arda-worlds/punchmark/index.html) checks the three allocation pairs against the archived navigation results. Use the viewer test’s `--refresh` flag only when intentionally updating the embedded figures. The 12 gallery angles include eight that support the Canvas switch. See the [sampling limits](../game/verification/arda-worlds/punchmark/README.md#frame-time).

### Quillbend checks

See the [walk and render results](../game/verification/arda-worlds/quillbend/README.md). Use the [two-package setup](#pinwheel-checks) with Imprint (`09414eb8`) at `$oldUrl` and Quillbend at `$url`, each with isolated storage. In the following commands `$previous` and `$current` are the two publication directories containing the server DLL and wwwroot. Run the offline checks first with Python 3.10+, [Playwright and Chrome](#glint-checks).

```powershell
$proof = 'game/verification/arda-worlds/quillbend'
$review = '.local-check/quillbend-review'
python -B -X utf8 tools/run_local.py --check-drafts
python -B -X utf8 game/qa/quillbend_nav_verify.py "$proof/routes"
python -B -X utf8 game/qa/quillbend_viewer.py "$review/gallery"
```

For paired replays follow the [navigation checks](../game/verification/arda-worlds/quillbend/routes/README.md#repeat) and the [world suite](../game/verification/arda-worlds/quillbend/checks/README.md#repeat). Use the .NET 10 SDK, PowerShell, Node, Pillow and NumPy. Keep the browser idle during the last comparison.

```powershell
node game/qa/quillbend_sweep.mjs "$previous/wwwroot" "$current/wwwroot" "$review/sweep.json"
python -B -X utf8 game/qa/quillbend_views.py $oldUrl $url "$review/views"
python -B -X utf8 game/qa/register_tour_check.py $oldUrl "$review/before"
python -B -X utf8 game/qa/register_tour_check.py $url "$review/after"
python -B -X utf8 game/qa/imprint_tour.py "$review/press" --url $url
python -B -X utf8 game/qa/quillbend_story.py "$review/before" "$review/after" "$review/press" "$review/story.json"
python -B -X utf8 game/qa/refresh_sector_atlas.py $url game/verification/arda-worlds/imprint/atlas.json "$review/atlas" melbourne
python -B -X utf8 game/qa/quillbend_cost.py $oldUrl $url "$review/cost.json"
```

The [release](../game/verification/arda-worlds/quillbend/release.json) lists hashes of the guide, the scene, the new painted mesh and the unchanged bot navigation source. The server binary embeds build information and can change on a rebuild. Look up the legacy map key `melbourne` when comparing the catalogue. The [viewer](../game/verification/arda-worlds/quillbend/index.html) reads local photos and a compact copy of the measured traces. The viewer check compares all 104 hashes and rebuilds that copy only with `--refresh`.

### Imprint checks

Use the [two-package setup](#pinwheel-checks) with Clasp (`8df0033e`) at `$oldUrl` and Imprint at `$url`, using separate data directories. Use the .NET 10 SDK, Node, PowerShell, [Chrome](#glint-checks) and Python with Playwright, Pillow and NumPy. The first block works from a checkout without a server.

```powershell
$proof = 'game/verification/arda-worlds/imprint'
$review = '.local-check/imprint-review'
python -B -X utf8 tools/run_local.py --check-drafts
python -B -X utf8 game/qa/imprint_nav.py verify "$proof/routes"
python -B -X utf8 game/qa/imprint_tour.py "$proof/story"
python -B -X utf8 game/qa/imprint_viewer.py "$review/gallery"
```

Use [the native ping suite](../game/verification/arda-worlds/imprint/routes/README.md#repeat) and [both-build regression](../game/verification/arda-worlds/imprint/checks/README.md#reproduce). With both releases running, compare the original two approaches and the new print. Run the last timing command with other GPU tasks idle.

```powershell
python -B -X utf8 game/qa/register_tour_check.py $oldUrl "$review/before"
python -B -X utf8 game/qa/register_tour_check.py $url "$review/after"
python -B -X utf8 game/qa/imprint_tour.py "$review/story" --url $url
python -B -X utf8 game/qa/imprint_film.py $oldUrl $url "$review/film"
python -B -X utf8 game/qa/imprint_replay.py $oldUrl $url "$review/walk"
python -B -X utf8 game/qa/refresh_sector_atlas.py $url game/verification/arda-worlds/clasp/atlas.json "$review/atlas" melbourne
python -B -X utf8 game/qa/imprint_cost.py $url "$review/film/cost.json"
```

The [release](../game/verification/arda-worlds/imprint/release.json) identifies the four browser assets and the source of the server change. Check the BotRoute.cs SHA-256 separately from map revisions. The [viewer](../game/verification/arda-worlds/imprint/index.html) uses a copy of the original PNG in postcard.js because Chrome can open local PNG links as separate origins. The viewer check verifies the copy or refreshes it from the archived postcard with `--refresh`. The [C2 view](../game/verification/arda-worlds/imprint/walk/walk.json) uses the archived south-approach samples at each indicated server tick.

### Clasp checks

Use the [two-package setup](#pinwheel-checks) with Sunplume (`96e5f471`) at `$oldUrl` and Clasp at `$url`. Keep separate data directories. Use [the Chrome setup](#glint-checks) with Python, Pillow, NumPy, Playwright, Node, PowerShell and the .NET 10 SDK. From the repository root check the archived room records and [offline viewer](../game/verification/arda-worlds/clasp/index.html) first.

```powershell
$proof = 'game/verification/arda-worlds/clasp'
$review = '.local-check/clasp-review'
python -B -X utf8 game/qa/clasp_nav.py verify "$proof/routes"
python -B -X utf8 game/qa/clasp_viewer.py "$review/gallery"
```

Set `$old` and `$new` to the respective publish directories. Run the [paired game checks](../game/verification/arda-worlds/clasp/checks/README.md#reproduce), including their two native capture commands. Then run these comparisons separately to keep other GPU work out of the timing samples.

```powershell
python -B -X utf8 game/qa/clasp_views.py $oldUrl $url "$review/views"
python -B -X utf8 game/qa/clasp_cost.py $oldUrl $url "$review/cost.json"
python -B -X utf8 game/qa/sunplume_tour.py "$review/story" --url $url
python -B -X utf8 game/qa/refresh_sector_atlas.py $url game/verification/arda-worlds/sunplume/atlas.json "$review/atlas" gyumri
```

The [story record](../game/verification/arda-worlds/clasp/story.json) retains camera states and postcard hashes. It omits the live lobby screenshots. The [current plates](../game/verification/arda-worlds/clasp/atlas.json) replace only `15-front-now.webp` and `15-crew-now.webp`. The capture package and final publish had identical server assemblies and rendered world files. The release adds those two refreshed photographs. Check the [three source hashes](../game/verification/arda-worlds/clasp/release.json) on another computer. A fresh server build can embed a different Git revision in the assembly.

### Sunplume checks

Use [two isolated packages](#pinwheel-checks) with Detent (`bd7f3671`) at `$oldUrl` and Sunplume at `$url`. Set `$old` and `$new` to their publish directories. Use [the Chrome setup](#glint-checks), .NET 10, Node, PowerShell, Python with Pillow, NumPy and Playwright. Run from the repository root. The first block reads committed captures and opens the offline viewer in Chrome.

```powershell
$proof = 'game/verification/arda-worlds/sunplume'
$qa = '.local-check/sunplume-review'
python -B -X utf8 game/qa/sunplume_routes.py verify "$proof/routes"
python -B -X utf8 game/qa/sunplume_tour.py "$proof/story"
python -B -X utf8 game/qa/sunplume_viewer.py "$qa/gallery"
```

With both servers running, follow the [route checks](../game/verification/arda-worlds/sunplume/routes/README.md#repeat) and [paired camera checks](../game/verification/arda-worlds/sunplume/views/README.md#repeat) using the corresponding packages and URLs. Keep GPU measurements separate from other tests. For the reversed replay, Sunplume occupies the field named `before`.

```powershell
python -B -X utf8 game/qa/sunplume_film.py $oldUrl $url "$qa/film"
python -B -X utf8 game/qa/sunplume_cost.py $url "$qa/film/cost.json"
python -B -X utf8 game/qa/rekindle_tour_check.py $url "$qa/rekindle"
python -B -X utf8 game/qa/sunplume_tour.py "$qa/story" --url $url
python -B -X utf8 game/qa/refresh_sector_atlas.py $url game/verification/arda-worlds/detent/atlas.json "$qa/atlas" gyumri
./game/qa/sunplume_checks.ps1 -Before $old -After $new -Old $oldUrl -New $url -Scratch "$qa/checks" -Output "$qa/verified"
python -B -X utf8 game/qa/frontline_replay_check.py $new --candidate $old --compare-artwork --tier high --scratch "$qa/reverse" --world gyumri --output "$qa/reverse.json" --rounds 4 --block-frames 12 --check-load --tape "$proof/checks/gyumri.json.gz" --capture-proof game/verification/arda-worlds/rekindle/performance.json
```

Check the [five asset hashes](../game/verification/arda-worlds/sunplume/release.json) before comparing the [timings and actor masks](../game/verification/arda-worlds/sunplume/checks/README.md). The [gallery](../game/verification/arda-worlds/sunplume/index.html) opens directly from the checkout. The earlier `enamel` archive belongs to a different release.

### Detent checks

Use the [two-package setup](#pinwheel-checks) with Pinion (`f71a0907`) at `$oldUrl` and Detent at `$url`. Keep their server data separate. Use [Chrome and the QA environment](#glint-checks), NumPy, Pillow, Node and the .NET 10 SDK. The first two Python commands check the archive and the offline comparison. Subsequent commands use fresh output folders. Let the rig sweep finish before starting timed runs.

```powershell
$qa = '.local-check/detent-review'
$old = '.local-check/pinion-clock'
$new = '.local-check/detent-still'
$proof = 'game/verification/arda-worlds/detent'
python -B -X utf8 game/qa/detent_timing.py
python -B -X utf8 game/qa/detent_viewer.py "$qa/gallery"
node --max-old-space-size=768 game/qa/detent_rigs.mjs "$old/wwwroot" "$new/wwwroot" "$qa/rigs"
python -B -X utf8 game/qa/detent_views.py $oldUrl $url "$qa/views"
$keys = (Get-Content -Raw "$proof/release.json" | ConvertFrom-Json).changedWorlds
python -B -X utf8 game/qa/refresh_sector_atlas.py $url game/verification/arda-worlds/pinion/atlas.json "$qa/atlas" @keys
./game/qa/detent_checks.ps1 -Before $old -After $new -Old $oldUrl -New $url -Scratch "$qa/checks" -Output "$qa/verified"
python -B -X utf8 game/qa/detent_probe.py $oldUrl "$qa/timing/before.json.gz"
python -B -X utf8 game/qa/detent_probe.py $url "$qa/timing/after.json.gz"
./game/qa/detent_replay.ps1 -Pinion $old -Detent $new -Work "$qa/salt"
python -B -X utf8 game/qa/detent_timing.py --raw "$qa/salt" --timing "$qa/timing"
```

The [replay notes](../game/verification/arda-worlds/detent/README.md) separate whole-frame wall time from the diagnostic hooks. The latter use isolated tabs and instrument a copy of the renderer in memory. The 13 historical map IDs continue to use their archived renderer inputs in `ArenaVersion.cs`. Compare the current renderer hash and [package records](../game/verification/arda-worlds/detent/release.json) when identifying the build. The other 11 IDs include the current renderer. All camera and atlas image hashes survived this change.

### Pinion checks

Use [separate packages and profiles](#pinwheel-checks) for Homewake (`25c7fc44` at `$oldUrl`) and Pinion (`$url`). For the browser checks use [the QA setup](#glint-checks), Chrome, NumPy and Pillow with animated WebP support. The first three Python commands verify archived material locally. Use a separate output folder when recapturing.

```powershell
$qa = '.local-check/pinion-review'
$proof = 'game/verification/arda-worlds/pinion'
python -B -X utf8 game/qa/pinion_routes.py verify "$proof/routes"
python -B -X utf8 game/qa/pinion_tour.py "$proof/story"
python -B -X utf8 game/qa/pinion_viewer.py "$qa/gallery"
python -B -X utf8 game/qa/waymark_tour_check.py $url "$qa/waymark"
python -B -X utf8 game/qa/pinion_tour.py "$qa/story" --url $url
python -B -X utf8 game/qa/pinion_film.py $oldUrl $url "$qa/film"
python -B -X utf8 game/qa/pinion_cost.py $url "$qa/film/cost.json"
python -B -X utf8 game/qa/refresh_sector_atlas.py $url game/verification/arda-worlds/homewake/atlas.json "$qa/atlas" yerevan
```

Generate [movement traces](../game/verification/arda-worlds/pinion/routes/README.md) before the [matched photographs](../game/verification/arda-worlds/pinion/tiles/README.md). The viewer checks both image digests before generating each entry. Use `--refresh` only to rebuild `frames.js` from approved photographs. The normal and crouched eyes differ in the market control. Keep their height and the raised story camera separate. Run [the world checks and match replay](../game/verification/arda-worlds/pinion/checks/README.md) with the GPU free for timings. Compare [the publication hashes](../game/verification/arda-worlds/pinion/release.json) before playing the two saved postcard routes on a replacement host.

### Homewake checks

Use the [two-build setup](#pinwheel-checks) with Underleaf (`2f12b0df`) at `$oldUrl` and Homewake at `$url`. Keep profiles separate. See [browser setup](#glint-checks) and add NumPy and Pillow with animated WebP support. From the repository root, the first four commands after the variables check archived photos and downloaded postcards without running either server.

```powershell
$qa = '.local-check/homewake-review'
$proof = 'game/verification/arda-worlds/homewake'
python -B -X utf8 game/qa/homewake_edges.py verify "$proof/edges"
python -B -X utf8 game/qa/homewake_sight.py verify
python -B -X utf8 game/qa/homewake_tour.py "$proof/story"
python -B -X utf8 game/qa/homewake_viewer.py "$qa/viewer"
python -B -X utf8 game/qa/homewake_film.py $oldUrl $url "$qa/film"
python -B -X utf8 game/qa/homewake_tour.py "$qa/story" --url $url
python -B -X utf8 game/qa/homewake_cost.py $url "$qa/film/cost.json"
python -B -X utf8 game/qa/refresh_sector_atlas.py $url game/verification/arda-worlds/underleaf/atlas.json "$qa/atlas" saffron-tideworks
```

Generate [both sets of room traces](../game/verification/arda-worlds/homewake/edges/README.md) before [the matching views](../game/verification/arda-worlds/homewake/sight/README.md). The offline viewer loads only the four selected offsets at aim 15, with two crew lists and two releases. Use the viewer test’s `--refresh` flag to regenerate `frames.js` after reviewing new photos. Run the [24-world checks](../game/verification/arda-worlds/homewake/checks/README.md) separately from animation timing and keep the GPU free for the match replay. Start the next release from [Homewake’s atlas](../game/verification/arda-worlds/homewake/atlas.json).

For the separate Salt Archive comparison, see [SALT-TAIL](../game/verification/arda-worlds/homewake/timing/README.md). Use the original Frond and Drawell packages. The recorded 16-seat match excludes Explore. Verify all 4,512 timed draws offline with `python -B -X utf8 game/qa/homewake_tail.py game/verification/arda-worlds/homewake/timing` or append `--viewer .local-check/salt-charts` for the two Chrome layouts.

### Underleaf checks

Follow the [two-build setup](#pinwheel-checks) with Drawell (`7401c404`) at `$oldUrl` and Underleaf at `$url`, using separate profiles. See [browser setup](#glint-checks) and include NumPy and Pillow with animated WebP support. From the repository root, the first four Python commands check archived files. The viewer uses Chrome directly from disk.

```powershell
$qa = '.local-check/underleaf-review'
$proof = 'game/verification/arda-worlds/underleaf'
python -B -X utf8 game/qa/underleaf_rooms.py verify "$proof/rooms"
python -B -X utf8 game/qa/underleaf_sight.py verify
python -B -X utf8 game/qa/underleaf_tour.py "$proof/story"
python -B -X utf8 game/qa/underleaf_viewer.py "$qa/viewer"
python -B -X utf8 game/qa/underleaf_film.py $oldUrl $url "$qa/film"
python -B -X utf8 game/qa/underleaf_tour.py "$qa/story" --url $url
python -B -X utf8 game/qa/afterrain_tour_check.py $oldUrl $url "$qa/pump"
python -B -X utf8 game/qa/underleaf_cost.py $url "$qa/film/cost.json"
python -B -X utf8 game/qa/refresh_sector_atlas.py $url game/verification/arda-worlds/drawell/atlas.json "$qa/atlas" rain-gardens
```

For a new baseline, capture the [room trials](../game/verification/arda-worlds/underleaf/rooms/README.md) before the [images](../game/verification/arda-worlds/underleaf/sight/README.md). The viewer reads the archived 360 × 204 images. Use its `--refresh` flag only after reviewing the new pairs to rebuild `frames.js`. The [paired regressions and replay](../game/verification/arda-worlds/underleaf/checks/README.md) need separate running builds. Measure optional animation and match replay separately with the GPU free. Use [Underleaf’s atlas](../game/verification/arda-worlds/underleaf/atlas.json) as the next baseline.

### Drawell checks

Use the [two-build setup](#pinwheel-checks) with Frond (`c9e40b1b`) at `$oldUrl` and Drawell at `$url`. Use separate profiles and the [browser setup](#glint-checks) with NumPy and Pillow including animated WebP support. Start in the repository root.

```powershell
$qa = '.local-check/drawell-review'
$proof = 'game/verification/arda-worlds/drawell'
python -B -X utf8 game/qa/drawell_rooms.py verify "$proof/rooms"
python -B -X utf8 game/qa/drawell_sight.py verify
python -B -X utf8 game/qa/drawell_survey.py "$proof/story"
python -B -X utf8 game/qa/drawell_viewer.py "$qa/viewer"
python -B -X utf8 game/qa/drawell_film.py $oldUrl $url "$qa/film"
python -B -X utf8 game/qa/drawell_survey.py "$qa/story" --url $url
python -B -X utf8 game/qa/drawell_cost.py $url "$qa/film/cost.json"
python -B -X utf8 game/qa/refresh_sector_atlas.py $url game/verification/arda-worlds/frond/atlas.json "$qa/atlas" salt-archive
```

The first four commands read archived evidence. The viewer loads from disk and Chrome needs no game server for it. After new [native room recordings](../game/verification/arda-worlds/drawell/rooms/README.md) and [rendered frames](../game/verification/arda-worlds/drawell/sight/README.md) agree, use `--refresh` on the viewer check to regenerate its local mask table. Run the [paired regressions](../game/verification/arda-worlds/drawell/checks/README.md) and [order controls](../game/verification/arda-worlds/drawell/timing/README.md) separately with the GPU free. Use Drawell’s atlas as the next baseline.

### Frond checks

Use the [two-build setup](#pinwheel-checks) with Haulback (`726afc13`) at `$oldUrl` and Frond at `$url`. Use distinct profiles. See [browser dependencies](#glint-checks) and add NumPy and Pillow with WebP support. From the checkout root, check the archived photographs, run the offline viewer and capture the three current Cloudbell plates.

```powershell
$qa = '.local-check/frond-review'
python -B -X utf8 game/qa/frond_views.py --verify
python -B -X utf8 game/qa/frond_gallery.py "$qa/gallery"
python -B -X utf8 game/qa/refresh_sector_atlas.py $url game/verification/arda-worlds/haulback/atlas.json "$qa/atlas" cloudbell-conservatory
```

Use the [capture instructions](../game/verification/arda-worlds/frond/photos/README.md) for a new comparison. The short trial uses the Haulback package and its intercepted script. The [mask replay](../game/verification/arda-worlds/frond/masks/README.md) compares the new surface with Fernspring and Haulback. Run the [regression suite](../game/verification/arda-worlds/frond/checks/README.md) separately for timing. The [release notes](../game/verification/arda-worlds/frond/README.md) explain the six pressure runs and which photos are included. Keep the comparison page beside its `photos` directory.

### Haulback checks

Use the [two-build setup](#pinwheel-checks) and the [browser dependencies](#glint-checks). Serve Wayfern (`e79c0cb2`) at `$oldUrl` and Haulback at `$url`. Use a fresh profile for each. The final package uses the landing at segment 6 of 48. The early segment 4 prototype clips the station roof. From the repository root run

```powershell
$qa = '.local-check/haulback-recheck'
python -B -X utf8 game/qa/haulback_tour_check.py $url "$qa/controls"
python -B -X utf8 game/qa/haulback_film.py $oldUrl $url "$qa/film"
python -B -X utf8 game/qa/haulback_cost.py $url "$qa/cost.json"
python -B -X utf8 game/qa/haulback_gallery.py "$qa/gallery"
python -B game/qa/refresh_sector_atlas.py $url game/verification/arda-worlds/wayfern/atlas.json "$qa/atlas" kestrel-cableway
python -B game/qa/haulback_edge.py --verify game/verification/arda-worlds/haulback/edge
```

Use the [regression commands](../game/verification/arda-worlds/haulback/checks/README.md) for both teams, movement, cover, legacy tours and performance. Run timing captures separately. The [film](../game/verification/arda-worlds/haulback/film/README.md) records the actual renderer. Keep the [comparison page](../game/verification/arda-worlds/haulback/index.html) next to its `film` directory. Opening the winch uses an alternate Explore scene and restores the parked car on exit. The temporary scene has no match colliders. The [Cloudbell test](../game/verification/arda-worlds/haulback/edge/README.md) only changes the test browser.

### Wayfern checks

Use the [two-build setup](#pinwheel-checks) with Fernspring (`eb3f991b`) at `$oldUrl` and Wayfern at `$url`. Follow the [browser setup](#glint-checks). Include Pillow with WebP support and NumPy. Run these commands from the checkout root.

```powershell
$qa = '.local-check/wayfern-recheck'
python -B game/qa/wayfern_views.py $oldUrl "$qa/photos" before
python -B game/qa/wayfern_views.py $url "$qa/photos" after --archive "$qa/gallery/photos"
Copy-Item game/verification/arda-worlds/wayfern/index.html "$qa/gallery/"
python -B game/qa/wayfern_gallery.py "$qa/viewer" --page "$qa/gallery"
python -B -X utf8 game/qa/highbeam_tour_check.py $url "$qa/kestrel"
python -B game/qa/refresh_sector_atlas.py $url game/verification/arda-worlds/bookcloth/atlas.json "$qa/atlas" cloudbell-conservatory saffron-tideworks reedline-conservatory
```

The [offline comparison](../game/verification/arda-worlds/wayfern/index.html) needs its adjacent `photos` tree. The recording script checks camera, zoom, clearance and lossless decoding. Keep the original atlas poses. Reedline needs a new revision entry since Bookcloth even though its three pictures match. Only two current Cloudbell plates change. Check the [Cloudbell replay and route suite](../game/verification/arda-worlds/wayfern/checks/README.md) and [Saffron sightlines](../game/verification/arda-worlds/wayfern/saffron/README.md) on separate runs for timing. Use the [release record](../game/verification/arda-worlds/wayfern/release.json) for runtime hashes.

### Fernspring checks

Follow the [two-build setup](#pinwheel-checks) with Moonwake (`820c5b92`) as the baseline and Fernspring as the candidate. Use the [Glint browser setup](#glint-checks). From the repository root, set `$oldUrl` and `$url` to the respective servers. Keep scratch data and player profiles separate.

```powershell
$qa = '.local-check/fernspring-recheck'
python -B game/qa/fernspring_tour_check.py $oldUrl $url "$qa/story"
python -B game/qa/fernspring_film.py $url "$qa/replay" --part capture
python -B game/qa/fernspring_film.py $url "$qa/replay" --part profile
```

Run the final command with a quiet GPU. The [pressure test](../game/verification/arda-worlds/fernspring/README.md) follows every reachable transition and checks the rendered sequence. With no story active the frame under the same glasshouse window must match Moonwake. [Route and replay commands](../game/verification/arda-worlds/fernspring/checks/README.md) include the old straight approach to the cabinet and the measured turn. The [locker and shelf experiments](../game/verification/arda-worlds/fernspring/edges/README.md) use scratch variants. The player build retains the existing ties.

To regenerate the [steering diagram](../game/verification/arda-worlds/fernspring/route.html), set `$oldGame` and `$game` to the Moonwake and Fernspring publish directories. The optional last argument saves a self-contained HTML file with the recorded paths.

```powershell
node game/qa/fernspring_regression_return.mjs "$oldGame/wwwroot" "$game/wwwroot" "$qa/sweep.json" "$qa/route.html"
```

The [standing target test](../game/verification/arda-worlds/fernspring/cinder/README.md) isolates shelf 19 at Cinder in the browser.

### Moonwake checks

Use the [two-build setup](#pinwheel-checks) and [Glint prerequisites](#glint-checks). Set `$oldUrl` to Bookcloth (`9726e327`), `$url` to Moonwake and `$game` to the Moonwake publish directory. Run these checks from the repository root. Use a separate output directory for each build.

```powershell
$qa = '.local-check/moonwake-recheck'
python -B game/qa/moonwake_tour_check.py $oldUrl $url "$qa/story"
python -B game/qa/moonwake_film.py $url "$qa/replay"
python -B game/qa/moonwake_time.py $url "$qa/work" "$qa/cinder" --game $game
```

[Guide moth](../game/verification/arda-worlds/moonwake/README.md) uses transient faces. The base nursery must match at the same camera with the model disabled. Check both loom positions. The replay compares decoded RGB, the last moving frame and the reduced-motion still. Its alternating desktop timing passes need a quiet GPU. Compare [unchanged routes and combat](../game/verification/arda-worlds/moonwake/checks/README.md) separately. The [Cinder probe](../game/verification/arda-worlds/moonwake/cinder/README.md) validates the local server hash in both generated reports before comparing the rest with the pinned Bookcloth data. Omit `--game $game` to reuse the recorded poses only.

### Bookcloth checks

Use the [two build setup](#pinwheel-checks) with Nightfold (`0f0d55e2`) as the baseline and Bookcloth as the candidate. From the repository root use the [Glint prerequisites](#glint-checks) and the two isolated servers. No production data is needed.

```powershell
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$work = '.local-check/bookcloth-review'
$before = (Resolve-Path .local-check/old).Path
$after = (Resolve-Path .local-check/review).Path
New-Item -ItemType Directory -Force $work | Out-Null
python -B -X utf8 game/qa/bookcloth_views.py $old $new "$work/details"
python -B -X utf8 game/qa/frontline_cover_tour_check.py $new $old "$work/retained" --retained --repainted-worlds cinder-library saffron-tideworks
dotnet build game/qa/bookcloth_sweep.csproj -c Release --artifacts-path "$work/grid-obj" -o "$work/grid" "-p:GameDir=$before"
foreach ($map in 'cinder','saffron') {
    $dst = "$work/$map"
    $fixture = if ($map -eq 'cinder') { 'lantern' } else { 'skiff' }
    $capture = if ($map -eq 'cinder') { 'vellum' } else { 'tideprint' }
    foreach ($phase in 'before','after') {
        $pub = if ($phase -eq 'before') { $before } else { $after }
        $label = if ($phase -eq 'before') { 'Nightfold' } else { 'Bookcloth' }
        python -B -X utf8 game/qa/ParallaxArrivals/run.py $phase $pub $dst $label --world $map
        dotnet build "game/qa/${fixture}_arrivals.csproj" -c Release --artifacts-path "$dst/obj-$phase" -o "$dst/bin-$phase" "-p:GameDir=$pub"
        $extra = @()
        if ($map -eq 'cinder') { $extra = @("$dst/sealed/$phase-cinder-static.json") }
        dotnet "$dst/bin-$phase/BotNavigationChecks.dll" $pub "$dst/$phase-native.json" @extra
        $opts = @()
        if ($phase -eq 'after') { $opts = @('--bookcloth') }
        node "game/qa/${fixture}_arrivals.mjs" $pub $dst $phase @opts
        if ($phase -eq 'before') {
            python -B -X utf8 "game/qa/${capture}_visibility.py" $old $new $before $after "$dst/sealed" "$dst/motion" --stage before
        }
    }
    node game/qa/bookcloth_edges.mjs $after $work $before $map
    dotnet "$work/grid/BotNavigationChecks.dll" $before "$dst/sealed/before-$map-readability.json" "$work/$map-input.json"
    python -B -X utf8 game/qa/bookcloth_visibility.py $map $new $after $work
}
node game/qa/bookcloth_sweep.mjs $before $after $work "$work/intervals.json"
python -B -X utf8 game/qa/bookcloth_readability.py $old $work before "$work/colour/before"
python -B -X utf8 game/qa/bookcloth_readability.py $new $work after "$work/colour/after" --compare "$work/colour/before"
```

The original exact comparison raises a mask mismatch on this pair of releases. Preserve that result. For each map where the capture produced the complete paired report and the failure concerns edge pixels, inspect the changed poses using the following commands. Other failures require investigation before packaging.

```powershell
foreach ($map in 'cinder','saffron') {
    python -B -X utf8 game/qa/bookcloth_pixels.py $map $new $work
    if ($LASTEXITCODE) { throw "Target visibility changed on $map" }
    python -B -X utf8 game/qa/bookcloth_visibility.py $map $new $after $work --edge-review
}
```

Run the camera timings and isolated 16-seat replays from [Nightfold](#nightfold-checks) and [Skiff](#skiff-checks) using separate output folders. Use the Errata tape for Cinder and the Skiff tape with the Brinefall receipt for Saffron. [Full findings](../game/verification/arda-worlds/bookcloth/README.md) · [Next baseline](../game/verification/arda-worlds/bookcloth/atlas.json)

### Nightfold checks

For normal play see the [player handoff](START-HERE.md). For comparison use [two builds](#pinwheel-checks), Skiff (`f248fe10`) at `.local-check/old` and Nightfold at `.local-check/review`, with separate test databases. Use the [Glint prerequisites](#glint-checks), .NET 10 SDK, Node, Chrome, Python, Playwright, Pillow and NumPy. Run these PowerShell commands from the repository root.

```powershell
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$out = '.local-check/nightfold-review'
$proof = 'game/verification/arda-worlds/nightfold'
New-Item -ItemType Directory -Force $out | Out-Null
python -B -X utf8 game/qa/nightfold_tour_check.py $old $new "$out/story"
python -B -X utf8 game/qa/nightfold_film.py $new "$out/replay"
python -B -X utf8 game/qa/vellum_tour_check.py $new "$out/original"
python -B -X utf8 game/qa/station_walk_check.py $new --world cinder-library --channel chrome --evidence "$out/walk"
python -B -X utf8 game/qa/nightfold_panels.py $old $new "$out/panels"
python -B -X utf8 game/qa/frontline_cover_tour_check.py $new $old "$out/retained" --retained --renderer-only cinder-library
python -B -X utf8 game/qa/glint_atlas_check.py $new "$proof/atlas.json" "$out/atlas"
foreach ($phase in 'before','after') {
    $pub = if ($phase -eq 'before') { (Resolve-Path .local-check/old).Path } else { (Resolve-Path .local-check/review).Path }
    $label = if ($phase -eq 'before') { 'Skiff' } else { 'Nightfold' }
    $url = if ($phase -eq 'before') { $old } else { $new }
    python -B -X utf8 game/qa/ParallaxArrivals/run.py $phase $pub $out $label --world cinder
    dotnet build game/qa/lantern_arrivals.csproj -c Release --artifacts-path "$out/shot-obj-$phase" -o "$out/shot-bin-$phase" "-p:GameDir=$pub"
    dotnet "$out/shot-bin-$phase/BotNavigationChecks.dll" $pub "$out/$phase-native.json" "$out/sealed/$phase-cinder-static.json"
    node game/qa/lantern_arrivals.mjs $pub $out $phase
    python -B -X utf8 game/qa/vellum_visibility.py $old $new .local-check/old .local-check/review "$out/sealed" "$out/motion" --stage $phase
    $base = @()
    if ($phase -eq 'after') { $base = @('--compare',"$out/colour/before") }
    foreach ($test in 'static','readability') {
        python -B -X utf8 game/qa/lantern_readability.py $url "$out/sealed/$phase-cinder-$test.json" "$out/colour/$phase" @base
    }
    python -B -X utf8 game/qa/lantern_profile.py $url "$out/sealed/$phase-cinder-readability.json" "$out/colour/$phase"
}
python -B -X utf8 game/qa/lantern_arrivals.py $out
python -B -X utf8 game/qa/nightfold_cost.py $new "$out/flight.json"
python -B -X utf8 game/qa/sidelight_timings.py $old $new "$out/inspection.json" --vellum
python -B -X utf8 game/qa/frontline_replay_check.py .local-check/old --candidate .local-check/review --compare-artwork --tier high --scratch "$out/match" --world cinder-library --output "$out/art-replay.json" --rounds 3 --block-frames 12 --check-load --tape game/verification/arda-worlds/errata/cinder-library.json.gz --capture-proof game/verification/arda-worlds/errata/performance.json --focus-frame 62 --focus-frame 64 --focus-frame 66 --focus-frame 76 --focus-frame 77 --focus-frame 78
```

Run the profile, flight, camera and replay measurements separately from captures. Compare [the two positions of C5](../game/verification/arda-worlds/nightfold/README.md#visibility) at aim 14. Hold the server and current settings constant when trying a change to shelf 19. Use [Nightfold](../game/verification/arda-worlds/nightfold/atlas.json) for subsequent comparisons.

### Skiff checks

For normal play see the [player handoff](START-HERE.md). For comparison use [two builds](#pinwheel-checks), Wellmark (`341ebe0c`) at `.local-check/old` and Skiff at `.local-check/review`, with separate test databases. Use the [Glint prerequisites](#glint-checks), .NET 10 SDK, Node, Chrome, Python, Playwright, Pillow and NumPy. Run these PowerShell commands from the repository root.

```powershell
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$out = '.local-check/skiff-review'
$proof = 'game/verification/arda-worlds/skiff'
New-Item -ItemType Directory -Force $out | Out-Null
python -B -X utf8 game/qa/skiff_tour_check.py $old $new "$out/story"
python -B -X utf8 game/qa/skiff_film.py $new "$out/replay"
python -B -X utf8 game/qa/tideprint_tour_check.py $new "$out/original"
python -B -X utf8 game/qa/station_walk_check.py $new --world saffron-tideworks --channel chrome --evidence "$out/walk"
python -B -X utf8 game/qa/saffron_vane_check.py $old $new "$out/fixtures" --retained
python -B -X utf8 game/qa/frontline_cover_tour_check.py $new $old "$out/retained" --retained --renderer-only saffron-tideworks
python -B -X utf8 game/qa/glint_atlas_check.py $new "$proof/atlas.json" "$out/atlas"
foreach ($phase in 'before','after') {
    $pub = if ($phase -eq 'before') { (Resolve-Path .local-check/old).Path } else { (Resolve-Path .local-check/review).Path }
    $label = if ($phase -eq 'before') { 'Wellmark' } else { 'Skiff' }
    $url = if ($phase -eq 'before') { $old } else { $new }
    python -B -X utf8 game/qa/ParallaxArrivals/run.py $phase $pub $out $label --world saffron
    dotnet build game/qa/skiff_arrivals.csproj -c Release --artifacts-path "$out/obj-$phase" -o "$out/bin-$phase" "-p:GameDir=$pub"
    dotnet "$out/bin-$phase/BotNavigationChecks.dll" $pub "$out/$phase-native.json"
    node game/qa/skiff_arrivals.mjs $pub $out $phase
    python -B -X utf8 game/qa/tideprint_visibility.py $old $new .local-check/old .local-check/review "$out/sealed" "$out/motion" --stage $phase
    $base = @()
    if ($phase -eq 'after') { $base = @('--compare',"$out/colour/before") }
    python -B -X utf8 game/qa/skiff_readability.py $url "$out/sealed/$phase-saffron-readability.json" "$out/colour/$phase" @base
    python -B -X utf8 game/qa/skiff_readability.py $url "$out/sealed/$phase-saffron-readability.json" "$out/colour/$phase" @base --occlusion
}
python -B -X utf8 game/qa/skiff_arrivals.py $out
python -B -X utf8 game/qa/skiff_profile.py $new "$out/sealed/after-saffron-readability.json" "$out/small.json"
python -B -X utf8 game/qa/sidelight_timings.py $old $new "$out/inspection.json" --tideprint
python -B -X utf8 game/qa/frontline_replay_check.py .local-check/old --candidate .local-check/review --compare-artwork --tier high --scratch "$out/match" --world saffron-tideworks --output "$out/art-replay.json" --rounds 3 --block-frames 12 --check-load --tape "$proof/saffron-tideworks.json.gz" --capture-proof game/verification/arda-worlds/brinefall/performance.json --focus-frame 62 --focus-frame 64 --focus-frame 66 --focus-frame 76 --focus-frame 77 --focus-frame 78
```

Run the last three commands after other captures finish. In the cover check, `--renderer-only` requires a new map revision and the exact prior image. The locker and kiln checks now also compare panel alignment in this mode. Keep [the small-screen measurements](../game/verification/arda-worlds/skiff/README.md#visibility) distinct from physical device tests. Use [Skiff](../game/verification/arda-worlds/skiff/atlas.json) as the next atlas baseline.

### Wellmark checks

See the [player handoff](START-HERE.md) for play on a new computer. To repeat the comparison from the repo root follow [the two-build setup](#pinwheel-checks) with Sunshower (`173b4335`) in `.local-check/old` and Wellmark in `.local-check/review`. Use .NET 10 SDK, Node, Chrome and [the Glint prerequisites](#glint-checks) including Python, Playwright and Pillow. Give each loopback server its own test databases. Start them from the corresponding published folders. PowerShell commands follow.

```powershell
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$out = '.local-check/wellmark-review'
$proof = 'game/verification/arda-worlds/wellmark'
New-Item -ItemType Directory -Force $out | Out-Null
python -B -X utf8 game/qa/wellmark_tour_check.py $old $new "$out/story"
python -B -X utf8 game/qa/wellmark_film.py $new "$out/replay"
python -B -X utf8 game/qa/brinefold_tour_check.py $new "$out/original"
python -B -X utf8 game/qa/station_walk_check.py $new --world salt-archive --channel chrome --evidence "$out/walk"
python -B -X utf8 game/qa/salt_register_check.py $old $new "$out/fixtures" --retained
python -B -X utf8 game/qa/glint_atlas_check.py $new "$proof/atlas.json" "$out/atlas"
foreach ($phase in 'before','after') {
    $pub = if ($phase -eq 'before') { (Resolve-Path .local-check/old).Path } else { (Resolve-Path .local-check/review).Path }
    $label = if ($phase -eq 'before') { 'Sunshower' } else { 'Wellmark' }
    python -B -X utf8 game/qa/ParallaxArrivals/run.py $phase $pub $out $label --world salt
    dotnet build game/qa/wellmark_arrivals.csproj -c Release --artifacts-path "$out/obj-$phase" -o "$out/bin-$phase" "-p:GameDir=$pub"
    dotnet "$out/bin-$phase/BotNavigationChecks.dll" $pub "$out/sealed" $phase
}
python -B -X utf8 game/qa/wellmark_arrivals.py $old $new .local-check/old .local-check/review "$out/sealed" "$out/motion"
python -B -X utf8 game/qa/wellmark_timings.py $old $new "$out/timings.json" --rounds 2 --exact
python -B -X utf8 game/qa/frontline_replay_check.py .local-check/old --candidate .local-check/review --compare-artwork --tier high --scratch "$out/match" --world salt-archive --output "$out/art-replay.json" --rounds 3 --block-frames 12 --check-load --tape "$proof/salt-archive.json.gz" --capture-proof game/verification/arda-worlds/counterfoil/performance.json --focus-frame 62 --focus-frame 64 --focus-frame 66 --focus-frame 76 --focus-frame 77 --focus-frame 78
```

Run timings after other renders finish. The [archived comparison](../game/verification/arda-worlds/wellmark/README.md#performance) uses Vellum (`25181197`) and Brinefold (`c58a2640`) with the current runner. Use the same timing command with those two URLs and omit `--rounds 2 --exact` because the older artwork differs. Repeat with Brinefold at both URLs and `--exact` for a control. Use `game/qa/sidelight_timings.py $old $new "$out/legacy.json" --brinefold` via Python for the original six stops. The [Wellmark ledger](../game/verification/arda-worlds/wellmark/atlas.json) is the next atlas baseline.

### Sunshower checks

Follow the [two-build setup](#pinwheel-checks) with Scallop (`4ee6c2dd`) at `.local-check/old` and Sunshower at `.local-check/review`. Use isolated test databases and start each release from its own published folder. The [player guide](START-HERE.md) only needs the game. For the tests use the [Glint prerequisites](#glint-checks), .NET 10 SDK, Node, Chrome, Python, Playwright and Pillow. Run from the repository root. The first two commands below need the servers at ports 6101 and 6103.

```powershell
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$root = '.local-check/sunshower-review'
$proof = 'game/verification/arda-worlds/sunshower'
python -B -X utf8 game/qa/sunshower_tour_check.py $old $new "$root/story"
python -B -X utf8 game/qa/glint_atlas_check.py $new "$proof/atlas.json" "$root/atlas"
foreach ($phase in 'before','after') {
    $pub = if ($phase -eq 'before') { (Resolve-Path .local-check/old).Path } else { (Resolve-Path .local-check/review).Path }
    $dir = "$root/$phase"
    New-Item -ItemType Directory -Force $dir | Out-Null
    dotnet build game/qa/sunshower_route -c Release --artifacts-path "$dir/build" -p:GameDir="$pub" -o "$dir/bin"
    dotnet "$dir/bin/BotNavigationChecks.dll" $pub $dir
    node game/qa/sunshower_route/poses.mjs $pub $dir
}
python -B -X utf8 game/qa/sunshower_visibility.py $old "$root/before/poses.json" "$root/base"
python -B -X utf8 game/qa/sunshower_visibility.py $new "$root/after/poses.json" "$root/current" --compare "$root/base/sealed"
python -B -X utf8 game/qa/sunshower_art.py $old "$root/before/poses.json" "$root/base" "$root/gallery"
```

Check both comparison flags in `current/sealed/sunshower-sight.json`. The album uses the original poses. Exact screen coverage can depend on the GPU. Keep the same browser, resolution and machine for comparisons. The [album](../game/verification/arda-worlds/sunshower/art/index.html) opens locally without running a server. To repeat the paired timings, make a disposable copy of the old package. The destination must be new. Only that copy omits the two copper risers.

```powershell
$control = "$root/no-risers"
if (Test-Path $control) { throw 'Choose a fresh scratch folder' }
Copy-Item -Recurse .local-check/old $control
@'
const fs = require('node:fs'), z = require('node:zlib')
const file = process.argv[2] + '/wwwroot/assets/worlds/rain-gardens/dripline.js'
const source = fs.readFileSync(file,'utf8')
if (source.split('risers(front);').length !== 2) throw Error('Unexpected rain scene')
const copy = Buffer.from(source.replace('risers(front);','// Test scene without the copper connections.'))
fs.writeFileSync(file, copy)
fs.writeFileSync(file+'.gz', z.gzipSync(copy))
fs.writeFileSync(file+'.br', z.brotliCompressSync(copy))
'@ | node - $control
if ($LASTEXITCODE) { throw 'Failed to prepare control' }
$replay = @('--compare-artwork','--tier','high','--world','rain-gardens','--block-frames','12','--check-load',
    '--tape',"$proof/rain-gardens.json.gz",'--capture-proof','game/verification/arda-worlds/dripline/performance.json')
python -B game/qa/frontline_replay_check.py $control --candidate .local-check/old --scratch "$root/paired" --output "$root/isolated.json" --rounds 4 @replay
python -B game/qa/frontline_replay_check.py .local-check/old --candidate .local-check/review --scratch "$root/release" --output "$root/release.json" --rounds 3 @replay
```

See the [results](../game/verification/arda-worlds/sunshower/README.md#performance) for the paired controls. Use [Sunshower](../game/verification/arda-worlds/sunshower/atlas.json) as the new atlas baseline. The three Rain Gardens atlas pictures did not change.

### Scallop checks

Use the [two-build setup](#pinwheel-checks) and [Glint prerequisites](#glint-checks). Publish Afterrain (`9b5ec2be`) at `.local-check/old` and Scallop at `.local-check/review`. Start them with separate scratch databases. Use .NET 10 SDK, Node with JSON imports, Chrome, Python and Playwright. The [latest ledger](../game/verification/arda-worlds/scallop/atlas.json) tracks Opal Viaduct revision `668a7022`. Its three current atlas photos match Afterrain byte for byte. See [the player handoff](START-HERE.md) for ordinary play.

```powershell
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$root = '.local-check/scallop-review'
$edges = "$root/edges"
New-Item -ItemType Directory -Force $edges | Out-Null
python -B -X utf8 game/qa/scallop_tour_check.py $old $new "$root/story"
python -B -X utf8 game/qa/kitewire_tour_check.py $new "$root/kite"
python -B -X utf8 game/qa/waypost_tour_check.py $new "$root/post"
python -B -X utf8 game/qa/glint_atlas_check.py $new game/verification/arda-worlds/scallop/atlas.json "$root/atlas"
node game/qa/ParallaxArrivals/KitewireGuide.mjs .local-check/review/wwwroot "$root/guide.json"
foreach ($phase in 'before','after') {
    $pub = if ($phase -eq 'before') { (Resolve-Path .local-check/old).Path } else { (Resolve-Path .local-check/review).Path }
    $url = if ($phase -eq 'before') { $old } else { $new }
    $label = if ($phase -eq 'before') { 'Afterrain' } else { 'Scallop' }
    $dir = "$root/$phase"
    node game/qa/scallop_route/scallop.mjs $pub $dir
    dotnet build game/qa/scallop_route -c Release --artifacts-path "$dir/build" -p:GameDir="$pub" -o "$dir/bin"
    dotnet "$dir/bin/BotNavigationChecks.dll" $pub $dir
    python -B -X utf8 game/qa/scallop_visibility.py $phase $url $dir "$root/motion"
    dotnet build game/qa/ParallaxArrivals -c Release --artifacts-path "$dir/replay" -p:GameDir="$pub" -o "$dir/runner"
    $exe = "$dir/runner/BotNavigationChecks.dll"
    dotnet $exe $pub "$edges/$phase" $label opal
    dotnet $exe --opal-guide $pub "$root/guide.json" "$edges/$phase-opal-story.json"
    dotnet $exe --opal-edges $pub game/verification/arda-worlds/kitewire/native/opal-edges.json "$edges/$phase-opal-edges.json"
}
python -B -X utf8 -c "import sys;sys.path.insert(0,'game/qa/ParallaxArrivals');from kitewire import distribute,Path;[distribute(Path('$edges'),i) for i in ('before','after')]"
python -B -X utf8 game/qa/rivetline_edges.py $old $new $edges "$root/wide"
python -B -X utf8 game/qa/scallop_art.py $old "$root/before" "$root/motion/before" "$root/art"
```

The shared pose file identifies the original Glint heading source. Each room receipt identifies the tested map and server. Compare the 91 marks and the [2,436 moving views](../game/verification/arda-worlds/scallop/corners/rivetline-edges.json). The rejected trial is preserved separately in [trial.json](../game/verification/arda-worlds/scallop/trial.json). The mobile checks use Chrome touch emulation.

### Afterrain checks

Use [the two test servers](#pinwheel-checks) and [Glint prerequisites](#glint-checks). Publish Rainfold (`f62d50b7`) to `.local-check/old` and Afterrain to `.local-check/review`. Keep the two scratch databases separate. Start these commands at the repository root. For an ordinary visit use [the player setup](START-HERE.md). The commands here are for reproducing the [comparison](../game/verification/arda-worlds/afterrain/README.md).

```powershell
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$report = '.local-check/afterrain-review'
$evidence = 'game/verification/arda-worlds/afterrain'
New-Item -ItemType Directory -Force $report | Out-Null
python -B -X utf8 game/qa/afterrain_tour_check.py $old $new "$report/story"
python -B -X utf8 game/qa/rainfold_tray_check.py $new "$report/switch"
python -B -X utf8 game/qa/dewmark_tour_check.py $new "$report/tour"
python -B -X utf8 game/qa/rain_tray_check.py $old $new "$report/rack"
python -B -X utf8 game/qa/glint_atlas_check.py $new "$evidence/atlas.json" "$report/atlas"
python -B -X utf8 game/qa/frontline_cover_tour_check.py $new $old "$report/retained" --retained --renderer-only rain-gardens
```

The [Afterrain atlas](../game/verification/arda-worlds/afterrain/atlas.json) records Rain Gardens revision `5427eea8`. Its three photographs remain byte-identical to Rainfold. Use the newest ledger from the current handoff for any subsequent refresh. For geometry, use .NET 10 SDK and Node.js. The reference damage files below contain the original headings. For a changed map, first regenerate its damage file with the [room harness](#dripline-checks).

```powershell
foreach ($phase in 'old','review') {
    $pub = (Resolve-Path ".local-check/$phase").Path
    $ledger = if ($phase -eq 'old') { 'game/verification/arda-worlds/rainfold/native/damage.json' } else { "$evidence/native/damage.json" }
    dotnet build game/qa/afterrain_route -c Release --artifacts-path "$report/$phase-build" -p:GameDir="$pub" -o "$report/$phase-route"
    dotnet "$report/$phase-route/BotNavigationChecks.dll" $pub "$report/$phase-pulses.json" $ledger
    node game/qa/afterrain_route/geometry.mjs $pub "$report/$phase-pulses.json" "$report/$phase-rays.json"
}
python -B -X utf8 game/qa/afterrain_art.py $old "$report/old-pulses.json" "$report/art"
python -B -X utf8 game/qa/afterrain_visibility.py $old "$report/old-pulses.json" "$report/before"
python -B -X utf8 game/qa/afterrain_visibility.py $new "$report/review-pulses.json" "$report/after"
```

Use a fresh output directory when changing builds. The sight checks keep the native headings, the viewer eye, the mesh intersection and the final pixel count separate. Canvas caps an 800 × 450 view at 640 × 360. The 320 px story test uses touch emulation. No physical phone was profiled. See [Rainfold checks](#rainfold-checks) for the tray circuits and replay commands.

### Rainfold checks

Use the [two-build setup](#pinwheel-checks) with Glint (`fd2ec568`) and Rainfold. Publish to `.local-check/old` and `.local-check/review`. Use a separate scratch database for each server. Follow the [Glint prerequisites](#glint-checks). The Rainfold [atlas ledger](../game/verification/arda-worlds/rainfold/atlas.json) includes the three refreshed plates for Rain Gardens. The historical plates still use the 18 December build.

```powershell
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$report = '.local-check/rainfold-review'
$glint = 'game/verification/arda-worlds/glint/atlas.json'
$latest = 'game/verification/arda-worlds/rainfold/atlas.json'
New-Item -ItemType Directory $report | Out-Null
python -B -X utf8 game/qa/rainfold_art.py $old $new "$report/art"
python -B -X utf8 game/qa/rainfold_tray_check.py $new "$report/switch"
python -B -X utf8 game/qa/dewmark_tour_check.py $new "$report/story"
python -B -X utf8 game/qa/rain_tray_check.py $old $new "$report/rack"
python -B -X utf8 game/qa/rainfold_visibility.py before $old "$report/motion"
python -B -X utf8 game/qa/rainfold_visibility.py after $new "$report/motion"
python -B -X utf8 game/qa/refresh_sector_atlas.py $new $glint "$report/update" rain-gardens
python -B -X utf8 game/qa/glint_atlas_check.py $new $latest "$report/atlas"
```

The refresh command outputs the requested current plates and catalogue in `update/sectors` alongside `update/atlas.json`. It checks the saved camera first. Review the images and hashes against the [gallery](../game/verification/arda-worlds/rainfold/art/index.html). For subsequent changes use the latest ledger as input and list the changed sector keys after the output folder.

Build the route runner once per publication. Use the [Dripline checks](#dripline-checks) for the room, damage and door commands with the matching server assembly. The extension to the fifth planter is already present in both builds.

```powershell
foreach ($phase in 'old','review') {
    $pub = (Resolve-Path ".local-check/$phase").Path
    dotnet build game/qa/rainfold_route -c Release --artifacts-path "$report/$phase-build" -p:GameDir="$pub" -o "$report/$phase-route"
    dotnet "$report/$phase-route/BotNavigationChecks.dll" $pub "$report/$phase-tray.json"
}
$source = 'game/verification/arda-worlds/dripline'
python -B -X utf8 game/qa/frontline_replay_check.py .local-check/old --candidate .local-check/review --compare-artwork --tier high --scratch "$report/replay" --world rain-gardens --output "$report/replay.json" --rounds 3 --block-frames 12 --check-load --tape "$source/rain-gardens.json.gz" --capture-proof "$source/performance.json"
```

### Glint checks

Use the [two-build setup](#pinwheel-checks) and [Prismline prerequisites](#prismline-checks). Publish Crossgrain (`a9dccaaf`) in `.local-check/old` and Glint in `.local-check/review` on independent scratch databases. The atlas uses a third build of the game from 18 December (`568ef297824f85b71237c122e7ae01049af31a8b`) for its historical plates. Only start that build to recapture the photographs. Keep the checkout, browser and image encoding stable when comparing hashes.

```powershell
$new = 'http://127.0.0.1:6103'
$report = '.local-check/glint-review'
$ledger = 'game/verification/arda-worlds/glint/atlas.json'
New-Item -ItemType Directory $report | Out-Null
python -B -X utf8 game/qa/glint_atlas_check.py $new $ledger "$report/atlas"
python -B -X utf8 game/qa/glint_landings.py $new $ledger "$report/landings.json"
python -B -X utf8 game/qa/glint_poses.py $new "$report/poses.json"
python -B -X utf8 game/qa/glint_visibility.py $new "$report/poses.json" "$report/motion"
node game/qa/ParallaxArrivals/glint.mjs .local-check/review "$report/poses.json" "$report/motion/sealed/glint-sight.json" "$report/glint-rays.json"
python -B -X utf8 game/qa/glint_art.py $new "$report/poses.json" "$report/art"
Copy-Item game/verification/arda-worlds/glint/art/index.html "$report/art/index.html"
python -B -X utf8 game/qa/glint_gallery_check.py "$report/art"
```

To reproduce the plates with the historical server on 6105, run `python -B -X utf8 game/qa/glint_capture.py http://127.0.0.1:6105 $new "$report/photos"`. The command writes `atlas.json` and a `sectors` folder with 144 WebPs and `views.js`. For a new release, keep matching historical plates when updating a scene. Review both sides at the same coordinates. Copy approved assets to `game/work/full-game/PrismYard.Server/wwwroot/assets/sector-atlas`, preserve the old report, and record a new ledger. Republish before checking the served bytes. The [Glint report](../game/verification/arda-worlds/glint/README.md) includes the controls and measurement limits.

### Crossgrain checks

Use the [two-build setup](#pinwheel-checks) with Prismline (`7baf421d`) in `.local-check/old` and Crossgrain in `.local-check/review`, with separate scratch databases. Follow the [Prismline prerequisites](#prismline-checks). Start each publication on the appropriate local port. Use a fresh output folder.

```powershell
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$report = '.local-check/crossgrain-review'
New-Item -ItemType Directory $report | Out-Null
node game/qa/prismline_coverage.mjs
python -B -X utf8 game/qa/crossgrain_art.py $old $new "$report/art"
python -B -X utf8 game/qa/crossgrain_visibility.py $old $new "$report/visibility"
python -B -X utf8 game/qa/crossgrain_profile.py $old $new "$report/crossgrain-profile.json" --rounds 4
python -B -X utf8 game/qa/crossgrain_gallery_check.py game/verification/arda-worlds/crossgrain
```

For the independent ray check, run the following command for each publication with `3` samples. The older Prismline comparison expected one ray on its earlier baseline. Both of these builds use three.

```powershell
node game/qa/ParallaxArrivals/prismline.mjs .local-check/review game/verification/arda-worlds/rivetline/motion/edge-poses.json.gz 3
```

Once other game checks finish, run both comparisons sequentially. The order alternates in each run. The second starts with Crossgrain. The same-focus option requires all software colours and depths, including both side samples and the cached static scene, to match. Benchmark a fresh publication for each build. Check the [recorded renderer digests](../game/verification/arda-worlds/crossgrain/canvas.json) because Opal retains its archived map identity.

```powershell
python -B -X utf8 game/qa/prismline_timings.py $old $new "$report/canvas.json" --rounds 8 --same-focus
python -B -X utf8 game/qa/prismline_timings.py $old $new "$report/reverse.json" --rounds 8 --same-focus --reverse
```

The [gallery](../game/verification/arda-worlds/crossgrain/index.html) switches between the two timings, both resolutions, moving and parked cameras, and the median and 95th percentile. The [report](../game/verification/arda-worlds/crossgrain/README.md) distinguishes screen comparisons, software depth and the separate single-sample WebGL depth replay.

### Prismline checks

For a quick check with Node alone, run `node game/qa/prismline_coverage.mjs` from the repository root. It exercises a synthetic opening across landscape and portrait sizes, opaque and translucent surfaces, sky alpha, resize and cache reuse.

Use the [two-build setup](#pinwheel-checks) with Rivetline (`5b0a55d5`) in `.local-check/old` and Prismline in `.local-check/review`. Run each with its own scratch databases. Use .NET 10 SDK, a Node runtime supporting JSON imports, Python 3.10+, Playwright, Chrome, Pillow and NumPy. The [navigation comparison](../game/qa/ParallaxArrivals/README.md) and browser tests use Rivetline’s archived camera poses. Run from the repository root with a fresh output folder.

```powershell
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$report = '.local-check/prismline-review'
New-Item -ItemType Directory $report | Out-Null
python -B -X utf8 game/qa/ParallaxArrivals/kitewire.py .local-check/old .local-check/review "$report/native" --prismline
python -B -X utf8 game/qa/prismline_art.py $old $new "$report/art"
python -B -X utf8 game/qa/prismline_visibility.py $old $new "$report/visibility" --workers 3
python -B -X utf8 game/qa/prismline_gallery_check.py game/verification/arda-worlds/prismline
$shared = 'yerevan','gyumri','tokyo','rio-de-janeiro','lisbon','cape-town','stockholm','montreal','seoul','melbourne','marrakesh'
python -B game/qa/frontline_cover_tour_check.py $new $old "$report/retained" --retained --renderer-only $shared
python -B game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --renderer-only $shared --include-unchanged
python -B -X utf8 game/qa/prismline_timings.py $old $new "$report/canvas.json" --rounds 8
```

The [renderer](../game/work/full-game/PrismYard.Server/wwwroot/world-renderer.js) stores the centre plane at the beginning of each colour and depth array. Extra rays follow it in pairs of rows within the focus square. Its side is a quarter of the shorter software axis, rounded to a whole pixel. At 640 × 360 the extra planes cost 16,200 samples and 259,200 bytes for working and cached colour and depth. The cached static colours are copied before the final blend. The timing check hashes the original depth plane, all pixels outside the square, and warm versus cold renders. Keep comparisons on unchanged poses and identical audio settings.

Use the [release report](../game/verification/arda-worlds/prismline/README.md) for the measurements. Only eleven map hashes change. In particular, the Opal hash alone cannot identify this release. Check the SHA-256 of the served `world-renderer.js` against the candidate in [the paired capture](../game/verification/arda-worlds/prismline/motion/prismline-sight.json).

### Rivetline checks

Follow the [two-build setup](#pinwheel-checks) with Kitewire (`97732891`) in `.local-check/old` and Rivetline in `.local-check/review`. Give each server separate scratch databases. Use .NET 10 SDK, Node with JSON imports, Python 3.10+, Playwright, Chrome, Pillow and NumPy. From the repository root, choose a fresh directory. The native step writes the camera feeds. Run the visibility and edge steps before the active lighting check.

```powershell
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$report = '.local-check/rivetline-review'
$archive = 'game/verification/arda-worlds/rivetline'
New-Item -ItemType Directory $report | Out-Null
python -B -X utf8 game/qa/ParallaxArrivals/kitewire.py .local-check/old .local-check/review "$report/native" --rivetline
python -B -X utf8 game/qa/rivetline_art.py $old $new "$report/art" --nav "$report/native/sealed"
python -B -X utf8 game/qa/rivetline_views.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python -B -X utf8 game/qa/rivetline_edges.py $old $new "$report/native/sealed" "$report/motion"
python -B -X utf8 game/qa/rivetline_lights.py $old $new "$report/motion"
python -B -X utf8 game/qa/rivetline_gallery_check.py $archive --output "$report/gallery.json"
python -B -X utf8 game/qa/kitewire_tour_check.py $new "$report/sky"
python -B -X utf8 game/qa/waypost_tour_check.py $new "$report/story"
python -B -X utf8 game/qa/sidelight_timings.py $old $new "$report/inspection.json" --rivetline
python -B -X utf8 game/qa/sidelight_timings.py $new $old "$report/reverse.json" --rivetline
```

See the [results and limitations](../game/verification/arda-worlds/rivetline/README.md). Compare `priorCanvas.contribution` with `modes.canvas.results` in the [live lighting checks](../game/verification/arda-worlds/rivetline/motion/rivetline-lights.json). The paired camera inputs are in [edge-poses.json.gz](../game/verification/arda-worlds/rivetline/motion/edge-poses.json.gz). Check both C6/A7 assignments. Use ticks 388 and 390 as blocked controls and the 640-wide WebGL sample as a visual reference.

### Kitewire checks

Follow the [two-build setup](#pinwheel-checks) with Wickglass (`bbe806ff`) in `.local-check/old` and Kitewire in `.local-check/review`. Use separate scratch profiles. Run the commands from the repository root with the .NET 10 SDK, Node with JSON imports, Python 3.10+, Playwright, Chrome, Pillow and NumPy. Use a fresh report directory. The movement run creates the input files for the three camera checks.

```powershell
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$report = '.local-check/kitewire-review'
$archive = 'game/verification/arda-worlds/kitewire'
New-Item -ItemType Directory $report | Out-Null
node game/qa/kitewire_story.mjs .local-check/old .local-check/review "$report/geometry.json"
python -B -X utf8 game/qa/ParallaxArrivals/kitewire.py .local-check/old .local-check/review "$report/native"
python -B -X utf8 game/qa/kitewire_marks.py $old $new "$report/marks" --nav "$report/native/sealed"
python -B -X utf8 game/qa/kitewire_gallery.py $old $new "$report/art" --nav "$report/native/sealed"
python -B -X utf8 game/qa/kitewire_views.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python -B -X utf8 game/qa/kitewire_tour_check.py $new "$report/sky"
python -B -X utf8 game/qa/waypost_tour_check.py $new "$report/story"
python -B -X utf8 game/qa/kitewire_flight.py $new "$report/film"
python -B -X utf8 game/qa/kitewire_gallery_check.py $archive --output "$report/gallery.json"
python -B -X utf8 game/qa/sidelight_timings.py $old $new "$report/inspection.json" --waypost
python -B -X utf8 game/qa/sidelight_timings.py $new $old "$report/reverse.json" --waypost
```

Read [Kitewire results and limits](../game/verification/arda-worlds/kitewire/README.md). Retain the [entry and exit coordinates](../game/verification/arda-worlds/kitewire/native/opal-edges.json) alongside the native report. Compare static stops independently of whether a character is visible. At tick 44 part of a character is visible while the shot is blocked. Test the original ending on a 320 × 568 viewport with both landmarks, both choices and **Fly signal** visible.

### Wickglass checks

Follow the [two-build setup](#pinwheel-checks) with Gullwing (`e226c905`) in `.local-check/old` and Wickglass in `.local-check/review`. Run each server with a separate scratch profile. Use the repository root, .NET 10 SDK, Chrome, Playwright, Pillow, NumPy, Python 3.10+ and Node. Create a fresh report directory each time. New route feeds depend on both publications.

```powershell
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$report = '.local-check/wickglass-review'
$archive = 'game/verification/arda-worlds/wickglass'
New-Item -ItemType Directory $report | Out-Null
python tools/run_local.py --check-drafts
node game/qa/wickglass_geometry.mjs .local-check/old .local-check/review "$report/geometry.json"
node game/qa/bellflower_story.mjs .local-check/old .local-check/review "$report/tours.json" --retained
node game/qa/waymark_story.mjs .local-check/old .local-check/review "$report/gestures.json"
python -B -X utf8 game/qa/CeruleanArrivals/wickglass.py .local-check/old .local-check/review "$report/native"
python -B -X utf8 game/qa/wickglass_check.py $old $new "$report/art" --nav "$report/native/sealed"
python -B -X utf8 game/qa/wickglass_views.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python -B -X utf8 game/qa/wickglass_tram.py $new "$report/film"
python -B -X utf8 game/qa/wickglass_tour_check.py $new "$report/night"
python -B -X utf8 game/qa/gullwing_tour_check.py $new "$report/hall"
python -B -X utf8 game/qa/breakline_tour_check.py $new "$report/trail"
python -B -X utf8 game/qa/handline_tour_check.py $new "$report/story"
python -B -X utf8 game/qa/waymark_tour_check.py $new "$report/rosevault"
python -B -X utf8 game/qa/bellflower_departures.py $new $archive "$report/departures.json"
python -B -X utf8 game/qa/ferry_banks_check.py $new "$report/panels" --world lisbon
python -B -X utf8 game/qa/station_walk_check.py $new --world lisbon --channel chrome --evidence "$report/walk"
python -B -X utf8 game/qa/wickglass_gallery_check.py $archive --output "$report/gallery.json"
python -B -X utf8 game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python -B -X utf8 game/qa/sidelight_timings.py $old $new "$report/inspection.json" --handline
python -B -X utf8 game/qa/sidelight_timings.py $new $old "$report/reverse-inspection.json" --handline
python -B -X utf8 game/qa/sidelight_timings.py $old $new "$report/marker-cost.json" --wickglass
python -B -X utf8 game/qa/sidelight_timings.py $new $old "$report/reverse-marker-cost.json" --wickglass
python -B -X utf8 game/qa/frontline_replay_check.py .local-check/old --candidate .local-check/review --compare-artwork --tier high --scratch "$report/compare" --world lisbon --output "$report/art-replay.json" --rounds 3 --block-frames 12 --check-load --tape "$archive/lisbon.json.gz" --capture-proof "$archive/art-replay.json"
```

The [navigation report](../game/verification/arda-worlds/wickglass/native/wickglass-navigation.json) includes the marker guard for both background outcomes, post contacts and native recipients. Compare against [actor measurements](../game/verification/arda-worlds/wickglass/motion/wickglass-sight.json) at a fixed resolution. See [the archive](../game/verification/arda-worlds/wickglass/README.md) for the remaining device check and rendering times.

### Gullwing checks

Follow the [two-build setup](#pinwheel-checks) with Breakline (`75450c33`) in `.local-check/old` and Gullwing in `.local-check/review`. Run each server with a separate scratch profile. Use the repository root, .NET 10 SDK, Chrome, Playwright, Pillow, NumPy, Python 3.10+ and Node. Create a fresh report directory each time. New route feeds depend on both publications.

```powershell
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$report = '.local-check/gullwing-review'
$archive = 'game/verification/arda-worlds/gullwing'
New-Item -ItemType Directory $report | Out-Null
python tools/run_local.py --check-drafts
node game/qa/gullwing_geometry.mjs .local-check/old .local-check/review "$report/geometry.json"
node game/qa/bellflower_story.mjs .local-check/old .local-check/review "$report/tours.json" --retained
node game/qa/waymark_story.mjs .local-check/old .local-check/review "$report/gestures.json"
python -B -X utf8 game/qa/ParallaxArrivals/water_navigation.py .local-check/old .local-check/review "$report/native" --gullwing
python -B -X utf8 game/qa/gullwing_check.py $old $new "$report/art" --nav "$report/native/sealed"
python -B -X utf8 game/qa/gullwing_visibility.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python -B -X utf8 game/qa/gullwing_lights.py $new "$report/lamps"
python -B -X utf8 game/qa/gullwing_tour_check.py $new "$report/hall"
python -B -X utf8 game/qa/breakline_rescue.py $new "$report/film"
python -B -X utf8 game/qa/breakline_tour_check.py $new "$report/trail"
python -B -X utf8 game/qa/tidemark_tour_check.py $new "$report/story"
python -B -X utf8 game/qa/waymark_tour_check.py $new "$report/rosevault"
python -B -X utf8 game/qa/bellflower_departures.py $new $archive "$report/departures.json"
python -B -X utf8 game/qa/ferry_banks_check.py $new "$report/panels" --world cape-town
python -B -X utf8 game/qa/station_walk_check.py $new --world cape-town --channel chrome --evidence "$report/walk"
python -B -X utf8 game/qa/gullwing_gallery_check.py $archive --output "$report/gallery.json"
python -B -X utf8 game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python -B -X utf8 game/qa/sidelight_timings.py $old $new "$report/inspection.json" --fender
python -B -X utf8 game/qa/sidelight_timings.py $new $old "$report/reverse-inspection.json" --fender
python -B -X utf8 game/qa/sidelight_timings.py $old $new "$report/hall-cost.json" --rebate
python -B -X utf8 game/qa/sidelight_timings.py $new $old "$report/reverse-hall-cost.json" --rebate
python -B -X utf8 game/qa/frontline_replay_check.py .local-check/old --candidate .local-check/review --compare-artwork --tier high --scratch "$report/compare" --world cape-town --output "$report/art-replay.json" --rounds 3 --block-frames 12 --check-load --tape "$archive/cape-town.json.gz" --capture-proof game/verification/arda-worlds/fender/art-replay.json
```

Read `builds[].hall.clearSweeps` in the [native report](../game/verification/arda-worlds/gullwing/native/gullwing-navigation.json). Each policy tests the full scene. The earlier `torsoSweep` is scoped to the receiver and its guard. The visibility command writes its report under `motion/sealed`. The [archive](../game/verification/arda-worlds/gullwing/README.md) includes the gallery, focus views, recordings and timing caveats.

### Breakline checks

Follow the [two-build setup](#pinwheel-checks) with Waymark (`ff6c1dda`) in `.local-check/old` and Breakline in `.local-check/review`. Run each server with a separate scratch profile. Use the repository root, .NET 10 SDK, Chrome, Playwright, Pillow, NumPy, Python 3.10+ and Node. Create a fresh report directory each time. New route feeds depend on both publications.

```powershell
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$report = '.local-check/breakline-review'
$archive = 'game/verification/arda-worlds/breakline'
New-Item -ItemType Directory $report | Out-Null
python tools/run_local.py --check-drafts
node game/qa/breakline_geometry.mjs .local-check/old .local-check/review "$report/geometry.json"
node game/qa/bellflower_story.mjs .local-check/old .local-check/review "$report/tours.json" --retained
node game/qa/waymark_story.mjs .local-check/old .local-check/review "$report/gestures.json"
python -B -X utf8 game/qa/ParallaxArrivals/water_navigation.py .local-check/old .local-check/review "$report/native" --breakline
python -B -X utf8 game/qa/breakline_check.py $old $new "$report/art" --nav "$report/native/sealed"
python -B -X utf8 game/qa/breakline_visibility.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python -B -X utf8 game/qa/breakline_prop.py $old $new "$report/motion"
python -B -X utf8 game/qa/breakline_rescue.py $new "$report/film"
python -B -X utf8 game/qa/breakline_tour_check.py $new "$report/trail"
python -B -X utf8 game/qa/tidemark_tour_check.py $new "$report/story"
python -B -X utf8 game/qa/waymark_tour_check.py $new "$report/rosevault"
python -B -X utf8 game/qa/bellflower_departures.py $new $archive "$report/departures.json"
python -B -X utf8 game/qa/ferry_banks_check.py $new "$report/panels" --world cape-town
python -B -X utf8 game/qa/station_walk_check.py $new --world cape-town --channel chrome --evidence "$report/walk"
python -B -X utf8 game/qa/breakline_gallery_check.py $archive --output "$report/gallery.json"
python -B -X utf8 game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python -B -X utf8 game/qa/sidelight_timings.py $old $new "$report/inspection.json" --fender
python -B -X utf8 game/qa/sidelight_timings.py $new $old "$report/reverse-inspection.json" --fender
python -B -X utf8 game/qa/frontline_replay_check.py .local-check/old --candidate .local-check/review --compare-artwork --tier high --scratch "$report/compare" --world cape-town --output "$report/art-replay.json" --rounds 3 --block-frames 12 --check-load --tape "$archive/cape-town.json.gz" --capture-proof game/verification/arda-worlds/fender/art-replay.json
```

For the [receiver sweep](../game/verification/arda-worlds/breakline/native/breakline-navigation.json) read the `shoulder` section inside each movement policy. Its missing count follows the casing and corner-post checks. The west quay camera sits beside a solid slipway wall. The native walk test checks a short step towards the wall. The animation test checks geometry beyond it. The [archive](../game/verification/arda-worlds/breakline/README.md) records both cases.

### Waymark checks

Use the [two-build setup](#pinwheel-checks) with Bellflower (`7859eb71`) in `.local-check/old` and Waymark in `.local-check/review`. Use distinct scratch profiles for the two servers and a fresh report directory. Run from the repository root with .NET 10 SDK, Node, Chrome, Python 3.10+, Playwright, Pillow and NumPy.

```powershell
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$report = '.local-check/waymark-review'
$archive = 'game/verification/arda-worlds/waymark'
New-Item -ItemType Directory $report | Out-Null
python tools/run_local.py --check-drafts
node game/qa/bellflower_story.mjs .local-check/old .local-check/review "$report/tours.json" --retained
node game/qa/waymark_story.mjs .local-check/old .local-check/review "$report/gestures.json"
python -B -X utf8 game/qa/ParallaxArrivals/rosevault_navigation.py .local-check/old .local-check/review "$report/native" --waymark
python -B -X utf8 game/qa/waymark_visibility.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python -B -X utf8 game/qa/waymark_art_check.py $old $new "$report/art" --nav "$report/native/sealed"
python -B -X utf8 game/qa/waymark_window.py $new "$report/window"
python -B -X utf8 game/qa/waymark_tour_check.py $new "$report/trail"
python -B -X utf8 game/qa/bellflower_tour_check.py $new "$report/story"
python -B -X utf8 game/qa/bellflower_reels.py $new "$report/reels"
python -B -X utf8 game/qa/bellflower_departures.py $new $archive "$report/departures.json"
python -B -X utf8 game/qa/waymark_gallery_check.py $archive --output "$report/gallery.json"
python -B -X utf8 game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python -B -X utf8 game/qa/frontline_replay_check.py .local-check/old --candidate .local-check/review --compare-artwork --tier high --scratch "$report/compare" --world yerevan --output "$report/art-replay.json" --rounds 3 --block-frames 12 --check-load --tape "$archive/rosevault.json.gz" --capture-proof game/verification/arda-worlds/waybill/performance.json
```

The [archive](../game/verification/arda-worlds/waymark/README.md) includes the trail, the window replay and both approaches to every world. Keep the original camera tests for Call train. On the last stop, check the third button with the journal, postcard and exit controls visible at 320 × 568. The native report keeps the original relay samples in `edges` and the new sweep in `panels.edges`. Use the corresponding field lists. In the elevated case check the full room as well as the duel.

### Bellflower checks

Use the [two-build setup](#pinwheel-checks) with Rivet (`a647b8ed`) in `.local-check/old` and Bellflower in `.local-check/review`. Keep player profiles separate. Run these checks from the repository root with the .NET 10 SDK, Node, Chrome, Python 3.10+, Playwright, Pillow and NumPy. Use a fresh directory for the native feeds.

```powershell
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$report = '.local-check/bellflower-review'
$archive = 'game/verification/arda-worlds/bellflower'
New-Item -ItemType Directory $report | Out-Null
python tools/run_local.py --check-drafts
node game/qa/bellflower_story.mjs .local-check/old .local-check/review "$report/tours.json"
python -B game/qa/ParallaxArrivals/rosevault_navigation.py .local-check/old .local-check/review "$report/native"
python -B game/qa/bellflower_visibility.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python -B game/qa/bellflower_art_check.py $old $new "$report/art" --nav "$report/native/sealed"
python -B game/qa/bellflower_reels.py $new "$report/reels"
python -B game/qa/bellflower_post.py $new "$report/native/sealed" "$report/post"
python -B game/qa/bellflower_tour_check.py $new "$report/story"
python -B game/qa/bellflower_gallery_check.py $archive --output "$report/gallery.json"
python -B game/qa/bellflower_departures.py $new $archive "$report/departures.json"
python game/qa/platform_tour_check.py $new "$report/panels"
python game/qa/station_walk_check.py $new --world yerevan --channel chrome --evidence "$report/walk"
python game/qa/journal_find_walks_check.py $new --channel chrome --evidence "$report/journal"
node game/qa/guided_walk_exit_check.mjs
node game/work/full-game/checks/CityDistrictRoutes/frontline-walks.mjs .local-check/review/wwwroot --baseline .local-check/old/wwwroot
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
python game/qa/frontline_cover_tour_check.py $new $old "$report/retained" --retained --repainted-rosevault
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed yerevan --include-unchanged
Copy-Item game/verification/arda-worlds/capstan/districts.json "$report/retained"
Copy-Item "$archive/retained/crew.json","$archive/retained/machine.json" $report
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference "$report/retained" --machines --crew-reference $report
}
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/frontline_replay_check.py .local-check/old --candidate .local-check/review --compare-artwork --tier high --scratch "$report/compare" --world yerevan --output "$report/art-replay.json" --rounds 3 --block-frames 12 --check-load --tape "$archive/rosevault.json.gz" --capture-proof game/verification/arda-worlds/waybill/performance.json
python game/qa/frontline_replay_check.py .local-check/review --scratch "$report/toggle" --world yerevan --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit --tape "$archive/rosevault.json.gz" --capture-proof "$report/art-replay.json"
```

[Results and limitations](../game/verification/arda-worlds/bellflower/README.md) · [Offline route and frame viewer](../game/verification/arda-worlds/bellflower/index.html) · [Remaining contacts on other panels](../game/verification/arda-worlds/bellflower/native/next-panel.json)

### Rivet checks

Use the [two-build setup](#pinwheel-checks) with Waxwing (`73092bb6`) in `.local-check/old` and Rivet in `.local-check/review`. Use separate loopback ports, local profiles and a new report directory. Run from the repository root with the .NET 10 SDK, Node, Python 3.10+, Playwright, Chrome, Pillow and NumPy. Keep Waxwing’s archived poses and tape receipt available.

```powershell
$report = '.local-check/rivet-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$archive = 'game/verification/arda-worlds/rivet'
New-Item -ItemType Directory $report | Out-Null
python tools/run_local.py --check-drafts
node game/qa/rivet_geometry.mjs .local-check/old .local-check/review "$report/geometry.json"
node game/qa/waxwing_story.mjs .local-check/old .local-check/review "$report/tours.json" --retained
python -B game/qa/ParallaxArrivals/coil_navigation.py .local-check/old .local-check/review "$report/native" --rivet
python -B game/qa/rivet_visibility.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python -B game/qa/rivet_check.py $old $new "$report/art" --nav "$report/native/sealed"
python -B game/qa/waxwing_tour_check.py $new "$report/story"
python -B game/qa/rivet_gallery_check.py $archive --output "$report/gallery.json"
python game/qa/ferry_banks_check.py $new "$report/panels" --world tokyo
python game/qa/station_walk_check.py $new --world tokyo --channel chrome --evidence "$report/walk"
python game/qa/journal_find_walks_check.py $new --channel chrome --evidence "$report/journal"
node game/qa/guided_walk_exit_check.mjs
node game/work/full-game/checks/CityDistrictRoutes/frontline-walks.mjs .local-check/review/wwwroot --baseline .local-check/old/wwwroot
python game/qa/frontline_cover_tour_check.py $new $old "$report/retained" --retained --repainted-coil
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed tokyo --include-unchanged
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/frontline_replay_check.py .local-check/old --candidate .local-check/review --compare-artwork --check-rivet --tier high --scratch "$report/compare" --world tokyo --output "$report/art-replay.json" --rounds 3 --block-frames 12 --check-load --tape "$archive/tokyo.json.gz" --capture-proof game/verification/arda-worlds/waxwing/art-replay.json
python game/qa/frontline_replay_check.py .local-check/review --scratch "$report/toggle" --world tokyo --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit --tape "$archive/tokyo.json.gz" --capture-proof "$report/art-replay.json"
python -B game/qa/RosevaultArrivals/run.py before .local-check/review "$report/rosevault" Rivet
node game/qa/ParallaxArrivals/rosevault_relay.mjs .local-check/review "$report/rosevault/sealed/before-rosevault" "$report/rosevault/sealed/rosevault-relay.json"
```

[The offline viewer](../game/verification/arda-worlds/rivet/index.html) shows the original contact, notches and clearances. The [release notes](../game/verification/arda-worlds/rivet/README.md) explain why the general identical-mask check reports a difference at frame 103. The opt-in check is specific to the archived tape and High tier. It verifies the affected frame, location and count, plus a third pass with the repair removed.

### Waxwing checks

Follow the [two-build setup](#pinwheel-checks) with Fender (`ebac56c3`) in `.local-check/old` and Waxwing in `.local-check/review`. Start each on its own loopback port and profile. Run from the Waxwing repository root with .NET 10 SDK, Node, Python 3.10+, Playwright, Chrome, Pillow and NumPy. Start with an empty report folder. The first replay creates a recording reused by the second.

```powershell
$report = '.local-check/waxwing-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$archive = 'game/verification/arda-worlds/waxwing'
New-Item -ItemType Directory $report | Out-Null
python tools/run_local.py --check-drafts
node game/qa/waxwing_story.mjs .local-check/old .local-check/review "$report/tours.json"
python -B game/qa/ParallaxArrivals/coil_navigation.py .local-check/old .local-check/review "$report/native"
python -B game/qa/waxwing_visibility.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python -B game/qa/waxwing_check.py $old $new "$report/art" --singles "$report/singles"
python -B game/qa/waxwing_tour_check.py $new "$report/story"
python -B game/qa/waxwing_gallery_check.py $archive --output "$report/gallery.json"
python game/qa/ferry_banks_check.py $new "$report/panels" --world tokyo
python game/qa/station_walk_check.py $new --world tokyo --channel chrome --evidence "$report/walk"
python game/qa/journal_find_walks_check.py $new --channel chrome --evidence "$report/journal"
node game/qa/guided_walk_exit_check.mjs
node game/work/full-game/checks/CityDistrictRoutes/frontline-walks.mjs .local-check/review/wwwroot --baseline .local-check/old/wwwroot
python game/qa/frontline_cover_tour_check.py $new $old "$report/retained" --retained --repainted-coil
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed tokyo --include-unchanged
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/frontline_replay_check.py .local-check/old --candidate .local-check/review --compare-artwork --tier high --scratch "$report/compare" --world tokyo --output "$report/art-replay.json" --rounds 3 --block-frames 12 --check-load --tape "$report/tokyo.json.gz"
python game/qa/frontline_replay_check.py .local-check/review --scratch "$report/toggle" --world tokyo --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit --tape "$report/tokyo.json.gz" --capture-proof "$report/art-replay.json"
```

[Open the comparison](../game/verification/arda-worlds/waxwing/index.html) directly from the checkout. [The release notes](../game/verification/arda-worlds/waxwing/README.md) distinguish the shot toward the torso from visible parts of the rival.

### Fender checks

Follow the [two-build setup](#pinwheel-checks) on Windows with Rebate (`f243b0f6`) in `.local-check/old` and Fender in `.local-check/review`. Start each on a separate loopback port with its own local profile. Run from the Fender repository root with the .NET 10 SDK, Node, Python 3.10+, Playwright, Chrome, Pillow and NumPy. Use a fresh report directory.

```powershell
$report = '.local-check/fender-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$archive = 'game/verification/arda-worlds/fender'
$tape = "$archive/cape-town.json.gz"
python tools/run_local.py --check-drafts
python -B game/qa/ParallaxArrivals/water_navigation.py .local-check/old .local-check/review "$report/native" --fender
node game/qa/fender_geometry.mjs .local-check/old .local-check/review "$report/geometry.json"
python -B game/qa/fender_visibility.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python -B game/qa/fender_prop.py $old $new "$report/motion" "$report/prop.json"
python -B game/qa/fender_check.py $old $new "$report/art" --nav "$report/native/sealed"
python game/qa/tidemark_tour_check.py $new "$report/story"
python game/qa/fender_gallery_check.py $archive --output "$report/gallery.json"
python game/qa/ferry_banks_check.py $new "$report/panels" --world cape-town
python game/qa/station_walk_check.py $new --world cape-town --channel chrome --evidence "$report/walk"
python game/qa/journal_find_walks_check.py $new --channel chrome --evidence "$report/journal"
node game/qa/guided_walk_exit_check.mjs
python game/qa/frontline_cover_tour_check.py $new $old "$report/retained" --retained --repainted-spindle
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed cape-town --include-unchanged
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/sidelight_timings.py $old $new "$report/inspection-first.json" --fender
python game/qa/sidelight_timings.py $old $new "$report/inspection-quiet.json" --fender
python game/qa/sidelight_timings.py $new $old "$report/inspection-reverse.json" --fender
python game/qa/sidelight_timings.py $old $new "$report/inspection-late-quiet.json" --fender
python game/qa/sidelight_timings.py $new $old "$report/inspection-late-reverse.json" --fender
python game/qa/frontline_replay_check.py .local-check/old --candidate .local-check/review --compare-artwork --tier high --scratch "$report/art-compare" --world cape-town --output "$report/art-replay.json" --rounds 3 --block-frames 12 --check-load --tape $tape --capture-proof game/verification/arda-worlds/tidemark/art-replay.json
python game/qa/frontline_replay_check.py .local-check/old --candidate .local-check/review --compare-artwork --tier high --scratch "$report/art-late" --world cape-town --output "$report/art-late.json" --rounds 3 --block-frames 12 --check-load --tape $tape --capture-proof game/verification/arda-worlds/tidemark/art-replay.json
python game/qa/frontline_replay_check.py .local-check/review --scratch "$report/toggle" --world cape-town --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit --tape $tape --capture-proof "$report/art-replay.json"
```

Use [the comparison](../game/verification/arda-worlds/fender/index.html) offline. The [notes](../game/verification/arda-worlds/fender/README.md) explain how matching the collision corner affects the two player views. The prop check reads the raw work directory from the preceding visibility run. Use the same 16-seat recording and Tidemark capture receipt for both timing runs.

### Rebate checks

Follow the [two-build setup](#pinwheel-checks) on Windows with Tidemark (`74593103`) in `.local-check/old` and Rebate in `.local-check/review`. Start each on a separate loopback port with its own local profile. Run from the Rebate repository root with the .NET 10 SDK, Node, Python 3.10+, Playwright, Chrome, Pillow and NumPy. Use a fresh report directory.

```powershell
$report = '.local-check/rebate-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$archive = 'game/verification/arda-worlds/rebate'
$tape = "$archive/cape-town.json.gz"
python tools/run_local.py --check-drafts
python -B game/qa/ParallaxArrivals/water_navigation.py .local-check/old .local-check/review "$report/native" --rebate
node game/qa/rebate_geometry.mjs .local-check/old .local-check/review "$report/geometry.json"
python -B game/qa/rebate_visibility.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python -B game/qa/rebate_visibility.py --edge-proof $new "$report/motion"
python -B game/qa/rebate_check.py $old $new "$report/art" --nav "$report/native/sealed"
python game/qa/tidemark_tour_check.py $new "$report/story"
python game/qa/rebate_gallery_check.py $archive --output "$report/gallery.json"
python game/qa/ferry_banks_check.py $new "$report/panels" --world cape-town
python game/qa/station_walk_check.py $new --world cape-town --channel chrome --evidence "$report/walk"
python game/qa/journal_find_walks_check.py $new --channel chrome --evidence "$report/journal"
node game/qa/guided_walk_exit_check.mjs
python game/qa/frontline_cover_tour_check.py $new $old "$report/retained" --retained --repainted-spindle
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed cape-town --include-unchanged
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/sidelight_timings.py $old $new "$report/inspection-first.json" --rebate
python game/qa/sidelight_timings.py $old $new "$report/inspection-quiet.json" --rebate
python game/qa/sidelight_timings.py $new $old "$report/inspection-reverse.json" --rebate
python game/qa/sidelight_timings.py $old $new "$report/inspection-late-quiet.json" --rebate
python game/qa/sidelight_timings.py $new $old "$report/inspection-late-reverse.json" --rebate
python game/qa/frontline_replay_check.py .local-check/old --candidate .local-check/review --compare-artwork --tier high --scratch "$report/art-compare" --world cape-town --output "$report/art-replay.json" --rounds 3 --block-frames 12 --check-load --tape $tape --capture-proof game/verification/arda-worlds/tidemark/art-replay.json
python game/qa/frontline_replay_check.py .local-check/review --scratch "$report/toggle" --world cape-town --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit --tape $tape --capture-proof "$report/art-replay.json"
```


Compare [the shutter](../game/verification/arda-worlds/rebate/index.html) in both directions. [The release notes](../game/verification/arda-worlds/rebate/README.md) describe the separate tests for actor colour, body-mask pixels and the line to the torso. Keep the Tidemark motion archive alongside Rebate for the reference readings. The 16-seat tape comes from Tidemark’s paired run and is bound to the same game layout.

### Tidemark checks

Follow the [two-build setup](#pinwheel-checks) on Windows with Archlight (`271acf68`) in `.local-check/old` and Tidemark in `.local-check/review`. Start each on a separate loopback port with its own local profile. Run from the Tidemark repository root with the .NET 10 SDK, Node, Python 3.10+, Playwright, Chrome, Pillow and NumPy. Use a fresh report directory.

```powershell
$report = '.local-check/tidemark-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$archive = 'game/verification/arda-worlds/tidemark'
$tape = "$archive/cape-town.json.gz"
python tools/run_local.py --check-drafts
python -B game/qa/ParallaxArrivals/water_navigation.py .local-check/old .local-check/review "$report/native"
python -B game/qa/tidemark_visibility.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python -B game/qa/tidemark_visibility.py --door-proof $old $new "$report/motion"
python -B game/qa/tidemark_check.py $old $new "$report/art" --nav "$report/native/sealed"
python game/qa/tidemark_tour_check.py $new "$report/story"
python game/qa/tidemark_gallery_check.py $archive --output "$report/gallery.json"
python game/qa/ferry_banks_check.py $new "$report/panels" --world cape-town
python game/qa/station_walk_check.py $new --world cape-town --channel chrome --evidence "$report/walk"
python game/qa/journal_find_walks_check.py $new --channel chrome --evidence "$report/journal"
node game/qa/guided_walk_exit_check.mjs
python game/qa/frontline_cover_tour_check.py $new $old "$report/retained" --retained --repainted-spindle
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed cape-town --include-unchanged
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/sidelight_timings.py $old $new "$report/inspection-first.json" --tidemark
python game/qa/sidelight_timings.py $old $new "$report/inspection-quiet.json" --tidemark
python game/qa/sidelight_timings.py $new $old "$report/inspection-reverse.json" --tidemark
python game/qa/sidelight_timings.py $old $new "$report/inspection-late-quiet.json" --tidemark
python game/qa/sidelight_timings.py $new $old "$report/inspection-late-reverse.json" --tidemark
python game/qa/frontline_replay_check.py .local-check/old --candidate .local-check/review --compare-artwork --check-waterline --tier high --scratch "$report/art-compare" --world cape-town --output "$report/art-replay.json" --rounds 3 --block-frames 12 --check-load --tape $tape
python game/qa/frontline_replay_check.py .local-check/review --scratch "$report/toggle" --world cape-town --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit --tape $tape --capture-proof "$report/art-replay.json"
```


Open [the harbour comparison](../game/verification/arda-worlds/tidemark/index.html) locally. The native check writes contact data to `native/sealed` for the camera and motion tests. The [inspection table](../game/verification/arda-worlds/tidemark/README.md#rendering-cost) keeps columns in release order even when the ports swap. The replay uses the archived Archlight recording. The optional `--check-waterline` test requires the old static mask when the offshore mesh is absent. With the mesh present it permits additions only. Every pass compares player masks and actor identities.

### Archlight checks

Follow the [two-build setup](#pinwheel-checks) on Windows with Spokeline (`a47d1637`) in `.local-check/old` and Archlight in `.local-check/review`. Start each on a separate loopback port with its own local profile. Run from the Archlight repository root with the .NET 10 SDK, Node, Python 3.10+, Playwright, Chrome, Pillow and NumPy. Use a fresh report directory.

```powershell
$report = '.local-check/archlight-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$archive = 'game/verification/arda-worlds/archlight'
$tape = "$archive/montreal.json.gz"
python tools/run_local.py --check-drafts
python -B game/qa/ParallaxArrivals/trim_navigation.py .local-check/old .local-check/review "$report/native"
node game/qa/archlight_geometry.mjs .local-check/old .local-check/review "$report/geometry.json"
python -B game/qa/archlight_visibility.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python -B game/qa/archlight_check.py $old $new "$report/art" --nav "$report/native/sealed"
python game/qa/spokeline_tour_check.py $new "$report/story"
python game/qa/archlight_gallery_check.py $archive --output "$report/gallery.json"
python game/qa/ferry_banks_check.py $new "$report/panels" --world montreal
python game/qa/station_walk_check.py $new --world montreal --channel chrome --evidence "$report/walk"
python game/qa/journal_find_walks_check.py $new --channel chrome --evidence "$report/journal"
node game/qa/guided_walk_exit_check.mjs
python game/qa/frontline_cover_tour_check.py $new $old "$report/retained" --retained --repainted-frostwheel
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed montreal --include-unchanged
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/sidelight_timings.py $old $new "$report/inspection-first.json" --archlight
python game/qa/sidelight_timings.py $old $new "$report/inspection-quiet.json" --archlight
python game/qa/sidelight_timings.py $new $old "$report/inspection-reverse.json" --archlight
python game/qa/sidelight_timings.py $old $new "$report/inspection-late-quiet.json" --archlight
python game/qa/sidelight_timings.py $new $old "$report/inspection-late-reverse.json" --archlight
python game/qa/frontline_replay_check.py .local-check/old --candidate .local-check/review --compare-artwork --tier high --scratch "$report/art-compare" --world montreal --output "$report/art-replay.json" --rounds 3 --block-frames 12 --check-load --tape $tape
python game/qa/frontline_replay_check.py .local-check/review --scratch "$report/toggle" --world montreal --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit --tape $tape --capture-proof "$report/art-replay.json"
```

Review [the east lane](../game/verification/arda-worlds/archlight/index.html) and [the timing limits](../game/verification/arda-worlds/archlight/README.md#rendering-cost). The recording belongs to Spokeline. Use the Archlight archive's copy of it. The separate inspection measures the doorway at both magnifications. In the saved gallery, 4× detail enlarges an existing image.

### Spokeline checks

Use the [two-build setup](#pinwheel-checks) with Petal (`85ab7845`) in `.local-check/old` and Spokeline in `.local-check/review`. Use separate local profiles on ports 6101 and 6103. Run from Spokeline with the .NET 10 SDK, Python 3.10+, Playwright, Chrome, Pillow, NumPy and Node. Run the native comparison on Windows.

```powershell
$report = '.local-check/spokeline-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$archive = 'game/verification/arda-worlds/spokeline'
$tape = "$archive/montreal.json.gz"
python tools/run_local.py --check-drafts
python -B game/qa/ParallaxArrivals/run.py before .local-check/old "$report/native" Petal --world frostwheel
python -B game/qa/ParallaxArrivals/run.py after .local-check/review "$report/native" Spokeline --world frostwheel
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$report/native/check-artifacts" -o "$report/native/runner"
Copy-Item -LiteralPath ".local-check/review/PrismYard.Server.dll" -Destination "$report/native/runner/PrismYard.Server.dll" -Force
$check = "$report/native/runner/BotNavigationChecks.dll"
$frostwheel = (Get-Content "$report/native/sealed/after-frostwheel-returns.json" -Raw | ConvertFrom-Json).world
dotnet $check --moving-sight $frostwheel .local-check/old .local-check/review "$report/native/sealed/sight.json"
dotnet $check --frostwheel-encounters .local-check/review "$report/native/sealed/frostwheel-rooms.json"
dotnet "$report/native/bin-before/BotNavigationChecks.dll" .local-check/old "$report/native/spindle-data/before" Petal spindle
dotnet "$report/native/bin-after/BotNavigationChecks.dll" .local-check/review "$report/native/spindle-data/after" Spokeline spindle
dotnet $check --spindle-return .local-check/review "$report/native/sealed/spindle-return.json"
$spindle = (Get-Content "$report/native/sealed/spindle-return.json" -Raw | ConvertFrom-Json).world
dotnet $check --moving-sight $spindle .local-check/old .local-check/review "$report/native/sealed/spindle-sight.json"
python -B game/qa/ParallaxArrivals/spindle_seed.py "$report/native" .local-check/review
dotnet "$report/native/bin-before/BotNavigationChecks.dll" --frostwheel-lane .local-check/old "$report/native/sealed/lane/before.json" known
dotnet "$report/native/bin-after/BotNavigationChecks.dll" --frostwheel-lane .local-check/review "$report/native/sealed/lane/after.json" fixed
python -B game/qa/spokeline_visibility.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python -B game/qa/spokeline_visibility.py --door-proof $old $new "$report/motion"
python -B game/qa/spokeline_check.py $old $new "$report/art" --nav "$report/native/sealed"
python game/qa/spokeline_tour_check.py $new "$report/story"
python game/qa/spokeline_gallery_check.py $archive --output "$report/gallery.json"
python game/qa/ferry_banks_check.py $new "$report/panels" --world montreal
python game/qa/station_walk_check.py $new --world montreal --channel chrome --evidence "$report/walk"
python game/qa/journal_find_walks_check.py $new --channel chrome --evidence "$report/journal"
node game/qa/guided_walk_exit_check.mjs
python game/qa/frontline_cover_tour_check.py $new $old "$report/retained" --retained --repainted-frostwheel
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed montreal --include-unchanged
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/sidelight_timings.py $old $new "$report/inspection-first.json" --spokeline
python game/qa/sidelight_timings.py $old $new "$report/inspection-quiet.json" --spokeline
python game/qa/sidelight_timings.py $new $old "$report/inspection-reverse.json" --spokeline
python game/qa/sidelight_timings.py $old $new "$report/inspection-late-quiet.json" --spokeline
python game/qa/sidelight_timings.py $new $old "$report/inspection-late-reverse.json" --spokeline
python game/qa/frontline_replay_check.py .local-check/old --candidate .local-check/review --compare-artwork --tier high --scratch "$report/art-compare" --world montreal --output "$report/art-replay.json" --rounds 3 --block-frames 12 --check-load --tape $tape
python game/qa/frontline_replay_check.py .local-check/review --scratch "$report/toggle" --world montreal --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit --tape $tape --capture-proof "$report/art-replay.json"
```

Open the [local gallery](../game/verification/arda-worlds/spokeline/index.html#sight) to compare both cameras around the market walls. The [native checks](../game/qa/ParallaxArrivals/README.md#testing-the-east-lane-exit) require the original failure on Petal and an unaided exit on Spokeline. The [door reproduction](../game/verification/arda-worlds/spokeline/motion/door-proof.json) records the outstanding eight ticks in Amber’s view. Compare [measurements](../game/verification/arda-worlds/spokeline/README.md#controls-and-performance) with their replay settings.

### Petal checks

Use the [two-build setup](#pinwheel-checks) with Dewmark (`1dcc87b5`) in `.local-check/old` and Petal in `.local-check/review`. Use separate local profiles on ports 6101 and 6103. Run from Petal with the .NET 10 SDK, Python 3.10+, Playwright, Chrome, Pillow, NumPy and Node. Run the native comparison on Windows.

```powershell
$report = '.local-check/petal-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$archive = 'game/verification/arda-worlds/petal'
$tape = "$archive/cloudbell-conservatory.json.gz"
python tools/run_local.py --check-drafts
python -B game/qa/ParallaxArrivals/run.py before .local-check/old "$report/native" Dewmark --world cloudbell
python -B game/qa/ParallaxArrivals/run.py after .local-check/review "$report/native" Petal --world cloudbell
python -B game/qa/petal_visibility.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python -B game/qa/petal_check.py $old $new "$report/art" --nav "$report/native/sealed"
python game/qa/petal_tour_check.py $new "$report/story"
python game/qa/petal_gallery_check.py $archive --output "$report/gallery.json"
python game/qa/ferry_banks_check.py $new "$report/panels" --world cloudbell-conservatory
python game/qa/station_walk_check.py $new --world cloudbell-conservatory --channel chrome --evidence "$report/walk"
python game/qa/journal_find_walks_check.py $new --channel chrome --evidence "$report/journal"
node game/qa/guided_walk_exit_check.mjs
python game/qa/frontline_cover_tour_check.py $new $old "$report/retained" --retained --repainted-cloudbell
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed cloudbell-conservatory --include-unchanged
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/sidelight_timings.py $old $new "$report/inspection-first.json" --petal
python game/qa/sidelight_timings.py $old $new "$report/inspection-quiet.json" --petal
python game/qa/sidelight_timings.py $new $old "$report/inspection-reverse.json" --petal
python game/qa/sidelight_timings.py $old $new "$report/inspection-late-quiet.json" --petal
python game/qa/sidelight_timings.py $new $old "$report/inspection-late-reverse.json" --petal
python game/qa/frontline_replay_check.py .local-check/old --candidate .local-check/review --compare-artwork --tier high --scratch "$report/art-compare" --world cloudbell-conservatory --output "$report/art-replay.json" --rounds 3 --block-frames 12 --check-load --tape $tape
python game/qa/frontline_replay_check.py .local-check/old --candidate .local-check/review --compare-artwork --tier high --scratch "$report/later-compare" --world cloudbell-conservatory --output "$report/repeated-high.json" --rounds 3 --block-frames 12 --check-load --tape $tape
python game/qa/frontline_replay_check.py .local-check/review --scratch "$report/toggle" --world cloudbell-conservatory --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit --tape $tape --capture-proof "$report/art-replay.json"
```

The [offline comparison](../game/verification/arda-worlds/petal/index.html#sight) includes both cameras and the moving and held arrival for C6/A6 and C6/A4. The first replay uses the previous release and Petal on High. The second switches multi-draw within Petal on three quality settings. Keep the [timing limits](../game/verification/arda-worlds/petal/README.md#controls-and-performance) with the measurements.

### Dewmark checks

Use the [two-build setup](#pinwheel-checks) with Waypost (`df0eb897`) in `.local-check/old` and Dewmark in `.local-check/review`. Use separate local profiles on ports 6101 and 6103. Run from Dewmark with the .NET 10 SDK, Python 3.10+, Playwright, Chrome, Pillow, NumPy and Node. Run the native comparison on Windows.

```powershell
$report = '.local-check/dewmark-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$archive = 'game/verification/arda-worlds/dewmark'
$tape = "$archive/rain-gardens.json.gz"
python tools/run_local.py --check-drafts
python -B game/qa/ParallaxArrivals/run.py before .local-check/old "$report/native" Waypost --world rain
python -B game/qa/ParallaxArrivals/run.py after .local-check/review "$report/native" Dewmark --world rain
python -B game/qa/dewmark_visibility.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python -B game/qa/dewmark_check.py $old $new "$report/art" --nav "$report/native/sealed"
python game/qa/dewmark_tour_check.py $new "$report/story"
python game/qa/dewmark_gallery_check.py $archive --output "$report/gallery.json"
python game/qa/ferry_banks_check.py $new "$report/panels" --world rain-gardens
python game/qa/station_walk_check.py $new --world rain-gardens --channel chrome --evidence "$report/walk"
python game/qa/journal_find_walks_check.py $new --channel chrome --evidence "$report/journal"
node game/qa/guided_walk_exit_check.mjs
python game/qa/frontline_cover_tour_check.py $new $old "$report/retained" --retained --repainted-rain --renderer-only yerevan gyumri tokyo rio-de-janeiro lisbon cape-town stockholm montreal seoul melbourne marrakesh
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed rain-gardens --include-unchanged --renderer-only yerevan gyumri tokyo rio-de-janeiro lisbon cape-town stockholm montreal seoul melbourne marrakesh
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/sidelight_timings.py $old $new "$report/inspection-first.json" --dewmark
python game/qa/sidelight_timings.py $old $new "$report/inspection-quiet.json" --dewmark
python game/qa/sidelight_timings.py $new $old "$report/inspection-reverse.json" --dewmark
python game/qa/sidelight_timings.py $old $new "$report/inspection-late-quiet.json" --dewmark
python game/qa/sidelight_timings.py $new $old "$report/inspection-late-reverse.json" --dewmark
python game/qa/frontline_replay_check.py .local-check/old --candidate .local-check/review --compare-artwork --tier high --scratch "$report/art-compare" --world rain-gardens --output "$report/art-replay.json" --rounds 3 --block-frames 12 --check-load --tape $tape
python game/qa/frontline_replay_check.py .local-check/review --scratch "$report/toggle" --world rain-gardens --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit --tape $tape --capture-proof "$report/art-replay.json"
```

The eleven renderer-only maps must have new revisions and identical JPEGs at cover and on both approaches. Compare Rain Gardens floor polygons to the Waypost mesh before running the material and height probes.

Use [the gallery](../game/verification/arda-worlds/dewmark/index.html) to check the tick labels against the signed post margins. The first replay compares two releases on High. The second checks two draw paths within the new build on three tiers. Keep the original [test limits](../game/verification/arda-worlds/dewmark/README.md#controls-and-performance) with the numbers.

### Waypost checks

Use the [two-build setup](#pinwheel-checks) with Brinefold (`c58a2640`) in `.local-check/old` and Waypost in `.local-check/review`. Use separate local profiles on ports 6101 and 6103. Run from Waypost with the .NET 10 SDK, Python 3.10+, Playwright, Chrome, Pillow, NumPy and Node. Run the native comparison on Windows.

```powershell
$report = '.local-check/waypost-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$archive = 'game/verification/arda-worlds/waypost'
$tape = "$archive/opal-viaduct.json.gz"
python tools/run_local.py --check-drafts
python -B game/qa/ParallaxArrivals/run.py before .local-check/old "$report/native" Brinefold --world opal
python -B game/qa/ParallaxArrivals/run.py after .local-check/review "$report/native" Waypost --world opal
python -B game/qa/waypost_visibility.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python -B game/qa/waypost_check.py $old $new "$report/art" --nav "$report/native/sealed"
python game/qa/waypost_tour_check.py $new "$report/story"
python game/qa/waypost_gallery_check.py $archive --output "$report/gallery.json"
python game/qa/ferry_banks_check.py $new "$report/panels" --world opal-viaduct
python game/qa/station_walk_check.py $new --world opal-viaduct --channel chrome --evidence "$report/walk"
python game/qa/journal_find_walks_check.py $new --channel chrome --evidence "$report/journal"
node game/qa/guided_walk_exit_check.mjs
python game/qa/frontline_cover_tour_check.py $new $old "$report/retained" --retained --repainted-opal
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed opal-viaduct --include-unchanged
python game/qa/sidelight_timings.py $old $new "$report/inspection-first.json" --waypost
python game/qa/sidelight_timings.py $old $new "$report/inspection-quiet.json" --waypost
python game/qa/sidelight_timings.py $new $old "$report/inspection-reverse.json" --waypost
python game/qa/sidelight_timings.py $old $new "$report/inspection-late-quiet.json" --waypost
python game/qa/sidelight_timings.py $new $old "$report/inspection-late-reverse.json" --waypost
python game/qa/frontline_replay_check.py .local-check/old --candidate .local-check/review --compare-artwork --tier high --scratch "$report/art-compare" --world opal-viaduct --output "$report/art-replay.json" --rounds 3 --block-frames 12 --check-load --tape $tape
python game/qa/frontline_replay_check.py .local-check/review --scratch "$report/toggle" --world opal-viaduct --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit --tape $tape --capture-proof "$report/art-replay.json"
```

Use [the gallery](../game/verification/arda-worlds/waypost/index.html) to check the tick labels against the signed post margins. The first replay compares two releases on High. The second checks two draw paths within the new build on three tiers. Keep the original [test limits](../game/verification/arda-worlds/waypost/README.md#controls-and-performance) with the numbers.

### Brinefold checks

Use the [two-build setup](#pinwheel-checks) with Vellum (`25181197`) in `.local-check/old` and Brinefold in `.local-check/review`. Use separate local profiles on ports 6101 and 6103. Run from Brinefold with the .NET 10 SDK, Python 3.10+, Playwright, Chrome, Pillow, NumPy and Node. Run the native comparison on Windows.

```powershell
$report = '.local-check/brinefold-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$archive = 'game/verification/arda-worlds/brinefold'
$tape = 'game/verification/arda-worlds/counterfoil'
python tools/run_local.py --check-drafts
python -B game/qa/ParallaxArrivals/run.py before .local-check/old "$report/native" Vellum --world salt
python -B game/qa/ParallaxArrivals/run.py after .local-check/review "$report/native" Brinefold --world salt
python -B game/qa/brinefold_visibility.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python -B game/qa/brinefold_check.py $old $new "$report/art" --nav "$report/native/sealed"
python game/qa/brinefold_tour_check.py $new "$report/story"
python game/qa/brinefold_gallery_check.py $archive --output "$report/gallery.json"
python game/qa/ferry_banks_check.py $new "$report/panels" --world salt-archive
python game/qa/station_walk_check.py $new --world salt-archive --channel chrome --evidence "$report/walk"
python game/qa/journal_find_walks_check.py $new --channel chrome --evidence "$report/journal"
node game/qa/guided_walk_exit_check.mjs
python game/qa/frontline_cover_tour_check.py $new $old "$report/retained" --retained --repainted-salt
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed salt-archive --include-unchanged
python game/qa/sidelight_timings.py $old $new "$report/inspection-first.json" --brinefold
python game/qa/sidelight_timings.py $old $new "$report/inspection-quiet.json" --brinefold
python game/qa/sidelight_timings.py $new $old "$report/inspection-reverse.json" --brinefold
python game/qa/frontline_replay_check.py .local-check/review --world salt-archive --output "$report/performance.json" --scratch "$report/play" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit --tape "$tape/salt-archive.json.gz" --capture-proof "$tape/performance.json" --focus-frame 62 --focus-frame 64 --focus-frame 66 --focus-frame 76 --focus-frame 77 --focus-frame 78
python game/qa/frontline_replay_check.py .local-check/old --candidate .local-check/review --compare-artwork --tier high --scratch "$report/art-compare" --world salt-archive --output "$report/art-replay.json" --rounds 3 --block-frames 12 --check-load --tape "$tape/salt-archive.json.gz" --capture-proof "$tape/performance.json" --focus-frame 62 --focus-frame 64 --focus-frame 66 --focus-frame 76 --focus-frame 77 --focus-frame 78
dotnet run -c Release --project game/qa/BotNavigationChecks -- --salt-encounters .local-check/review "$report/salt-rooms.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --moving-sight salt-archive .local-check/old .local-check/review "$report/sight.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --opal-return .local-check/review "$report/opal-return.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --moving-sight opal-viaduct .local-check/old .local-check/review "$report/opal-sight.json"
```

To repeat the [Cinder Library comparison](../game/verification/arda-worlds/vellum/art-replay.json) with this runner, use Wildleaf and Vellum as the two packages, `cinder-library` as the world and the tape and proof from `errata`. Keep the same focus frames and record to a separate scratch directory.

The multi-draw diagnostic runs the same publication twice. The separate artwork comparison requires distinct map revisions, matching geometry, actor identities on every frame and matching sampled depth and visibility masks. RGB differences are reported. The default replay still checks colour identity.

Use [Salt Archive replay](../game/qa/ParallaxArrivals/README.md#salt-archive) for the full native sequence and Opal Viaduct samples. The [offline comparison](../game/verification/arda-worlds/brinefold/index.html) runs directly from the checkout. Select Amber 2 at tick 268, then change Running to Waiting to compare the two shots at the same instant.

### Vellum checks

Use the [two-build setup](#pinwheel-checks) with Wildleaf (`62a23289`) in `.local-check/old` and Vellum in `.local-check/review`. Use separate local profiles on ports 6101 and 6103. Run from Vellum with the .NET 10 SDK, Python 3.10+, Playwright, Chrome, Pillow, NumPy and Node. Run the native comparison on Windows.

```powershell
$report = '.local-check/vellum-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$archive = 'game/verification/arda-worlds/vellum'
$tape = 'game/verification/arda-worlds/errata'
python tools/run_local.py --check-drafts
python -B game/qa/ParallaxArrivals/run.py before .local-check/old "$report/native" Wildleaf --world cinder
python -B game/qa/ParallaxArrivals/run.py after .local-check/review "$report/native" Vellum --world cinder
python -B game/qa/vellum_visibility.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python -B game/qa/vellum_check.py $old $new "$report/art" --nav "$report/native/sealed"
python game/qa/vellum_tour_check.py $new "$report/story"
python game/qa/vellum_gallery_check.py $archive --output "$report/gallery.json"
python game/qa/ferry_banks_check.py $new "$report/panels" --world cinder-library
python game/qa/station_walk_check.py $new --world cinder-library --channel chrome --evidence "$report/walk"
python game/qa/journal_find_walks_check.py $new --channel chrome --evidence "$report/journal"
node game/qa/guided_walk_exit_check.mjs
python game/qa/frontline_cover_tour_check.py $new $old "$report/retained" --retained --repainted-cinder
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed cinder-library --include-unchanged
python game/qa/sidelight_timings.py $old $new "$report/inspection-first.json" --vellum
python game/qa/sidelight_timings.py $old $new "$report/inspection-quiet.json" --vellum
python game/qa/sidelight_timings.py $new $old "$report/inspection-reverse.json" --vellum
python game/qa/frontline_replay_check.py .local-check/review --world cinder-library --output "$report/performance.json" --scratch "$report/play" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit --tape "$tape/cinder-library.json.gz" --capture-proof "$tape/performance.json" --focus-frame 62 --focus-frame 64 --focus-frame 66 --focus-frame 76 --focus-frame 77 --focus-frame 78
dotnet run -c Release --project game/qa/BotNavigationChecks -- --cinder-encounters .local-check/review "$report/cinder-rooms.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --moving-sight cinder-library .local-check/old .local-check/review "$report/sight.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --salt-return .local-check/review "$report/salt-return.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --moving-sight salt-archive .local-check/old .local-check/review "$report/salt-sight.json"
```

See [Cinder Library replay](../game/qa/ParallaxArrivals/README.md#cinder-library) for the native runner and Salt Archive samples. The [offline comparison](../game/verification/arda-worlds/vellum/index.html) also works from a local clone with no server or browser tools.

### Wildleaf checks

Use the [two-build setup](#pinwheel-checks) with Tideprint (`4eccbd1c`) in `.local-check/old` and Wildleaf in `.local-check/review`. Use separate local profiles on ports 6101 and 6103. Run from Wildleaf with the .NET 10 SDK, Python 3.10+, Playwright, Chrome, Pillow, NumPy and Node. Run the native comparison on Windows.

```powershell
$report = '.local-check/wildleaf-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$archive = 'game/verification/arda-worlds/wildleaf'
$tape = 'game/verification/arda-worlds/dewpoint'
python tools/run_local.py --check-drafts
python -B game/qa/ParallaxArrivals/run.py before .local-check/old "$report/native" Tideprint --world reedline
python -B game/qa/ParallaxArrivals/run.py after .local-check/review "$report/native" Wildleaf --world reedline
python -B game/qa/wildleaf_visibility.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python -B game/qa/wildleaf_check.py $old $new "$report/art" --nav "$report/native/sealed"
node game/qa/wildleaf_weave_check.mjs .local-check/review/wwwroot
python game/qa/wildleaf_tour_check.py $new "$report/story"
python game/qa/wildleaf_gallery_check.py $archive --output "$report/gallery.json"
python game/qa/ferry_banks_check.py $new "$report/panels" --world reedline-conservatory
python game/qa/station_walk_check.py $new --world reedline-conservatory --channel chrome --evidence "$report/walk"
python game/qa/frontline_cover_tour_check.py $new $old "$report/retained" --retained --repainted-reedline
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed reedline-conservatory --include-unchanged
python game/qa/sidelight_timings.py $old $new "$report/inspection-first.json" --wildleaf
python game/qa/sidelight_timings.py $old $new "$report/inspection-quiet.json" --wildleaf
python game/qa/sidelight_timings.py $new $old "$report/inspection-reverse.json" --wildleaf
python game/qa/frontline_replay_check.py .local-check/review --world reedline-conservatory --output "$report/performance.json" --scratch "$report/play" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit --tape "$tape/reedline-conservatory.json.gz" --capture-proof "$tape/performance.json" --focus-frame 62 --focus-frame 64 --focus-frame 66 --focus-frame 76 --focus-frame 77 --focus-frame 78
dotnet run -c Release --project game/qa/BotNavigationChecks -- --reedline-encounters .local-check/review "$report/reedline-rooms.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --moving-sight reedline-conservatory .local-check/old .local-check/review "$report/sight.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --cinder-return .local-check/review "$report/cinder-return.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --moving-sight cinder-library .local-check/old .local-check/review "$report/cinder-sight.json"
```

See [native replay](../game/qa/ParallaxArrivals/README.md#reedline-conservatory) for the single-tick opening and Cinder measurements. The station walk check reaches the mat by walking, switches the loose strip twice and verifies the return on desktop and touch. The [offline viewer](../game/verification/arda-worlds/wildleaf/index.html) also checks the routes against native clearance values. For the other stories use [Tideprint](#tideprint-checks) and the earlier checks. Only Reedline Conservatory changes revision.

### Tideprint checks

Use the [two-build setup](#pinwheel-checks) with Register (`fa289fd4`) in `.local-check/old` and Tideprint in `.local-check/review`. Use separate local profiles on ports 6101 and 6103. Run from Tideprint with the .NET 10 SDK, Python 3.10+, Playwright, Chrome, Pillow, NumPy and Node. Run the native comparison on Windows.

```powershell
$report = '.local-check/tideprint-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$archive = 'game/verification/arda-worlds/tideprint'
$tape = 'game/verification/arda-worlds/brinefall'
python tools/run_local.py --check-drafts
python -B game/qa/ParallaxArrivals/run.py before .local-check/old "$report/native" Register --world saffron
python -B game/qa/ParallaxArrivals/run.py after .local-check/review "$report/native" Tideprint --world saffron
python -B game/qa/tideprint_visibility.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python -B game/qa/tideprint_check.py $old $new "$report/art" --nav "$report/native/sealed"
python game/qa/tideprint_tour_check.py $new "$report/story"
python game/qa/tideprint_gallery_check.py $archive --output "$report/gallery.json"
python game/qa/ferry_banks_check.py $new "$report/panels" --world saffron-tideworks
python game/qa/station_walk_check.py $new --world saffron-tideworks --channel chrome --evidence "$report/walk"
python game/qa/frontline_cover_tour_check.py $new $old "$report/retained" --retained --repainted-saffron
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed saffron-tideworks --include-unchanged
python game/qa/sidelight_timings.py $old $new "$report/inspection-first.json" --tideprint
python game/qa/sidelight_timings.py $old $new "$report/inspection-quiet.json" --tideprint
python game/qa/sidelight_timings.py $new $old "$report/inspection-reverse.json" --tideprint
python game/qa/frontline_replay_check.py .local-check/review --world saffron-tideworks --output "$report/performance.json" --scratch "$report/play" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit --tape "$tape/saffron-tideworks.json.gz" --capture-proof "$tape/performance.json" --focus-frame 62 --focus-frame 64 --focus-frame 66 --focus-frame 76 --focus-frame 77 --focus-frame 78
dotnet run -c Release --project game/qa/BotNavigationChecks -- --saffron-encounters .local-check/review "$report/saffron-rooms.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --moving-sight saffron-tideworks .local-check/old .local-check/review "$report/sight.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --reedline-return .local-check/review "$report/reedline-return.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --moving-sight reedline-conservatory .local-check/old .local-check/review "$report/reedline-sight.json"
```

The [native notes](../game/qa/ParallaxArrivals/README.md) include the two short openings, held poses and Reedline measurements. Use [Register](#register-checks) and the earlier checks for the other thirteen stories. Check both renderers in the [offline viewer](../game/verification/arda-worlds/tideprint/index.html). Only Saffron Tideworks changes revision. The 11 tracked draft sets are unchanged.

### Register checks

Use the [two-build setup](#pinwheel-checks) with Slipmark (`7dd8d6ff`) in `.local-check/old` and Register in `.local-check/review`. Use separate local profiles on ports 6101 and 6103. Run from Register with the .NET 10 SDK, Python 3.10+, Playwright, Chrome, Pillow, NumPy and Node. Run the native comparison on Windows.

```powershell
$report = '.local-check/register-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$archive = 'game/verification/arda-worlds/register'
$tape = 'game/verification/arda-worlds/newsprint'
python tools/run_local.py --check-drafts
python -B game/qa/ParallaxArrivals/run.py before .local-check/old "$report/native" Slipmark --world ink
python -B game/qa/ParallaxArrivals/run.py after .local-check/review "$report/native" Register --world ink
python -B game/qa/register_visibility.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python -B game/qa/register_check.py $old $new "$report/art" --nav "$report/native/sealed"
python game/qa/register_tour_check.py $new "$report/story"
python game/qa/register_gallery_check.py $archive --output "$report/gallery.json"
python game/qa/ferry_banks_check.py $new "$report/panels" --world melbourne
python game/qa/station_walk_check.py $new --world melbourne --channel chrome --evidence "$report/walk"
python game/qa/frontline_cover_tour_check.py $new $old "$report/retained" --retained
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed melbourne --include-unchanged
python game/qa/sidelight_timings.py $old $new "$report/inspection-first.json" --register
python game/qa/sidelight_timings.py $old $new "$report/inspection-quiet.json" --register
python game/qa/sidelight_timings.py $new $old "$report/inspection-reverse.json" --register
python game/qa/frontline_replay_check.py .local-check/review --world melbourne --output "$report/performance.json" --scratch "$report/play" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit --tape "$tape/melbourne.json.gz" --capture-proof "$tape/performance.json" --focus-frame 62 --focus-frame 64 --focus-frame 66 --focus-frame 115 --focus-frame 116 --focus-frame 117
dotnet run -c Release --project game/qa/BotNavigationChecks -- --ink-encounters .local-check/review "$report/ink-rooms.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --moving-sight melbourne .local-check/old .local-check/review "$report/sight.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --saffron-return .local-check/review "$report/saffron-return.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --moving-sight saffron-tideworks .local-check/old .local-check/review "$report/saffron-sight.json"
```

The [native notes](../game/qa/ParallaxArrivals/README.md) describe the corner margins and held views. The [offline review](../game/verification/arda-worlds/register/index.html) pairs 88 views. For the earlier tours, use [Slipmark](#slipmark-checks) and [Icewire](#icewire-checks) with separate output folders for each story. Only Ink Junction changes revision. The draft manifest pins the integrated scene while preserving the saved house preview.

### Slipmark checks

Follow the [two-build setup](#pinwheel-checks) with Icewire (`be022ddf`) in `.local-check/old` and Slipmark in `.local-check/review`. Use separate scratch profiles. Run in the Slipmark checkout with the .NET 10 SDK, Python 3.10+, Playwright, Chrome, Pillow, NumPy and Node. The native comparison runs on Windows.

```powershell
$report = '.local-check/slipmark-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$archive = 'game/verification/arda-worlds/slipmark'
python game/qa/ParallaxArrivals/run.py before .local-check/old "$report/native" Icewire --world kiln
python game/qa/ParallaxArrivals/run.py after .local-check/review "$report/native" Slipmark --world kiln
python -B game/qa/slipmark_visibility.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python -B game/qa/slipmark_check.py $old $new "$report/art" --nav "$report/native/sealed"
python game/qa/slipmark_tour_check.py $new "$report/story"
python game/qa/slipmark_light_check.py $new "$report/lights"
python game/qa/slipmark_gallery_check.py $archive --output "$report/gallery.json"
python game/qa/kiln_splint_check.py $old $new "$report/fixtures"
python game/qa/ferry_banks_check.py $new "$report/panels" --world kiln-arcade
python game/qa/station_walk_check.py $new --world kiln-arcade --channel chrome --evidence "$report/walk"
python game/qa/frontline_cover_tour_check.py $new $old "$report/retained" --retained --repainted-kiln
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed kiln-arcade --include-unchanged
python game/qa/sidelight_timings.py $old $new "$report/inspection-first.json" --slipmark
python game/qa/sidelight_timings.py $old $new "$report/inspection-quiet.json" --slipmark
python game/qa/sidelight_timings.py $new $old "$report/inspection-reverse.json" --slipmark
$frames = @(2..86 | Where-Object { $_ % 4 -eq 2 } | ForEach-Object { '--focus-frame'; "$_" })
python game/qa/frontline_replay_check.py .local-check/review --world kiln-arcade --output "$report/performance.json" --scratch "$report/play" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit --tape "$archive/kiln-arcade.json.gz" --capture-proof "$archive/performance.json" @frames
dotnet run -c Release --project game/qa/BotNavigationChecks -- --kiln-encounters .local-check/review "$report/kiln-rooms.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --moving-sight kiln-arcade .local-check/old .local-check/review "$report/sight.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --ink-return .local-check/review "$report/ink-return.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --moving-sight melbourne .local-check/old .local-check/review "$report/ink-sight.json"
```

The [gallery](../game/verification/arda-worlds/slipmark/index.html) opens straight from disk. [Icewire checks](#icewire-checks) below list the eleven earlier story tests and the shared lighting, static, fallback, walk and audio checks. For the prior ferry story use separate output folders `seedwake-story` and `seed-trays`. Kiln is the only revised sector. Its four cover panels must still fit the server blocks. The other 23 cover photographs must match byte for byte.

### Icewire checks

Use the [two-build setup](#pinwheel-checks) with Seedwake (`898f1801`) in `.local-check/old` and Icewire in `.local-check/review`. Start the two servers on 6101 and 6103 with separate scratch profiles. Run from the Icewire checkout with the .NET 10 SDK, Python 3.10+, Playwright, Chrome, Pillow, NumPy and Node with JSON module support.

```powershell
$report = '.local-check/icewire-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
node game/qa/guided_walk_exit_check.mjs
node game/work/full-game/checks/CityDistrictRoutes/frontline-walks.mjs .local-check/review/wwwroot --baseline .local-check/old/wwwroot
python game/qa/parallax_exposure_check.py $new "$report/exposure"
python game/qa/journal_find_walks_check.py $new --channel chrome --evidence "$report/journal"
python game/qa/ParallaxArrivals/run.py before .local-check/old "$report/native" Seedwake --world rime
python game/qa/ParallaxArrivals/run.py after .local-check/review "$report/native" Icewire --world rime
python -B game/qa/seedwake_visibility.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion" --icewire
python game/qa/ferry_banks_check.py $new "$report/panels" --world stockholm
python game/qa/icewire_check.py $old $new "$report/art" --nav "$report/native/sealed" --prefix both
python game/qa/seedwake_tour_check.py $new "$report/story"
python game/qa/seedwake_light_check.py $new "$report/trays"
python game/qa/icewire_gallery_check.py game/verification/arda-worlds/icewire --output "$report/gallery-checks.json"
python game/qa/bellcord_tour_check.py $new "$report/bellcord-story"
python game/qa/bellcord_light_check.py $new "$report/cord"
python game/qa/sunletter_tour_check.py $new "$report/sunletter-story"
python game/qa/sunletter_light_check.py $new "$report/signal"
python game/qa/highbeam_tour_check.py $new "$report/highbeam-story"
python game/qa/highbeam_light_check.py $new "$report/lamp"
python game/qa/ferryman_tour_check.py $new "$report/ferryman-story"
python game/qa/ferryman_passage_check.py $new "$report/passage"
python game/qa/station_walk_check.py $new --world stockholm --channel chrome --evidence "$report/walk"
python game/qa/rime_catkin_check.py $old $new "$report/fixtures"
python game/qa/rime_release_check.py $old $new "$report/lever"
python game/qa/rekindle_tour_check.py $new "$report/rekindle-story"
python game/qa/rekindle_fire_check.py $new "$report/fire"
python game/qa/sounding_tour_check.py $new "$report/sounding-story"
python game/qa/handline_tour_check.py $new "$report/handline-story"
python game/qa/goldleaf_tour_check.py $new "$report/goldleaf-story"
python game/qa/downbeat_tour_check.py $new "$report/downbeat-story"
python game/qa/quill_tour_check.py $new "$report/quill-story"
python game/qa/watchglass_tour_check.py $new "$report/sand"
python game/qa/sidelight_timings.py $old $new "$report/inspection-first.json" --rime
python game/qa/sidelight_timings.py $old $new "$report/inspection-quiet.json" --rime
python game/qa/sidelight_timings.py $new $old "$report/inspection-reverse.json" --rime
python game/qa/frontline_replay_check.py .local-check/review --world stockholm --output "$report/performance.json" --scratch "$report/play" --toggle-multi-draw --fixed-range-audit --rounds 2 --block-frames 12 --check-load --tape game/verification/arda-worlds/boom/stockholm.json.gz --capture-proof game/verification/arda-worlds/boom/performance.json --focus-frame 93 --focus-frame 96 --focus-frame 99
dotnet run -c Release --project game/qa/BotNavigationChecks -- --rime-encounters .local-check/review "$report/rime-rooms.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --rime-return .local-check/review "$report/rime-return.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --moving-sight stockholm .local-check/old .local-check/review "$report/sight.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --kiln-return .local-check/review "$report/kiln-return.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --moving-sight kiln-arcade .local-check/old .local-check/review "$report/kiln-sight.json"
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_render_check.py $new $old $report --mode fallback
```

The [photo test](../game/qa/icewire_check.py) needs both native runs for matched target poses. The [motion check](../game/qa/seedwake_visibility.py) uses both servers during the final comparison to query the visible floor in addition to checking body coverage. The overhead lines in the [viewer](../game/verification/arda-worlds/icewire/index.html#sight) use native torso rays. The screen pictures interpolate remote movement. Use the [Kiln Arcade observations](../game/verification/arda-worlds/icewire/kiln-seed.json) as inputs to the next door checks. Run the three inspections in both orders and compare the replay modes inside the same build.

### Seedwake checks

Reproduce [Load ferry](../game/verification/arda-worlds/seedwake/README.md) with the [two-build setup](#pinwheel-checks). Use Bellcord (`3ec792ab`) in `.local-check/old` and Seedwake in `.local-check/review`. Keep local profiles separate. Use the .NET 10 SDK, Python 3.10+, Node with JSON module support, Chrome, Playwright, Pillow and NumPy. Run these checks from the Seedwake checkout.

```powershell
$report = '.local-check/seedwake-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
node game/qa/guided_walk_exit_check.mjs
node game/work/full-game/checks/CityDistrictRoutes/frontline-walks.mjs .local-check/review/wwwroot --baseline .local-check/old/wwwroot
python game/qa/parallax_exposure_check.py $new "$report/exposure"
python game/qa/journal_find_walks_check.py $new --channel chrome --evidence "$report/journal"
python game/qa/ParallaxArrivals/run.py before .local-check/old "$report/native" Bellcord --world rime
python game/qa/ParallaxArrivals/run.py after .local-check/review "$report/native" Seedwake --world rime
python -B game/qa/seedwake_visibility.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python game/qa/ferry_banks_check.py $new "$report/panels" --world stockholm
python game/qa/seedwake_check.py $old $new "$report/art"
python game/qa/seedwake_tour_check.py $new "$report/story"
python game/qa/seedwake_light_check.py $new "$report/trays"
python game/qa/seedwake_gallery_check.py game/verification/arda-worlds/seedwake --output "$report/gallery-checks.json"
python game/qa/bellcord_tour_check.py $new "$report/bellcord-story"
python game/qa/bellcord_light_check.py $new "$report/cord"
python game/qa/sunletter_tour_check.py $new "$report/sunletter-story"
python game/qa/sunletter_light_check.py $new "$report/signal"
python game/qa/highbeam_tour_check.py $new "$report/highbeam-story"
python game/qa/highbeam_light_check.py $new "$report/lamp"
python game/qa/ferryman_tour_check.py $new "$report/ferryman-story"
python game/qa/ferryman_passage_check.py $new "$report/passage"
python game/qa/station_walk_check.py $new --world stockholm --channel chrome --evidence "$report/walk"
python game/qa/rime_catkin_check.py $old $new "$report/fixtures"
python game/qa/rime_release_check.py $old $new "$report/lever"
python game/qa/rekindle_tour_check.py $new "$report/rekindle-story"
python game/qa/rekindle_fire_check.py $new "$report/fire"
python game/qa/sounding_tour_check.py $new "$report/sounding-story"
python game/qa/handline_tour_check.py $new "$report/handline-story"
python game/qa/goldleaf_tour_check.py $new "$report/goldleaf-story"
python game/qa/downbeat_tour_check.py $new "$report/downbeat-story"
python game/qa/quill_tour_check.py $new "$report/quill-story"
python game/qa/watchglass_tour_check.py $new "$report/sand"
python game/qa/sidelight_timings.py $old $new "$report/inspection-first.json" --rime
python game/qa/sidelight_timings.py $old $new "$report/inspection-quiet.json" --rime
python game/qa/sidelight_timings.py $new $old "$report/inspection-reverse.json" --rime
python game/qa/frontline_replay_check.py .local-check/review --world stockholm --output "$report/performance.json" --scratch "$report/play" --toggle-multi-draw --fixed-range-audit --rounds 2 --block-frames 12 --check-load --tape game/verification/arda-worlds/boom/stockholm.json.gz --capture-proof game/verification/arda-worlds/boom/performance.json --focus-frame 93 --focus-frame 96 --focus-frame 99
dotnet run -c Release --project game/qa/BotNavigationChecks -- --rime-encounters .local-check/review "$report/rime-rooms.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --rime-return .local-check/review "$report/rime-return.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --moving-sight stockholm .local-check/old .local-check/review "$report/sight.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --kiln-return .local-check/review "$report/kiln-return.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --moving-sight kiln-arcade .local-check/old .local-check/review "$report/kiln-sight.json"
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
```

Use the [native checker](../game/qa/ParallaxArrivals/README.md#rime-ferry) first. Its sealed records feed the [moving views](../game/verification/arda-worlds/seedwake/index.html#sight). The [water height experiment](../game/verification/arda-worlds/seedwake/ramps.html#channel) changes rays only in the checker. Keep the movement inputs and server rules identical. The replay uses the existing Rime Ferry recording from Boom with its layout proof to cover both exposed and screened actors. Both rendering modes run on Seedwake. For a comparison across releases use the three inspection runs and swap the labels for the reverse run.

### Bellcord checks

Reproduce [Call the tram](../game/verification/arda-worlds/bellcord/README.md) with the [two-build setup](#pinwheel-checks). Use Sunletter (`d00cd5ee`) in `.local-check/old` and Bellcord in `.local-check/review`. Keep local profiles separate. Use the .NET 10 SDK, Python 3.10+, Node with JSON module support, Chrome, Playwright, Pillow and NumPy. Run these checks from the Bellcord checkout.

```powershell
$report = '.local-check/bellcord-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
node game/qa/guided_walk_exit_check.mjs
node game/work/full-game/checks/CityDistrictRoutes/frontline-walks.mjs .local-check/review/wwwroot --baseline .local-check/old/wwwroot
python game/qa/parallax_exposure_check.py $new "$report/exposure"
python game/qa/journal_find_walks_check.py $new --channel chrome --evidence "$report/journal"
python game/qa/ParallaxArrivals/run.py before .local-check/old "$report/native" Sunletter --world switchyard
python game/qa/ParallaxArrivals/run.py after .local-check/review "$report/native" Bellcord --world switchyard
python -B game/qa/bellcord_visibility.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python game/qa/ferry_banks_check.py $new "$report/panels" --world depot
python game/qa/bellcord_check.py $old $new "$report/art"
python game/qa/bellcord_tour_check.py $new "$report/story"
python game/qa/bellcord_light_check.py $new "$report/cord"
python game/qa/bellcord_gallery_check.py game/verification/arda-worlds/bellcord --output "$report/gallery-checks.json"
python game/qa/sunletter_tour_check.py $new "$report/sunletter-story"
python game/qa/sunletter_light_check.py $new "$report/signal"
python game/qa/highbeam_tour_check.py $new "$report/highbeam-story"
python game/qa/highbeam_light_check.py $new "$report/lamp"
python game/qa/ferryman_tour_check.py $new "$report/ferryman-story"
python game/qa/ferryman_passage_check.py $new "$report/passage"
python game/qa/switchyard_tram_check.py $old $new "$report/fixtures" --retained-turnback
python game/qa/rekindle_tour_check.py $new "$report/rekindle-story"
python game/qa/rekindle_fire_check.py $new "$report/fire"
python game/qa/sounding_tour_check.py $new "$report/sounding-story"
python game/qa/handline_tour_check.py $new "$report/handline-story"
python game/qa/goldleaf_tour_check.py $new "$report/goldleaf-story"
python game/qa/downbeat_tour_check.py $new "$report/downbeat-story"
python game/qa/quill_tour_check.py $new "$report/quill-story"
python game/qa/watchglass_tour_check.py $new "$report/breakwater"
python game/qa/sidelight_timings.py $old $new "$report/inspection.json" --switchyard
python game/qa/frontline_replay_check.py .local-check/review --world depot --output "$report/performance.json" --scratch "$report/play" --toggle-multi-draw --fixed-range-audit --rounds 2 --block-frames 12 --check-load
dotnet run -c Release --project game/qa/BotNavigationChecks -- --switchyard-encounters .local-check/review "$report/switchyard-rooms.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --switchyard-sight .local-check/review "$report/cover-approaches.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --moving-sight depot .local-check/old .local-check/review "$report/sight.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --rime-return .local-check/review "$report/rime-return.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --moving-sight stockholm .local-check/old .local-check/review "$report/rime-sight.json"
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
```

Use the [native checker](../game/qa/ParallaxArrivals/README.md) with the explicit Switchyard option above. The default reproduces Parallax. Use the extended east reader for both Switchyard publications. The [cabinet comparison](../game/verification/arda-worlds/bellcord/ramps.html#lip) pairs tick 173 with 174. The [player comparison](../game/verification/arda-worlds/bellcord/index.html#sight) separates changes behind the runner from coverage. Run the inspection checks in both orders. The replay compares two rendering modes within Bellcord.

### Sunletter checks

Reproduce [Send a letter](../game/verification/arda-worlds/sunletter/README.md) with the [two-build setup](#pinwheel-checks). Use Highbeam (`4232f702`) in `.local-check/old` and Sunletter in `.local-check/review`. Keep local profiles separate. Use the .NET 10 SDK, Python 3.10+, Node with JSON module support, Chrome, Playwright, Pillow and NumPy. Run these checks from the Sunletter checkout.

```powershell
$report = '.local-check/sunletter-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
node game/qa/guided_walk_exit_check.mjs
node game/work/full-game/checks/CityDistrictRoutes/frontline-walks.mjs .local-check/review/wwwroot --baseline .local-check/old/wwwroot
python game/qa/parallax_exposure_check.py $new "$report/exposure"
python game/qa/journal_find_walks_check.py $new --channel chrome --evidence "$report/journal"
python game/qa/ParallaxArrivals/run.py before .local-check/old "$report/native" Highbeam
python game/qa/ParallaxArrivals/run.py after .local-check/review "$report/native" Sunletter
python -B game/qa/sunletter_visibility.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python game/qa/ferry_banks_check.py $new "$report/panels" --world observatory
python game/qa/sunletter_check.py $old $new "$report/art"
python game/qa/sunletter_tour_check.py $new "$report/story"
python game/qa/sunletter_light_check.py $new "$report/signal"
python game/qa/sunletter_gallery_check.py game/verification/arda-worlds/sunletter --output "$report/gallery-checks.json"
python game/qa/highbeam_tour_check.py $new "$report/highbeam-story"
python game/qa/highbeam_light_check.py $new "$report/lamp"
python game/qa/ferryman_tour_check.py $new "$report/ferryman-story"
python game/qa/ferryman_passage_check.py $new "$report/passage"
python game/qa/parallax_sweep_check.py $old $new "$report/fixtures" --baffle
python game/qa/rekindle_tour_check.py $new "$report/rekindle-story"
python game/qa/rekindle_fire_check.py $new "$report/fire"
python game/qa/sounding_tour_check.py $new "$report/sounding-story"
python game/qa/handline_tour_check.py $new "$report/handline-story"
python game/qa/goldleaf_tour_check.py $new "$report/goldleaf-story"
python game/qa/downbeat_tour_check.py $new "$report/downbeat-story"
python game/qa/quill_tour_check.py $new "$report/quill-story"
python game/qa/watchglass_tour_check.py $new "$report/breakwater"
python game/qa/sidelight_timings.py $old $new "$report/inspection.json" --parallax
python game/qa/frontline_replay_check.py .local-check/review --world observatory --output "$report/performance.json" --scratch "$report/play" --toggle-multi-draw --fixed-range-audit --rounds 2 --block-frames 12 --check-load
dotnet run -c Release --project game/qa/BotNavigationChecks -- --parallax-encounters .local-check/review "$report/parallax-rooms.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --parallax-return .local-check/review "$report/parallax-return.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --moving-sight observatory .local-check/old .local-check/review "$report/sight.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --switchyard-return .local-check/review "$report/switchyard-return.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --moving-sight depot .local-check/old .local-check/review "$report/switchyard-sight.json"
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
```

The [native check](../game/qa/ParallaxArrivals/README.md) saves the full approach through the later deck entry, plus a trial with the first arrival held still. Read the [three camera controls](../game/verification/arda-worlds/sunletter/index.html#sight) alongside the [contact windows](../game/verification/arda-worlds/sunletter/ramps.html). The replay compares two drawing modes within Sunletter. For release comparisons run the inspection command in both orders. On a fresh checkout use `python tools/run_local.py --port 5081` for play. The QA tools above are optional.

### Highbeam checks

Reproduce [Signal car](../game/verification/arda-worlds/highbeam/README.md) with the [two-build setup](#pinwheel-checks). Use Ferryman (`16a395e4`) in `.local-check/old` and Highbeam in `.local-check/review`. Keep local profiles separate. Use the .NET 10 SDK, Python 3.10+, Node with JSON module support, Chrome, Playwright, Pillow and NumPy. Run these checks from the Highbeam checkout.

```powershell
$report = '.local-check/highbeam-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
node game/qa/guided_walk_exit_check.mjs
node game/work/full-game/checks/CityDistrictRoutes/frontline-walks.mjs .local-check/review/wwwroot --baseline .local-check/old/wwwroot
python game/qa/station_walk_check.py $new --world kestrel-cableway --channel chrome --evidence "$report/walk"
python game/qa/journal_find_walks_check.py $new --channel chrome --evidence "$report/journal"
python game/qa/KestrelArrivals/run.py before .local-check/old "$report/native" Ferryman
python game/qa/KestrelArrivals/run.py after .local-check/review "$report/native" Highbeam
python -B game/qa/highbeam_visibility.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python game/qa/ferry_banks_check.py $new "$report/panels" --world kestrel-cableway
python game/qa/highbeam_check.py $old $new "$report/art"
python game/qa/highbeam_tour_check.py $new "$report/story"
python game/qa/highbeam_light_check.py $new "$report/lamp"
python game/qa/highbeam_gallery_check.py game/verification/arda-worlds/highbeam --output "$report/gallery-checks.json"
python game/qa/ferryman_tour_check.py $new "$report/ferryman-story"
python game/qa/ferryman_passage_check.py $new "$report/passage"
python game/qa/kestrel_lamp_check.py $old $new "$report/fixtures" --retained
python game/qa/rekindle_tour_check.py $new "$report/rekindle-story"
python game/qa/rekindle_fire_check.py $new "$report/fire"
python game/qa/sounding_tour_check.py $new "$report/sounding-story"
python game/qa/handline_tour_check.py $new "$report/handline-story"
python game/qa/goldleaf_tour_check.py $new "$report/goldleaf-story"
python game/qa/downbeat_tour_check.py $new "$report/downbeat-story"
python game/qa/quill_tour_check.py $new "$report/quill-story"
python game/qa/watchglass_tour_check.py $new "$report/breakwater"
python game/qa/sidelight_timings.py $old $new "$report/inspection.json" --lampline
python game/qa/frontline_replay_check.py .local-check/review --world kestrel-cableway --output "$report/performance.json" --scratch "$report/play" --toggle-multi-draw --fixed-range-audit --rounds 2 --block-frames 12 --check-load
dotnet run -c Release --project game/qa/BotNavigationChecks -- --kestrel-encounters .local-check/review "$report/kestrel-rooms.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --kestrel-return .local-check/review "$report/kestrel-return.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --moving-sight kestrel-cableway .local-check/old .local-check/review "$report/sight.json"
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
```

Use the [two Kestrel publications](../game/qa/KestrelArrivals/README.md) for the motion inputs. The [lamp controls](../game/verification/arda-worlds/highbeam/lamp/lamp.json) sample a single sequence over 6.5 seconds on both sides. Use the [first-sight viewer](../game/verification/arda-worlds/highbeam/ramps.html#flash) to compare the displayed pose with the server’s position and facing independently. Keep the [offline gallery](../game/verification/arda-worlds/highbeam/index.html) beside its image folders. The checker exercises every three-note reply and every first-contact cell at both widths.

### Ferryman checks

Reproduce [Send water](../game/verification/arda-worlds/ferryman/README.md) with the [two-build setup](#pinwheel-checks). Use Rekindle (`375aee0c`) in `.local-check/old` and Ferryman in `.local-check/review`. Keep local profiles separate. Use the .NET 10 SDK, Python 3.10+, Node with JSON module support, Chrome, Playwright, Pillow and NumPy. Run these checks from the Ferryman checkout.

```powershell
$report = '.local-check/ferryman-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
node game/qa/guided_walk_exit_check.mjs
node game/work/full-game/checks/CityDistrictRoutes/frontline-walks.mjs .local-check/review/wwwroot --baseline .local-check/old/wwwroot
python game/qa/station_walk_check.py $new --world tideglass-works --channel chrome --evidence "$report/walk"
python game/qa/journal_find_walks_check.py $new --channel chrome --evidence "$report/journal"
python game/qa/TideglassArrivals/run.py before .local-check/old "$report/native" Rekindle
python game/qa/TideglassArrivals/run.py after .local-check/review "$report/native" Ferryman
python -B game/qa/ferryman_visibility.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python game/qa/ferry_banks_check.py $new "$report/panels" --world tideglass-works
python game/qa/ferryman_check.py $old $new "$report/art"
python game/qa/ferryman_tour_check.py $new "$report/story"
python game/qa/ferryman_passage_check.py $new "$report/passage"
python game/qa/tideglass_flasks_check.py $old $new "$report/fixtures"
python game/qa/rekindle_tour_check.py $new "$report/rekindle-story"
python game/qa/rekindle_fire_check.py $new "$report/fire"
python game/qa/sounding_tour_check.py $new "$report/sounding-story"
python game/qa/handline_tour_check.py $new "$report/handline-story"
python game/qa/goldleaf_tour_check.py $new "$report/goldleaf-story"
python game/qa/downbeat_tour_check.py $new "$report/downbeat-story"
python game/qa/quill_tour_check.py $new "$report/quill-story"
python game/qa/watchglass_tour_check.py $new "$report/breakwater"
python game/qa/sidelight_timings.py $old $new "$report/inspection.json" --flaskline
python game/qa/frontline_replay_check.py .local-check/review --world tideglass-works --output "$report/performance.json" --scratch "$report/play" --toggle-multi-draw --fixed-range-audit --rounds 2 --block-frames 12 --check-load
dotnet run -c Release --project game/qa/BotNavigationChecks -- --tideglass-encounters .local-check/review "$report/tideglass-rooms.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --tideglass-return .local-check/review "$report/tideglass-return.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --moving-sight tideglass-works .local-check/old .local-check/review "$report/sight.json"
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
```

Use [the Tideglass runners](../game/qa/TideglassArrivals/README.md) before the moving silhouettes. The optional wheel walks use the same Wayfinder movement. The [quay controls](../game/verification/arda-worlds/ferryman/index.html#passage) compare the initial pool, loading, mid-channel and arrival at both magnifications. The [bridge viewer](../game/verification/arda-worlds/ferryman/ramps.html#53) works from a local file. For cross-map checks compare crew and machine cameras to the previous release and cover cameras to the retained set. The historical Capstan district pictures remain valid. Its early cover headings have changed.

### Rekindle checks

Reproduce [Light a kiln](../game/verification/arda-worlds/rekindle/README.md) with the [two-build setup](#pinwheel-checks). Use Sounding (`a183d08c`) in `.local-check/old` and Rekindle in `.local-check/review`. Keep local profiles separate. Use the .NET 10 SDK, Python 3.10+, Node with JSON module support, Chrome, Playwright, Pillow and NumPy. Run these checks from the Rekindle checkout.

```powershell
$report = '.local-check/rekindle-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
node game/qa/guided_walk_exit_check.mjs
node game/work/full-game/checks/CityDistrictRoutes/frontline-walks.mjs .local-check/review/wwwroot --baseline .local-check/old/wwwroot
python game/qa/station_walk_check.py $new --world gyumri --channel chrome --evidence "$report/walk"
python game/qa/journal_find_walks_check.py $new --channel chrome --evidence "$report/journal"
python game/qa/CoalclayEast/run.py before .local-check/old "$report/native" Sounding
python game/qa/CoalclayEast/run.py after .local-check/review "$report/native" Rekindle
python -B game/qa/rekindle_views.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python game/qa/rekindle_gallery.py $old $new "$report/views"
python game/qa/ferry_banks_check.py $new "$report/panels" --world gyumri
python game/qa/rekindle_check.py $old $new "$report/art"
python game/qa/rekindle_tour_check.py $new "$report/story"
python game/qa/rekindle_fire_check.py $new "$report/fire"
python game/qa/sounding_tour_check.py $new "$report/sounding-story"
python game/qa/handline_tour_check.py $new "$report/handline-story"
python game/qa/goldleaf_tour_check.py $new "$report/goldleaf-story"
python game/qa/downbeat_tour_check.py $new "$report/downbeat-story"
python game/qa/quill_tour_check.py $new "$report/quill-story"
python game/qa/watchglass_tour_check.py $new "$report/breakwater"
python game/qa/sidelight_timings.py $old $new "$report/inspection.json" --eastwind
python game/qa/frontline_replay_check.py .local-check/review --world gyumri --output "$report/performance.json" --scratch "$report/play" --toggle-multi-draw --fixed-range-audit --rounds 2 --block-frames 12 --check-load
dotnet run -c Release --project game/qa/BotNavigationChecks -- --coalclay-encounters .local-check/review "$report/coalclay-rooms.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --coalclay-return .local-check/review "$report/coalclay-return.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --coalclay-approaches .local-check/review game/verification/arda-worlds/rekindle/coalclay-races.json "$report/coalclay-approaches.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --coalclay-turn .local-check/review "$report/coalclay-turns.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --moving-sight gyumri .local-check/old .local-check/review "$report/sight.json"
python game/qa/occupied_visibility_audit.py game/verification/arda-worlds/rekindle --check
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
```

Run [both native captures](../game/qa/CoalclayEast/README.md) before the moving silhouettes. Open the [ramp viewer](../game/verification/arda-worlds/rekindle/step.html) locally to compare the same two starts on either ramp. First sight assumes both players face one another. The 512 cases measure timing and visibility only. Use the [fire check](../game/verification/arda-worlds/rekindle/fire/fire.json) to verify that closing the vents restores the cold scene at both zoom levels.

### Sounding checks

Reproduce [Signal tug](../game/verification/arda-worlds/sounding/README.md) with the [two-build setup](#pinwheel-checks). Use Handline (`2fa8b58b`) in `.local-check/old` and Sounding in `.local-check/review`. Keep local profiles separate. Use the .NET 10 SDK, Python 3.10+, Node with JSON module support, Chrome, Playwright, Pillow and NumPy. Run these checks from the Sounding checkout.

```powershell
$report = '.local-check/sounding-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
node game/qa/guided_walk_exit_check.mjs
node game/work/full-game/checks/CityDistrictRoutes/frontline-walks.mjs .local-check/review/wwwroot --baseline .local-check/old/wwwroot
python game/qa/station_walk_check.py $new --world harbor --channel chrome --evidence "$report/walk"
python game/qa/journal_find_walks_check.py $new --channel chrome --evidence "$report/journal"
python game/qa/BreakwaterArrivals/run.py before .local-check/old "$report/native" Handline
python game/qa/BreakwaterArrivals/run.py after .local-check/review "$report/native" Sounding
python -B game/qa/sounding_views.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python game/qa/sounding_gallery.py $old $new "$report/views"
python game/qa/ferry_banks_check.py $new "$report/panels" --world harbor
python game/qa/sounding_check.py $old $new "$report/art"
python game/qa/sounding_tour_check.py $new "$report/story"
python game/qa/handline_tour_check.py $new "$report/handline-story"
python game/qa/goldleaf_tour_check.py $new "$report/goldleaf-story"
python game/qa/downbeat_tour_check.py $new "$report/downbeat-story"
python game/qa/quill_tour_check.py $new "$report/quill-story"
python game/qa/watchglass_tour_check.py $new "$report/breakwater"
python game/qa/sidelight_timings.py $old $new "$report/inspection.json" --watchglass
python game/qa/frontline_replay_check.py .local-check/review --world harbor --output "$report/performance.json" --scratch "$report/play" --toggle-multi-draw --fixed-range-audit --rounds 2 --block-frames 12 --check-load
dotnet run -c Release --project game/qa/BotNavigationChecks -- --breakwater-room-damage .local-check/old .local-check/review "$report/damage.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --breakwater-encounters .local-check/review "$report/breakwater-rooms.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --breakwater-return .local-check/review "$report/breakwater-return.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --breakwater-sight .local-check/review "$report/breakwater-sight.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --moving-sight harbor .local-check/old .local-check/review "$report/sight.json"
python game/qa/occupied_visibility_audit.py game/verification/arda-worlds/sounding --check
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
```

Run [both native captures](../game/qa/BreakwaterArrivals/README.md) first. For the movement and room checks, build BotNavigationChecks against the server in the candidate publication. The executable verifies its loaded server DLL against the publication. The historical dock relocation test requires a different starting layout. For an unchanged layout use the moving sight test above.

Open the [cabinet comparison](../game/verification/arda-worlds/sounding/step.html) from disk. The first four controls choose a camera, the second group swaps only the cabinet model in a recorded view. The timeline shows independently fired shots and supports both mark assignments. The [eight-map comparison](../game/verification/arda-worlds/sounding/visibility.html) includes all occupied hits for the selected pairs in the matching releases. Keep the older map folders for links to their source reports.

### Handline checks

Reproduce [Carry supplies](../game/verification/arda-worlds/handline/README.md) with the [two-build setup](#pinwheel-checks). Use Goldleaf (`592cee99`) in `.local-check/old` and Handline in `.local-check/review`. Keep local profiles separate. Use the .NET 10 SDK, Python 3.10+, Node with JSON module support, Chrome, Playwright, Pillow and NumPy. Run these checks from the Handline checkout.

```powershell
$report = '.local-check/handline-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
node game/qa/guided_walk_exit_check.mjs
node game/work/full-game/checks/CityDistrictRoutes/frontline-walks.mjs .local-check/review/wwwroot --baseline .local-check/old/wwwroot
python game/qa/station_walk_check.py $new --world lisbon --channel chrome --evidence "$report/walk"
python game/qa/journal_find_walks_check.py $new --channel chrome --evidence "$report/journal"
python game/qa/CeruleanArrivals/run.py before .local-check/old "$report/native" Goldleaf
python game/qa/CeruleanArrivals/run.py after .local-check/review "$report/native" Handline
python -B game/qa/handline_views.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python game/qa/handline_gallery.py $old $new "$report/views"
python game/qa/ferry_banks_check.py $new "$report/panels" --world lisbon
python game/qa/handline_check.py $old $new "$report/art"
python game/qa/handline_tour_check.py $new "$report/story"
python game/qa/goldleaf_tour_check.py $new "$report/goldleaf-story"
python game/qa/downbeat_tour_check.py $new "$report/downbeat-story"
python game/qa/quill_tour_check.py $new "$report/quill-story"
python game/qa/watchglass_tour_check.py $new "$report/breakwater"
python game/qa/sidelight_timings.py $old $new "$report/inspection.json" --handline
python game/qa/frontline_replay_check.py .local-check/review --world lisbon --output "$report/performance.json" --scratch "$report/play" --toggle-multi-draw --fixed-range-audit --rounds 2 --block-frames 12 --check-load
dotnet run -c Release --project game/qa/BotNavigationChecks -- --cerulean-room-damage .local-check/old .local-check/review "$report/damage.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --cerulean-return .local-check/review "$report/cerulean-return.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --cerulean-encounters .local-check/review "$report/cerulean-rooms.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --breakwater-return .local-check/review "$report/breakwater-return.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --breakwater-sight .local-check/review "$report/breakwater-sight.json"
python game/qa/occupied_visibility_audit.py game/verification/arda-worlds/handline --check
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
```

Run [both native captures](../game/qa/CeruleanArrivals/README.md) before checking visibility. The [replay](../game/verification/arda-worlds/handline/step.html#sight) compares full rooms with individual omissions at 60 Hz and shows the 20 Hz rival view. In [the eight-map viewer](../game/verification/arda-worlds/handline/visibility.html) choose a display, then a shooter and actual recipient. Only full-room hits contribute to these totals. Both pages open offline from a checkout. Keep the other map folders alongside Handline for the source reports.

### Goldleaf checks

Reproduce [Mend the bowl](../game/verification/arda-worlds/goldleaf/README.md) with the [two-build setup](#pinwheel-checks). Use Downbeat (`098506c5`) in `.local-check/old` and Goldleaf in `.local-check/review`. Keep local profiles separate. Use the .NET 10 SDK, Python 3.10+, Node with JSON module support, Chrome, Playwright, Pillow and NumPy. Run these checks from the Goldleaf checkout.

```powershell
$report = '.local-check/goldleaf-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
node game/qa/guided_walk_exit_check.mjs
node game/work/full-game/checks/CityDistrictRoutes/frontline-walks.mjs .local-check/review/wwwroot --baseline .local-check/old/wwwroot
python game/qa/station_walk_check.py $new --world seoul --channel chrome --evidence "$report/walk"
python game/qa/journal_find_walks_check.py $new --channel chrome --evidence "$report/journal"
python game/qa/GlazeArrivals/run.py before .local-check/old "$report/native" Downbeat
python game/qa/GlazeArrivals/run.py after .local-check/review "$report/native" Goldleaf
python -B game/qa/goldleaf_views.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python game/qa/goldleaf_gallery.py $old $new "$report/views"
python game/qa/ferry_banks_check.py $new "$report/panels" --world seoul
python game/qa/goldleaf_check.py $old $new "$report/art"
python game/qa/goldleaf_tour_check.py $new "$report/story"
python game/qa/downbeat_tour_check.py $new "$report/downbeat-story"
python game/qa/quill_tour_check.py $new "$report/quill-story"
python game/qa/watchglass_tour_check.py $new "$report/breakwater"
python game/qa/sidelight_timings.py $old $new "$report/inspection.json" --goldleaf
python game/qa/frontline_replay_check.py .local-check/review --world seoul --output "$report/performance.json" --scratch "$report/play" --toggle-multi-draw --fixed-range-audit --rounds 2 --block-frames 12 --check-load
dotnet run -c Release --project game/qa/BotNavigationChecks -- --glaze-room-damage .local-check/old .local-check/review "$report/damage.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --glaze-return .local-check/review "$report/glaze-return.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --glaze-encounters .local-check/review "$report/glaze-rooms.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --glaze-west-damage .local-check/old .local-check/review "$report/west-damage.json"
python game/qa/occupied_visibility_audit.py game/verification/arda-worlds/goldleaf --check
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
```

The [native runner](../game/qa/GlazeArrivals/README.md) writes the two builds’ independent motion tracks. Run both phases before the visibility sampler. The [interactive replay](../game/verification/arda-worlds/goldleaf/step.html) works locally without the game server. Compare aim with travel heading, native feet with 20 Hz rivals, and both mark assignments. The full-room audit checks the [saved sample set](../game/verification/arda-worlds/goldleaf/occupied-cases.json) against seven matching map revisions. It excludes the individual removals used to diagnose occlusion.

### Downbeat checks

Reproduce [Beat the loop](../game/verification/arda-worlds/downbeat/README.md) with the [two-build setup](#pinwheel-checks). Use Quill (`b59a96eb`) in `.local-check/old` and Downbeat in `.local-check/review`. Keep local profiles separate. Use the .NET 10 SDK, Python 3.10+, Node with JSON module support, Chrome, Playwright, Pillow and NumPy. Run these checks from the Downbeat checkout.

```powershell
$report = '.local-check/downbeat-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
node game/qa/guided_walk_exit_check.mjs
node game/work/full-game/checks/CityDistrictRoutes/frontline-walks.mjs .local-check/review/wwwroot --baseline .local-check/old/wwwroot
python game/qa/station_walk_check.py $new --world rio-de-janeiro --channel chrome --evidence "$report/walk"
python game/qa/journal_find_walks_check.py $new --channel chrome --evidence "$report/journal"
python game/qa/ResonanceArrivals/run.py before .local-check/old "$report/native" Quill
python game/qa/ResonanceArrivals/run.py after .local-check/review "$report/native" Downbeat
python -B game/qa/downbeat_views.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python game/qa/downbeat_gallery.py $old $new "$report/views"
python game/qa/ferry_banks_check.py $new "$report/panels" --world rio-de-janeiro
python game/qa/downbeat_check.py $old $new "$report/art"
python game/qa/downbeat_tour_check.py $new "$report/story"
python game/qa/quill_tour_check.py $new "$report/quill-story"
python game/qa/watchglass_tour_check.py $new "$report/breakwater"
python game/qa/sidelight_timings.py $old $new "$report/inspection.json" --downbeat
python game/qa/frontline_replay_check.py .local-check/review --world rio-de-janeiro --output "$report/performance.json" --scratch "$report/play" --toggle-multi-draw --fixed-range-audit --rounds 2 --block-frames 12 --check-load
dotnet run -c Release --project game/qa/BotNavigationChecks -- --resonance-room-damage .local-check/old .local-check/review "$report/damage.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --resonance-return .local-check/review "$report/resonance-return.json"
dotnet run -c Release --project game/qa/BotNavigationChecks -- --resonance-encounters .local-check/review "$report/resonance-rooms.json"
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
```

The [native runner](../game/qa/ResonanceArrivals/README.md) writes the two builds’ independent motion tracks. Run both phases before the visibility sampler. The [interactive replay](../game/verification/arda-worlds/downbeat/step.html) works locally without the game server. Compare aim with travel heading, native feet with 20 Hz rivals, and both mark assignments.

### Quill checks

To reproduce [Dyer’s Cut](../game/verification/arda-worlds/quill/README.md), follow the [two-build setup](#pinwheel-checks) with Watchglass (`2d8c176a`) in `.local-check/old` and Quill in `.local-check/review`. Use separate local profiles. Install the .NET 10 SDK, Python 3.10+, Node with JSON module support, Chrome, Playwright, Pillow and NumPy. From the Quill checkout run

```powershell
$report = '.local-check/quill-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
node game/qa/guided_walk_exit_check.mjs
node game/work/full-game/checks/CityDistrictRoutes/frontline-walks.mjs .local-check/review/wwwroot --baseline .local-check/old/wwwroot
python game/qa/station_walk_check.py $new --world marrakesh --channel chrome --evidence "$report/walk"
python game/qa/journal_find_walks_check.py $new --channel chrome --evidence "$report/journal"
python game/qa/DyerArrivals/run.py before .local-check/old "$report/native" Watchglass
python game/qa/DyerArrivals/run.py after .local-check/review "$report/native" Quill
python -B game/qa/quill_views.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python game/qa/quill_gallery.py $old $new "$report/views"
python game/qa/ferry_banks_check.py $new "$report/panels" --world marrakesh
python game/qa/quill_check.py $old $new "$report/art"
python game/qa/quill_tour_check.py $new "$report/story"
python game/qa/watchglass_tour_check.py $new "$report/breakwater"
python game/qa/sidelight_timings.py $old $new "$report/inspection.json" --quill
python game/qa/frontline_replay_check.py .local-check/review --world marrakesh --output "$report/performance.json" --scratch "$report/play" --toggle-multi-draw --fixed-range-audit --rounds 2 --block-frames 12 --check-load
```

In [Find the forgery](../game/verification/arda-worlds/quill/story/quill.json) inspect both decisions and retry without closing Explore. At 2× the virtual camera on the jar uses a lens centre 0.57 m above the floor. Return to 1× to check walking clearance. [The native test guide](../game/qa/DyerArrivals/README.md) explains the signed distances to the screens and the sloping terrace. The paired cameras in [the replay](../game/verification/arda-worlds/quill/step.html#sight) show the difference between seeing a player and being able to land a hit.

### Watchglass checks

To reproduce [Breakwater](../game/verification/arda-worlds/watchglass/README.md), follow the [two-build setup](#pinwheel-checks) with Watermark (`b50ea949`) in `.local-check/old` and Watchglass in `.local-check/review`. Use separate local profiles. The checks need .NET 10 SDK, Python 3.10+, Node with JSON module support, Chrome, Playwright, Pillow and NumPy. From the Watchglass checkout run

```powershell
$report = '.local-check/watchglass-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
node game/qa/guided_walk_exit_check.mjs
node game/work/full-game/checks/CityDistrictRoutes/frontline-walks.mjs .local-check/review/wwwroot --baseline .local-check/old/wwwroot
python game/qa/station_walk_check.py $new --world harbor --channel chrome --evidence "$report/walk"
python game/qa/journal_find_walks_check.py $new --channel chrome --evidence "$report/journal"
python game/qa/BreakwaterArrivals/run.py before .local-check/old "$report/native" Watermark
python game/qa/BreakwaterArrivals/run.py after .local-check/review "$report/native" Watchglass
python -B game/qa/watchglass_views.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python game/qa/watchglass_gallery.py $old $new "$report/views"
python game/qa/ferry_banks_check.py $new "$report/panels" --world harbor
python game/qa/watchglass_check.py $old $new "$report/art"
python game/qa/watchglass_tour_check.py $new "$report/story"
python game/qa/sidelight_timings.py $old $new "$report/inspection.json" --watchglass
python game/qa/frontline_replay_check.py .local-check/review --world harbor --output "$report/performance.json" --scratch "$report/play" --toggle-multi-draw --fixed-range-audit --rounds 2 --block-frames 12 --check-load
```

Compare the five [story cameras](../game/verification/arda-worlds/watchglass/story/sand.json) with the [fixed views](../game/verification/arda-worlds/watchglass/watchglass-views.json). The last story camera uses the roof view. The standard detour uses the feed view. Check both 1× and 2×. The replay can collect a fresh recording if a room ends early. Require visible and occluded actor samples at each tier. The [native replay notes](../game/qa/BreakwaterArrivals/README.md) document the mark assignments and player removals.

### Watermark checks

For [Salt Archive](../game/verification/arda-worlds/watermark/README.md), follow the [two-build setup](#pinwheel-checks) with Splice (`b010f960`) at `.local-check/old` and Watermark at `.local-check/review` on separate profiles. Use .NET 10 SDK, Python 3.10+, compatible Node with JSON module support, Chrome, Playwright, Pillow and NumPy. From the Watermark checkout run

```powershell
$report = '.local-check/watermark-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
node game/qa/guided_walk_exit_check.mjs
node game/work/full-game/checks/CityDistrictRoutes/frontline-walks.mjs .local-check/review/wwwroot --baseline .local-check/old/wwwroot
python game/qa/station_walk_check.py $new --world salt-archive --channel chrome --evidence "$report/walk"
python game/qa/journal_find_walks_check.py $new --channel chrome --evidence "$report/journal"
python game/qa/SaltArrivals/run.py before .local-check/old "$report/native" Splice
python game/qa/SaltArrivals/run.py after .local-check/review "$report/native" Watermark
python -B game/qa/watermark_check.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python game/qa/watermark_views.py $old $new "$report/views"
python game/qa/ferry_banks_check.py $new "$report/panels" --world salt-archive
python game/qa/salt_register_check.py $old $new "$report/fixtures" --retained
python game/qa/sidelight_timings.py $old $new "$report/inspection.json" --watermark
python game/qa/frontline_replay_check.py .local-check/review --world salt-archive --output "$report/performance.json" --scratch "$report/play" --toggle-multi-draw --fixed-range-audit --rounds 2 --block-frames 12 --check-load --focus-frame 4 --focus-frame 9 --focus-frame 17 --focus-frame 26 --focus-frame 33 --focus-frame 39
```

The default `frontline-walks.mjs` compares bare maps to field equipment. It still flags a 5.6 mm movement difference near the pottery studio on the original layout. The new `--baseline` mode compares both deployed collision sets, checks that earlier walks still exist and runs all current paths through both camera implementations. Register walk uses the ground west of the deck. The archive has no stamp. Verify independent progress and resume from the first and third stops.

Use `--retained` for two releases that already have the east bindings. Keep `--counterfoil` for the original extension. In BotNavigationChecks compare `--salt-return`, `--salt-encounters`, `--salt-room-damage` and `--moving-sight salt-archive`. The [native guide](../game/qa/SaltArrivals/README.md) documents the 16 rosters. [Opal replay](../game/verification/arda-worlds/watermark/opal-regression.json) verifies the shared native recorder against its previous results. For performance, a sample with only hidden opponents fails the capture requirement. Use a fresh scratch folder to record another full room.

### Splice checks

For [Opal Viaduct](../game/verification/arda-worlds/splice/README.md) use the [two-build setup](#pinwheel-checks) with Fourfold (`2b46206b`) at `.local-check/old` and Splice at `.local-check/review`. Use separate profiles on 6101 and 6103. From the Splice root with .NET 10 SDK, Python 3.10+, Chrome, Playwright and Pillow installed, run

```powershell
$report = '.local-check/splice-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
python game/qa/OpalArrivals/run.py before .local-check/old "$report/native" Fourfold
python game/qa/OpalArrivals/run.py after .local-check/review "$report/native" Splice
python -B game/qa/splice_check.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python game/qa/splice_views.py $old $new "$report/views"
python game/qa/ferry_banks_check.py $new "$report/panels" --world opal-viaduct
python game/qa/opal_span_check.py $old $new "$report/fixtures"
python game/qa/opal_winch_check.py $old $new "$report/winch"
python game/qa/coil_start_check.py $old $new "$report/starts" --opal --retained
python game/qa/sidelight_timings.py $old $new "$report/timing.json" --splice
```

The default start check tests the original repair and expects the earlier lead pair to be visible. Both of these releases already shelter it. `--retained` requires identical spawns and primary poses, visible controls with cleared depth, hidden lead seats, and unchanged masks in the remaining 126 standing directions. Compare [native checks](../game/qa/OpalArrivals/README.md) with BotNavigationChecks `--opal-return`, `--opal-sight` and `--opal-encounters` for each publication. Use `--moving-sight opal-viaduct` and `--opal-timing` on the pair. Preserve the 1× and 2× van and scanner views and the 11.5 m inspection height at Stranded car.

### Fourfold checks

[Rosevault](../game/verification/arda-worlds/fourfold/README.md) uses `yerevan`. Keep the complete brass key on both the high radio panel and the low red chest. The 2× Station clock guide crouches and crops the upper key. The keyway stays inside the relay dial. The sorter holds the loose fourth petal away from the other three. Geometry is in `fourfold.js`, `chime.js` and `platform-barriers.js` under the map's asset directory.

Use the [two-build setup](#pinwheel-checks) with Broadsheet (`64c9400d`) at `.local-check/old` and Fourfold at `.local-check/review`. Use separate local profiles on 6101 and 6103. With .NET 10 SDK, Node 22.13+, Python 3.10+, Playwright, Pillow and Chrome, run from the Fourfold root.

```powershell
$report = '.local-check/fourfold-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
python game/qa/RosevaultArrivals/run.py before .local-check/old "$report/native" Broadsheet
python game/qa/RosevaultArrivals/run.py after .local-check/review "$report/native" Fourfold
python -B game/qa/fourfold_check.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python game/qa/fourfold_views.py $old $new "$report/views"
python game/qa/ferry_banks_check.py $new "$report/panels" --world yerevan
python game/qa/rosevault_signal_check.py $old $new "$report/boards" --bobbin
python game/qa/postbell_check.py $old $new "$report/bells"
python game/qa/lastpost_check.py $old $new "$report/letters"
python game/qa/sidelight_check.py $old $new "$report/gates"
python game/qa/platform_tour_check.py $new "$report/signs"
python game/qa/station_walk_check.py $new --channel chrome --evidence "$report/walk"
python game/qa/sidelight_timings.py $old $new "$report/timing.json" --fourfold
```

Keep the [native timing and recipient tests](../game/qa/RosevaultArrivals/README.md), `--rosevault-return` and `--rosevault-encounters`. Run both variants of `--rosevault-room-damage` on the same pair of builds. The [west approach](../game/verification/arda-worlds/fourfold/west.json) allows the established centre hits and rejects new ones. The [strict check](../game/verification/arda-worlds/fourfold/damage.json) still fails with 456 centre samples. The two versions agree. The [viewer](../game/verification/arda-worlds/fourfold/step.html#sight) reads local `walks.js` and `photos/`. It compares actual recipients with visible body colour. A teammate may block the camera while the server selects the nearest reachable opponent.

### Broadsheet checks

[Ink Junction](../game/verification/arda-worlds/broadsheet/README.md) keeps the existing internal key `melbourne`. The two faces of the hand press and the seized receiver use `hand-press.js`. The separate notice markings stay inside the existing case at Printer’s wall. The five clues in `frontline-tour.js` retain their coordinates, controls and zoom. The release checksum for `scene.js` changed in `context/city-drafts/manifest.json`. The saved house draft is intact.

The [album](../game/verification/arda-worlds/broadsheet/index.html) includes both 8 × 8 first-contact matrices for each world. Choose the map, open **First clear line**, then select the two seat numbers and switch assignments. The [local replay](../game/verification/arda-worlds/broadsheet/step.html) reads `walks.js` and the adjacent `photos/`. Use the movement selector to isolate each player’s contribution to the gallery clearance. Changing **Direction** compares the walking and aimed cameras in the recorded two-player run.

Use the [two-build setup](#pinwheel-checks) with Lampline (`e15bf817`) at `.local-check/old` and Broadsheet at `.local-check/review`. Use separate local profiles on 6101 and 6103. With the .NET 10 SDK, Node 22.13+, Python 3.10+, Playwright, Pillow and Chrome, run these commands from the Broadsheet checkout.

```powershell
$report = '.local-check/broadsheet-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
python tools/run_local.py --check-drafts
python game/qa/InkArrivals/run.py before .local-check/old "$report/native" Lampline
python game/qa/InkArrivals/run.py after .local-check/review "$report/native" Broadsheet
python -B game/qa/broadsheet_check.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python game/qa/broadsheet_views.py $old $new "$report/views"
python game/qa/ink_press_check.py $old $new "$report/fixtures"
python game/qa/ferry_banks_check.py $new "$report/panels" --world melbourne
python game/qa/sidelight_timings.py $old $new "$report/inspection-times.json" --broadsheet
```

The [native runner](../game/qa/InkArrivals/README.md) measures the 1.25 m crossing. The separate gallery wall is 4 m high. Keep the `--ink-return` and `--ink-encounters` checks. Run `--ink-room-damage .local-check/old .local-check/review .local-check/broadsheet-review/damage.json` with the BotNavigationChecks runner for the review build, then run `python game/qa/ink_sight_check.py $old $new "$report/damage.json" "$report/ink-sightlines.json"`. When reviewing contacts, distinguish visible body colour from the [aimed shots](../game/verification/arda-worlds/broadsheet/after-ink-contact.json).

### Lampline checks

[Kestrel Cableway](../game/verification/arda-worlds/lampline/README.md) uses `kestrel-cableway`. The four meshes in `assets/worlds/kestrel-cableway/lantern.js` keep their bounds. The radio, passenger’s lamp and powered case share a shutter pattern. The lens has a copper iris and a record of the three flashes above each display. The five hints in `frontline-tour.js` preserve all camera coordinates and zoom settings.

Use the [two-build setup](#pinwheel-checks) with Flaskline (`c8664e51`) published to `.local-check/old` and Lampline in `.local-check/review`. Launch separate local profiles at 6101 and 6103. Use the .NET 10 SDK, Node 22.13 or later, Python 3.10+ with Playwright and Pillow, and Chrome. From the Lampline root run the following commands.

```powershell
$report = '.local-check/lampline-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
python game/qa/KestrelArrivals/run.py before .local-check/old "$report/native" Flaskline
python game/qa/KestrelArrivals/run.py after .local-check/review "$report/native" Lampline
python -B game/qa/lampline_check.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python game/qa/lampline_views.py $old $new "$report/views"
python game/qa/kestrel_lamp_check.py $old $new "$report/fixtures" --retained
python game/qa/ferry_banks_check.py $new "$report/panels" --world kestrel-cableway
python game/qa/sidelight_timings.py $old $new "$report/inspection-times.json" --lampline
```

The [native runner](../game/qa/KestrelArrivals/README.md) separates the ramps at x = 17.25 and 23.75 from the low platform north of them. Keep `--kestrel-return`, `--kestrel-encounters` and `--kestrel-room-damage` in the server checks. The [offline viewer](../game/verification/arda-worlds/lampline/step.html) reads the adjacent `walks.js` and `photos/`. Change **Direction** to compare the aimed and walking views. The [contact report](../game/verification/arda-worlds/lampline/after-kestrel-contact.json) includes the two controls that hold one player still. A visible sleeve can precede centre-line clearance.

### Flaskline checks

[Tideglass Works](../game/verification/arda-worlds/flaskline/README.md) uses `tideglass-works`. The new slings and brass tag are in `assets/worlds/tideglass-works/flask.js`. Keep the pump rope inside the enamel labels. Its first outline obscured a passing player. `frontline-tour.js` keeps the four original camera positions. The [local replay](../game/verification/arda-worlds/flaskline/step.html) reads the adjacent `walks.js` and photos. Choose **8th arrivals**, **9th arrivals** or **Most turns**, then **Back to start → Play**.

Use the [two-build setup](#pinwheel-checks) with Eastwind (`df56f51b`) published to `.local-check/old` and Flaskline in `.local-check/review`. Launch separate local profiles at 6101 and 6103. Use the .NET 10 SDK, Node 22.13 or later, Python 3.10+ with Playwright and Pillow, and Chrome. From the Flaskline root run the following commands.

```powershell
$report = '.local-check/flaskline-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
python game/qa/TideglassArrivals/run.py before .local-check/old "$report/native" Eastwind
python game/qa/TideglassArrivals/run.py after .local-check/review "$report/native" Flaskline
python -B game/qa/flaskline_check.py $old $new .local-check/old .local-check/review "$report/native/sealed" "$report/motion"
python game/qa/flaskline_views.py $old $new "$report/views"
python game/qa/tideglass_flasks_check.py $old $new "$report/fixtures"
python game/qa/ferry_banks_check.py $new "$report/panels" --world tideglass-works
python game/qa/sidelight_timings.py $old $new "$report/inspection-times.json" --flaskline
```

The [native checks](../game/qa/TideglassArrivals/README.md) use the raised bridge at 1.4 m. Its ramps are separate from the smaller channel platform. Keep the `--tideglass-return` and `--tideglass-encounters` controls. The [sight measurements](../game/verification/arda-worlds/flaskline/flaskline-sight.json) separate the Fitter opening paths from the Wayfinder cover tests. Compare the controller’s centre line and colour at the same tick before changing any cover.

### Eastwind checks

[Coalclay](../game/verification/arda-worlds/eastwind/README.md) uses the saved key `gyumri`. The new `eastwind.js` meshes mount on the building facing the east approach and on the outer kiln gantry. The existing `frontline-tour.js` positions are unchanged. Open [the comparison](../game/verification/arda-worlds/eastwind/step.html) locally with its adjacent `walks.js` and photos. The route selector covers 32 starts and marks, each paired with eight opponents.

Use the [two-build setup](#pinwheel-checks) with Kilnthread (`a841e16b`) in `.local-check/old` and Eastwind in `.local-check/review`. Launch separate temporary profiles on ports 6101 and 6103. Run the following from the Eastwind checkout with the .NET 10 SDK, Node 22.13 or later, Python 3.10+ with Playwright and Pillow, and Chrome.

```powershell
$report = '.local-check/eastwind-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
python game/qa/CoalclayEast/run.py before .local-check/old "$report/native" Kilnthread
python game/qa/CoalclayEast/run.py after .local-check/review "$report/native" Eastwind
python -B game/qa/eastwind_check.py $old $new .local-check/old .local-check/review "$report/motion"
python game/qa/eastwind_views.py $old $new "$report/views"
python game/qa/sidelight_timings.py $old $new "$report/inspection-times.json" --eastwind
python game/qa/ferry_banks_check.py $new "$report/panels" --world gyumri
```

The [native replay](../game/qa/CoalclayEast/README.md) constrains deck entry only inside QA. The chosen waypoints run through the production steering controller. Check the two `sealed` folders for full precision paths and [motion samples](../game/verification/arda-worlds/eastwind/eastwind-motion.json). The desktop tour checks use 1× and 2× on three detail tiers in WebGL and Canvas. Reuse the [Kilnthread checks](#kilnthread-checks) for the van, charger and workshop controls, and [Signalcord](#signalcord-checks) for the opening matrix. Only the Coalclay revision should differ.

### Kilnthread checks

[Coalclay](../game/verification/arda-worlds/kilnthread/README.md) retains the saved key `gyumri`. The changes are in `assets/worlds/gyumri/kiln-rescue.js` and the two arrival clues in `frontline-tour.js`. The five cell indicators sit above the new reel lamp. The fuse count checks the indicator row. [Replay the 32 approaches](../game/verification/arda-worlds/kilnthread/step.html) locally without starting a server.

Use the [two-publication setup](#pinwheel-checks) with Signalcord (`8529f6e3`) in `.local-check/old` and Kilnthread in `.local-check/review`. Serve the publications with separate temporary profiles on ports 6101 and 6103. Run the checks from the Kilnthread checkout with the .NET 10 SDK, Node 22.13 or later, Python 3.10+ with Playwright and Pillow, and Chrome.

```powershell
$report = '.local-check/kilnthread-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
python game/qa/CoalclayArrivals/run.py before .local-check/old "$report/native" Signalcord
python game/qa/CoalclayArrivals/run.py after .local-check/review "$report/native" Kilnthread
python -B game/qa/coalclay_motion_check.py $old $new .local-check/old .local-check/review "$report/motion"
python game/qa/kilnthread_check.py $old $new "$report/birds"
python game/qa/coalclay_check.py $old $new "$report/van"
python game/qa/coalclay_yard_check.py $old $new "$report/yard"
python game/qa/coalclay_edge_check.py $old $new "$report/coalclay-edge.json" --same-depth
python game/qa/ferry_banks_check.py $new "$report/panels" --world gyumri
python game/qa/sidelight_timings.py $old $new "$report/inspection-times.json" --kilnthread
```

The native and moving checks write their own `sealed` directories. [Native records](../game/qa/CoalclayArrivals/README.md) retain every 60 Hz sample. [The earlier comparison](#signalcord-checks) describes the 24-map opening suites. Keep the same display settings on both sides. The [two colour differences](../game/verification/arda-worlds/kilnthread/contrast.json) occurred behind a moving target at the pottery street door. Recheck the 360 px smoothed view on a real handset before changing defaults.

### Signalcord checks

[Switchyard](../game/verification/arda-worlds/signalcord/README.md) uses the saved key `depot`. The two spindle meshes in `assets/depot/semaphore.js` share the west ticket benches’ transforms. The clues in `frontline-tour.js` retain both cameras. Only the Switchyard revision changed. All 24 maps have [paired crossing views and first arrivals](../game/verification/arda-worlds/signalcord/index.html#13). Open the HTML from a local checkout.

Follow [the two-build setup](#pinwheel-checks) with Postbell (`516334e5`) in `.local-check/old` and Signalcord in `.local-check/review`. Use separate local profiles on ports 6101 and 6103. Run from the Signalcord checkout with the .NET 10 SDK, Node 22.13 or later, Python 3 with Playwright and Pillow, and Chrome.

```powershell
$report = '.local-check/signalcord-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$proof = 'game/verification/arda-worlds/signalcord'
python game/qa/SwitchyardFirstHit/run.py before .local-check/old $report Postbell
python game/qa/SwitchyardFirstHit/run.py after .local-check/review $report Signalcord
Copy-Item "$proof/inputs/twinfare.json.gz" "$report/sealed" -Force
python -B "$proof/source/run.py" "$report/views" $old $new "$report/sealed"
python game/qa/spindle_check.py $old $new "$report/cords"
python game/qa/twinfare_check.py $old $new "$report/stamps"
python game/qa/flagman_check.py $old $new "$report/equipment"
python game/qa/flagman_tour_check.py $new "$report/panels" --spindle
python game/qa/frontline_cover_tour_check.py $new $old "$report/retained" --retained
python game/qa/sidelight_timings.py $old $new "$report/inspection-times.json" --twinfare
dotnet build game/qa/BotNavigationChecks -c Release -o "$report/runner"
$runner = "$report/runner/BotNavigationChecks.dll"
Copy-Item .local-check/review/PrismYard.Server.dll "$report/runner" -Force
dotnet $runner --switchyard-return --sheltered .local-check/review "$report/switchyard-return.json"
dotnet $runner --switchyard-sight .local-check/review "$report/cover-approaches.json"
dotnet $runner --switchyard-room-damage .local-check/old .local-check/review "$report/room-damage.json"
dotnet $runner --switchyard-encounters .local-check/review "$report/encounters.json"
dotnet $runner --moving-sight depot .local-check/old .local-check/review "$report/sight.json"
```

The [native fixture](../game/qa/SwitchyardFirstHit/README.md) includes the earlier movement and shot checks. The [viewer](../game/verification/arda-worlds/signalcord/step.html) pairs the real view and diagnostic overlay with the horizontal disk and the signed clearance at the guard. The column spans the equipped model’s vertical extent for illustration. Compare the native shot line and the rendered pixels separately.

### Postbell checks

[Rosevault](../game/verification/arda-worlds/postbell/README.md) uses the saved key `yerevan`. Only this map’s revision changed. The two appearances of the luggage desk share `frontline-screen-2` in `assets/worlds/yerevan/platform-barriers.js`. Both clues use the original Left luggage poses in `frontline-tour.js`. The bell is a visual clue. No sound event is attached.

Follow the [Waybill setup](#waybill-checks) with Hemside (`a932a31b`) in `.local-check/old` and Postbell in `.local-check/review`. Use .NET 10 SDK, Python 3 with Playwright and Pillow, Chrome and Node 22.13 or newer. Keep both publications on separate disposable profiles. Run the checks from the Postbell checkout.

```powershell
$report = '.local-check/postbell-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
python game/qa/RosevaultSnapshot/run.py before .local-check/old $report Hemside
python game/qa/RosevaultSnapshot/run.py after .local-check/review $report Postbell
python -B game/verification/arda-worlds/postbell/source/run.py "$report/views" $old $new "$report/sealed"
python game/qa/postbell_check.py $old $new "$report/bells"
python game/qa/frontline_cover_tour_check.py $new $old "$report/retained" --retained
python game/qa/lastpost_check.py $old $new "$report/stamps"
python game/qa/sidelight_check.py $old $new "$report/gates"
python game/qa/rosevault_signal_check.py $old $new "$report/boards" --bobbin
python game/qa/platform_tour_check.py $new "$report/panels"
python game/qa/sidelight_timings.py $old $new "$report/inspection-times.json" --postbell
dotnet build game/qa/BotNavigationChecks -c Release -o "$report/runner"
$runner = "$report/runner/BotNavigationChecks.dll"
Copy-Item .local-check/review/PrismYard.Server.dll "$report/runner" -Force
dotnet $runner --waybill-damage --retained .local-check/old .local-check/review "$report/waybill-damage.json"
dotnet $runner --rosevault-room-damage --west-approach .local-check/old .local-check/review "$report/west.json"
dotnet $runner --rosevault-return .local-check/review "$report/rosevault-return.json"
dotnet $runner --rosevault-encounters .local-check/review "$report/encounters.json"
dotnet $runner --moving-sight yerevan .local-check/old .local-check/review "$report/sight.json"
```

The [room fixture](../game/qa/RosevaultSnapshot/README.md) records a real C5 outbox and changes arrival times locally. Each before/after run starts from its own publication. To inspect the saved evidence without running the tests, open the [station album](../game/verification/arda-worlds/postbell/index.html) and [two-mover comparison](../game/verification/arda-worlds/postbell/step.html) from the cloned folder. Both use local files.

### Hemside checks

[Coil Market](../game/verification/arda-worlds/hemside/README.md) keeps the key `tokyo`. The umbrella fits `frontline-screen-2` at (−1.375, −3.5) in `assets/worlds/tokyo/postmark.js`. The two low views in `frontline-tour.js` use the original walkable ground. The westward visibility test starts behind the separate return locker, `frontline-screen-4`. A longer walk brings the middle locker into the line of fire.

Use [the two-build setup](#pinwheel-checks) with Twinfare (`9d322f63`) as the earlier publication and Hemside as the candidate. Use isolated profiles on 6101 and 6103. Run from the Hemside root with .NET 10 SDK, Node 22.13 or later, Python 3, Pillow, Playwright and Chrome. [Native replay instructions](../game/verification/arda-worlds/hemside/native/README.md) include the 45-tick extension and the extra Foldline reference at commit `5c79b0fd`. The commands below use the archived poses for the visual replay.

```powershell
$report = '.local-check/hemside-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$proof = 'game/verification/arda-worlds/hemside'
$revision = (Get-Content "$proof/before-coil-foot.json" -Raw | ConvertFrom-Json).revision
python -B "$proof/source/run.py" "$report/views" $old $new "$proof/inputs"
python -B "$proof/widths.py" $old "$report/widths"
python game/qa/coil_corner_check.py $old $new "$report/corner.json" --baseline-revision $revision
python game/qa/pinwheel_check.py $old $new "$report/panels" --world tokyo
python game/qa/hemside_check.py $old $new "$report/relief"
python game/qa/foldline_check.py $old $new "$report/stamps"
python game/qa/coil_check.py $old $new "$report/equipment"
python game/qa/sidelight_timings.py $old $new "$report/inspection.json" --hemside
dotnet build game/qa/BotNavigationChecks -c Release -o "$report/runner"
$runner = "$report/runner/BotNavigationChecks.dll"
Copy-Item .local-check/review/PrismYard.Server.dll "$report/runner" -Force
dotnet $runner --coil-return .local-check/review "$report/coil-return.json"
dotnet $runner --coil-sight .local-check/review "$report/cover-approaches.json"
dotnet $runner --coil-encounters .local-check/review "$report/encounters.json"
dotnet $runner --moving-sight tokyo .local-check/old .local-check/review "$report/sight.json"
```

Open the [photo album](../game/verification/arda-worlds/hemside/index.html) and [46-tick viewer](../game/verification/arda-worlds/hemside/step.html) directly from a local checkout. Switch between the two 360 × 204 settings before comparing the desktop view. The separate width experiment changes only an isolated test page.

### Twinfare checks

[Switchyard](../game/verification/arda-worlds/twinfare/README.md) uses the key `depot`. The west ticket drawers are in `assets/depot/semaphore.js`. The steel strip in `assets/depot/scene.js` bridges the gantry and the eastern reader. The two optional low views are in `frontline-tour.js`. Collision, player movement and sound settings are unchanged.

Follow [the two-build setup](#pinwheel-checks) using Foldline (`5c79b0fd`) as the old publication and Twinfare as the new one. Keep isolated profiles on ports 6101 and 6103. Run these commands from the Twinfare root with the .NET 10 SDK, Node 22.13 or later, Python 3, Pillow, Playwright and Chrome.

```powershell
$report = '.local-check/twinfare-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$proof = 'game/verification/arda-worlds/twinfare'
python game/qa/SwitchyardStep/run.py before .local-check/old $report Foldline
python game/qa/SwitchyardStep/run.py after .local-check/review $report Twinfare
python -B "$proof/source/run.py" "$report/views" $old $new "$proof/signed-frames.json.gz"
python game/qa/twinfare_check.py $old $new "$report/stamps"
python game/qa/flagman_check.py $old $new "$report/equipment"
python game/qa/flagman_tour_check.py $new "$report/panels" --twinfare
python game/qa/sidelight_timings.py $old $new "$report/inspection-times.json" --twinfare
dotnet build game/qa/BotNavigationChecks -c Release -o "$report/runner"
$runner = "$report/runner/BotNavigationChecks.dll"
Copy-Item .local-check/review/PrismYard.Server.dll "$report/runner" -Force
dotnet $runner --switchyard-return --sheltered .local-check/review "$report/switchyard-return.json"
dotnet $runner --switchyard-sight .local-check/review "$report/cover-approaches.json"
dotnet $runner --switchyard-room-damage .local-check/old .local-check/review "$report/room-damage.json"
dotnet $runner --switchyard-encounters .local-check/review "$report/encounters.json"
dotnet $runner --moving-sight depot .local-check/old .local-check/review "$report/sight.json"
```

The [native fixture](../game/qa/SwitchyardStep/README.md) advances each fresh room in explicit 60 Hz steps. Check both runs against the saved [clock receipt](../game/verification/arda-worlds/twinfare/switchyard-clock.json). The camera replay uses the same 384 signed rows for each display. Open [the photo album](../game/verification/arda-worlds/twinfare/index.html) and [the sight comparison](../game/verification/arda-worlds/twinfare/step.html) from a local checkout.

### Foldline checks

[Coil Market](../game/verification/arda-worlds/foldline/README.md) uses the saved key `tokyo`. The kite occupies `frontline-screen-1`, the ribbon `frontline-screen-3`. Both are inside the steel trim. The four new low views in `frontline-tour.js` use the earlier crossing and preserve the opposite itinerary. The original return locker is `frontline-screen-4`. Only Coil Market changed revision.

Follow [the two-build setup](#pinwheel-checks) with Lastpost (`074f324b`) in `.local-check/old` and Foldline in `.local-check/review`. Serve separate profiles at 6101 and 6103. The [motion fixture](../game/qa/CoilFoot/README.md) needs .NET 10 SDK, Node 22.13 or newer and Python 3. Browser checks use Playwright, Chrome and Pillow. Run from the Foldline root.

```powershell
$report = '.local-check/foldline-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$proof = 'game/verification/arda-worlds/foldline'
$revision = (Get-Content "$proof/before-coil-foot.json" -Raw | ConvertFrom-Json).revision
python game/qa/CoilFoot/run.py before .local-check/old $report Lastpost
python game/qa/CoilFoot/run.py after .local-check/review $report Foldline
python game/qa/CoilFoot/run.py before .local-check/old $report Lastpost --east-pair
python game/qa/CoilFoot/run.py after .local-check/review $report Foldline --east-pair
python "$proof/source/run.py" "$report/views" $old $new "$proof/inputs"
python game/qa/coil_corner_check.py $old $new "$report/corner.json" --baseline-revision $revision
python game/qa/pinwheel_check.py $old $new "$report/panels" --world tokyo
python game/qa/foldline_check.py $old $new "$report/stamps"
python game/qa/coil_check.py $old $new "$report/equipment"
python game/qa/sidelight_timings.py $old $new "$report/times.json" --foldline
dotnet build game/qa/BotNavigationChecks -c Release -o "$report/runner"
$runner = "$report/runner/BotNavigationChecks.dll"
Copy-Item .local-check/review/PrismYard.Server.dll "$report/runner" -Force
dotnet $runner --coil-return .local-check/review "$report/coil-return.json"
dotnet $runner --coil-sight .local-check/review "$report/cover-approaches.json"
dotnet $runner --coil-encounters .local-check/review "$report/encounters.json"
dotnet $runner --moving-sight tokyo .local-check/old .local-check/review "$report/sight.json"
```

The browser replay reads the four published [compressed inputs](../game/verification/arda-worlds/foldline/inputs). Compare their decompressed SHA-256 values with the native receipts when regenerating inputs. The five-display static check verifies the earlier Sightglass masks and their exact pose order before accepting the new baseline. Open the [photo album](../game/verification/arda-worlds/foldline/index.html) and [moving comparison](../game/verification/arda-worlds/foldline/step.html) from a local checkout.

### Lastpost checks

[Rosevault](../game/verification/arda-worlds/lastpost/README.md) uses the saved key `yerevan`. Its levers and mail slot occupy the existing `frontline-screen-6` and `frontline-screen-0` in `assets/worlds/yerevan/platform-barriers.js`. The clues in `frontline-tour.js` follow the same cameras in both directions. Only this map revision changed.

Follow the [Waybill setup](#waybill-checks) with Flagman (`7f8f14e0`) published into `.local-check/old` and Lastpost into `.local-check/review`. Serve those games with isolated test profiles on ports 6101 and 6103. Use .NET 10 SDK, Python 3, Node 22.13 or newer, Chrome, Playwright and Pillow. Run from the Lastpost checkout.

```powershell
$report = '.local-check/lastpost-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
python game/qa/RosevaultDelivery/run.py before .local-check/old $report Flagman
python game/qa/RosevaultDelivery/run.py after .local-check/review $report Lastpost
python game/verification/arda-worlds/lastpost/source/run.py "$report/views" $old "$report/sealed/before-c1-delivery-frames.json.gz" $new "$report/sealed/after-c1-delivery-frames.json.gz"
python game/qa/lastpost_check.py $old $new "$report/stamps"
python game/qa/sidelight_check.py $old $new "$report/gates"
python game/qa/rosevault_signal_check.py $old $new "$report/boards" --bobbin
python game/qa/platform_tour_check.py $new "$report/panels"
python game/qa/sidelight_timings.py $old $new "$report/inspection-times.json" --lastpost
dotnet build game/qa/BotNavigationChecks -c Release -o "$report/runner"
$runner = "$report/runner/BotNavigationChecks.dll"
Copy-Item .local-check/review/PrismYard.Server.dll "$report/runner" -Force
dotnet $runner --waybill-damage --retained .local-check/old .local-check/review "$report/waybill-damage.json"
dotnet $runner --rosevault-room-damage --west-approach .local-check/old .local-check/review "$report/west.json"
dotnet $runner --rosevault-return .local-check/review "$report/rosevault-return.json"
dotnet $runner --rosevault-encounters .local-check/review "$report/encounters.json"
dotnet $runner --moving-sight yerevan .local-check/old .local-check/review "$report/sight.json"
```

The [delivery fixture](../game/qa/RosevaultDelivery/README.md) exercises the published client’s RivalMotion with one C1 update delivered two render ticks late or omitted. C5 holds position and aims at A7. The nearer A3 takes the hit. Open [the interactive comparison](../game/verification/arda-worlds/lastpost/step.html) locally to inspect the first and continuous colour ticks at each display size. The [station album](../game/verification/arda-worlds/lastpost/index.html) includes all 24 crossings.

### Flagman checks

[Switchyard](../game/verification/arda-worlds/flagman/README.md) keeps the key `depot`. The two drawer meshes inherit the east service benches in `assets/depot/semaphore.js`. The four low views in `frontline-tour.js` start and end at Tram interlock. Only the depot revision changed.

Use the [Waybill setup](#waybill-checks) with Sidelight (`553f0420`) published to `.local-check/old` and Flagman to `.local-check/review`. Start isolated profiles on 6101 and 6103. The [native fixture](../game/qa/SwitchyardStep/README.md) needs the .NET 10 SDK, Python 3 and Node 22.13 or newer. Browser checks use Chrome, Playwright and Pillow. Run from the Flagman root.

```powershell
$report = '.local-check/flagman-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
python game/qa/SwitchyardStep/run.py before .local-check/old $report Sidelight
python game/qa/SwitchyardStep/run.py after .local-check/review $report Flagman
python game/verification/arda-worlds/flagman/source/run.py "$report/views" $old "$report/sealed/before-switchyard-frames.json.gz" $new "$report/sealed/after-switchyard-frames.json.gz"
python game/qa/flagman_check.py $old $new "$report/stamps"
python game/qa/flagman_tour_check.py $new "$report/panels"
python game/qa/sidelight_timings.py $old $new "$report/inspection-times.json" --switchyard
dotnet build game/qa/BotNavigationChecks -c Release -o "$report/runner"
$runner = "$report/runner/BotNavigationChecks.dll"
Copy-Item .local-check/review/PrismYard.Server.dll "$report/runner" -Force
dotnet $runner --switchyard-return --sheltered .local-check/review "$report/switchyard-return.json"
dotnet $runner --switchyard-sight .local-check/review "$report/cover-approaches.json"
dotnet $runner --switchyard-room-damage .local-check/old .local-check/review "$report/room-damage.json"
dotnet $runner --switchyard-encounters .local-check/review "$report/encounters.json"
dotnet $runner --moving-sight depot .local-check/old .local-check/review "$report/sight.json"
```

Open [the album](../game/verification/arda-worlds/flagman/index.html) and [the two sight lines](../game/verification/arda-worlds/flagman/step.html) directly from a local checkout. Frame 0 is stationary. Tick 1 is the first simulated step. A5 and C5 move in separate trials. Keep the 360 mm chord separate from the 378 and 432 mm tangent shots. Switchyard inspection timings include a one-pixel readback on both builds to resolve short submissions.

### Sidelight checks

[Rosevault](../game/verification/arda-worlds/sidelight/README.md) uses the existing key `yerevan`. The ticket punch and gate are `frontline-screen-3` and `frontline-screen-5` in `assets/worlds/yerevan/platform-barriers.js`. The last two stops in `platformViews` in `frontline-tour.js` explain the opposite faces. The camera positions stay fixed.

Follow the [Waybill setup](#waybill-checks) with Turnback (`542f1f1f`) in `.local-check/old` and Sidelight in `.local-check/review`. Use separate test profiles and serve those builds on ports 6101 and 6103. The [motion fixture](../game/qa/RosevaultStep/README.md) uses .NET 10, Python 3 and Node 22.13 or newer. The browser tests also use Playwright with Chrome and Pillow. Run these in the Sidelight checkout.

```powershell
$report = '.local-check/sidelight-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
python game/qa/RosevaultStep/run.py before .local-check/old $report Turnback
python game/qa/RosevaultStep/run.py after .local-check/review $report Sidelight
python game/verification/arda-worlds/sidelight/source/run.py "$report/views" $old "$report/before-frames.json" $new "$report/after-frames.json"
python game/qa/sidelight_check.py $old $new "$report/stamps"
python game/qa/sidelight_timings.py $old $new "$report/inspection-times.json"
python game/qa/rosevault_signal_check.py $old $new "$report/boards" --bobbin
python game/qa/platform_tour_check.py $new "$report/panels"
dotnet build game/qa/BotNavigationChecks -c Release -o "$report/runner"
$runner = "$report/runner/BotNavigationChecks.dll"
Copy-Item .local-check/review/PrismYard.Server.dll "$report/runner" -Force
dotnet $runner --waybill-damage --retained .local-check/old .local-check/review "$report/waybill-damage.json"
dotnet $runner --rosevault-room-damage --west-approach .local-check/old .local-check/review "$report/west.json"
dotnet $runner --rosevault-return .local-check/review "$report/rosevault-return.json"
dotnet $runner --moving-sight yerevan .local-check/old .local-check/review "$report/sight.json"
```

Use [the per-tick data](../game/verification/arda-worlds/sidelight/rosevault-frames.json) with `rowIds` to index `atlas`. Each key identifies the side, C5 and A7 posture, source of C1’s position and tick. A3 stands throughout. Compare the full frame with the same frame suppressing only A3’s body. The shadow stays present in both views. The separate body pass excludes shadows. The viewer also checks that the changed colour falls inside that mask. Each shot uses a fresh room, so the same target can take damage on consecutive sample ticks.

### Turnback checks

[Switchyard](../game/verification/arda-worlds/turnback/README.md) uses the key `depot`. Entry `cover[9]` in `assets/frontlines.json` holds the east reader. Its mesh is `frontline-screen-7` in `assets/depot/lockplate.js`. The inner face stays at x = 7 m. The outer face reaches x = 7.15 m. The ends reach z = ±1.55 m. The red and gold bands tile the end faces. Recessing the sheets 6.2 mm left 46 extra standing pixels at the near edge.

Follow the [Waybill setup](#waybill-checks) using Bobbin (`b08c0477`) as the previous publication and Turnback as the new one. Use separate data directories on 6101 and 6103. From the Turnback checkout run these checks with the browser dependencies in place.

```powershell
$report = '.local-check/turnback-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
dotnet build game/qa/BotNavigationChecks -c Release -o "$report/runner"
$runner = "$report/runner/BotNavigationChecks.dll"
Copy-Item .local-check/review/PrismYard.Server.dll "$report/runner" -Force
dotnet $runner --switchyard-room-damage .local-check/old .local-check/review "$report/room-damage.json"
dotnet $runner --switchyard-return --sheltered .local-check/review "$report/switchyard-return.json"
dotnet $runner --switchyard-sight .local-check/review "$report/cover-approaches.json"
dotnet $runner --moving-sight depot .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --switchyard-encounters .local-check/review "$report/encounters.json"
python game/qa/turnback_check.py $old $new "$report/reader"
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --include-unchanged
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
```

Compare [baseline turns and trips](../game/verification/arda-worlds/turnback/earlier-return.json) with the new records. Check the full records including the tenth leg. The old two-piece fix still reached every destination. Compare [the reader](../game/verification/arda-worlds/turnback/reader.json) with three strips added to the old depth buffer. Each stance must have identical front, partial edge and hidden centre masks on all three settings. All 24 revisions rotate because the layout is a shared input. Compare the parsed layouts separately.

### Bobbin checks

[Rosevault](../game/verification/arda-worlds/bobbin/README.md) uses the key `yerevan`. The sign is `frontline-screen-1` and uses cover entry 3. The two faces of `departures` in `platform-barriers.js` keep the 04 and 17 call signs. The porters record the five pulses from the adjacent relay. The scanner erases the short fourth pulse. The two approach clues live in `frontline-tour.js`.

Follow the [Waybill setup](#waybill-checks) using Sightglass (`33880920`) for the previous publication and Bobbin for the new one. Launch them on 6101 and 6103 with separate profiles. From the Bobbin checkout run the following commands.

```powershell
$report = '.local-check/bobbin-review'
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
dotnet build game/qa/BotNavigationChecks -c Release -o "$report/runner"
$runner = "$report/runner/BotNavigationChecks.dll"
Copy-Item .local-check/review/PrismYard.Server.dll "$report/runner" -Force
dotnet $runner --waybill-damage --retained .local-check/old .local-check/review "$report/waybill-damage.json"
dotnet $runner --rosevault-room-damage --west-approach .local-check/old .local-check/review "$report/west.json"
dotnet $runner --rosevault-return .local-check/review "$report/rosevault-return.json"
dotnet $runner --moving-sight yerevan .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --rosevault-encounters .local-check/review "$report/encounters.json"
python game/qa/rosevault_signal_check.py $old $new "$report/boards" --bobbin
python game/qa/platform_tour_check.py $new "$report/panels"
python game/qa/ferry_banks_check.py $new "$report/radio" --world yerevan
```

The historical `--waybill-damage` command compares earlier unbound cover with the wider board and gate. It expects newly closed angles. Use `--retained` when both publications have those extensions. This mode requires equality of accepted shot counts and the ordered hit records, including actual recipients. It also checks the +54 mm closures and the C8 gate. The two comparisons are archived [from Fenders](../game/verification/arda-worlds/bobbin/bindings.json) and [from Sightglass](../game/verification/arda-worlds/bobbin/waybill-damage.json).

To reproduce the remaining failure, run `dotnet $runner --rosevault-room-damage .local-check/old .local-check/review "$report/room-damage.json"`. The strict test exits 1 for 456 centre hits across the repeated roster and posture trials. Open the [seat comparison](../game/verification/arda-worlds/bobbin/centre.html) offline to isolate A3 and the intervening teammate. Keep the exchange corridor clear. The west face can only advance 2 mm before touching that walk.

### Sightglass checks

[Coil Market](../game/verification/arda-worlds/sightglass/README.md) uses the key `tokyo`. The brass key and machine eye share the existing locker pull in `assets/worlds/tokyo/winder.js`. Keep the west rails at 30% relief above the aluminium. The full-depth trial hid the last four samples in the standing-to-crouched A8 → C8 duel at +410 mm with landscape smoothing enabled. Keep the rubber foot, the west lip and the 44 mm rack guard.

Use [the two-build setup](#pinwheel-checks) with Catkin (`bfb359e1`) as the old build on 6101 and Sightglass as the new one on 6103. Start each with a separate profile. The tests use .NET 10, Python, Playwright, Chrome and Pillow. Run from the checkout containing Sightglass.

```powershell
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$report = '.local-check/sightglass-review'
dotnet build game/qa/BotNavigationChecks -c Release -o "$report/runner"
$runner = "$report/runner/BotNavigationChecks.dll"
Copy-Item .local-check/review/PrismYard.Server.dll "$report/runner" -Force
dotnet $runner --coil-return .local-check/review "$report/coil-return.json"
dotnet $runner --coil-sight .local-check/review "$report/cover-approaches.json"
dotnet $runner --coil-encounters .local-check/review "$report/encounters.json"
dotnet $runner --moving-sight tokyo .local-check/old .local-check/review "$report/sight.json"
python game/qa/coil_corner_check.py $old $new "$report/corner.json"
python game/qa/pinwheel_check.py $old $new "$report/panels" --world tokyo
python game/qa/coil_check.py $old $new "$report/equipment"
```

The [duel probe](../game/qa/coil_corner_check.py) derives 31 locker and 23 teammate poses from the archived Pinwheel shots. It runs the actor draw with and without the returned foot shadows. Count a pose as visible only in the tested display mode. A few alpha samples cannot establish recognisability. Treatments other than `actual` are diagnostic copies of the earlier scene and never change the server. Use the [dispatch results](../game/verification/arda-worlds/sightglass/dispatch-races.json) to compare all 128 first-contact ticks. The historical `--coil-timing` check expects four earlier encounters from a previous change and rejects a zero-change comparison.

### Catkin checks

[Rime Ferry](../game/verification/arda-worlds/catkin/README.md) keeps its original key `stockholm`. In `catkin.js`, the insulated tray fronts and lever tag use local cover coordinates. The ferry frames use metres around the bow centre. The white tally goes above each leaf so the ring buoy cannot hide the second mark at Quay view. Preserve the empty gap over the trays. Extra leaves there changed partial player silhouettes in the first trial.

Use [the two-build setup](#pinwheel-checks) with Seedling (`21858abf`) on 6101 and Catkin on 6103, each with its own profile. The browser checks use Chrome, Python with Playwright, NumPy and Pillow. Use .NET 10 for the server and native checks.

```powershell
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$report = '.local-check/catkin-review'
dotnet build game/qa/BotNavigationChecks -c Release -o "$report/runner"
$runner = "$report/runner/BotNavigationChecks.dll"
Copy-Item .local-check/old/PrismYard.Server.dll "$report/runner" -Force
dotnet $runner --rime-return .local-check/old "$report/rime-earlier.json"
Copy-Item .local-check/review/PrismYard.Server.dll "$report/runner" -Force
dotnet $runner --rime-return .local-check/review "$report/rime-return.json"
dotnet $runner --rime-timing .local-check/old .local-check/review "$report/timing.json"
dotnet $runner --rime-encounters .local-check/review "$report/encounters.json"
dotnet $runner --moving-sight stockholm .local-check/old .local-check/review "$report/sight.json"
python game/qa/rime_catkin_check.py $old $new "$report/labels"
python game/qa/ferry_signal_check.py $old $new "$report/signal"
python game/qa/ferry_lock_check.py $old $new "$report/lock"
python game/qa/rime_release_check.py $old $new "$report/equipment"
python game/qa/rime_boom_check.py $old $new "$report/pontoon"
python game/qa/ferry_tour_check.py $new "$report/tour"
python game/qa/ferry_banks_check.py $new "$report/banks" --world stockholm
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --world stockholm --toggle-multi-draw --fixed-range-audit --rounds 2 --block-frames 12 --check-load --tape game/verification/arda-worlds/boom/stockholm.json.gz --capture-proof game/verification/arda-worlds/boom/performance.json --focus-frame 93 --focus-frame 96 --focus-frame 99 --output "$report/performance.json" --scratch "$report/replay"
```

The [signal check](../game/verification/arda-worlds/catkin/signal/ferry-signal.json) checks the pontoon post at deck centre and requires both shutters, the latch and three pulses at x = −0.24 m on the same deck. The historical `--boom-sight` test requires Winch as the older build because it expects two seat relocations. Use `--moving-sight stockholm` for two releases with identical starts. The [paired rooms](../game/verification/arda-worlds/catkin/rime-bot-rooms.json), [starting shots](../game/verification/arda-worlds/catkin/rime-opening-damage.json), [target masks](../game/verification/arda-worlds/catkin/rime-sight.json) and [six camera timings](../game/verification/arda-worlds/catkin/tour-times.json) are separate local measurements.

### Seedling checks

[Glaze Circuit](../game/verification/arda-worlds/seedling/README.md) uses the existing key `seoul`. The arm, tray and both kiln paintings take their fork from `fracture` in `assets/worlds/seoul/seedling.js`. The vessels use the curve in three dimensions. The kiln tiles trace its elevation. Keep the two meshes inside cover 4 and 3, with at least 0.59 m free to either side of the centre. The straight reverse view of the brush meets a workshop wall. The test looks around the corner from the lane.

Use [the two-build setup](#pinwheel-checks) with Backbeat (`b9bdc6e1`) in `.local-check/old` on 6101 and Seedling in `.local-check/review` on 6103. Keep their profiles separate. Use Chrome, Python with Playwright and Pillow, and the .NET 10 SDK. For native routes copy the matching server assembly before each run.

```powershell
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$report = '.local-check/seedling-review'
dotnet build game/qa/BotNavigationChecks -c Release -o "$report/runner"
$runner = "$report/runner/BotNavigationChecks.dll"
Copy-Item .local-check/old/PrismYard.Server.dll "$report/runner" -Force
dotnet $runner --glaze-return .local-check/old "$report/glaze-earlier.json"
Copy-Item .local-check/review/PrismYard.Server.dll "$report/runner" -Force
dotnet $runner --glaze-return .local-check/review "$report/glaze-return.json"
dotnet $runner --glaze-room-damage .local-check/old .local-check/review "$report/arm-damage.json"
dotnet $runner --glaze-west-damage .local-check/old .local-check/review "$report/west-damage.json"
dotnet $runner --glaze-encounters .local-check/review "$report/encounters.json"
dotnet $runner --moving-sight seoul .local-check/old .local-check/review "$report/sight.json"
python game/qa/pinwheel_check.py $old $new "$report/panels" --world seoul
python game/qa/glaze_seedling_check.py $new "$report/tiles.json"
python game/qa/glaze_check.py $old $new "$report/equipment"
python game/qa/frontline_crossings_check.py $new $old "$report/crossings" --phase frames --both-sides --changed seoul --include-unchanged
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
```

The native stop names, positions, yaw and reverse flag in `trips[].kilnViews` match the six stops in each [browser circuit](../game/verification/arda-worlds/seedling/panels.json). Compare both lists without the Kiln vents anchor. The [occupied starts](../game/verification/arda-worlds/seedling/glaze-opening-damage.json), [paired rooms](../game/verification/arda-worlds/seedling/glaze-bot-rooms.json), [target outlines](../game/verification/arda-worlds/seedling/glaze-sight.json) and [empty tour timing](../game/verification/arda-worlds/seedling/tour-times.json) came from separate local checks. The reports include the build identities and sampling methods.

### Backbeat checks

[Resonance](../game/verification/arda-worlds/backbeat/README.md) uses the legacy key `rio-de-janeiro`. The field set, chimes, trawler plate, mast and actual boat use the same five note lengths from `pulse-line.js`. In `backbeat.js` the two plates have separate bounds so the renderer can cull them independently. The copper bypass shares the tape reader. Preserve the four illuminated cells in the middle bay and both blank side strips.

Use [the two-build setup](#pinwheel-checks) with Snowline (`93826f0b`) in `.local-check/old` on 6101 and Backbeat in `.local-check/review` on 6103. Use separate profiles, a fresh report directory, Chrome, Python with Playwright and Pillow, and the .NET 10 SDK.

```powershell
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$report = '.local-check/backbeat-review'
dotnet build game/qa/BotNavigationChecks -c Release -o "$report/runner"
Copy-Item .local-check/review/PrismYard.Server.dll "$report/runner" -Force
$runner = "$report/runner/BotNavigationChecks.dll"
dotnet $runner --resonance-return .local-check/review "$report/radio-return.json"
dotnet $runner --resonance-timing .local-check/old .local-check/review "$report/timing.json"
dotnet $runner --resonance-sight .local-check/review "$report/cover-matrix.json"
dotnet $runner --resonance-encounters .local-check/review "$report/encounters.json"
dotnet $runner --moving-sight rio-de-janeiro .local-check/old .local-check/review "$report/sight.json"
python game/qa/pinwheel_check.py $old $new "$report/panels" --world rio-de-janeiro
python game/qa/resonance_backbeat_check.py $new "$report/cabinets.json"
python game/qa/resonance_check.py $old $new "$report/equipment"
python game/qa/resonance_tuner_check.py $old $new "$report/tuner"
python game/qa/frontline_crossings_check.py $new $old "$report/crossings" --phase frames --both-sides --changed rio-de-janeiro --include-unchanged
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
```

The [cabinet test](../game/verification/arda-worlds/backbeat/cabinets.json) checks the original cover volume on the server and counts the visible tubes and wheelhouse marks on both sides. The thin highlight down each tube belongs to that tube. The [occupied starts](../game/verification/arda-worlds/backbeat/resonance-opening-damage.json), [paired rooms](../game/verification/arda-worlds/backbeat/resonance-bot-rooms.json) and [actor masks](../game/verification/arda-worlds/backbeat/resonance-sight.json) came from separate local fixtures with both build identities recorded.

### Snowline checks

[Frostwheel](../game/verification/arda-worlds/snowline/README.md) uses the legacy key `montreal`. The road markers, market plates and painted treads in `assets/worlds/montreal/snowline.js` join the winter market mesh. The street runs beside the curb at x = −7.407. The two signs sit on solid brick on opposite sides of the entrance. Keep the hall, carriage arch and yard door clear. The ten painted treads cover only the first 1.6 m of the climb.

Use [the two-build setup](#pinwheel-checks) with Indigo (`336e52ef`) in `.local-check/old` on 6101 and Snowline in `.local-check/review` on 6103. Use separate profiles, a fresh report directory, Chrome, Python with Playwright and Pillow, and the .NET 10 SDK.

```powershell
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$report = '.local-check/snowline-review'
dotnet build game/qa/BotNavigationChecks -c Release -o "$report/runner"
Copy-Item .local-check/review/PrismYard.Server.dll "$report/runner" -Force
$runner = "$report/runner/BotNavigationChecks.dll"
dotnet $runner --frostwheel-return .local-check/review "$report/frost-return.json"
dotnet $runner --moving-sight montreal .local-check/old .local-check/review "$report/sight.json"
python game/qa/pinwheel_check.py $old $new "$report/panels" --world montreal
python game/qa/frostwheel_trail_check.py $old $new "$report/trail.json"
python game/qa/frostwheel_check.py $old $new "$report/equipment"
python game/qa/frontline_crossings_check.py $new $old "$report/crossings" --phase frames --both-sides --changed montreal --include-unchanged
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
```

The [trail check](../game/verification/arda-worlds/snowline/trail.json) runs the original movement code at 60 Hz in both directions. Three lines on the steps and one route through the market and workshop each run at three speeds. The report stores a digest after comparing every position. The [occupied starts](../game/verification/arda-worlds/snowline/frostwheel-opening-damage.json), [12 paired rooms](../game/verification/arda-worlds/snowline/frostwheel-bot-rooms.json) and [actor masks](../game/verification/arda-worlds/snowline/frostwheel-sight.json) use additional local fixtures. Each report identifies both builds.

### Indigo checks

[Dyer’s Cut](../game/verification/arda-worlds/indigo/README.md) uses the legacy key `marrakesh`. The street and alley share one screen. The cloth faces negative Z. The jar seals face positive Z. The camera for Wash line gains 4.55 m only at 2×, while the terrace at Cut wire has a 3 m walk surface. Keep that distinction in camera and postcard tests.

Use [the two-build setup](#pinwheel-checks) with Switchback (`a7ef2930`) in `.local-check/old` and Indigo in `.local-check/review`. Serve both from separate profiles on 6101 and 6103 respectively. Use a fresh report directory, Chrome, Python with Playwright and Pillow, and the .NET 10 SDK.

```powershell
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$report = '.local-check/indigo-review'
dotnet build game/qa/BotNavigationChecks -c Release -o "$report/runner"
Copy-Item .local-check/review/PrismYard.Server.dll "$report/runner" -Force
$runner = "$report/runner/BotNavigationChecks.dll"
dotnet $runner --dyer-return .local-check/review "$report/dyer-return.json"
dotnet $runner --dyer-room-damage .local-check/old .local-check/review "$report/damage.json"
dotnet $runner --dyers-contact .local-check/review "$report/contact.json"
dotnet $runner --dyer-encounters .local-check/review "$report/dyer-rooms.json"
dotnet $runner --moving-sight marrakesh .local-check/old .local-check/review "$report/sight.json"
python game/qa/pinwheel_check.py $old $new "$report/panels" --world marrakesh
python game/qa/dyer_census_check.py $old $new "$report/equipment" --indigo
python game/qa/frontline_crossings_check.py $new $old "$report/crossings" --phase frames --both-sides --changed marrakesh --include-unchanged
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
```

Use `--indigo` when both builds have the solid terrace. The historical `--selvage` mode expects the earlier change in pulse collision. The new check counts the drop by the bill, three jade diamonds in the pool, three small ones on the jar, two blue seals and the reader contacts with normal scene depth. The [12 paired rooms](../game/verification/arda-worlds/indigo/dyer-bot-rooms.json) and [occupied seat comparisons](../game/verification/arda-worlds/indigo/dyer-sight.json) use additional local fixtures. The records include both build identities and the limits of those tests.

### Switchback checks

[Cerulean Lift](../game/verification/arda-worlds/switchback/README.md) uses the legacy key `lisbon`. The two market pictures in `assets/worlds/lisbon/switchback.js` share the clinic mesh. The ceramic path in `hillside-quarter.js` follows all 24 original treads. The continuous walk surface rises 3.6 m. The upper camera gets its height from the square. A camera placed at zero elevation there would look into the terrace.

Use [the two-build setup](#pinwheel-checks) with Keel (`c2376ea6`) published in `.local-check/old` and Switchback in `.local-check/review`. Start Keel on 6101 and Switchback on 6103 with separate profiles. Use a fresh report directory. The browser checks use Chrome, Playwright and Pillow.

```powershell
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
$report = '.local-check/switchback-review'
dotnet build game/qa/BotNavigationChecks -c Release -o "$report/runner"
Copy-Item .local-check/review/PrismYard.Server.dll "$report/runner" -Force
$runner = "$report/runner/BotNavigationChecks.dll"
dotnet $runner --cerulean-return .local-check/review "$report/lift-return.json"
dotnet $runner --moving-sight lisbon .local-check/old .local-check/review "$report/sight.json"
python game/qa/pinwheel_check.py $old $new "$report/panels" --world lisbon
python game/qa/cerulean_stairs_check.py $old $new "$report/stairs.json"
python game/qa/cerulean_check.py $old $new "$report/equipment"
python game/qa/frontline_crossings_check.py $new $old "$report/crossings" --phase frames --both-sides --changed lisbon --include-unchanged
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
```

The three full lanes are x = 10.9, 13 and 15.1. The fourth probe at x = 15.65 deliberately meets the upper lamp at z = 17.43. It steps sideways 0.8 m to clear the post. Keep the entrance, railings and landing unchanged. The [paired room records](../game/verification/arda-worlds/switchback/cerulean-bot-rooms.json) and [depth comparisons](../game/verification/arda-worlds/switchback/cerulean-sight.json) came from additional local test fixtures and include both build identities.

### Keel checks

[Breakwater](../game/verification/arda-worlds/keel/README.md) uses the legacy key `harbor`. The paintings are part of the net loft mesh in `assets/worlds/harbor/keel.js`. The existing pressure gauge stays in front of the door. The other 23 map revisions and both directions of their crossing photographs must match.

Use the two-checkout setup in [Pinwheel checks](#pinwheel-checks) with Pinwheel (`867d8d64`) in `.local-check/old` and Keel in `.local-check/review`. Build the same runner against the published Keel server and use a fresh report directory. Run the two local builds with separate profiles on ports 6101 and 6103.

```powershell
$report = '.local-check/keel-review'
dotnet build game/qa/BotNavigationChecks -c Release -o "$report/runner"
$runner = "$report/runner/BotNavigationChecks.dll"
Copy-Item .local-check/review/PrismYard.Server.dll "$report/runner" -Force
dotnet $runner --breakwater-room-damage .local-check/old .local-check/review "$report/damage.json"
dotnet $runner --breakwater-return .local-check/review "$report/dock-return.json"
dotnet $runner --breakwater-sight .local-check/review "$report/dock-sight.json"
dotnet $runner --breakwater-encounters .local-check/review "$report/dock-rooms.json"
dotnet $runner --moving-sight harbor .local-check/old .local-check/review "$report/sight.json"
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
python game/qa/pinwheel_check.py $old $new "$report/loft" --world harbor
python game/qa/pinwheel_check.py $old $new "$report/locker"
python game/qa/frontline_crossings_check.py $new $old "$report/crossings" --phase frames --both-sides --changed harbor --include-unchanged
```

The fixed-start moving comparison checks the current two rosters. The older `--dock-sight` experiment requires the historical spawn relocation. Use `--include-unchanged` to save the other 46 pairs after their JPEG equality checks.

### Pinwheel checks

[Coil Market](../game/verification/arda-worlds/pinwheel/README.md) uses the legacy key `tokyo`. The ninth cover in `assets/frontlines.json` is the low return-locker edge. The server checks height here. Render it with `frontline-screen-6` and keep the older `frontline-screen-5` in place. The illustrations in `assets/worlds/tokyo/winder.js` sit on `frontline-screen-4`. The west envelope uses one fifth of the usual relief to preserve two grazing views. The tour reads the return locker at cover index 6.

Use the .NET 10 SDK, Python 3, Chrome, Playwright and Pillow for this comparison. From a separate checkout of Carbonleaf (`845ac011`), publish the server to the current checkout’s `.local-check/old`. Keep the two profiles separate as in [Loomlight](#loomlight-checks). In the current checkout run the following commands.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
$report = '.local-check/pinwheel-review'
dotnet build game/qa/BotNavigationChecks -c Release -o "$report/runner"
$runner = "$report/runner/BotNavigationChecks.dll"
Copy-Item .local-check/review/PrismYard.Server.dll "$report/runner" -Force
dotnet $runner --winder-damage .local-check/old .local-check/review "$report/damage.json"
dotnet $runner --coil-return .local-check/review "$report/coil-return.json"
dotnet $runner --coil-encounters .local-check/review "$report/coil-rooms.json"
dotnet $runner --coil-sight .local-check/review "$report/coil-sight.json"
dotnet $runner --moving-sight tokyo .local-check/old .local-check/review "$report/sight.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
```

Run Carbonleaf on 6101 and Pinwheel on 6103 in separate terminals. Compare both end prints at identical cameras, then check both directions, postcard labels, scenic mode and the restored approach. The final two tests exercise the shared button in the other two tours.

```powershell
$old = 'http://127.0.0.1:6101'
$new = 'http://127.0.0.1:6103'
python game/qa/pinwheel_check.py $old $new "$report/panels"
python game/qa/platform_tour_check.py $new "$report/platform"
python game/qa/ferry_tour_check.py $new "$report/ferry"
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
```

Run `python game/qa/pinwheel_angles.py game/verification/arda-worlds/pinwheel` to rebuild the [two groups of remaining shots](../game/verification/arda-worlds/pinwheel/remaining.json) from the saved damage records and target masks. This runs offline.

Before changing the panel depth, check the [five screen settings](../game/verification/arda-worlds/pinwheel/coil-index.json). At 800 × 450 the crouched A1 to standing C8 shot at index 96 and the crouched A8 duel at index 98 have only two and one target pixels respectively. The four blocked angles are the crouched **target** cases at index 96. Keep their stance distinction in the test.

### Carbonleaf checks

[Ink Junction](../game/verification/arda-worlds/carbonleaf/README.md) keeps the physical map and hit tests fixed. The press illustrations in `assets/worlds/melbourne/newsprint.js` fit inside the existing end boards. The shared `depot-renderer.js` changes all 24 revision hashes. In narrow landscape WebGL views, Ink Junction now samples `round(width × 23 / 10)` columns when the option is on. Other sectors retain the Loomlight rule. The portrait exception is applied in both client render paths.

Publish Loomlight (`02b47701`) from its own checkout to the current checkout’s `.local-check/old`. Publish Carbonleaf and make a fresh test directory in the current checkout. Start the two versions in separate terminals with distinct data paths as described under [Loomlight](#loomlight-checks). Use Loomlight on port 6101 and Carbonleaf on 6103. The Python browser tests use Playwright and Chrome.

```powershell
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
$report = '.local-check/carbonleaf-review'
dotnet build game/qa/BotNavigationChecks -c Release -o "$report/runner"
$runner = "$report/runner/BotNavigationChecks.dll"
dotnet $runner --ink-room-damage .local-check/old .local-check/review "$report/damage.json"
dotnet $runner --moving-sight melbourne .local-check/old .local-check/review "$report/ink-sight.json"
dotnet $runner --ink-return .local-check/review "$report/ink-return.json"
python -X utf8 game/qa/ink_sight_check.py http://127.0.0.1:6101 http://127.0.0.1:6103 "$report/damage.json" "$report/ink-sightlines.json"
python -X utf8 game/qa/small_screen_check.py http://127.0.0.1:6101 http://127.0.0.1:6103 "$report/panel" --carbonleaf
```

The first browser test joins recorded native damage to the actual spawn coordinates and replays 25 specific alignments. It checks the target after world and bystander depth testing, with a clear-depth control for each detail tier. The second compares the unaffected sectors, cached frames, resolution limits, settings persistence and rotation. The wide press views can differ in colour because the artwork changed. Keep the covered and uncovered actor masks separate from scene colour comparisons.

### Loomlight checks

[Small-screen comparison](../game/verification/arda-worlds/loomlight/README.md) uses Winder (`78b3beb9`) as the control. Use two independent checkouts and empty data directories. Run the first server in the Winder checkout, the second and the test in the Loomlight checkout. Use separate terminals and paths for the servers. The test needs Python Playwright and installed Chrome.

```powershell
python tools/run_local.py --port 6101 --data-dir .local-check/winder-data
python tools/run_local.py --port 6103 --data-dir .local-check/loomlight-data
python -X utf8 game/qa/small_screen_check.py http://127.0.0.1:6101 http://127.0.0.1:6103 .local-check/edge-review
```

The checkbox saves `arda.smallScreenSmoothing` independently of environment detail, footsteps and ambience. The logical canvas size controls eligibility. WebGL uses double height for geometry at widths up to 480 and heights up to 1,024. The client keeps native sampling in portrait on Ink Junction after [a lost target pixel](../game/verification/arda-worlds/loomlight/ink-pilot.json). Check both render calls and preserve the saved preference on rotation. Keep the height in the still-frame cache key. Check both live and cached output with smoothing on, off and after resizing. [Example report](../game/verification/arda-worlds/loomlight/smoothing.json) and [active match](../game/verification/arda-worlds/loomlight/practice.json). The browser test checks the setting, RGBA hashes and paired world pictures. The separate actor and timing studies use controlled poses and graphics readback.

### Winder checks

[Winder](../game/verification/arda-worlds/winder/README.md) adds cover 8 to the `tokyo` entry in `assets/frontlines.json`. The server traces the height of frontline cover. Keep this guard in that list. A regular map block would also stop shots above the guard. The mesh uses the same bounds and rotates a quarter-turn to follow the narrow edge.

Publish Brinefall (`35125850`) from a separate checkout into the current checkout’s `.local-check/old` directory. Use separate data directories for each local server. From the Winder repository root use a fresh report directory and the .NET 10 SDK.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$city = 'game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll'
$report = '.local-check/winder-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
Copy-Item .local-check/review/PrismYard.Server.dll (Split-Path $runner) -Force
dotnet $runner --winder-damage .local-check/old .local-check/review "$report/damage.json"
dotnet $runner --coil-sight .local-check/review "$report/coil-sight.json"
dotnet $city --frontlines .local-check/review "$report/routes.json"
dotnet $runner --moving-sight tokyo .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --coil-return .local-check/review "$report/coil-return.json"
dotnet $runner --coil-encounters .local-check/review "$report/coil-rooms.json"
dotnet $city --balance .local-check/old .local-check/review "$report/balance.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
```

The room check rejects new damage and interceptions. The paired check reads its output and requires precisely the six expected directions of aim for each shooter stance against crouched C2. To reproduce the paired pictures, run the published players in separate local profiles on 5082 and 5081. The scripts use Python 3 with Playwright, Chrome, NumPy and Pillow.

```powershell
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python -X utf8 game/qa/winder_check.py $old $new $report --damage "$report/damage.json"
python -X utf8 game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python -X utf8 game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python -X utf8 game/qa/frontline_replay_check.py .local-check/review --scratch "$report/replay" --world tokyo --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

The new rack guard stops the legacy +432 mm yaw and chord offsets +390 to +430 mm in 10 mm steps against crouched C2 from either A2 stance. Keep the +440 mm standing-to-crouched witness visible at 800 × 450. Compare the complete [seat and model evidence](../game/verification/arda-worlds/winder/edge-index.json) and the [close crossings](../game/verification/arda-worlds/winder/close.json).

### Brinefall checks

[Brinefall](../game/verification/arda-worlds/brinefall/README.md) keeps the original locker in place. The brine collector at (7.541, −17.0075) is a separate 0.2 × 0.265 × 1.85 m map solid. Its top and bottom bands belong inside that volume. The browser compares actor visibility with an opaque control of that exact size and checks the old two-sided gauge in the same run. Other dispatch screens retain their earlier panel designs.

Publish Dewpoint (`ae048e40`) from a separate checkout into the current checkout’s `.local-check/old` directory. From the Brinefall repository root use a fresh report directory and the .NET 10 SDK.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$city = 'game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll'
$report = '.local-check/brinefall-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
Copy-Item .local-check/review/PrismYard.Server.dll (Split-Path $runner) -Force
dotnet $runner --locker-room-damage .local-check/old .local-check/review "$report/damage.json"
dotnet $runner --saffron-room-damage .local-check/old .local-check/review "$report/legacy-damage.json"
dotnet $city --frontlines .local-check/review "$report/routes.json"
dotnet $runner --moving-sight saffron-tideworks .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --saffron-return .local-check/review "$report/saffron-return.json"
dotnet $runner --saffron-encounters .local-check/review "$report/saffron-rooms.json"
dotnet $city --balance .local-check/old .local-check/review "$report/balance.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
```

The occupied-room check rejects a new damaging angle, an interception or damage on any of the two selected directions. To reproduce the paired pictures, run the published players in separate local profiles on 5082 and 5081. The scripts use Python 3 with Playwright, Chrome, NumPy and Pillow.

```powershell
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python -X utf8 game/qa/saffron_vane_check.py $old $new $report --brinefall
python -X utf8 game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python -X utf8 game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python -X utf8 game/qa/frontline_replay_check.py .local-check/review --scratch "$report/replay" --world saffron-tideworks --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

The dense sweep covers 109 angles per stance combination, all seat pairs for two uniform rosters and all nine model combinations and duels on A4 ↔ C3. Each uniform roster must retain 692 hits. Check C8 to crouching A7 at 360 × 204 against the [six failed cases](../game/verification/arda-worlds/brinefall/rejected-240.json) and the new [screen measurements](../game/verification/arda-worlds/brinefall/trap-clearance.json). Both widths and every detail tier matter.

### Dewpoint checks

[Dewpoint](../game/verification/arda-worlds/dewpoint/README.md) adds a drain at the north end of Mist Gallery and 20 mm to the west side of the nursery screen. The map comparison accepts exactly the new gallery block at index 29. The browser check inserts that box before the four frontline solids and compares the extra strip separately. The old reference for other maps is unchanged.

Publish Errata (`f777ddea`) from a separate checkout into the current checkout’s `.local-check/old` directory. From the Dewpoint repository root use a fresh report directory and the .NET 10 SDK.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$city = 'game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll'
$report = '.local-check/dewpoint-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
Copy-Item .local-check/review/PrismYard.Server.dll (Split-Path $runner) -Force
dotnet $runner --reedline-room-damage .local-check/old .local-check/review "$report/damage.json"
dotnet $city --frontlines .local-check/review "$report/routes.json"
dotnet $runner --moving-sight reedline-conservatory .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --reedline-return .local-check/review "$report/reedline-return.json"
dotnet $runner --reedline-encounters .local-check/review "$report/reedline-rooms.json"
dotnet $city --balance .local-check/old .local-check/review "$report/balance.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
```

The occupied-room check rejects a new damaging angle, an interception or damage on any of the four selected directions. To reproduce the paired pictures, run the published players in separate local profiles on 5082 and 5081. The scripts use Python 3 with Playwright, Chrome, NumPy and Pillow.

```powershell
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python -X utf8 game/qa/reedline_power_check.py $old $new $report --dewpoint
python -X utf8 game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python -X utf8 game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python -X utf8 game/qa/frontline_replay_check.py .local-check/review --scratch "$report/replay" --world reedline-conservatory --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

Verify C4 ↔ A8 and A7 ↔ C6. The 55,808-angle Wayfinder sweep should leave 352 hits. Check actual recipients on both widths and keep the C1 to A7 witness visible. The [contact matrix](../game/verification/arda-worlds/dewpoint/exposed-approaches-races.json) uses Cyan rows and Amber columns. The two scripted relay runs and the races to deck marks use different paths. A repeat of the original scenic test can omit `--dewpoint` when checking two identical layouts.

### Errata checks

[Errata](../game/verification/arda-worlds/errata/README.md) keeps both old Cinder Library bookcases in their original world coordinates. `assets/worlds/cinder-library/errata.js` builds a south-facing frame inside each revised collision box. The optional sixth and seventh values of a cover view in `frontline-tour.js` fix the X and Z coordinates the visitor looks at. The north view and both door approaches remain in place.

Publish Counterfoil (`d5bae15c`) from a separate checkout into the current checkout’s `.local-check/old` directory. From the Errata repository root use a fresh report directory and the .NET 10 SDK.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$city = 'game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll'
$report = '.local-check/errata-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
Copy-Item .local-check/review/PrismYard.Server.dll (Split-Path $runner) -Force
dotnet $runner --cinder-room-damage .local-check/old .local-check/review "$report/damage.json"
dotnet $city --frontlines .local-check/review "$report/routes.json"
dotnet $runner --moving-sight cinder-library .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --cinder-return .local-check/review "$report/cinder-return.json"
dotnet $runner --cinder-encounters .local-check/review "$report/cinder-rooms.json"
dotnet $city --balance .local-check/old .local-check/review "$report/balance.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
```

The occupied-room check rejects a new damaging angle, an interception or damage on any of the four selected directions. To reproduce the paired pictures, run the published players in separate local profiles on 5082 and 5081. The scripts use Python 3 with Playwright, Chrome, NumPy and Pillow.

```powershell
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python -X utf8 game/qa/cinder_bookmark_check.py $old $new $report --errata
python -X utf8 game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python -X utf8 game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python -X utf8 game/qa/frontline_replay_check.py .local-check/review --scratch "$report/replay" --world cinder-library --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

For the four focus directions, test Amber 6 against Cyan 7 and 8, then reverse each shot. Use `--openings --suite folio` to include Cinder Library’s seat races. Preserve the separate A7 to C5 narrow-screen control. Its first standing sample at +324 mm still registers a hit with zero recipient pixels at 360 × 204.

### Counterfoil checks

[Salt Archive](../game/verification/arda-worlds/counterfoil/README.md) uses two wider collision boxes in `assets/frontlines.json`. The bindings in `assets/worlds/salt-archive/counterfoil.js` leave the existing drawer openings fixed in world space. In `frontline-tour.js`, the optional sixth field of a cover view pins its focus X independently of the centre of the wider solid.

Publish Selvage (`a34de242`) from a separate checkout into the current checkout’s `.local-check/old` directory. From the Counterfoil repository root, use a fresh report directory and the .NET 10 SDK.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$city = 'game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll'
$report = '.local-check/counterfoil-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
Copy-Item .local-check/review/PrismYard.Server.dll (Split-Path $runner) -Force
dotnet $runner --salt-room-damage .local-check/old .local-check/review "$report/damage.json"
dotnet $city --frontlines .local-check/review "$report/routes.json"
dotnet $runner --moving-sight salt-archive .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --salt-return .local-check/review "$report/salt-return.json"
dotnet $runner --salt-encounters .local-check/review "$report/salt-rooms.json"
dotnet $city --balance .local-check/old .local-check/review "$report/balance.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
```

The occupied-room check rejects a new damaging angle, an interception or damage on any of the three selected directions. To reproduce the paired pictures, run the published players in separate local profiles on 5082 and 5081. The scripts use Python 3 with Playwright, Chrome, NumPy and Pillow.

```powershell
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python -X utf8 game/qa/salt_register_check.py $old $new $report --counterfoil
python -X utf8 game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python -X utf8 game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python -X utf8 game/qa/frontline_replay_check.py .local-check/review --scratch "$report/replay" --world salt-archive --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

Keep the old observer pose in the tour. Inspect the wax seal, third punch and both red bindings. Compare actor masks to the baseline with only the solid east extensions added. See [the measured visibility cost](../game/verification/arda-worlds/counterfoil/visibility-cost.json).

### Selvage checks

[Selvage](../game/verification/arda-worlds/selvage/README.md) compares Dyer’s Cut with Newsprint (`a95e2c81`). Only the three masonry surfaces of the eastern terrace opt into `blocksPulse`. New walk surfaces still default to pass-through underneath, which keeps open walkways and upper rooms playable. The existing frontline slopes keep their previous behaviour. Both bot line of sight and the room’s damage check use the same height-aware trace.

For reproduction, publish Newsprint from a separate checkout into `.local-check/old` under the new checkout. Use fresh data directories and the two isolated test profiles described under Fenders. In a terminal at the new checkout root, prepare the candidate and check server geometry with .NET 10 SDK and Node.js.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$city = 'game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll'
$report = '.local-check/selvage-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
Copy-Item .local-check/review/PrismYard.Server.dll (Split-Path $runner) -Force
dotnet $runner --dyer-room-damage .local-check/old .local-check/review "$report/damage.json"
dotnet $city --frontlines .local-check/review "$report/routes.json"
dotnet $runner --moving-sight marrakesh .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --dyer-return .local-check/review "$report/dyer-return.json"
dotnet $runner --dyer-encounters .local-check/review "$report/dyer-rooms.json"
dotnet $city --houses .local-check/review
dotnet $city --balance .local-check/old .local-check/review "$report/balance.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
```

The damage harness rejects any surviving A7 to C3, A7 to C7 or A5 to C5 hit, including duels. It also rejects a new damaging angle or a change of victim. A separate control checks contact at half-height on both slopes, a side ray through the landing, a clear ray over the crest and both side lanes. A full comparison needs the baseline DLL when replaying baseline rooms. Use the same checkout for all the route fixtures.
For browser tests install Python 3, Playwright, Chrome, NumPy and Pillow. Run the Newsprint baseline on 5082 and Selvage on 5081 in the two isolated profiles. Use a fresh scratch directory so a tape from another revision cannot be reused.

```powershell
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python -X utf8 game/qa/dyer_census_check.py $old $new $report --selvage
python -X utf8 game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python -X utf8 game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python -X utf8 game/qa/frontline_replay_check.py .local-check/review --scratch "$report/replay" --world marrakesh --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

### Newsprint checks

[Newsprint](../game/verification/arda-worlds/newsprint/README.md) compares Ink Junction against Dripline (`7c8ba987`). The seventh collider is an 85 × 120 mm post, rendered as screen 4 with the long axis along Z. Screen 0 carries the poster and reader inside the original collider. For the camera reference, add only the post to the old scene. Retain the full before and after masks for both screen faces and the two sides of the post.

For reproduction, publish Dripline from a separate checkout into `.local-check/old` under the new checkout. Use fresh data directories and the two isolated test profiles described under Fenders. In a terminal at the new checkout root, prepare the candidate and check server geometry with .NET 10 SDK and Node.js.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$city = 'game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll'
$report = '.local-check/newsprint-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
Copy-Item .local-check/review/PrismYard.Server.dll (Split-Path $runner) -Force
dotnet $runner --ink-room-damage .local-check/old .local-check/review "$report/damage.json"
dotnet $city --frontlines .local-check/review "$report/routes.json"
dotnet $runner --moving-sight melbourne .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --ink-return .local-check/review "$report/ink-return.json"
dotnet $runner --ink-encounters .local-check/review "$report/ink-rooms.json"
dotnet $city --houses .local-check/review
dotnet $city --balance .local-check/old .local-check/review "$report/balance.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
```

Reject transfers, any new damaging samples and any remaining A6 to C6 damage. The mixed fixture varies the two models with standing bystanders. The duel removes the other fourteen players. Current combat remains possible in eight directions in the 109-angle grid. Use a separate runner with the corresponding server DLL for old encounter samples.

For browser tests install Python 3, Playwright, Chrome, NumPy and Pillow. Run the Dripline baseline on 5082 and Newsprint on 5081 in the two isolated profiles. Use a fresh scratch directory so a tape from another revision cannot be reused.

```powershell
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python -X utf8 game/qa/ink_press_check.py $old $new $report --newsprint
python -X utf8 game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python -X utf8 game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python -X utf8 game/qa/frontline_replay_check.py .local-check/review --scratch "$report/replay" --world melbourne --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

### Dripline checks

[Dripline evidence](../game/verification/arda-worlds/dripline/README.md) compares Rain Gardens with Waybill (`606d2258`). The fifth planter extends 45 mm south. Keep the nursery, the dish and the gauge in view. The camera comparison draws just that extension on the previous scene for the solid reference. The three rows of machine contacts have distinct colour IDs because several contacts share the same screen columns.

For reproduction, publish Waybill from a separate checkout into `.local-check/old` under the new checkout. Use fresh data directories and the two isolated test profiles described under Fenders. In a terminal at the new checkout root, prepare the candidate and check server geometry with .NET 10 SDK and Node.js.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$city = 'game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll'
$report = '.local-check/dripline-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
Copy-Item .local-check/review/PrismYard.Server.dll (Split-Path $runner) -Force
dotnet $runner --rain-room-damage .local-check/old .local-check/review "$report/damage.json"
dotnet $city --canopy-access .local-check/review "$report/access.json"
dotnet $runner --moving-sight rain-gardens .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --rain-return .local-check/review "$report/rain-return.json"
dotnet $runner --rain-encounters .local-check/review "$report/rain-rooms.json"
dotnet $city --houses .local-check/review
dotnet $city --balance .local-check/old .local-check/review "$report/balance.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
```

The damage command rejects any new damaging pose, offset or recipient, and rejects every residual interception. The historical Rosevault all-centre test remains separate. Six directed pairings in the 109-angle Rain Gardens test can still reach the intended target.

For browser tests install Python 3, Playwright, Chrome, NumPy and Pillow. Run the Waybill baseline on 5082 and Dripline on 5081 in the two isolated profiles. Use a fresh scratch directory so a tape from another revision cannot be reused.

```powershell
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python -X utf8 game/qa/rain_tray_check.py $old $new $report --dripline
python -X utf8 game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python -X utf8 game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python -X utf8 game/qa/frontline_replay_check.py .local-check/review --scratch "$report/replay" --world rain-gardens --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

### Waybill checks

The [Waybill evidence](../game/verification/arda-worlds/waybill/README.md) compares Rosevault against Fenders (`58026f66`). The two west extensions work together. The first closes a near-centre intercept. The second blocks the diagonal that would otherwise hit an invisible player. Use [the documented local launch](START-HERE.md) to play. No review dependencies are required to play.

For reproduction, publish Fenders from a separate checkout into `.local-check/old` under the new checkout. Use fresh data directories and the two isolated test profiles described under Fenders. In a terminal at the new checkout root, prepare the candidate and check server geometry with .NET 10 SDK and Node.js.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$city = 'game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll'
$report = '.local-check/waybill-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
Copy-Item .local-check/review/PrismYard.Server.dll (Split-Path $runner) -Force
dotnet $runner --waybill-damage .local-check/old .local-check/review "$report/waybill-damage.json"
dotnet $runner --rosevault-room-damage --west-approach .local-check/old .local-check/review "$report/west.json"
dotnet $runner --moving-sight yerevan .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --rosevault-return .local-check/review "$report/rosevault-return.json"
dotnet $runner --rosevault-encounters .local-check/review "$report/rosevault-rooms.json"
dotnet $city --houses .local-check/review
dotnet $city --balance .local-check/old .local-check/review "$report/balance.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
```

Run the all-centre test separately. It still exits 1. Inspect [the recorded failures](../game/verification/arda-worlds/waybill/damage.json) for the 456 remaining hits including the repeated model and roster controls. The eight uniform Wayfinder hits in [the 24-map survey](../game/verification/arda-worlds/waybill/survey.json) are a different sample.

```powershell
dotnet $runner --rosevault-room-damage .local-check/old .local-check/review "$report/damage.json"
```

For browser tests install Python 3, Playwright, Chrome, NumPy and Pillow. Run Fenders on 5082 and Waybill on 5081 in the two isolated profiles. Use a fresh scratch directory so a tape from another revision cannot be reused.

```powershell
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python -X utf8 game/qa/rosevault_signal_check.py $old $new $report --waybill
python -X utf8 game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python -X utf8 game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python -X utf8 game/qa/frontline_replay_check.py .local-check/review --scratch "$report/replay" --world yerevan --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

### Fenders checks

For the two test servers, give `tools/run_local.py` distinct `--data-dir` directories and use the corresponding `--port`. For a published server, set `ECONOMY_DB_PATH` to a fresh `economy.sqlite3` and `SOCIAL_DB_PATH` to a separate `social.json` in that server’s directory. The ranked store derives `economy.ranked.sqlite3` from the economy path. Use `Identity__Mail__Mode=Loopback` for the local test account. The waiting-room check now verifies that the signed-in profile can load its empty friends list before entering practice.

[Release evidence](../game/verification/arda-worlds/fenders/README.md) compares Breakwater and Switchyard with Slipcase (`29b711c`). Publish the Slipcase server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Fenders on 5081 with separate test profiles. From the Fenders repository root, use .NET 10 SDK, Node.js, Python 3, Playwright, Pillow, NumPy and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
dotnet test game/qa/BotNavigationChecks -c Release --no-build
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
Copy-Item .local-check/review/PrismYard.Server.dll (Split-Path $runner) -Force
$report = '.local-check/fenders-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
dotnet game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll --balance .local-check/old .local-check/review "$report/balance.json"
$city = 'game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll'
dotnet $city --frontlines .local-check/review "$report/routes.json"
dotnet $city --dispatch-access .local-check/old .local-check/review "$report/dispatch.json"
dotnet $city --canopy-access .local-check/review "$report/access.json"
dotnet $city --folio-access .local-check/review "$report/pier.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
foreach ($run in @(@('old','breakwater-earlier'),@('review','breakwater-rooms'))) {
    $pub = ".local-check/$($run[0])"
    $copy = "$report/$($run[1])-checker"
    New-Item -ItemType Directory -Path $copy | Out-Null
    Copy-Item "$(Split-Path $runner)/*" $copy -Recurse
    Copy-Item "$pub/PrismYard.Server.dll" $copy -Force
    dotnet "$copy/BotNavigationChecks.dll" --breakwater-encounters $pub "$report/$($run[1]).json"
}
$prior = "$report/breakwater-earlier-checker/BotNavigationChecks.dll"
dotnet $prior --breakwater-return .local-check/old "$report/earlier-return.json"
dotnet $runner --breakwater-return .local-check/review "$report/breakwater-return.json"
dotnet $prior --breakwater-sight .local-check/old "$report/earlier-sight.json"
dotnet $runner --breakwater-sight .local-check/review "$report/breakwater-sight.json"
dotnet $runner --moving-sight harbor .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --breakwater-room-damage .local-check/old .local-check/review "$report/damage.json"
dotnet $runner .local-check/review/wwwroot "$report/nav.json"
foreach ($suite in 'sightlines','saffron','relay','dispatch','signal') {
    dotnet $prior --openings --suite $suite .local-check/old "$report/$suite-base.json"
    dotnet $runner --openings --suite $suite "$report/$suite-base.json" "$report/$suite-races.json" .local-check/review "$report/nav.json"
}
dotnet $prior --openings .local-check/old "$report/base.json"
dotnet $runner --openings "$report/base.json" "$report/races.json" .local-check/review "$report/nav.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/frontline_render_check.py $new $old $report --mode fallback
python game/qa/ferry_banks_check.py $new $report
python game/qa/breakwater_patch_check.py $old $new $report --fenders
python game/qa/switchyard_shield_check.py $old $new "$report/shields"
python game/qa/switchyard_tram_check.py $old $new "$report/tram" --retained-bellcrank
python game/qa/rosevault_fallback_check.py $old $new "$report/fenders-repeat.json" --world harbor
python game/qa/parallax_exposure_check.py $new $report
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/fenders/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/fenders-bench --world harbor --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit --tape game/verification/arda-worlds/fenders/harbor.json.gz
```




Inspect [the life ring and net locker](../game/verification/arda-worlds/fenders/index.html) from both approaches. The chart, course pins and red camera pupil have separate colour masks. Both fenders must match their server boxes. Test the locker wall and the two narrow corners with standing and crouching actors.

[BreakwaterRoomDamage.cs](../game/qa/BotNavigationChecks/BreakwaterRoomDamage.cs) repeats C1→A8 and C2→A5 with nine ordered model pairs and after removing all fourteen bystanders. Compare [the actual recipients](../game/verification/arda-worlds/fenders/damage.json). The mixed and isolated fixtures should each report zero damage after the change. The denser uniform sweeps include C1→A5 as well. For the moving comparison use fixed starts. The historical `--dock-sight` command is specific to the earlier change to spawn positions.

### Slipcase checks

For the two test servers, give `tools/run_local.py` distinct `--data-dir` directories and use the corresponding `--port`. For a published server, set `ECONOMY_DB_PATH` to a fresh `economy.sqlite3` and `SOCIAL_DB_PATH` to a separate `social.json` in that server’s directory. The ranked store derives `economy.ranked.sqlite3` from the economy path. Use `Identity__Mail__Mode=Loopback` for the local test account. The waiting-room check now verifies that the signed-in profile can load its empty friends list before entering practice.

[Release evidence](../game/verification/arda-worlds/slipcase/README.md) compares Glaze Circuit and Switchyard with Shuttle (`38a6d1c`). Publish the Shuttle server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Slipcase on 5081 with separate test profiles. From the Slipcase repository root, use .NET 10 SDK, Node.js, Python 3, Playwright, Pillow, NumPy and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
dotnet test game/qa/BotNavigationChecks -c Release --no-build
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
Copy-Item .local-check/review/PrismYard.Server.dll (Split-Path $runner) -Force
$report = '.local-check/slipcase-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
dotnet game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll --balance .local-check/old .local-check/review "$report/balance.json"
$city = 'game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll'
dotnet $city --frontlines .local-check/review "$report/routes.json"
dotnet $city --dispatch-access .local-check/old .local-check/review "$report/dispatch.json"
dotnet $city --canopy-access .local-check/review "$report/access.json"
dotnet $city --folio-access .local-check/review "$report/pier.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
foreach ($run in @(@('old','glaze-earlier'),@('review','glaze-rooms'))) {
    $pub = ".local-check/$($run[0])"
    $copy = "$report/$($run[1])-checker"
    New-Item -ItemType Directory -Path $copy | Out-Null
    Copy-Item "$(Split-Path $runner)/*" $copy -Recurse
    Copy-Item "$pub/PrismYard.Server.dll" $copy -Force
    dotnet "$copy/BotNavigationChecks.dll" --glaze-encounters $pub "$report/$($run[1]).json"
}
$prior = "$report/glaze-earlier-checker/BotNavigationChecks.dll"
dotnet $prior --glaze-return .local-check/old "$report/earlier-return.json"
dotnet $runner --glaze-return .local-check/review "$report/glaze-return.json"
dotnet $runner --moving-sight seoul .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --glaze-west-damage .local-check/old .local-check/review "$report/west.json"
dotnet $runner --glaze-room-damage .local-check/old .local-check/review "$report/damage.json"
dotnet $runner .local-check/review/wwwroot "$report/nav.json"
foreach ($suite in 'sightlines','saffron','relay','dispatch','signal') {
    dotnet $prior --openings --suite $suite .local-check/old "$report/$suite-base.json"
    dotnet $runner --openings --suite $suite "$report/$suite-base.json" "$report/$suite-races.json" .local-check/review "$report/nav.json"
}
dotnet $prior --openings .local-check/old "$report/base.json"
dotnet $runner --openings "$report/base.json" "$report/races.json" .local-check/review "$report/nav.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/frontline_render_check.py $new $old $report --mode fallback
python game/qa/ferry_banks_check.py $new $report
python game/qa/glaze_check.py $old $new $report --slipcase
python game/qa/switchyard_shield_check.py $old $new "$report/shields"
python game/qa/switchyard_tram_check.py $old $new "$report/tram" --retained-bellcrank
python game/qa/rosevault_fallback_check.py $old $new "$report/shuttle-repeat.json" --world seoul
python game/qa/parallax_exposure_check.py $new $report
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/slipcase/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/slipcase-bench --world seoul --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit --tape game/verification/arda-worlds/slipcase/seoul.json.gz
```



Inspect [the seed vault and inspection gate](../game/verification/arda-worlds/slipcase/index.html) at both zooms in WebGL and Canvas. Check the green leaves and three packets on one side, the barcode and red beam on the other. The hall and west passes have separate sets of seven colour IDs. Actor silhouettes must match the three added plain boxes. The house preview must load all 11 cover pieces with no unknown materials.

[GlazeRoomDamage.cs](../game/qa/BotNavigationChecks/GlazeRoomDamage.cs) retains the three earlier lines and adds a western replay. Compare [the four western lines](../game/verification/arda-worlds/slipcase/west.json) in a full room and with only the original shooter and target left. Across both [the earlier hall replay](../game/verification/arda-worlds/slipcase/damage.json) and this test, no fixture should report a damaging sample on Slipcase. The [24-world survey](../game/verification/arda-worlds/slipcase/survey.json) uses fewer offsets.

### Shuttle checks

For the two test servers, give `tools/run_local.py` distinct `--data-dir` directories and use the corresponding `--port`. For a published server, set `ECONOMY_DB_PATH` to a fresh `economy.sqlite3` and `SOCIAL_DB_PATH` to a separate `social.json` in that server’s directory. The ranked store derives `economy.ranked.sqlite3` from the economy path. Use `Identity__Mail__Mode=Loopback` for the local test account. The waiting-room check now verifies that the signed-in profile can load its empty friends list before entering practice.

[Release evidence](../game/verification/arda-worlds/shuttle/README.md) compares Glaze Circuit and Switchyard with Bellcrank (`68ed105`). Publish the Bellcrank server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Shuttle on 5081 with separate test profiles. From the Shuttle repository root, use .NET 10 SDK, Node.js, Python 3, Playwright, Pillow, NumPy and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
dotnet test game/qa/BotNavigationChecks -c Release --no-build
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
Copy-Item .local-check/review/PrismYard.Server.dll (Split-Path $runner) -Force
$report = '.local-check/shuttle-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
dotnet game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll --balance .local-check/old .local-check/review "$report/balance.json"
$city = 'game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll'
dotnet $city --frontlines .local-check/review "$report/routes.json"
dotnet $city --dispatch-access .local-check/old .local-check/review "$report/dispatch.json"
dotnet $city --canopy-access .local-check/review "$report/access.json"
dotnet $city --folio-access .local-check/review "$report/pier.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
foreach ($run in @(@('old','glaze-earlier'),@('review','glaze-rooms'))) {
    $pub = ".local-check/$($run[0])"
    $copy = "$report/$($run[1])-checker"
    New-Item -ItemType Directory -Path $copy | Out-Null
    Copy-Item "$(Split-Path $runner)/*" $copy -Recurse
    Copy-Item "$pub/PrismYard.Server.dll" $copy -Force
    dotnet "$copy/BotNavigationChecks.dll" --glaze-encounters $pub "$report/$($run[1]).json"
}
$prior = "$report/glaze-earlier-checker/BotNavigationChecks.dll"
dotnet $prior --glaze-return .local-check/old "$report/earlier-return.json"
dotnet $runner --glaze-return .local-check/review "$report/glaze-return.json"
dotnet $runner --moving-sight seoul .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --glaze-room-damage .local-check/old .local-check/review "$report/damage.json"
dotnet $runner .local-check/review/wwwroot "$report/nav.json"
foreach ($suite in 'sightlines','saffron','relay','dispatch','signal') {
    dotnet $prior --openings --suite $suite .local-check/old "$report/$suite-base.json"
    dotnet $runner --openings --suite $suite "$report/$suite-base.json" "$report/$suite-races.json" .local-check/review "$report/nav.json"
}
dotnet $prior --openings .local-check/old "$report/base.json"
dotnet $runner --openings "$report/base.json" "$report/races.json" .local-check/review "$report/nav.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/frontline_render_check.py $new $old $report --mode fallback
python game/qa/ferry_banks_check.py $new $report
python game/qa/glaze_check.py $old $new $report --shuttle
python game/qa/switchyard_shield_check.py $old $new "$report/shields"
python game/qa/switchyard_tram_check.py $old $new "$report/tram" --retained-bellcrank
python game/qa/rosevault_fallback_check.py $old $new "$report/shuttle-repeat.json" --world seoul
python game/qa/parallax_exposure_check.py $new $report
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/shuttle/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/shuttle-bench --world seoul --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit --tape game/verification/arda-worlds/shuttle/seoul.json.gz
```


Inspect [both kiln faces](../game/verification/arda-worlds/shuttle/index.html) in WebGL and Canvas. The 36 actor placements must match plain cover at all three detail levels. Check that the white courier, both plants and the two red crosses remain visible in their own masks. Use the archived residential preview on a separate port to check the same fittings in the house layout.

[GlazeRoomDamage.cs](../game/qa/BotNavigationChecks/GlazeRoomDamage.cs) uses [the shared occupied-room replay](../game/qa/BotNavigationChecks/OccupiedOpeningDamage.cs). Compare the actual victim and points lost with Bellcrank. For the three focal lanes repeat the original coordinates with the intervening seat empty. Both mixed-roster fixtures should finish with zero damaging shots. The two uniform rosters still have 144 each. The separate [24-map survey](../game/verification/arda-worlds/shuttle/survey.json) samples fewer offsets. Its [remaining Glaze Circuit angles](../game/verification/arda-worlds/shuttle/edges.json) are the starting point for GLAZE-WEST.

### Bellcrank checks

For the two test servers, give `tools/run_local.py` distinct `--data-dir` directories and use the corresponding `--port`. For a published server, set `ECONOMY_DB_PATH` to a fresh `economy.sqlite3` and `SOCIAL_DB_PATH` to a separate `social.json` in that server’s directory. The ranked store derives `economy.ranked.sqlite3` from the economy path. Use `Identity__Mail__Mode=Loopback` for the local test account. The waiting-room check now verifies that the signed-in profile can load its empty friends list before entering practice.

[Release evidence](../game/verification/arda-worlds/bellcrank/README.md) compares Switchyard and Rosevault with Conductor (`67346b9`). Publish the Conductor server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Bellcrank on 5081 with separate test profiles. From the Bellcrank repository root, use .NET 10 SDK, Node.js, Python 3, Playwright, Pillow, NumPy and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
dotnet test game/qa/BotNavigationChecks -c Release --no-build
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
Copy-Item .local-check/review/PrismYard.Server.dll (Split-Path $runner) -Force
$report = '.local-check/bellcrank-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
dotnet game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll --balance .local-check/old .local-check/review "$report/balance.json"
$city = 'game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll'
dotnet $city --frontlines .local-check/review "$report/routes.json"
dotnet $city --dispatch-access .local-check/old .local-check/review "$report/dispatch.json"
dotnet $city --canopy-access .local-check/review "$report/access.json"
dotnet $city --folio-access .local-check/review "$report/pier.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
foreach ($run in @(@('old','switchyard-earlier'),@('review','switchyard-rooms'))) {
    $pub = ".local-check/$($run[0])"
    $copy = "$report/$($run[1])-checker"
    New-Item -ItemType Directory -Path $copy | Out-Null
    Copy-Item "$(Split-Path $runner)/*" $copy -Recurse
    Copy-Item "$pub/PrismYard.Server.dll" $copy -Force
    dotnet "$copy/BotNavigationChecks.dll" --switchyard-encounters $pub "$report/$($run[1]).json"
}
$prior = "$report/switchyard-earlier-checker/BotNavigationChecks.dll"
dotnet $prior --switchyard-return --sheltered .local-check/old "$report/earlier-return.json"
dotnet $runner --switchyard-return --sheltered .local-check/review "$report/switchyard-return.json"
dotnet $prior --switchyard-sight .local-check/old "$report/earlier-sight.json"
dotnet $runner --switchyard-sight .local-check/review "$report/switchyard-sight.json"
dotnet $runner --moving-sight depot .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --switchyard-room-damage .local-check/old .local-check/review "$report/damage.json"
dotnet $runner .local-check/review/wwwroot "$report/nav.json"
foreach ($suite in 'saffron','relay','dispatch','signal') {
    dotnet $prior --openings --suite $suite .local-check/old "$report/$suite-base.json"
    dotnet $runner --openings --suite $suite "$report/$suite-base.json" "$report/$suite-races.json" .local-check/review "$report/nav.json"
}
dotnet $prior --openings .local-check/old "$report/base.json"
dotnet $runner --openings "$report/base.json" "$report/races.json" .local-check/review "$report/nav.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/frontline_render_check.py $new $old $report --mode fallback
python game/qa/ferry_banks_check.py $new $report
python game/qa/switchyard_tram_check.py $old $new $report --bellcrank
python game/qa/switchyard_shield_check.py $old $new "$report/shields" --bellcrank
python game/qa/rosevault_signal_check.py $old $new "$report/station" --retained
python game/qa/rosevault_fallback_check.py $old $new "$report/bellcrank-repeat.json" --world depot
python game/qa/parallax_exposure_check.py $new $report
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/bellcrank/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/bellcrank-bench --world depot --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit --tape game/verification/arda-worlds/bellcrank/depot.json.gz
```

Inspect the [west cabinet controls](../game/verification/arda-worlds/bellcrank/bellcrank.json). The original cab-edge actor would intersect the new steel housing. Both builds now project that ray to x = −8.085 m, preserving the original camera and bearing. Compare the real casing against a solid box on the old scene. All 36 actor placements should match the box at all three detail levels. The original scene without the box can lose silhouette only where the box accounts for it.

[Occupied-room damage](../game/verification/arda-worlds/bellcrank/damage.json) should fall from 4,656 to 3,512 across the three rosters. Inspect the actual victim and points lost. A4↔C4 should have no hits. C5↔A5 remains open. The separate [24-map survey](../game/verification/arda-worlds/bellcrank/survey.json) uses fewer offsets and a uniform Wayfinder roster. Keep its counts separate from the denser Switchyard measurement.

### Conductor checks

For the two test servers, give `tools/run_local.py` distinct `--data-dir` directories and use the corresponding `--port`. For a published server, set `ECONOMY_DB_PATH` to a fresh `economy.sqlite3` and `SOCIAL_DB_PATH` to a separate `social.json` in that server’s directory. The ranked store derives `economy.ranked.sqlite3` from the economy path. Use `Identity__Mail__Mode=Loopback` for the local test account. The waiting-room check now verifies that the signed-in profile can load its empty friends list before entering practice.

[Release evidence](../game/verification/arda-worlds/conductor/README.md) compares Rosevault and Switchyard with Lockplate (`f613547`). Publish the Lockplate server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Conductor on 5081 with separate test profiles. From the Conductor repository root, use .NET 10 SDK, Node.js, Python 3, Playwright, Pillow, NumPy and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
dotnet test game/qa/BotNavigationChecks -c Release --no-build
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
Copy-Item .local-check/review/PrismYard.Server.dll (Split-Path $runner) -Force
$report = '.local-check/conductor-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
dotnet game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll --balance .local-check/old .local-check/review "$report/balance.json"
$city = 'game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll'
dotnet $city --frontlines .local-check/review "$report/routes.json"
dotnet $city --dispatch-access .local-check/old .local-check/review "$report/dispatch.json"
dotnet $city --canopy-access .local-check/review "$report/access.json"
dotnet $city --folio-access .local-check/review "$report/pier.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
foreach ($run in @(@('old','rosevault-earlier'),@('review','rosevault-rooms'))) {
    $pub = ".local-check/$($run[0])"
    $copy = "$report/$($run[1])-checker"
    New-Item -ItemType Directory -Path $copy | Out-Null
    Copy-Item "$(Split-Path $runner)/*" $copy -Recurse
    Copy-Item "$pub/PrismYard.Server.dll" $copy -Force
    dotnet "$copy/BotNavigationChecks.dll" --rosevault-encounters $pub "$report/$($run[1]).json"
}
$prior = "$report/rosevault-earlier-checker/BotNavigationChecks.dll"
dotnet $prior --rosevault-return .local-check/old "$report/earlier-return.json"
dotnet $runner --rosevault-return .local-check/review "$report/rosevault-return.json"
dotnet $runner --moving-sight yerevan .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --rosevault-room-damage --west-approach .local-check/old .local-check/review "$report/damage.json"
dotnet $runner .local-check/review/wwwroot "$report/nav.json"
foreach ($suite in 'saffron','relay','dispatch','signal') {
    dotnet $prior --openings --suite $suite .local-check/old "$report/$suite-base.json"
    dotnet $runner --openings --suite $suite "$report/$suite-base.json" "$report/$suite-races.json" .local-check/review "$report/nav.json"
}
dotnet $prior --openings .local-check/old "$report/base.json"
dotnet $runner --openings "$report/base.json" "$report/races.json" .local-check/review "$report/nav.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/frontline_render_check.py $new $old $report --mode fallback
python game/qa/ferry_banks_check.py $new $report
python game/qa/rosevault_signal_check.py $old $new $report --conductor
python game/qa/switchyard_shield_check.py $old $new "$report/shields"
python game/qa/switchyard_tram_check.py $old $new "$report/yard" --retained
python game/qa/rosevault_fallback_check.py $old $new "$report/conductor-repeat.json" --world yerevan
python game/qa/parallax_exposure_check.py $new $report
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/conductor/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/conductor-bench --world yerevan --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit --tape game/verification/arda-worlds/conductor/rosevault.json.gz
```

[RosevaultRoomDamage.cs](../game/qa/BotNavigationChecks/RosevaultRoomDamage.cs) uses [the common occupied-room fixture](../game/qa/BotNavigationChecks/RoomDamageReplay.cs). The command above tests west-approach cover. It rejects a new or transferred hit anywhere and requires the three west lines to stay clear. The 32,976 shots per release include 720 controls with standing, crouching, moved or absent amber 3. C1 and C5 are the only permitted existing centre cases in this mode. Run the strict test separately to check the unresolved centre shots.

```powershell
dotnet $runner --rosevault-room-damage .local-check/old .local-check/review "$report/strict-centre.json"
```

The strict invocation currently writes the report and exits 1. [The remaining 456 damaging samples](../game/verification/arda-worlds/conductor/damage.json) cover the repeated model and posture trials, including eight centre interceptions for each uniform roster. The [matched photographs](../game/verification/arda-worlds/conductor/west-photos.json) show the west sightlines at the actual yaw. The [signed walk](../game/verification/arda-worlds/conductor/clearance.json) runs directly through the proposed centre barrier. Keep the original clearance and track checks.

### Lockplate checks

For the two test servers, give `tools/run_local.py` distinct `--data-dir` directories and use the corresponding `--port`. For a published server, set `ECONOMY_DB_PATH` to a fresh `economy.sqlite3` and `SOCIAL_DB_PATH` to a separate `social.json` in that server’s directory. The ranked store derives `economy.ranked.sqlite3` from the economy path. Use `Identity__Mail__Mode=Loopback` for the local test account. The waiting-room check now verifies that the signed-in profile can load its empty friends list before entering practice.

[Release evidence](../game/verification/arda-worlds/lockplate/README.md) compares Switchyard and Saffron Tideworks with Telltale (`1aaf8c9`). Publish the Telltale server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Lockplate on 5081 with separate test profiles. From the Lockplate repository root, use .NET 10 SDK, Node.js, Python 3, Playwright, Pillow, NumPy and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
dotnet test game/qa/BotNavigationChecks -c Release --no-build
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
Copy-Item .local-check/review/PrismYard.Server.dll (Split-Path $runner) -Force
$report = '.local-check/lockplate-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
dotnet game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll --balance .local-check/old .local-check/review "$report/balance.json"
$city = 'game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll'
dotnet $city --frontlines .local-check/review "$report/routes.json"
dotnet $city --dispatch-access .local-check/old .local-check/review "$report/dispatch.json"
dotnet $city --canopy-access .local-check/review "$report/access.json"
dotnet $city --folio-access .local-check/review "$report/pier.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
foreach ($run in @(@('old','switchyard-earlier'),@('review','switchyard-rooms'))) {
    $pub = ".local-check/$($run[0])"
    $copy = "$report/$($run[1])-checker"
    New-Item -ItemType Directory -Path $copy | Out-Null
    Copy-Item "$(Split-Path $runner)/*" $copy -Recurse
    Copy-Item "$pub/PrismYard.Server.dll" $copy -Force
    dotnet "$copy/BotNavigationChecks.dll" --switchyard-encounters $pub "$report/$($run[1]).json"
}
$prior = "$report/switchyard-earlier-checker/BotNavigationChecks.dll"
dotnet $prior --switchyard-return --sheltered .local-check/old "$report/earlier-return.json"
dotnet $runner --switchyard-return --sheltered .local-check/review "$report/switchyard-return.json"
dotnet $prior --switchyard-sight .local-check/old "$report/earlier-sight.json"
dotnet $runner --switchyard-sight .local-check/review "$report/switchyard-sight.json"
dotnet $runner --moving-sight depot .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --switchyard-room-damage .local-check/old .local-check/review "$report/damage.json"
dotnet $runner .local-check/review/wwwroot "$report/nav.json"
foreach ($suite in 'saffron','relay','dispatch','signal') {
    dotnet $prior --openings --suite $suite .local-check/old "$report/$suite-base.json"
    dotnet $runner --openings --suite $suite "$report/$suite-base.json" "$report/$suite-races.json" .local-check/review "$report/nav.json"
}
dotnet $prior --openings .local-check/old "$report/base.json"
dotnet $runner --openings "$report/base.json" "$report/races.json" .local-check/review "$report/nav.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/frontline_render_check.py $new $old $report --mode fallback
python game/qa/ferry_banks_check.py $new $report
python game/qa/switchyard_tram_check.py $old $new $report --lockplate
python game/qa/switchyard_shield_check.py $old $new "$report/shields" --lockplate
python game/qa/saffron_vane_check.py $old $new "$report/gauge" --retained
python game/qa/rosevault_fallback_check.py $old $new "$report/lockplate-repeat.json" --world depot
python game/qa/parallax_exposure_check.py $new $report
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/lockplate/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/lockplate-bench --world depot --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit --tape game/verification/arda-worlds/lockplate/depot.json.gz
```

[SwitchyardRoomDamage.cs](../game/qa/BotNavigationChecks/SwitchyardRoomDamage.cs) runs two 55,808-shot rosters and 31,392 mixed corner shots per build. A hit that changes victim counts as a new damaging sample. The 109 aim samples include 17 legacy target-plane offsets, 90 chord offsets and two near-tangent controls. The comparison fails on any new damaging tuple. Check [the counts](../game/verification/arda-worlds/lockplate/damage.json) too, since comparing a build with itself can pass without closing the old angles.

[The tram views](../game/qa/switchyard_tram_check.py) use seven distinct IDs for the manual switch, machine reader and post. Both old and new builds must have the tide gauge for the retained check. The old publication must precede the three new Switchyard objects. [The separate 24-map survey](../game/verification/arda-worlds/lockplate/survey.json) checks full rooms. Its two centre counters distinguish the selected opponent from an intervening player. The [Rosevault controls](../game/verification/arda-worlds/lockplate/rosevault.json) repeat that case with amber 3 present or absent.

### Telltale checks

For the two test servers, give `tools/run_local.py` distinct `--data-dir` directories and use the corresponding `--port`. For a published server, set `ECONOMY_DB_PATH` to a fresh `economy.sqlite3` and `SOCIAL_DB_PATH` to a separate `social.json` in that server’s directory. The ranked store derives `economy.ranked.sqlite3` from the economy path. Use `Identity__Mail__Mode=Loopback` for the local test account. The waiting-room check now verifies that the signed-in profile can load its empty friends list before entering practice.

[Release evidence](../game/verification/arda-worlds/telltale/README.md) compares Saffron Tideworks and Kestrel Cableway with Windbreak (`bc41a53`). Publish the Windbreak server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Telltale on 5081 with separate test profiles. From the Telltale repository root, use .NET 10 SDK, Node.js, Python 3, Playwright, Pillow, NumPy and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
dotnet test game/qa/BotNavigationChecks -c Release --no-build
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
Copy-Item .local-check/review/PrismYard.Server.dll (Split-Path $runner) -Force
$report = '.local-check/telltale-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
dotnet game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll --balance .local-check/old .local-check/review "$report/balance.json"
$city = 'game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll'
dotnet $city --frontlines .local-check/review "$report/routes.json"
dotnet $city --dispatch-access .local-check/old .local-check/review "$report/dispatch.json"
dotnet $city --canopy-access .local-check/review "$report/access.json"
dotnet $city --folio-access .local-check/review "$report/pier.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
foreach ($run in @(@('old','saffron-earlier'),@('review','saffron-rooms'))) {
    $pub = ".local-check/$($run[0])"
    $copy = "$report/$($run[1])-checker"
    New-Item -ItemType Directory -Path $copy | Out-Null
    Copy-Item "$(Split-Path $runner)/*" $copy -Recurse
    Copy-Item "$pub/PrismYard.Server.dll" $copy -Force
    dotnet "$copy/BotNavigationChecks.dll" --saffron-encounters $pub "$report/$($run[1]).json"
}
$prior = "$report/saffron-earlier-checker/BotNavigationChecks.dll"
dotnet $prior --saffron-return .local-check/old "$report/earlier-return.json"
dotnet $runner --saffron-return .local-check/review "$report/saffron-return.json"
dotnet $runner --moving-sight saffron-tideworks .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --saffron-room-damage .local-check/old .local-check/review "$report/damage.json"
dotnet $runner .local-check/review/wwwroot "$report/nav.json"
foreach ($suite in 'saffron','relay','dispatch','signal') {
    dotnet $prior --openings --suite $suite .local-check/old "$report/$suite-base.json"
    dotnet $runner --openings --suite $suite "$report/$suite-base.json" "$report/$suite-races.json" .local-check/review "$report/nav.json"
}
dotnet $prior --openings .local-check/old "$report/base.json"
dotnet $runner --openings "$report/base.json" "$report/races.json" .local-check/review "$report/nav.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/frontline_render_check.py $new $old $report --mode fallback
python game/qa/ferry_banks_check.py $new $report
python game/qa/saffron_vane_check.py $old $new $report --telltale
python game/qa/kestrel_lamp_check.py $old $new "$report/cableway" --retained
python game/qa/rosevault_fallback_check.py $old $new "$report/telltale-repeat.json" --world saffron-tideworks
python game/qa/parallax_exposure_check.py $new $report
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/telltale/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/telltale-bench --world saffron-tideworks --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit --tape game/verification/arda-worlds/telltale/saffron-tideworks.json.gz
```

[SaffronRoomDamage.cs](../game/qa/BotNavigationChecks/SaffronRoomDamage.cs) checks 72 shots between cyan 7 and amber 6, pairing three character heights in both directions and four stances. The separate uniform-model checks use 128 directions, 17 offsets, four stances and three full rosters. The checker fails on a new damaging sample or a damaging centre shot in the candidate. Expect a nonzero exit if Windbreak is used on both sides. To measure the [ramp fixture](../game/qa/BotNavigationChecks/SaffronReturn.cs), fire along the quay through the two ends of the gauge and walk both clear paths beside it. At the west face the ramp raises the player’s torso above the casing.

[The camera test](../game/qa/saffron_vane_check.py) uses a separate ID pass for the dial, lock, scales and reader so the rest of the yard retains its original seven IDs. The old scene plus one solid block supplies the depth reference. Use `--retained` in [the Kestrel check](../game/qa/kestrel_lamp_check.py) when both publications already include the three end plates. The older `--windbreak` flag compares a map without plates to one with them.

### Windbreak checks

For the two test servers, give `tools/run_local.py` distinct `--data-dir` directories and use the corresponding `--port`. For a published server, set `ECONOMY_DB_PATH` to a fresh `economy.sqlite3` and `SOCIAL_DB_PATH` to a separate `social.json` in that server’s directory. The ranked store derives `economy.ranked.sqlite3` from the economy path. Use `Identity__Mail__Mode=Loopback` for the local test account. The waiting-room check now verifies that the signed-in profile can load its empty friends list before entering practice.

[Release evidence](../game/verification/arda-worlds/windbreak/README.md) compares Kestrel Cableway and Parallax with Baffle (`927b74a`). Publish the Baffle server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Windbreak on 5081 with separate test profiles. From the Windbreak repository root, use .NET 10 SDK, Node.js, Python 3, Playwright, Pillow, NumPy and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
dotnet test game/qa/BotNavigationChecks -c Release --no-build
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
Copy-Item .local-check/review/PrismYard.Server.dll (Split-Path $runner) -Force
$report = '.local-check/windbreak-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
dotnet game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll --balance .local-check/old .local-check/review "$report/balance.json"
$city = 'game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll'
dotnet $city --frontlines .local-check/review "$report/routes.json"
dotnet $city --dispatch-access .local-check/old .local-check/review "$report/dispatch.json"
dotnet $city --canopy-access .local-check/review "$report/access.json"
dotnet $city --folio-access .local-check/review "$report/pier.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
foreach ($run in @(@('old','kestrel-earlier'),@('review','kestrel-rooms'))) {
    $pub = ".local-check/$($run[0])"
    $copy = "$report/$($run[1])-checker"
    New-Item -ItemType Directory -Path $copy | Out-Null
    Copy-Item "$(Split-Path $runner)/*" $copy -Recurse
    Copy-Item "$pub/PrismYard.Server.dll" $copy -Force
    dotnet "$copy/BotNavigationChecks.dll" --kestrel-encounters $pub "$report/$($run[1]).json"
}
$prior = "$report/kestrel-earlier-checker/BotNavigationChecks.dll"
dotnet $prior --kestrel-return .local-check/old "$report/earlier-return.json"
dotnet $runner --kestrel-return .local-check/review "$report/kestrel-return.json"
dotnet $runner --moving-sight kestrel-cableway .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --kestrel-room-damage .local-check/old .local-check/review "$report/damage.json"
dotnet $runner .local-check/review/wwwroot "$report/nav.json"
foreach ($suite in 'relay','dispatch','signal') {
    dotnet $prior --openings --suite $suite .local-check/old "$report/$suite-base.json"
    dotnet $runner --openings --suite $suite "$report/$suite-base.json" "$report/$suite-races.json" .local-check/review "$report/nav.json"
}
dotnet $prior --openings .local-check/old "$report/base.json"
dotnet $runner --openings "$report/base.json" "$report/races.json" .local-check/review "$report/nav.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/frontline_render_check.py $new $old $report --mode fallback
python game/qa/ferry_banks_check.py $new $report
python game/qa/kestrel_lamp_check.py $old $new $report --windbreak
python game/qa/parallax_sweep_check.py $old $new "$report/receiver" --baffle
python game/qa/rosevault_fallback_check.py $old $new "$report/windbreak-repeat.json" --world kestrel-cableway
python game/qa/parallax_exposure_check.py $new $report
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/windbreak/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/windbreak-bench --world kestrel-cableway --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit --tape game/verification/arda-worlds/windbreak/kestrel-cableway.json.gz
```

Use [the occupied-room test](../game/qa/BotNavigationChecks/KestrelRoomDamage.cs) to check all 16 starting positions, both firing directions and all four stance combinations. It restores the roster between shots. The 109 horizontal samples include two different ways to aim at an offset, so the hit counts describe this grid only. Compare victim IDs and the set of newly damaging samples. The separate [moving test](../game/verification/arda-worlds/windbreak/sight.json) covers six seconds at 60 Hz.

[The end plate check](../game/qa/kestrel_lamp_check.py) checks three appended boxes and keeps the existing cameras. The depth comparison uses the previous scene with all three opaque boxes. An extra snow bank at the foot of each short plate used to hide four boot pixels outside the box. Keep the original banks. Capture all 24 maps when shared assets change. A new map revision alone does not prove a layout change.

### Baffle checks

For the two test servers, give `tools/run_local.py` distinct `--data-dir` directories and use the corresponding `--port`. For a published server, set `ECONOMY_DB_PATH` to a fresh `economy.sqlite3` and `SOCIAL_DB_PATH` to a separate `social.json` in that server’s directory. The ranked store derives `economy.ranked.sqlite3` from the economy path. Use `Identity__Mail__Mode=Loopback` for the local test account. The waiting-room check now verifies that the signed-in profile can load its empty friends list before entering practice.

[Release evidence](../game/verification/arda-worlds/baffle/README.md) compares Parallax and Rime Ferry with Boom (`f5dd86f`). Publish the Boom server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Baffle on 5081 with separate test profiles. From the Baffle repository root, use .NET 10 SDK, Node.js, Python 3, Playwright, Pillow, NumPy and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
dotnet test game/qa/BotNavigationChecks -c Release --no-build
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
Copy-Item .local-check/review/PrismYard.Server.dll (Split-Path $runner) -Force
$report = '.local-check/baffle-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
dotnet game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll --balance .local-check/old .local-check/review "$report/balance.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
foreach ($run in @(@('old','parallax-earlier'),@('review','parallax-rooms'))) {
    $pub = ".local-check/$($run[0])"
    $copy = "$report/$($run[1])-checker"
    New-Item -ItemType Directory -Path $copy | Out-Null
    Copy-Item "$(Split-Path $runner)/*" $copy -Recurse
    Copy-Item "$pub/PrismYard.Server.dll" $copy -Force
    dotnet "$copy/BotNavigationChecks.dll" --parallax-encounters $pub "$report/$($run[1]).json"
}
$prior = "$report/parallax-earlier-checker/BotNavigationChecks.dll"
dotnet $prior --parallax-return .local-check/old "$report/earlier-return.json"
dotnet $runner --parallax-return .local-check/review "$report/parallax-return.json"
dotnet $runner --moving-sight observatory .local-check/old .local-check/review "$report/sight.json"
dotnet $runner .local-check/review/wwwroot "$report/nav.json"
foreach ($suite in 'dispatch','signal') {
    dotnet $prior --openings --suite $suite .local-check/old "$report/$suite-base.json"
    dotnet $runner --openings --suite $suite "$report/$suite-base.json" "$report/$suite-races.json" .local-check/review "$report/nav.json"
}
dotnet $prior --openings .local-check/old "$report/base.json"
dotnet $runner --openings "$report/base.json" "$report/races.json" .local-check/review "$report/nav.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/frontline_render_check.py $new $old $report --mode fallback
python game/qa/ferry_banks_check.py $new $report
python game/qa/parallax_sweep_check.py $old $new $report --baffle
python game/qa/rosevault_fallback_check.py $old $new "$report/baffle-repeat.json" --world observatory
python game/qa/parallax_exposure_check.py $new $report
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed observatory stockholm
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/baffle/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/baffle-bench --world observatory --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit --tape game/verification/arda-worlds/baffle/observatory.json.gz
```

The [receiver check](../game/qa/parallax_sweep_check.py) keeps the old lens framing and adds a second south view at z = 2.6 m. Use `--baffle` to render the [extra housing details](../game/verification/arda-worlds/baffle/baffle.json) in their own ID pass. Seven non-black RGB codes are available per pass. The controller creates a separate page with the old scene plus a box at the receiver’s exact bounds. Compare every actor mask with this reference and check the original pair for any newly exposed samples. Unchanged cover and actors in front must match the earlier image.

Use [the separate diagnostic](../game/verification/arda-worlds/baffle/receiver-diagnostic.json) when interpreting partially transparent pixels. A four-sample pixel can have a centre below the top edge and still see over that edge. Check the matched single-sample results before interpreting a difference as a gap. The [recording](../game/verification/arda-worlds/baffle/observatory.json.gz) replays the same 143 frames across three settings. The [comparison album](../game/verification/arda-worlds/baffle/index.html) runs from disk.

### Boom checks

For the two test servers, give `tools/run_local.py` distinct `--data-dir` directories and use the corresponding `--port`. For a published server, set `ECONOMY_DB_PATH` to a fresh `economy.sqlite3` and `SOCIAL_DB_PATH` to a separate `social.json` in that server’s directory. The ranked store derives `economy.ranked.sqlite3` from the economy path. Use `Identity__Mail__Mode=Loopback` for the local test account. The waiting-room check now verifies that the signed-in profile can load its empty friends list before entering practice.

[Release evidence](../game/verification/arda-worlds/boom/README.md) compares Rime Ferry and Opal Viaduct with Winch (`dc54f42`). Publish the Winch server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Boom on 5081 with separate test profiles. From the Boom repository root, use .NET 10 SDK, Node.js, Python 3, Playwright, Pillow, NumPy and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
dotnet test game/qa/BotNavigationChecks -c Release --no-build
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
Copy-Item .local-check/review/PrismYard.Server.dll (Split-Path $runner) -Force
$report = '.local-check/boom-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
dotnet game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll --balance .local-check/old .local-check/review "$report/balance.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
foreach ($run in @(@('old','rime-earlier'),@('review','rime-rooms'))) {
    $pub = ".local-check/$($run[0])"
    $copy = "$report/$($run[1])-checker"
    New-Item -ItemType Directory -Path $copy | Out-Null
    Copy-Item "$(Split-Path $runner)/*" $copy -Recurse
    Copy-Item "$pub/PrismYard.Server.dll" $copy -Force
    dotnet "$copy/BotNavigationChecks.dll" --rime-encounters $pub "$report/$($run[1]).json"
}
$prior = "$report/rime-earlier-checker/BotNavigationChecks.dll"
dotnet $prior --rime-return .local-check/old "$report/earlier-return.json"
dotnet $runner --rime-return .local-check/review "$report/rime-return.json"
dotnet $runner --boom-sight .local-check/old .local-check/review "$report/sight.json"
dotnet $runner .local-check/review/wwwroot "$report/nav.json"
foreach ($suite in 'dispatch','signal') {
    dotnet $prior --openings --suite $suite .local-check/old "$report/$suite-base.json"
    dotnet $runner --openings --suite $suite "$report/$suite-base.json" "$report/$suite-races.json" .local-check/review "$report/nav.json"
}
dotnet $prior --openings .local-check/old "$report/base.json"
dotnet $runner --openings "$report/base.json" "$report/races.json" .local-check/review "$report/nav.json"
dotnet $runner --rime-timing .local-check/old .local-check/review "$report/boom-timing.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/frontline_render_check.py $new $old $report --mode fallback
python game/qa/ferry_banks_check.py $new $report
python game/qa/rime_boom_check.py $old $new $report
python game/qa/rime_release_check.py $old $new "$report/rime-retest"
python game/qa/rosevault_fallback_check.py $old $new "$report/boom-repeat.json" --world stockholm
python game/qa/parallax_exposure_check.py $new $report
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed stockholm opal-viaduct
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/boom/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/boom-bench --world stockholm --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit --tape game/verification/arda-worlds/boom/stockholm.json.gz --focus-frame 93 --focus-frame 96 --focus-frame 99
```

Use `--boom-sight` for the comparison with Winch. The [moving check](../game/qa/BotNavigationChecks/MovingSight.cs) allows only the two berth changes. The [pontoon check](../game/qa/rime_boom_check.py) measures the western fabric, eastern signal and original lock views. For a control, publish another copy of Winch using just the [new starts](../game/work/full-game/PrismYard.Server/wwwroot/assets/maps/stockholm.json) and compare that copy with Boom. [The results](../game/verification/arda-worlds/boom/moving.json) separate movement at the new starts from the effect of the screen.

The [recording](../game/verification/arda-worlds/boom/stockholm.json.gz) contains a synthetic test host and 15 bots. Keep the 12 regular samples and add frames 93, 96 and 99 for the brief interval with visible opponents. Compare multi-draw off and on within Boom. [Fixed-camera submissions](../game/verification/arda-worlds/boom/views.json) measure the separate change from Winch. [The album](../game/verification/arda-worlds/boom/index.html) opens from disk with no server.

### Winch checks

For the two test servers, give `tools/run_local.py` distinct `--data-dir` directories and use the corresponding `--port`. For a published server, set `ECONOMY_DB_PATH` to a fresh `economy.sqlite3` and `SOCIAL_DB_PATH` to a separate `social.json` in that server’s directory. The ranked store derives `economy.ranked.sqlite3` from the economy path. Use `Identity__Mail__Mode=Loopback` for the local test account. The waiting-room check now verifies that the signed-in profile can load its empty friends list before entering practice.

[Release evidence](../game/verification/arda-worlds/winch/README.md) compares Opal Viaduct and Resonance with Tuner (`0a9ed22`). Publish the Tuner server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Winch on 5081 with separate test profiles. From the Winch repository root, use .NET 10 SDK, Node.js, Python 3, Playwright, Pillow and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
Copy-Item .local-check/review/PrismYard.Server.dll (Split-Path $runner) -Force
$report = '.local-check/winch-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
dotnet game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll --balance .local-check/old .local-check/review "$report/balance.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
foreach ($run in @(@('old','opal-earlier'),@('review','opal-rooms'))) {
    $pub = ".local-check/$($run[0])"
    $copy = "$report/$($run[1])-checker"
    New-Item -ItemType Directory -Path $copy | Out-Null
    Copy-Item "$(Split-Path $runner)/*" $copy -Recurse
    Copy-Item "$pub/PrismYard.Server.dll" $copy -Force
    $leg = if ($run[0] -eq 'old') { 'earlier' } else { 'opal' }
    dotnet "$copy/BotNavigationChecks.dll" --opal-sight $pub "$report/$leg-sight.json"
    dotnet "$copy/BotNavigationChecks.dll" --opal-encounters $pub "$report/$($run[1]).json"
}
$prior = "$report/opal-earlier-checker/BotNavigationChecks.dll"
dotnet $prior --opal-return .local-check/old "$report/earlier-return.json"
dotnet $runner --opal-return .local-check/review "$report/opal-return.json"
dotnet $runner --winch-sight .local-check/old .local-check/review "$report/sight.json"
dotnet $runner .local-check/review/wwwroot "$report/nav.json"
foreach ($suite in 'dispatch','signal') {
    dotnet $prior --openings --suite $suite .local-check/old "$report/$suite-base.json"
    dotnet $runner --openings --suite $suite "$report/$suite-base.json" "$report/$suite-races.json" .local-check/review "$report/nav.json"
}
dotnet $prior --openings .local-check/old "$report/base.json"
dotnet $runner --openings "$report/base.json" "$report/races.json" .local-check/review "$report/nav.json"
dotnet $runner --opal-timing .local-check/old .local-check/review "$report/winch-timing.json"
dotnet $runner --rime-encounters .local-check/review "$report/rime-rooms.json"
dotnet $runner --rime-return .local-check/review "$report/rime-return.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/frontline_render_check.py $new $old $report --mode fallback
python game/qa/ferry_banks_check.py $new $report
python game/qa/coil_start_check.py --opal $old $new $report
python game/qa/opal_winch_check.py $old $new $report
python game/qa/opal_span_check.py $old $new "$report/opal-retest"
python game/qa/rosevault_fallback_check.py $old $new "$report/winch-repeat.json" --world opal-viaduct
python game/qa/parallax_exposure_check.py $new $report
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed opal-viaduct rio-de-janeiro
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/winch/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/winch-bench --world opal-viaduct --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

Use `--winch-sight` to compare Tuner and Winch. Only cyan 1 may change. The [gate test](../game/qa/BotNavigationChecks/OpalReturn.cs) walks from the new start to the original south gate, checks both directions on each street, then walks home. The [equipment check](../game/qa/opal_winch_check.py) tests the striped cradle and the [original survey test](../game/qa/opal_span_check.py) covers the scanner, route marks, lights and windows. The ferry trial lives in the report only. To repeat it, edit the two seats in a separate copy and run the standard openings and ferry return checks there.

### Tuner checks

For the two test servers, give `tools/run_local.py` distinct `--data-dir` directories and use the corresponding `--port`. For a published server, set `ECONOMY_DB_PATH` to a fresh `economy.sqlite3` and `SOCIAL_DB_PATH` to a separate `social.json` in that server’s directory. The ranked store derives `economy.ranked.sqlite3` from the economy path. Use `Identity__Mail__Mode=Loopback` for the local test account. The waiting-room check now verifies that the signed-in profile can load its empty friends list before entering practice.

[Release evidence](../game/verification/arda-worlds/tuner/README.md) compares Resonance and Breakwater with Dock (`2b6921d`). Publish the Dock server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Tuner on 5081 with separate test profiles. From the Tuner repository root, use .NET 10 SDK, Node.js, Python 3, Playwright, Pillow and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
Copy-Item .local-check/review/PrismYard.Server.dll (Split-Path $runner) -Force
$report = '.local-check/tuner-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
dotnet game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll --balance .local-check/old .local-check/review "$report/balance.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
foreach ($run in @(@('old','resonance-earlier'),@('review','resonance-rooms'))) {
    $pub = ".local-check/$($run[0])"
    $copy = "$report/$($run[1])-checker"
    New-Item -ItemType Directory -Path $copy | Out-Null
    Copy-Item "$(Split-Path $runner)/*" $copy -Recurse
    Copy-Item "$pub/PrismYard.Server.dll" $copy -Force
    $leg = if ($run[0] -eq 'old') { 'earlier' } else { 'resonance' }
    dotnet "$copy/BotNavigationChecks.dll" --resonance-sight $pub "$report/$leg-sight.json"
    dotnet "$copy/BotNavigationChecks.dll" --resonance-encounters $pub "$report/$($run[1]).json"
}
$prior = "$report/resonance-earlier-checker/BotNavigationChecks.dll"
dotnet $prior --resonance-return .local-check/old "$report/earlier-return.json"
dotnet $runner --resonance-return .local-check/review "$report/resonance-return.json"
dotnet $runner --tuner-sight .local-check/old .local-check/review "$report/sight.json"
dotnet $runner .local-check/review/wwwroot "$report/nav.json"
foreach ($suite in 'dispatch','signal') {
    dotnet $prior --openings --suite $suite .local-check/old "$report/$suite-base.json"
    dotnet $runner --openings --suite $suite "$report/$suite-base.json" "$report/$suite-races.json" .local-check/review "$report/nav.json"
}
dotnet $prior --openings .local-check/old "$report/base.json"
dotnet $runner --openings "$report/base.json" "$report/races.json" .local-check/review "$report/nav.json"
dotnet $runner --resonance-timing .local-check/old .local-check/review "$report/tuner-timing.json"
dotnet $runner --opal-sight .local-check/review "$report/opal-sight.json"
dotnet $runner --opal-return .local-check/review "$report/opal-return.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/frontline_render_check.py $new $old $report --mode fallback
python game/qa/ferry_banks_check.py $new $report
python game/qa/coil_start_check.py --resonance $old $new $report
python game/qa/resonance_tuner_check.py $old $new $report
python game/qa/resonance_check.py $old $new "$report/original-radio"
python game/qa/rosevault_fallback_check.py $old $new "$report/tuner-repeat.json" --world rio-de-janeiro
python game/qa/parallax_exposure_check.py $new $report
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed rio-de-janeiro harbor
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/tuner/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/tuner-bench --world rio-de-janeiro --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

Use `--tuner-sight` when comparing Dock with Tuner. It requires the signed cyan 1 change and identical tracks for the other 15 seats. The [equipment check](../game/qa/resonance_tuner_check.py) reads both faces of the reel deck and the clamp at three detail levels. The [Opal Viaduct results](../game/verification/arda-worlds/tuner/opal-sight.json) describe the unmodified bridge. The candidate coordinates are suggestions for a separate test release.

### Dock checks

For the two test servers, give `tools/run_local.py` distinct `--data-dir` directories and use the corresponding `--port`. For a published server, set `ECONOMY_DB_PATH` to a fresh `economy.sqlite3` and `SOCIAL_DB_PATH` to a separate `social.json` in that server’s directory. The ranked store derives `economy.ranked.sqlite3` from the economy path. Use `Identity__Mail__Mode=Loopback` for the local test account. The waiting-room check now verifies that the signed-in profile can load its empty friends list before entering practice.

[Release evidence](../game/verification/arda-worlds/dock/README.md) compares Breakwater and Coil Market with Parcel (`9a6c49a`). Publish the Parcel server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Dock on 5081 with separate test profiles. From the Dock repository root, use .NET 10 SDK, Node.js, Python 3, Playwright, Pillow and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
Copy-Item .local-check/review/PrismYard.Server.dll (Split-Path $runner) -Force
$report = '.local-check/dock-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
dotnet game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll --balance .local-check/old .local-check/review "$report/balance.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
foreach ($run in @(@('old','breakwater-earlier'),@('review','breakwater-rooms'))) {
    $pub = ".local-check/$($run[0])"
    $copy = "$report/$($run[1])-checker"
    New-Item -ItemType Directory -Path $copy | Out-Null
    Copy-Item "$(Split-Path $runner)/*" $copy -Recurse
    Copy-Item "$pub/PrismYard.Server.dll" $copy -Force
    $leg = if ($run[0] -eq 'old') { 'earlier' } else { 'breakwater' }
    dotnet "$copy/BotNavigationChecks.dll" --breakwater-sight $pub "$report/$leg-sight.json"
    dotnet "$copy/BotNavigationChecks.dll" --breakwater-encounters $pub "$report/$($run[1]).json"
}
$prior = "$report/breakwater-earlier-checker/BotNavigationChecks.dll"
dotnet $prior --breakwater-return .local-check/old "$report/earlier-return.json"
dotnet $runner --breakwater-return .local-check/review "$report/breakwater-return.json"
dotnet $runner --dock-sight .local-check/old .local-check/review "$report/sight.json"
dotnet $runner .local-check/review/wwwroot "$report/nav.json"
foreach ($suite in 'relay','dispatch','signal') {
    dotnet $prior --openings --suite $suite .local-check/old "$report/$suite-base.json"
    dotnet $runner --openings --suite $suite "$report/$suite-base.json" "$report/$suite-races.json" .local-check/review "$report/nav.json"
}
dotnet $prior --openings .local-check/old "$report/base.json"
dotnet $runner --openings "$report/base.json" "$report/races.json" .local-check/review "$report/nav.json"
dotnet $runner --breakwater-timing .local-check/old .local-check/review "$report/dock-timing.json"
dotnet $runner --resonance-sight .local-check/review "$report/resonance-sight.json"
dotnet $runner --resonance-return .local-check/review "$report/resonance-return.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/frontline_render_check.py $new $old $report --mode fallback
python game/qa/ferry_banks_check.py $new $report
python game/qa/coil_start_check.py --breakwater $old $new $report
python game/qa/breakwater_patch_check.py $old $new $report
python game/qa/breakwater_check.py $old $new "$report/old-fittings"
python game/qa/rosevault_fallback_check.py $old $new "$report/dock-repeat.json" --world harbor
python game/qa/parallax_exposure_check.py $new $report
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed harbor tokyo
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/dock/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/dock-bench --world harbor --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

Use `--dock-sight` for Parcel versus Dock. It locks both lead positions to the two map files and checks that every other track is unchanged. The centre lane still runs from (0, −8) to (0, 8). The [coupling test](../game/qa/breakwater_patch_check.py) requires fully hidden bodies behind the middle cell, with the original edge and foreground masks unchanged. The [timing replay](../game/verification/arda-worlds/dock/dock-timing.json) binds the correct server for each release. Keep the seat-matched duels separate from the 90-second room samples.

### Parcel checks

For the two test servers, give `tools/run_local.py` distinct `--data-dir` directories and use the corresponding `--port`. For a published server, set `ECONOMY_DB_PATH` to a fresh `economy.sqlite3` and `SOCIAL_DB_PATH` to a separate `social.json` in that server’s directory. The ranked store derives `economy.ranked.sqlite3` from the economy path. Use `Identity__Mail__Mode=Loopback` for the local test account. The waiting-room check now verifies that the signed-in profile can load its empty friends list before entering practice.

[Release evidence](../game/verification/arda-worlds/parcel/README.md) compares Coil Market and Switchyard with Rail (`b1df0cd`). Publish the Rail server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Parcel on 5081 with separate test profiles. From the Parcel repository root, use .NET 10 SDK, Node.js, Python 3, Playwright, Pillow and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
Copy-Item .local-check/review/PrismYard.Server.dll (Split-Path $runner) -Force
$report = '.local-check/parcel-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
dotnet game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll --balance .local-check/old .local-check/review "$report/balance.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
foreach ($run in @(@('old','coil-earlier'),@('review','coil-rooms'))) {
    $pub = ".local-check/$($run[0])"
    $copy = "$report/$($run[1])-checker"
    New-Item -ItemType Directory -Path $copy | Out-Null
    Copy-Item "$(Split-Path $runner)/*" $copy -Recurse
    Copy-Item "$pub/PrismYard.Server.dll" $copy -Force
    $leg = if ($run[0] -eq 'old') { 'earlier' } else { 'coil' }
    dotnet "$copy/BotNavigationChecks.dll" --coil-sight $pub "$report/$leg-sight.json"
    dotnet "$copy/BotNavigationChecks.dll" --coil-encounters $pub "$report/$($run[1]).json"
}
$prior = "$report/coil-earlier-checker/BotNavigationChecks.dll"
dotnet $prior --coil-return .local-check/old "$report/earlier-return.json"
dotnet $runner --coil-return .local-check/review "$report/coil-return.json"
dotnet $runner --courier-sight .local-check/old .local-check/review "$report/sight.json"
dotnet $runner .local-check/review/wwwroot "$report/nav.json"
foreach ($suite in 'relay','dispatch') {
    dotnet $prior --openings --suite $suite .local-check/old "$report/$suite-base.json"
    dotnet $runner --openings --suite $suite "$report/$suite-base.json" "$report/$suite-races.json" .local-check/review "$report/nav.json"
}
dotnet $prior --openings .local-check/old "$report/base.json"
dotnet $runner --openings "$report/base.json" "$report/races.json" .local-check/review "$report/nav.json"
dotnet $runner --coil-timing .local-check/old .local-check/review "$report/coil-timing.json"
dotnet $runner --breakwater-sight .local-check/review "$report/breakwater-sight.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/frontline_render_check.py $new $old $report --mode fallback
python game/qa/ferry_banks_check.py $new $report
python game/qa/coil_start_check.py $old $new $report
python game/qa/coil_parcel_check.py $old $new $report
python game/qa/coil_check.py $old $new "$report/postmark"
python game/qa/rosevault_fallback_check.py $old $new "$report/coil-repeat.json" --world tokyo
python game/qa/parallax_exposure_check.py $new $report
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed tokyo depot
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/parcel/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/parcel-bench --world tokyo --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

The [Coil Market pose](../game/work/full-game/PrismYard.Server/wwwroot/assets/maps/tokyo.json) changes cyan 1 only. Use `--courier-sight` when comparing Rail with Parcel. The baseline must have exactly two open pairs. Both assignments must show less exposure in the first second and across six seconds. The first runner must stay covered throughout the first second, and every other track and fixed pair must match. For unchanged starts use `--moving-sight tokyo`.

The [Switchyard timing study](../game/verification/arda-worlds/parcel/switchyard-timing.json) covers the earlier transition from Thaw to Rail. To repeat it, pass those two published directories in that order to `--switchyard-timing`, followed by a fresh output JSON path. Both timing commands bind the server from each release. They run seat-matched bot duels separately from the deck races.

### Rail checks

For the two test servers, give `tools/run_local.py` distinct `--data-dir` directories and use the corresponding `--port`. For a published server, set `ECONOMY_DB_PATH` to a fresh `economy.sqlite3` and `SOCIAL_DB_PATH` to a separate `social.json` in that server’s directory. The ranked store derives `economy.ranked.sqlite3` from the economy path. Use `Identity__Mail__Mode=Loopback` for the local test account. The waiting-room check now verifies that the signed-in profile can load its empty friends list before entering practice.

[Release evidence](../game/verification/arda-worlds/rail/README.md) compares Switchyard with Thaw (`5354748`). Publish the Thaw server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Rail on 5081 with separate test profiles. From the Rail repository root, use .NET 10 SDK, Node.js, Python 3, Playwright, Pillow and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
Copy-Item .local-check/review/PrismYard.Server.dll (Split-Path $runner) -Force
$report = '.local-check/rail-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
dotnet game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll --balance .local-check/old .local-check/review "$report/balance.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
foreach ($run in @(@('old','switchyard-earlier'),@('review','switchyard-rooms'))) {
    $pub = ".local-check/$($run[0])"
    $copy = "$report/$($run[1])-checker"
    New-Item -ItemType Directory -Path $copy | Out-Null
    Copy-Item "$(Split-Path $runner)/*" $copy -Recurse
    Copy-Item "$pub/PrismYard.Server.dll" $copy -Force
    $leg = if ($run[0] -eq 'old') { 'earlier' } else { 'switchyard' }
    dotnet "$copy/BotNavigationChecks.dll" --switchyard-sight $pub "$report/$leg-sight.json"
    dotnet "$copy/BotNavigationChecks.dll" --switchyard-encounters $pub "$report/$($run[1]).json"
}
$prior = "$report/switchyard-earlier-checker/BotNavigationChecks.dll"
dotnet $prior --switchyard-return .local-check/old "$report/earlier-return.json"
dotnet $runner --switchyard-return --sheltered .local-check/review "$report/switchyard-return.json"
dotnet $runner --boarding-sight .local-check/old .local-check/review "$report/sight.json"
dotnet $runner .local-check/review/wwwroot "$report/nav.json"
foreach ($suite in 'coalclay','relay','dispatch') {
    dotnet $prior --openings --suite $suite .local-check/old "$report/$suite-base.json"
    dotnet $runner --openings --suite $suite "$report/$suite-base.json" "$report/$suite-races.json" .local-check/review "$report/nav.json"
}
dotnet $runner --coalclay-approaches .local-check/review "$report/coalclay-races.json" "$report/coalclay-turns.json"
dotnet $runner --coil-return .local-check/review "$report/coil-return.json"
dotnet $runner --moving-sight tokyo .local-check/old .local-check/review "$report/market-sight.json"
dotnet $runner --moving-sight stockholm .local-check/old .local-check/review "$report/ferry-sight.json"
dotnet $runner --moving-sight gyumri .local-check/old .local-check/review "$report/coalclay-sight.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/frontline_render_check.py $new $old $report --mode fallback
python game/qa/ferry_banks_check.py $new $report
python game/qa/switchyard_boarding_check.py $old $new $report
python game/qa/switchyard_shield_check.py $old $new $report
python game/qa/switchyard_tram_check.py $old $new "$report/tram"
python game/qa/rosevault_fallback_check.py $old $new "$report/switchyard-repeat.json" --world depot
python game/qa/parallax_exposure_check.py $new $report
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed depot
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/rail/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/rail-bench --world depot --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

For Switchyard, the server and renderer share [boarding.json](../game/work/full-game/PrismYard.Server/wwwroot/assets/depot/boarding.json). A publication without it uses the old central starts. The new file participates in the Switchyard revision. Keep it beside the scene in packaged builds.

Use `--switchyard-return` for the archived centre starts and `--switchyard-return --sheltered` for Rail. Both retain the straight 26 m centre route and its offset. [The boarding comparison](../game/verification/arda-worlds/rail/sight.json) accepts only the four designated moves, checks every unchanged pair, rejects visible starts and requires lower exposure for each mark assignment over the first second and six seconds. Use `--moving-sight` for fixed-track comparisons. Keep the race JSON unedited for the Coalclay replay, which records its digest.

### Thaw checks

For the two test servers, give `tools/run_local.py` distinct `--data-dir` directories and use the corresponding `--port`. For a published server, set `ECONOMY_DB_PATH` to a fresh `economy.sqlite3` and `SOCIAL_DB_PATH` to a separate `social.json` in that server’s directory. The ranked store derives `economy.ranked.sqlite3` from the economy path. Use `Identity__Mail__Mode=Loopback` for the local test account. The waiting-room check now verifies that the signed-in profile can load its empty friends list before entering practice.

[Release evidence](../game/verification/arda-worlds/thaw/README.md) compares Rime Ferry and Coalclay with Frost (`c811a90`). Publish the Frost server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Thaw on 5081 with separate test profiles. From the Thaw repository root, use .NET 10 SDK, Node.js, Python 3, Playwright, Pillow and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
Copy-Item .local-check/review/PrismYard.Server.dll (Split-Path $runner) -Force
$report = '.local-check/thaw-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
dotnet game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll --balance .local-check/old .local-check/review "$report/balance.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
foreach ($run in @(@('old','rime-earlier'),@('review','rime-rooms'))) {
    $pub = ".local-check/$($run[0])"
    $copy = "$report/$($run[1])-checker"
    New-Item -ItemType Directory -Path $copy | Out-Null
    Copy-Item "$(Split-Path $runner)/*" $copy -Recurse
    Copy-Item "$pub/PrismYard.Server.dll" $copy -Force
    $clip = if ($run[0] -eq 'old') { 'rime-prior' } else { 'rime-return' }
    dotnet "$copy/BotNavigationChecks.dll" --rime-return $pub "$report/$clip.json"
    dotnet "$copy/BotNavigationChecks.dll" --rime-encounters $pub "$report/$($run[1]).json"
    $station = $run[1] -replace "rime", "coalclay"
    dotnet "$copy/BotNavigationChecks.dll" --coalclay-encounters $pub "$report/$station.json"
}
dotnet $runner --switchyard-return .local-check/review "$report/switchyard-return.json"
dotnet $runner --coalclay-turn .local-check/review "$report/coalclay-turn.json"
dotnet $runner --coalclay-return .local-check/review "$report/coalclay-return.json"
dotnet $runner --moving-sight stockholm .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --moving-sight gyumri .local-check/old .local-check/review "$report/coalclay-sight.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/frontline_render_check.py $new $old $report --mode fallback
python game/qa/ferry_banks_check.py $new $report
python game/qa/coalclay_edge_check.py $old $new "$report/coalclay-edge.json" --same-depth
python game/qa/rosevault_fallback_check.py $old $new "$report/coalclay-repeat.json" --world gyumri
python game/qa/coalclay_yard_check.py $old $new "$report/yard"
python game/qa/rime_release_check.py $old $new $report
python game/qa/ferry_signal_check.py $old $new "$report/signal"
python game/qa/ferry_lock_check.py $old $new "$report/gate"
python game/qa/ferry_tour_check.py $new "$report/boat"
python game/qa/parallax_exposure_check.py $new $report
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed gyumri stockholm
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/thaw/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/thaw-bench --world stockholm --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

Compare [the previous ferry walk](../game/verification/arda-worlds/thaw/rime-prior.json) with [the current walk](../game/verification/arda-worlds/thaw/rime-return.json). All fields except revision and server digest should agree. Use [Hand release](../game/verification/arda-worlds/thaw/hand-release.json) to check the crop on both screens. For a comparison against an earlier empty street, omit `--same-depth`. That switch requires two furnished yards.

Run the swaps before the solo replays. Keep each race file unmodified because the replay records its SHA-256 digest. The relay suite includes the [four Switchyard pairs](../game/verification/arda-worlds/thaw/switchyard.json). Seat numbers start at one.

```powershell
$prior = "$report/rime-earlier-checker/BotNavigationChecks.dll"
dotnet $runner .local-check/review/wwwroot "$report/nav.json"
dotnet $prior --openings .local-check/old "$report/base.json"
dotnet $runner --openings "$report/base.json" "$report/races.json" .local-check/review "$report/nav.json"
foreach ($suite in 'coalclay','relay') {
    dotnet $prior --openings --suite $suite .local-check/old "$report/$suite-base.json"
    dotnet $runner --openings --suite $suite "$report/$suite-base.json" "$report/$suite-races.json" .local-check/review "$report/nav.json"
}
dotnet $runner --coalclay-approaches .local-check/review "$report/coalclay-races.json" "$report/coalclay-turns.json"
```

### Frost checks

For the two test servers, give `tools/run_local.py` distinct `--data-dir` directories and use the corresponding `--port`. For a published server, set `ECONOMY_DB_PATH` to a fresh `economy.sqlite3` and `SOCIAL_DB_PATH` to a separate `social.json` in that server’s directory. The ranked store derives `economy.ranked.sqlite3` from the economy path. Use `Identity__Mail__Mode=Loopback` for the local test account. The waiting-room check now verifies that the signed-in profile can load its empty friends list before entering practice.

[Release evidence](../game/verification/arda-worlds/frost/README.md) compares Coalclay and Rosevault with Chime (`6b9c27e`). Publish the Chime server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Frost on 5081 with separate test profiles. From the Frost repository root, use .NET 10 SDK, Node.js, Python 3, Playwright, Pillow and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$report = '.local-check/frost-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
dotnet game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll --balance .local-check/old .local-check/review "$report/balance.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
foreach ($run in @(@('old','coalclay-earlier'),@('review','coalclay-rooms'))) {
    $pub = ".local-check/$($run[0])"
    $copy = "$report/$($run[1])-checker"
    New-Item -ItemType Directory -Path $copy | Out-Null
    Copy-Item "$(Split-Path $runner)/*" $copy -Recurse
    Copy-Item "$pub/PrismYard.Server.dll" $copy -Force
    $clip = if ($run[0] -eq 'old') { 'coalclay-prior' } else { 'coalclay-return' }
    dotnet "$copy/BotNavigationChecks.dll" --coalclay-return $pub "$report/$clip.json"
    dotnet "$copy/BotNavigationChecks.dll" --coalclay-encounters $pub "$report/$($run[1]).json"
    $station = $run[1] -replace "coalclay", "rosevault"
    dotnet "$copy/BotNavigationChecks.dll" --rosevault-encounters $pub "$report/$station.json"
}
dotnet $runner --coalclay-turn .local-check/review "$report/coalclay-turn.json"
dotnet $runner --rosevault-return .local-check/review "$report/rosevault-return.json"
dotnet $runner --moving-sight gyumri .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --moving-sight yerevan .local-check/old .local-check/review "$report/rosevault-sight.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/frontline_render_check.py $new $old $report --mode fallback
python game/qa/ferry_banks_check.py $new $report
python game/qa/coalclay_edge_check.py $old $new "$report/coalclay-edge.json"
python game/qa/rosevault_fallback_check.py $old $new "$report/coalclay-repeat.json" --world gyumri
python game/qa/coalclay_yard_check.py $old $new $report
python game/qa/coalclay_check.py $old $new "$report/van-retest"
python game/qa/parallax_exposure_check.py $new $report
python game/qa/rosevault_signal_check.py $old $new "$report/station-retest"
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed gyumri yerevan
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/frost/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/frost-bench --world gyumri --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

Only the revision and server digest differ between the [earlier](../game/verification/arda-worlds/frost/coalclay-prior.json) and [current](../game/verification/arda-worlds/frost/coalclay-return.json) native tours. Keep the near-boundary control. It demonstrates why the original camera is unsuitable as a walking stop. The [art check](../game/qa/coalclay_yard_check.py) counts tagged pixels in separate projected windows because falling snow can break thin seams into multiple pieces. [The edge check](../game/qa/coalclay_edge_check.py) compares first-frame time and occupied depth pixels. The decoded turn check measures subsequent draws.

```powershell
$prior = "$report/coalclay-earlier-checker/BotNavigationChecks.dll"
dotnet $runner .local-check/review/wwwroot "$report/nav.json"
dotnet $prior --openings .local-check/old "$report/base.json"
dotnet $runner --openings "$report/base.json" "$report/races.json" .local-check/review "$report/nav.json"
dotnet $prior --openings --suite coalclay .local-check/old "$report/coalclay-base.json"
dotnet $runner --openings --suite coalclay "$report/coalclay-base.json" "$report/coalclay-races.json" .local-check/review "$report/nav.json"
```

### Chime checks

For the two test servers, give `tools/run_local.py` distinct `--data-dir` directories and use the corresponding `--port`. For a published server, set `ECONOMY_DB_PATH` to a fresh `economy.sqlite3` and `SOCIAL_DB_PATH` to a separate `social.json` in that server’s directory. The ranked store derives `economy.ranked.sqlite3` from the economy path. Use `Identity__Mail__Mode=Loopback` for the local test account. The waiting-room check now verifies that the signed-in profile can load its empty friends list before entering practice.

[Release evidence](../game/verification/arda-worlds/chime/README.md) compares Rosevault and Saffron Tideworks with Vane (`b9625f0`). Publish the Vane server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Chime on 5081 with separate test profiles. From the Chime repository root, use .NET 10 SDK, Node.js, Python 3, Playwright, Pillow and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$report = '.local-check/chime-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
dotnet game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll --balance .local-check/old .local-check/review "$report/balance.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
foreach ($run in @(@('old','rosevault-earlier'),@('review','rosevault-rooms'))) {
    $pub = ".local-check/$($run[0])"
    $copy = "$report/$($run[1])-checker"
    New-Item -ItemType Directory -Path $copy | Out-Null
    Copy-Item "$(Split-Path $runner)/*" $copy -Recurse
    Copy-Item "$pub/PrismYard.Server.dll" $copy -Force
    $clip = if ($run[0] -eq 'old') { 'rosevault-prior' } else { 'rosevault-return' }
    dotnet "$copy/BotNavigationChecks.dll" --rosevault-return $pub "$report/$clip.json"
    dotnet "$copy/BotNavigationChecks.dll" --rosevault-encounters $pub "$report/$($run[1]).json"
    $shed = $run[1] -replace "rosevault", "saffron"
    dotnet "$copy/BotNavigationChecks.dll" --saffron-encounters $pub "$report/$shed.json"
}
dotnet $runner --saffron-return .local-check/review "$report/saffron-return.json"
dotnet $runner --moving-sight yerevan .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --moving-sight saffron-tideworks .local-check/old .local-check/review "$report/saffron-sight.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/frontline_render_check.py $new $old $report --mode fallback
python game/qa/ferry_banks_check.py $new $report
python game/qa/software_world_check.py $old $new "$report/raster.json"
python game/qa/rosevault_fallback_check.py $old $new "$report/rosevault-repeat.json"
python game/qa/rosevault_signal_check.py $old $new $report
python game/qa/parallax_exposure_check.py $new $report
python game/qa/saffron_vane_check.py $old $new "$report/saffron-retest"
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed saffron-tideworks yerevan gyumri tokyo rio-de-janeiro lisbon cape-town stockholm montreal seoul melbourne marrakesh
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/chime/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/chime-bench --world yerevan --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

Compare [the earlier station circuit](../game/verification/arda-worlds/chime/rosevault-prior.json) with [the current circuit](../game/verification/arda-worlds/chime/rosevault-return.json). Only the server digest and map revision changed. The shared software renderer contributes to the revisions of 11 city maps. Saffron Tideworks has a separate change to its wheel. The remaining twelve archived identifiers stayed stable. The [raster test](../game/qa/software_world_check.py) loads the earlier renderer into the current scene to compare the same geometry, decoded materials and camera. [The release notes](../game/verification/arda-worlds/chime/README.md#canvas) separate that comparison from the two-server test.

```powershell
$prior = "$report/rosevault-earlier-checker/BotNavigationChecks.dll"
dotnet $runner .local-check/review/wwwroot "$report/nav.json"
dotnet $prior --openings .local-check/old "$report/base.json"
dotnet $runner --openings "$report/base.json" "$report/races.json" .local-check/review "$report/nav.json"
dotnet $prior --openings --suite saffron .local-check/old "$report/saffron-base.json"
dotnet $runner --openings --suite saffron "$report/saffron-base.json" "$report/saffron-races.json" .local-check/review "$report/nav.json"
```

### Vane checks

For the two test servers, give `tools/run_local.py` distinct `--data-dir` directories and use the corresponding `--port`. For a published server, set `ECONOMY_DB_PATH` to a fresh `economy.sqlite3` and `SOCIAL_DB_PATH` to a separate `social.json` in that server’s directory. The ranked store derives `economy.ranked.sqlite3` from the economy path. Use `Identity__Mail__Mode=Loopback` for the local test account. The waiting-room check now verifies that the signed-in profile can load its empty friends list before entering practice.

[Release evidence](../game/verification/arda-worlds/vane/README.md) compares Saffron Tideworks and Reedline Conservatory with Reed (`c0dd448`). Publish the Reed server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Vane on 5081 with separate test profiles. From the Vane repository root, use .NET 10 SDK, Node.js, Python 3, Playwright, Pillow and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$report = '.local-check/vane-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
dotnet game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll --balance .local-check/old .local-check/review "$report/balance.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
foreach ($run in @(@('old','saffron-earlier'),@('review','saffron-rooms'))) {
    $pub = ".local-check/$($run[0])"
    $copy = "$report/$($run[1])-checker"
    New-Item -ItemType Directory -Path $copy | Out-Null
    Copy-Item "$(Split-Path $runner)/*" $copy -Recurse
    Copy-Item "$pub/PrismYard.Server.dll" $copy -Force
    $clip = if ($run[0] -eq 'old') { 'saffron-prior' } else { 'saffron-return' }
    dotnet "$copy/BotNavigationChecks.dll" --saffron-return $pub "$report/$clip.json"
    dotnet "$copy/BotNavigationChecks.dll" --saffron-encounters $pub "$report/$($run[1]).json"
    $shed = $run[1] -replace "saffron", "reedline"
    dotnet "$copy/BotNavigationChecks.dll" --reedline-encounters $pub "$report/$shed.json"
}
dotnet $runner --reedline-return .local-check/review "$report/reedline-return.json"
dotnet $runner --moving-sight saffron-tideworks .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --moving-sight reedline-conservatory .local-check/old .local-check/review "$report/reedline-sight.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/frontline_render_check.py $new $old $report --mode fallback
python game/qa/ferry_banks_check.py $new $report
python game/qa/saffron_vane_check.py $old $new $report
python game/qa/parallax_exposure_check.py $new $report
python game/qa/reedline_power_check.py $old $new "$report/reed-retest"
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed saffron-tideworks reedline-conservatory
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/vane/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/vane-bench --world saffron-tideworks --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

Compare [Reed](../game/verification/arda-worlds/vane/saffron-prior.json) and [Vane](../game/verification/arda-worlds/vane/saffron-return.json). Only the map revision and server hash differ. Both original seat pairs must stay protected. Crouched amber 5 meets the ramp before the winch when aiming toward cyan 7. In [the visual checks](../game/verification/arda-worlds/vane/saffron.json), verify paddle slots 1 through 19, keep the top saddle empty and retain the gaps between all three parcels. Inspect the hoist and lift plate from both sides.

Run `--openings --suite saffron` on the old checker first. Reuse the generated baseline for the new checker after obtaining its navigation report.

```powershell
dotnet "$report/saffron-earlier-checker/BotNavigationChecks.dll" --openings --suite saffron .local-check/old "$report/saffron-base.json"
dotnet $runner .local-check/review/wwwroot "$report/nav.json"
dotnet $runner --openings --suite saffron "$report/saffron-base.json" "$report/saffron-races.json" .local-check/review "$report/nav.json"
```

#### Rosevault Canvas follow-up

The [first comparison](../game/verification/arda-worlds/vane/rosevault-fallback.json) used the standard Canvas view and a second view waiting for image decoding. The [repeat](../game/verification/arda-worlds/vane/rosevault-repeat.json) uses the checked-in helper. It opens four pairs of pages in alternating edition order and reports the time for two changing headings in each view. Keep the camera fixed and record browser and GPU settings. The second view can benefit from warm caches. Check pixels independently because the sampled colour count alone cannot establish equality.

```powershell
python game/qa/rosevault_fallback_check.py $old $new "$report/rosevault-repeat.json"
```

### Reed checks

For the two test servers, give `tools/run_local.py` distinct `--data-dir` directories and use the corresponding `--port`. For a published server, set `ECONOMY_DB_PATH` to a fresh `economy.sqlite3` and `SOCIAL_DB_PATH` to a separate `social.json` in that server’s directory. The ranked store derives `economy.ranked.sqlite3` from the economy path. Use `Identity__Mail__Mode=Loopback` for the local test account. The waiting-room check now verifies that the signed-in profile can load its empty friends list before entering practice.

[Release evidence](../game/verification/arda-worlds/reed/README.md) compares Reedline Conservatory and Tideglass Works with Flask (`ebbe4f5`). Publish the Flask server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Reed on 5081 with separate test profiles. From the Reed repository root, use .NET 10 SDK, Node.js, Python 3, Playwright, Pillow and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$report = '.local-check/reed-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
dotnet game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll --balance .local-check/old .local-check/review "$report/balance.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
foreach ($run in @(@('old','reedline-earlier'),@('review','reedline-rooms'))) {
    $pub = ".local-check/$($run[0])"
    $copy = "$report/$($run[1])-checker"
    New-Item -ItemType Directory -Path $copy | Out-Null
    Copy-Item "$(Split-Path $runner)/*" $copy -Recurse
    Copy-Item "$pub/PrismYard.Server.dll" $copy -Force
    $clip = if ($run[0] -eq 'old') { 'reedline-prior' } else { 'reedline-return' }
    dotnet "$copy/BotNavigationChecks.dll" --reedline-return $pub "$report/$clip.json"
    dotnet "$copy/BotNavigationChecks.dll" --reedline-encounters $pub "$report/$($run[1]).json"
    $gate = $run[1] -replace "reedline", "tideglass"
    dotnet "$copy/BotNavigationChecks.dll" --tideglass-encounters $pub "$report/$gate.json"
}
dotnet $runner --tideglass-return .local-check/review "$report/tideglass-return.json"
dotnet $runner --moving-sight reedline-conservatory .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --moving-sight tideglass-works .local-check/old .local-check/review "$report/tideglass-sight.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/frontline_render_check.py $new $old $report --mode fallback
python game/qa/ferry_banks_check.py $new $report
python game/qa/reedline_power_check.py $old $new $report
python game/qa/parallax_exposure_check.py $new $report
python game/qa/tideglass_flasks_check.py $old $new "$report/tide-retest"
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed reedline-conservatory tideglass-works
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/reed/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/reed-bench --world reedline-conservatory --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

Compare the [Flask](../game/verification/arda-worlds/reed/reedline-prior.json) and [Reed](../game/verification/arda-worlds/reed/reedline-return.json) routes. Ignore only the revision and server hash. The raised inspection aims above the hub at terminals 7.18 and 8.52 in local mesh units. Both normal and raised views must retain the amber beacon and the separation between the cable tips. Compare the 108 player masks in [the album data](../game/verification/arda-worlds/reed/reedline.json). The opposite bank view fits just three central cells at 2×. The original machine stop shows five at both zooms.

The [second amber seat](../game/verification/arda-worlds/reed/README.md#amber-seat) starts at (5, 24). Compare scheduled actions, aim and pulse clearance before drawing conclusions from device counts. The 90 s room observation can include time after play ends.

### Flask checks

For the two test servers, give `tools/run_local.py` distinct `--data-dir` directories and use the corresponding `--port`. For a published server, set `ECONOMY_DB_PATH` to a fresh `economy.sqlite3` and `SOCIAL_DB_PATH` to a separate `social.json` in that server’s directory. The ranked store derives `economy.ranked.sqlite3` from the economy path. Use `Identity__Mail__Mode=Loopback` for the local test account. The waiting-room check now verifies that the signed-in profile can load its empty friends list before entering practice.

[Release evidence](../game/verification/arda-worlds/flask/README.md) compares Tideglass Works and Opal Viaduct with Trestle (`976ca76`). Publish the Trestle server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Flask on 5081 with separate test profiles. From the Flask repository root, use .NET 10 SDK, Node.js, Python 3, Playwright, Pillow and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$report = '.local-check/flask-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
dotnet game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll --balance .local-check/old .local-check/review "$report/balance.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
foreach ($run in @(@('old','tideglass-earlier'),@('review','tideglass-rooms'))) {
    $pub = ".local-check/$($run[0])"
    $copy = "$report/$($run[1])-checker"
    New-Item -ItemType Directory -Path $copy | Out-Null
    Copy-Item "$(Split-Path $runner)/*" $copy -Recurse
    Copy-Item "$pub/PrismYard.Server.dll" $copy -Force
    $clip = if ($run[0] -eq 'old') { 'tideglass-prior' } else { 'tideglass-return' }
    dotnet "$copy/BotNavigationChecks.dll" --tideglass-return $pub "$report/$clip.json"
}
dotnet $runner --opal-return .local-check/review "$report/opal-return.json"
dotnet $runner --moving-sight tideglass-works .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --moving-sight opal-viaduct .local-check/old .local-check/review "$report/opal-sight.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/frontline_render_check.py $new $old $report --mode fallback
python game/qa/ferry_banks_check.py $new $report
python game/qa/tideglass_flasks_check.py $old $new $report
python game/qa/parallax_exposure_check.py $new $report
python game/qa/opal_span_check.py $old $new "$report/opal-retest"
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed tideglass-works opal-viaduct
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/flask/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/flask-bench --world tideglass-works --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

Compare [the prior walks](../game/verification/arda-worlds/flask/tideglass-prior.json) with [the current walks](../game/verification/arda-worlds/flask/tideglass-return.json). Only the server hash and map revision should differ. Check `views[].sight` for the pump seal, the signal flag tip and the waterline under the flask. The camera crouches at the pump and rises 4.55 m at the sluice at 2×. The pool stays south of the playable area. In `tideglass.json`, compare the standing actors behind the pump from both sides.

Use the current checker with each publication’s own DLL. `--tideglass-encounters` records amber slot 1 at (23, 1). The first observations preceded the trace. Keep the first and repeat reports separate. `--salt-encounters` uses Salt Archive’s corresponding slot at (22, 6). A room can finish before its 90-second observation ends.

```powershell
foreach ($run in @(@('old','tideglass-earlier'),@('review','tideglass-rooms'))) {
    $pub = ".local-check/$($run[0])"
    $copy = "$report/$($run[1])-checker"
    $trace = $run[1] -replace "tideglass", "lift"
    dotnet "$copy/BotNavigationChecks.dll" --tideglass-encounters $pub "$report/$trace.json"
    $opal = $run[1] -replace "tideglass", "opal"
    dotnet "$copy/BotNavigationChecks.dll" --opal-encounters $pub "$report/$opal.json"
}
dotnet $runner --salt-encounters .local-check/review "$report/amber-control.json"
```

Compare [Trestle](../game/verification/arda-worlds/flask/lift-earlier.json) with [Flask](../game/verification/arda-worlds/flask/lift-rooms.json). Check target selection, round duration and visibility on each sampled action tick. After a hit the target may already have respawned when the sample is taken.

### Trestle checks

[Release evidence](../game/verification/arda-worlds/trestle/README.md) compares Opal Viaduct and Salt Archive with Ledger (`0a57e11`). Publish the Ledger server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Trestle on 5081 with separate test profiles. From the Trestle repository root, use .NET 10 SDK, Node.js, Python 3, Playwright, Pillow and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$report = '.local-check/trestle-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
dotnet game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll --balance .local-check/old .local-check/review "$report/balance.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
foreach ($run in @(@('old','opal-earlier'),@('review','opal-rooms'))) {
    $pub = ".local-check/$($run[0])"
    $copy = "$report/$($run[1])-checker"
    New-Item -ItemType Directory -Path $copy | Out-Null
    Copy-Item "$(Split-Path $runner)/*" $copy -Recurse
    Copy-Item "$pub/PrismYard.Server.dll" $copy -Force
    $clip = if ($run[0] -eq 'old') { 'opal-prior' } else { 'opal-return' }
    dotnet "$copy/BotNavigationChecks.dll" --opal-return $pub "$report/$clip.json"
}
dotnet $runner --salt-return .local-check/review "$report/salt-return.json"
dotnet $runner --moving-sight opal-viaduct .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --moving-sight salt-archive .local-check/old .local-check/review "$report/salt-sight.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/frontline_render_check.py $new $old $report --mode fallback
python game/qa/ferry_banks_check.py $new $report
python game/qa/opal_span_check.py $old $new $report
python game/qa/parallax_exposure_check.py $new $report
python game/qa/salt_register_check.py $old $new "$report/salt-retest"
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed opal-viaduct salt-archive
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/trestle/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/trestle-bench --world opal-viaduct --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

Compare [the prior walks](../game/verification/arda-worlds/trestle/opal-prior.json) with [the current walks](../game/verification/arda-worlds/trestle/opal-return.json). Only the server hash and map revision should differ. Inspect `views[].cameraSight` and the gameplay pulse results separately. The original pavilion footprint stops eight pulses toward the elevated car. Check both zooms on a phone and at 800 × 450. The selected 11.5 m detail lift keeps the loop and all five windows visible.

The first bot hits in Opal Viaduct arrive close to the short room cutoff. Test both modes on each release. The second command traces the amber bot from (22, 6) in Salt Archive. Read `amberSeat.events` as post-tick samples. A 90-second observation can include a finished round.

```powershell
foreach ($run in @(@('old','opal-earlier'),@('review','opal-rooms'))) {
    $pub = ".local-check/$($run[0])"
    $copy = "$report/$($run[1])-checker"
    dotnet "$copy/BotNavigationChecks.dll" --opal-encounters $pub "$report/$($run[1]).json"
    $trace = $run[1] -replace "opal", "salt"
    dotnet "$copy/BotNavigationChecks.dll" --salt-encounters $pub "$report/$trace.json"
}
```

Compare [Ledger](../game/verification/arda-worlds/trestle/opal-earlier.json) with [Trestle](../game/verification/arda-worlds/trestle/opal-rooms.json). Check all three bots’ device use and confirmed hits on opposing bots. Torso rays alone say nothing about range or aim.

### Ledger checks

[Release evidence](../game/verification/arda-worlds/ledger/README.md) compares Salt Archive and Dyer’s Cut with Cistern (`fa3a464`). Publish the Cistern server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Ledger on 5081 with separate test profiles. From the Ledger repository root, use .NET 10 SDK, Node.js, Python 3, Playwright, Pillow and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$report = '.local-check/ledger-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
dotnet game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll --balance .local-check/old .local-check/review "$report/balance.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
foreach ($run in @(@('old','salt-earlier'),@('review','salt-rooms'))) {
    $pub = ".local-check/$($run[0])"
    $copy = "$report/$($run[1])-checker"
    New-Item -ItemType Directory -Path $copy | Out-Null
    Copy-Item "$(Split-Path $runner)/*" $copy -Recurse
    Copy-Item "$pub/PrismYard.Server.dll" $copy -Force
    $clip = if ($run[0] -eq 'old') { 'salt-prior' } else { 'salt-return' }
    dotnet "$copy/BotNavigationChecks.dll" --salt-return $pub "$report/$clip.json"
}
dotnet $runner --dyer-return .local-check/review "$report/dyer-return.json"
dotnet $runner --moving-sight salt-archive .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --moving-sight marrakesh .local-check/old .local-check/review "$report/dyer-sight.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/frontline_render_check.py $new $old $report --mode fallback
python game/qa/ferry_banks_check.py $new $report
python game/qa/salt_register_check.py $old $new $report
python game/qa/parallax_exposure_check.py $new $report
python game/qa/dyer_census_check.py $old $new "$report/dyer-retest"
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed salt-archive marrakesh
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/ledger/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/ledger-bench --world salt-archive --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

Compare [the prior walks](../game/verification/arda-worlds/ledger/salt-prior.json) with [the current walks](../game/verification/arda-worlds/ledger/salt-return.json). Only the server hash and map revision should differ. Inspect `views[].targetSight` separately from the hit tests under `trips`. The 2× Dish reader camera rises 7.19 m and the paper drawer view crouches. The original wall still blocks shots. Keep the four battery columns separate. In `salt.json`, verify the same gap in column three of the middle row in both grids, all four original bounds and zero lost or gained pixels in the actor masks.

The short test found two device users in Gun Game. Follow the amber bot starting at (22, 6) in the longer tests. Run two 90-second rooms per mode on each build. Give each checker a separate copy of its own server DLL. The runner verifies the hash before loading any rooms.

```powershell
foreach ($run in @(@('old','salt-earlier'),@('review','salt-rooms'))) {
    $pub = ".local-check/$($run[0])"
    $copy = "$report/$($run[1])-checker"
    dotnet "$copy/BotNavigationChecks.dll" --salt-encounters $pub "$report/$($run[1]).json"
}
```

Compare [Cistern](../game/verification/arda-worlds/ledger/salt-earlier.json) with [Ledger](../game/verification/arda-worlds/ledger/salt-rooms.json). Check all three bots’ device use and confirmed hits on opposing bots. Torso rays alone say nothing about range or aim.

### Cistern checks

[Release evidence](../game/verification/arda-worlds/cistern/README.md) compares Dyer’s Cut and Cloudbell Conservatory with Vent (`a29c3e0`). Publish the Vent server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Cistern on 5081 with separate test profiles. From the Cistern repository root, use .NET 10 SDK, Node.js, Python 3, Playwright, Pillow and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$report = '.local-check/cistern-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
dotnet game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll --balance .local-check/old .local-check/review "$report/balance.json"
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/old/wwwroot .local-check/review/wwwroot "$report/paths.json" --all
foreach ($run in @(@('old','dyer-earlier'),@('review','dyer-rooms'))) {
    $pub = ".local-check/$($run[0])"
    $copy = "$report/$($run[1])-checker"
    New-Item -ItemType Directory -Path $copy | Out-Null
    Copy-Item "$(Split-Path $runner)/*" $copy -Recurse
    Copy-Item "$pub/PrismYard.Server.dll" $copy -Force
    $clip = if ($run[0] -eq 'old') { 'dyer-prior' } else { 'dyer-return' }
    dotnet "$copy/BotNavigationChecks.dll" --dyer-return $pub "$report/$clip.json"
}
dotnet $runner --cloudbell-return .local-check/review "$report/cloudbell-return.json"
dotnet $runner --moving-sight marrakesh .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --moving-sight cloudbell-conservatory .local-check/old .local-check/review "$report/cloudbell-sight.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/frontline_static_check.py $new $old "$report/static.json" --compare-poses "$report/views.json"
python game/qa/frontline_lighting_check.py $new --output "$report/lighting.json"
python game/qa/frontline_render_check.py $new $old $report --mode fallback
python game/qa/ferry_banks_check.py $new $report
python game/qa/dyer_census_check.py $old $new $report
python game/qa/parallax_exposure_check.py $new $report
python game/qa/cloudbell_pressure_check.py $old $new "$report/cloudbell-retest"
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed kiln-arcade rain-gardens cloudbell-conservatory marrakesh
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/cistern/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/cistern-bench --world marrakesh --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

Compare [the prior walks](../game/verification/arda-worlds/cistern/dyer-prior.json) with [the current walks](../game/verification/arda-worlds/cistern/dyer-return.json). Only the server hash and map revision should differ. Check `boundaryProbe`, the metre of travel and the sight tests at the corrected reader position. The ground zoom shows the gateway. Census lens raises the inspection camera by 4.55 m. Hidden jars crouches at 2×. The district carries the same fittings when either archived house is loaded. Use `python tools/run_local.py --city-draft marrakesh` or `--city-draft marrakesh-later` with a fresh profile to review them.

The 14-second room can stop before anyone fires. Run two 90-second rooms per mode on each build. Give each checker a separate copy of its own server DLL. The runner verifies the hash before loading any rooms.

```powershell
foreach ($run in @(@('old','dyer-earlier'),@('review','dyer-rooms'))) {
    $pub = ".local-check/$($run[0])"
    $copy = "$report/$($run[1])-checker"
    dotnet "$copy/BotNavigationChecks.dll" --dyer-encounters $pub "$report/$($run[1]).json"
}
```

Compare [Vent](../game/verification/arda-worlds/cistern/dyer-earlier.json) with [Cistern](../game/verification/arda-worlds/cistern/dyer-rooms.json). Check all three bots’ device use and confirmed hits on opposing bots. Torso rays alone say nothing about range or aim.

### Vent checks

[Release evidence](../game/verification/arda-worlds/vent/README.md) compares Cloudbell Conservatory and Rain Gardens with Rill (`4bcaaa9`). Publish the Rill server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Vent on 5081 with separate test profiles. From the Vent repository root, use .NET 10 SDK, Python 3, Playwright, Pillow and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$report = '.local-check/vent-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
dotnet game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll --balance .local-check/old .local-check/review "$report/balance.json"
dotnet $runner --cloudbell-return .local-check/old "$report/cloudbell-prior.json"
dotnet $runner --cloudbell-return .local-check/review "$report/cloudbell-return.json"
dotnet $runner --rain-return .local-check/review "$report/rain-return.json"
dotnet $runner --moving-sight cloudbell-conservatory .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --moving-sight rain-gardens .local-check/old .local-check/review "$report/rain-sight.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/ferry_banks_check.py $new $report
python game/qa/cloudbell_pressure_check.py $old $new $report
python game/qa/parallax_exposure_check.py $new $report
python game/qa/rain_tray_check.py $old $new "$report/rain-retest"
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed rain-gardens cloudbell-conservatory
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/vent/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/vent-bench --world cloudbell-conservatory --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

Compare [the prior walks](../game/verification/arda-worlds/vent/cloudbell-prior.json) with [the current walks](../game/verification/arda-worlds/vent/cloudbell-return.json). Only the server hash and map revision should differ. Inspect `trips[].fernBends` for the actual clearance and the distance from the guide point. The two inspection cameras use a low view at the gauges and a 9.8 m lift above the same spot at the roof.

The 14-second room can stop before anyone fires. Run two 90-second rooms per mode on each build. Give each checker a separate copy of its own server DLL. The runner verifies the hash before loading any rooms.

```powershell
foreach ($run in @(@('old','glass-prior'),@('review','glass-rooms'))) {
    $pub = ".local-check/$($run[0])"
    $copy = "$report/$($run[1])-checker"
    New-Item -ItemType Directory -Path $copy | Out-Null
    Copy-Item "$(Split-Path $runner)/*" $copy -Recurse
    Copy-Item "$pub/PrismYard.Server.dll" $copy -Force
    dotnet "$copy/BotNavigationChecks.dll" --cloudbell-encounters $pub "$report/$($run[1]).json"
}
```

Compare [Rill](../game/verification/arda-worlds/vent/glass-prior.json) with [Vent](../game/verification/arda-worlds/vent/glass-rooms.json). Check all three bots’ device use and confirmed hits on opposing bots. Torso rays alone say nothing about range or aim.

### Rill checks

[Release evidence](../game/verification/arda-worlds/rill/README.md) compares Rain Gardens and Kiln Arcade with Foundry (`23c891a`). Publish the Foundry server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Rill on 5081 with separate test profiles. From the Rill repository root, use .NET 10 SDK, Python 3, Playwright, Pillow and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$report = '.local-check/rill-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
dotnet game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll --balance .local-check/old .local-check/review "$report/balance.json"
dotnet $runner --rain-return .local-check/old "$report/rain-prior.json"
dotnet $runner --rain-return .local-check/review "$report/rain-return.json"
dotnet $runner --kiln-return .local-check/review "$report/kiln-return.json"
dotnet $runner --moving-sight rain-gardens .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --moving-sight kiln-arcade .local-check/old .local-check/review "$report/kiln-sight.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/ferry_banks_check.py $new $report
python game/qa/rain_tray_check.py $old $new $report
python game/qa/parallax_exposure_check.py $new $report
python game/qa/kiln_splint_check.py $old $new "$report/kiln-retest"
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed kiln-arcade rain-gardens cloudbell-conservatory marrakesh
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/rill/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/rill-bench --world rain-gardens --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

Compare [the previous circuits](../game/verification/arda-worlds/rill/rain-prior.json) with [the current run](../game/verification/arda-worlds/rill/rain-return.json). Only the server hash and map revision should differ. The exchange checks use the archived 36.10 m turn and the released 36.65 m turn. Keep the archive files in place. The [equipment check](../game/qa/rain_tray_check.py) reads the three scanner rows independently. At 2× the Hidden tray camera crouches while the Rain gauge inspection rises 5.85 m above the same ground point. The canopy suite compares the real starts on both publications.

### Foundry checks

[Release evidence](../game/verification/arda-worlds/foundry/README.md) compares Kiln Arcade and Parallax with Aperture (`5f850d6`). Publish the Aperture server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Foundry on 5081 with separate test profiles. From the Foundry repository root, use .NET 10 SDK, Python 3, Playwright, Pillow and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$report = '.local-check/foundry-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet build game/work/full-game/checks/CityDistrictRoutes -c Release
dotnet game/work/full-game/checks/CityDistrictRoutes/bin/Release/net10.0/CityDistrictRoutes.dll --balance .local-check/old .local-check/review "$report/balance.json"
dotnet $runner --kiln-return .local-check/old "$report/kiln-prior.json"
dotnet $runner --kiln-return .local-check/review "$report/kiln-return.json"
dotnet $runner --parallax-return .local-check/review "$report/parallax-return.json"
dotnet $runner --moving-sight kiln-arcade .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --moving-sight observatory .local-check/old .local-check/review "$report/peak-sight.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/ferry_banks_check.py $new $report
python game/qa/kiln_splint_check.py $old $new $report
python game/qa/parallax_exposure_check.py $new $report
python game/qa/parallax_sweep_check.py $old $new "$report/peak-retest"
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed observatory kiln-arcade rain-gardens cloudbell-conservatory marrakesh
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/foundry/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/foundry-bench --world kiln-arcade --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

The [signed movement run](../game/verification/arda-worlds/foundry/paths.json) starts at the old walking points. Use [KilnReturn](../game/qa/BotNavigationChecks/KilnReturn.cs) to check the real spawn connector separately. The balance check accepts one reviewed difference, cyan seat zero moving from (0, −16) to (2.25, −16). The [six-second comparison](../game/verification/arda-worlds/foundry/sight.json) counts that runner separately, requires fewer exposed samples and rejects any newly visible sample or any other runner changing track. Race reports use one-based seat numbers. Use the canopy suite to compare both publications. Keep the archive files at their original repository paths for the workshop walks.

### Aperture checks

[Release evidence](../game/verification/arda-worlds/aperture/README.md) compares Parallax and Spindle Quay with Selvedge (`a58e220`). Publish the Selvedge server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Aperture on 5081 with separate test profiles. From the Aperture repository root, use .NET 10 SDK, Python 3, Playwright, Pillow and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$report = '.local-check/aperture-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet $runner --spindle-return .local-check/review "$report/spindle-return.json"
dotnet $runner --parallax-return .local-check/review "$report/parallax-return.json"
dotnet $runner --moving-sight observatory .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --moving-sight cape-town .local-check/old .local-check/review "$report/quay-sight.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/ferry_banks_check.py $new $report
python game/qa/parallax_sweep_check.py $old $new $report
python game/qa/parallax_exposure_check.py $new $report
python game/qa/spindle_sails_check.py $old $new "$report/quay-retest"
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed observatory cape-town
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/aperture/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/aperture-bench --world observatory --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

Run the checks from the repository root for the archived plate cabinet and dome views. At 2× the chart camera rises 56 cm while the walking position stays on the snow. Verify [three separate gold tabs](../game/verification/arda-worlds/aperture/parallax.json) on both sides of the mirrors. The [exposure check](../game/verification/arda-worlds/aperture/plates.json) counts bright clusters of 14 or more pixels in each direction and checks the original plate returns. The [dispatch races](../game/verification/arda-worlds/aperture/dispatch-races.json) compare the same opening routes against Selvedge. The replay toggles multi-draw on one Aperture package.

### Selvedge checks

[Release evidence](../game/verification/arda-worlds/selvedge/README.md) compares Spindle Quay and Kestrel Cableway with Lamplight (`a08fd38`). Publish the Lamplight server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Selvedge on 5081 with separate test profiles. From the Selvedge repository root, use .NET 10 SDK, Python 3, Playwright, Pillow and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$report = '.local-check/selvedge-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet $runner --spindle-return .local-check/review "$report/spindle-return.json"
dotnet $runner --kestrel-return .local-check/review "$report/kestrel-return.json"
dotnet $runner --moving-sight cape-town .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --moving-sight kestrel-cableway .local-check/old .local-check/review "$report/cable-sight.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/ferry_banks_check.py $new $report
python game/qa/spindle_sails_check.py $old $new $report
python game/qa/kestrel_lamp_check.py $old $new "$report/cable-retest"
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed depot kestrel-cableway cape-town
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/selvedge/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/selvedge-bench --world cape-town --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

Run the checks from the repository root for the signed workshop and harbour routes. The saved draft uses the original house scene. Only its integrated release hash changed. Verify three separate pairs of sails under the straps and two triangles beside the scanner tick in [both renderers](../game/verification/arda-worlds/selvedge/spindle.json). At 2× the crane inspection lens rises 7.8 m above the ground. Both player walks remain on level ground. Compare the [relay races](../game/verification/arda-worlds/selvedge/relay-races.json) to Lamplight. The replay toggles multi-draw on the same Selvedge build.

### Lamplight checks

[Release evidence](../game/verification/arda-worlds/lamplight/README.md) compares Kestrel Cableway and Cinder Library with Bookmark (`874f81e`). Publish the Bookmark server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Lamplight on 5081 with separate test profiles. From the Lamplight repository root, use .NET 10 SDK, Python 3, Playwright, Pillow and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$report = '.local-check/lamplight-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet $runner --cinder-return .local-check/review "$report/cinder-return.json"
dotnet $runner --kestrel-return .local-check/review "$report/kestrel-return.json"
dotnet $runner --moving-sight kestrel-cableway .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --moving-sight cinder-library .local-check/old .local-check/review "$report/library-sight.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/ferry_banks_check.py $new $report
python game/qa/kestrel_lamp_check.py $old $new $report
python game/qa/cinder_bookmark_check.py $old $new "$report/library-retest"
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed depot cinder-library kestrel-cableway cape-town
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/lamplight/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/lamplight-bench --world kestrel-cableway --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

Run the navigation checks from the repository root so the carrier walk archive is available. [Kestrel Cableway](../game/verification/arda-worlds/lamplight/kestrel.json) needs three amber marks on each face of the radio and powered case, with two sets on each survey panel. The scenic 2× camera is elevated. Test walking and actor cover on the ground. Check [all three relay maps](../game/verification/arda-worlds/lamplight/relay-races.json) against Bookmark. The performance replay switches multi-draw on and off on the same Lamplight build.

### Bookmark checks

[Release evidence](../game/verification/arda-worlds/bookmark/README.md) compares Cinder Library and Switchyard with Semaphore (`06b0d80`). Publish the Semaphore server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Bookmark on 5081 with separate test profiles. From the Bookmark repository root, use .NET 10 SDK, Python 3, Playwright, Pillow and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$report = '.local-check/bookmark-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet $runner --cinder-return .local-check/review "$report/cinder-return.json"
dotnet $runner --switchyard-return .local-check/review "$report/switchyard-return.json"
dotnet $runner --moving-sight cinder-library .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --moving-sight depot .local-check/old .local-check/review "$report/tram-sight.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/ferry_banks_check.py $new $report
python game/qa/cinder_bookmark_check.py $old $new $report
python game/qa/switchyard_tram_check.py $old $new "$report/tram-retest"
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed depot cinder-library harbor
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/bookmark/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/bookmark-bench --world cinder-library --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

Run from the repository root for the archived Switchyard contacts. Compare the three shared sectors against [Semaphore](../game/verification/arda-worlds/semaphore/folio-races.json) using the [new folio races](../game/verification/arda-worlds/bookmark/folio-races.json). [Cinder Library](../game/verification/arda-worlds/bookmark/cinder.json) needs four distinct spine groups and four separate machine symbols at both zoom levels. The close-up lens at the mast is elevated. The two new detours stay on the ground. The replay toggles multi-draw on the same Bookmark package.

### Semaphore checks

[Release evidence](../game/verification/arda-worlds/semaphore/README.md) compares Switchyard and Breakwater with Drawdown (`1fdbbdb`). Publish the Drawdown server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Semaphore on 5081 with separate test profiles. From the Semaphore repository root, use .NET 10 SDK, Python 3, Playwright, Pillow and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$report = '.local-check/semaphore-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet $runner --switchyard-return .local-check/review "$report/switchyard-return.json"
dotnet $runner --breakwater-return .local-check/review "$report/breakwater-return.json"
dotnet $runner --moving-sight depot .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --moving-sight harbor .local-check/old .local-check/review "$report/tug-sight.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/ferry_banks_check.py $new $report
python game/qa/switchyard_tram_check.py $old $new $report
python game/qa/breakwater_check.py $old $new "$report/tug-retest"
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed depot cinder-library harbor
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/semaphore/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/semaphore-bench --world depot --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

Run the Switchyard check from the repository root so it can compare both first-contact matrices with the archived Brass run. Use [folio races](../game/verification/arda-worlds/semaphore/folio-races.json) for the three sectors sharing the same module. Cinder Library inherits the module revision and retains its measured rendering cost. The room replay toggles multi-draw within Semaphore. [Fixed cameras](../game/verification/arda-worlds/semaphore/views.json) compare submitted geometry with Drawdown.

### Drawdown checks

[Release evidence](../game/verification/arda-worlds/drawdown/README.md) compares Breakwater and Coil Market with Postmark (`7be30ca`). Publish the Postmark server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Drawdown on 5081 with separate test profiles. From the Drawdown repository root, use .NET 10 SDK, Python 3, Playwright, Pillow and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$report = '.local-check/drawdown-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet $runner --breakwater-return .local-check/review "$report/breakwater-return.json"
dotnet $runner --coil-return .local-check/review "$report/coil-return.json"
dotnet $runner --moving-sight harbor .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --moving-sight tokyo .local-check/old .local-check/review "$report/mail-sight.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/ferry_banks_check.py $new $report
python game/qa/breakwater_check.py $old $new $report
python game/qa/coil_check.py $old $new "$report/mail-retest"
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed depot cinder-library harbor tokyo
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/drawdown/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/drawdown-bench --world harbor --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

Breakwater, Cinder Library and Switchyard share the folio module. Only Breakwater changes its equipment there. Coil Market changes through its local mail fittings. Compare the 20 matched poses per sector in [views.json](../game/verification/arda-worlds/drawdown/views.json). The two arms of the room replay run the same Drawdown build with multi-draw off and on. Check both Water tug stops separately. The district postcard retains its direct exit, and only the crew stop offers the stern view.

### Postmark checks

[Release evidence](../game/verification/arda-worlds/postmark/README.md) compares Coil Market and Glaze Circuit with Sprout (`c9c51d6`). Publish the Sprout server from a separate checkout to the current checkout’s `.local-check/old`. Run it on 5082 and Postmark on 5081 with separate test profiles. From the Postmark repository root, use .NET 10 SDK, Python 3, Playwright, Pillow and Chrome. Choose fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$report = '.local-check/postmark-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet $runner --coil-return .local-check/review "$report/coil-return.json"
dotnet $runner --glaze-return .local-check/review "$report/glaze-return.json"
dotnet $runner --moving-sight tokyo .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --moving-sight seoul .local-check/old .local-check/review "$report/seed-sight.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/ferry_banks_check.py $new $report
python game/qa/coil_check.py $old $new $report
python game/qa/glaze_check.py $old $new "$report/seed-retest"
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides --changed opal-viaduct saffron-tideworks tokyo seoul
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/postmark/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/postmark-bench --world tokyo --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

Coil Market, Opal Viaduct and Saffron Tideworks share the dispatch module. Glaze Circuit has a local rendering change. The four changed revisions are listed explicitly in the frame comparison. The remaining 20 must have identical revisions and crossing images. Verify the gate by reading the zero and seven in camera order on both sides. All 52 Glaze Circuit comparison images should match Sprout. In `glaze-return.json`, compare the scripted `studioTurns` against `jambPass` and `jambContactTicks` for each bot.

### Sprout checks

[Release evidence](../game/verification/arda-worlds/sprout/README.md) compares Glaze Circuit and Cerulean Lift with Hoist (`554f809`). Publish the server from a separate Hoist checkout to the current checkout’s `.local-check/old`. Use independent test profiles and run Hoist on 5082 and Sprout on 5081. Run these commands at the Sprout repository root with .NET 10 SDK, Python 3, Playwright, Pillow and Chrome. Use fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$report = '.local-check/sprout-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet $runner --cerulean-return .local-check/review "$report/cerulean-return.json"
dotnet $runner --glaze-return .local-check/review "$report/glaze-return.json"
dotnet $runner --moving-sight seoul .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --moving-sight lisbon .local-check/old .local-check/review "$report/lift-sight.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/ferry_banks_check.py $new $report
python game/qa/glaze_check.py $old $new $report
python game/qa/cerulean_check.py $old $new "$report/lift-retest"
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/sprout/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/sprout-bench --world seoul --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

For the Cerulean Lift run, all 52 images should match Hoist. On Glaze Circuit the two vents fit at both zooms from the tile yard and reverse lane. The signed Kiln vents close view isolates one vent. Seed tray uses the existing low inspection lens at 2×. Verify the phone framing in the four 320 px PNGs from the detour check. A scripted crouched lap can replan once at the north studio door. Compare the real bot turns in `glaze-return.json` as a separate check.

### Hoist checks

[Release evidence](../game/verification/arda-worlds/hoist/README.md) compares Cerulean Lift to Cadence (`12c6528`). From a separate checkout of Cadence, publish its server into the current checkout’s `.local-check/old` and run that edition on 5082. Use the current game on 5081. Use separate test profiles for these servers. Run the following from the Hoist repository root with .NET 10 SDK, Python 3, Playwright, Pillow and Chrome available. Use fresh output directories.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$report = '.local-check/hoist-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet $runner --cerulean-return .local-check/review "$report/cerulean-return.json"
dotnet $runner --resonance-return .local-check/review "$report/resonance-return.json"
dotnet $runner --moving-sight lisbon .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --moving-sight rio-de-janeiro .local-check/old .local-check/review "$report/music-sight.json"
dotnet $runner --dyers-contact .local-check/review "$report/dyers-contact.json"
dotnet build game/qa/BotNavigationChecks -c Release -o .local-check/old-runner
Copy-Item .local-check/old/PrismYard.Server.dll .local-check/old-runner/PrismYard.Server.dll -Force
dotnet .local-check/old-runner/BotNavigationChecks.dll --dyers-contact .local-check/old "$report/dyers-cadence.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/ferry_banks_check.py $new $report
python game/qa/cerulean_check.py $old $new $report
python game/qa/resonance_check.py $old $new "$report/music-retest"
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/hoist/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/hoist-bench --world lisbon --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

The old runner uses its own copy of Cadence’s server assembly. Keep the new runner intact. Compare the two reports’ `trials` arrays. The .NET 10 diagnostic sets the internal Stopwatch fields in a test room to simulate the same elapsed intervals for both builds. It cannot recover the clock of a previous unrecorded match. Compare phone and desktop tour output with the **Hoist** clues, including the red cross. Use Cadence as the image baseline.

### Cadence checks

[Explore Resonance](http://127.0.0.1:5081/?world=rio-de-janeiro). Choose **Explore world → Visit front line → Machine log → Centre strip**. Check the dark outer cabinets and four lights in the centre. Choose **Carrier loop → Back to route → Visit crossing → Visit outpost → Crew mark → Radio lane**. Compare the five keys with the tower header at 1× and use **Five beats** to return. [Offline album](../game/verification/arda-worlds/cadence/index.html).

Optional checks require .NET 10 SDK, Python 3, Playwright, Pillow and Chrome. Serve Cadence on 5081 and Spindle (`7eba4b2`) from a separate checkout and profile on 5082. Publish Spindle to the absolute path of the Cadence checkout's `.local-check/old` directory for the sight tests. Run from the Cadence root.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$report = '.local-check/cadence-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet $runner --frostwheel-return .local-check/review "$report/frostwheel-return.json"
dotnet $runner --resonance-return .local-check/review "$report/resonance-return.json"
dotnet $runner --moving-sight rio-de-janeiro .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --moving-sight montreal .local-check/old .local-check/review "$report/snow-sight.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/ferry_banks_check.py $new $report
python game/qa/resonance_check.py $old $new $report
python game/qa/frostwheel_check.py $old $new "$report/snow-retest"
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/cadence/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/cadence-bench --world rio-de-janeiro --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

The [movement test](../game/verification/arda-worlds/cadence/resonance-return.json) follows the signed locations, holds forward against the seawall for 60 ticks and measures both directions across the deck. The [render check](../game/verification/arda-worlds/cadence/resonance.json) counts disjoint column runs of the same feature. A run needs at least two adjacent columns and 1% of the matching pixels to exclude thin edge fragments. The separate geometry assertion requires four lamps per face, all in the middle bay. Compare these counts with the unmodified phone captures and 108 WebGL depth masks.

### Spindle checks

[Explore Frostwheel](http://127.0.0.1:5081/?world=montreal). Choose **Explore world → Visit front line → Crew mark → Market stoops**. Look for both wheels before zooming in. Choose **Market wheel → Back to route → Visit crossing → Visit machine → Machine log → Rescue steps**. Move, zoom and use **Press cycle** to return. [Offline comparisons](../game/verification/arda-worlds/spindle/index.html).

For optional comparisons use .NET 10 SDK, Python 3, Playwright, Pillow and Chrome. Serve Spindle on port 5081 and Carbon (`277010e`) from a separate checkout and profile on port 5082. Publish Carbon to the absolute location of the Spindle checkout's `.local-check/old` directory before running the sight comparisons. Run these commands from the Spindle root.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$report = '.local-check/spindle-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet $runner --frostwheel-return .local-check/review "$report/frostwheel-return.json"
dotnet $runner --ink-return .local-check/review "$report/ink-return.json"
dotnet $runner --moving-sight montreal .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --moving-sight melbourne .local-check/old .local-check/review "$report/ink-sight.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/ferry_banks_check.py $new $report
python game/qa/frostwheel_check.py $old $new $report
python game/qa/ink_press_check.py $old $new "$report/ink-retest"
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/spindle/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
python game/qa/frontline_audio_check.py $new --waiting-room --output "$report/audio.json"
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/spindle-bench --world montreal --output "$report/performance.json" --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

The [rescue test](../game/verification/arda-worlds/spindle/frostwheel-return.json) uses authoritative movement for both teams and stances. Its final two circuits exercise the shipped standing bot steering. The [image test](../game/verification/arda-worlds/spindle/frostwheel.json) checks native snow, both renderers and WebGL actor depth. From Rescue steps the line through the near corner falls inside the press. Project to the far corner to verify an actor partially in view. Check the side-by-side images locally with `game/verification/arda-worlds/spindle/index.html`.

### Carbon checks

[Open Ink Junction](http://127.0.0.1:5081/?world=melbourne) and choose **Explore world → Visit front line**. Choose **Machine log → On air** for the clock horns. Choose **Print embargo → Back to route → Visit crossing → Visit outpost → Crew mark → Delivery lane** for the press. Try a postcard at 2×, then choose **Last edition** and verify that position and zoom return. [Offline album](../game/verification/arda-worlds/carbon/index.html).

For optional QA use .NET 10 SDK, Python 3, Playwright, Pillow and Chrome. Serve Carbon on 5081 and Ember (`4b00688`) from another checkout and profile on 5082. For sight tests publish Ember into the absolute path of the Carbon checkout's `.local-check/old` first. Run the following from the Carbon root. Keep the matches isolated from live profiles.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$report = '.local-check/carbon-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet $runner --ferry-return .local-check/review game/work/full-game/checks/CityDistrictRoutes/place-routes.json "$report/ferry-return.json"
dotnet $runner --coalclay-return .local-check/review "$report/coalclay-return.json"
dotnet $runner --coalclay-turn .local-check/review "$report/coalclay-turn.json"
dotnet $runner --ink-return .local-check/review "$report/ink-return.json"
dotnet $runner --moving-sight melbourne .local-check/old .local-check/review "$report/sight.json"
dotnet $runner --moving-sight gyumri .local-check/old .local-check/review "$report/coalclay-sight.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/ferry_tour_check.py $new $report
python game/qa/ferry_banks_check.py $new $report
python game/qa/coalclay_check.py $old $new $report
python game/qa/ink_press_check.py $old $new $report
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/carbon/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
```

The [corner report](../game/verification/arda-worlds/carbon/coalclay-turn.json) replays the older exact-stop walker, its adjusted targets and the shipped steering code on the same build. Only intermediate QA mesh points can move away from a tangent obstacle. The signed positions stay fixed. In [Ink Junction](../game/verification/arda-worlds/carbon/ink-return.json), examine each trip's delivery and detour records for physical access. The press and kiln image tests share the capture and actor-mask checks. Their JSON receipts and image names are distinct.

### Ember checks

[Open Coalclay](http://127.0.0.1:5081/?world=gyumri) and choose **Explore world → Visit front line → Visit crossing → Visit machine → Machine log → Cold kilns**. Use **2×**, then **Power diversion**. At [Rime Ferry](http://127.0.0.1:5081/?world=stockholm) choose **Visit outpost → Crew mark → Both banks** after the crossing. Both detours preserve the outpost camera. [Review the comparisons](../game/verification/arda-worlds/ember/index.html) in a local browser.

For optional QA use .NET 10 SDK, Python 3, Playwright, Pillow and Chrome. Serve Ember on 5081 and Lantern (`e6ca16e`) from a separate checkout and profile on 5082. For sight tests publish Lantern into the absolute path of the Ember checkout's `.local-check/old` first. Run from the Ember root.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$report = '.local-check/ember-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet $runner --ferry-return .local-check/review game/work/full-game/checks/CityDistrictRoutes/place-routes.json "$report/ferry-return.json"
dotnet $runner --coalclay-return .local-check/review "$report/coalclay-return.json"
dotnet $runner --moving-sight stockholm .local-check/old .local-check/review "$report/ferry-sight.json"
dotnet $runner --moving-sight gyumri .local-check/old .local-check/review "$report/sight.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/ferry_tour_check.py $new $report
python game/qa/ferry_banks_check.py $new $report
python game/qa/coalclay_check.py $old $new $report
python game/qa/ferry_lock_check.py $old $new $report
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/ember/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
```

The [Coalclay circuits](../game/verification/arda-worlds/ember/coalclay-return.json) include the wheelwright arch, all three room markers and both stances. When a scripted walker stops for 30 consecutive ticks on an intermediate mesh cell it can request one new path that avoids the cell. The report records each retry. Signed stops and archived route legs cannot skip or reroute. The test driver uses exact stops. Live BotRoute steering follows longer runs. The Carbon checks above cover this corner with live steering.

### Lantern checks

[Open Rime Ferry](http://127.0.0.1:5081/?world=stockholm). Choose **Explore world → Visit front line → Visit crossing → Cover view → Trace signal → Quay view**. Return with **Back to route**, choose **Other side** and repeat. Check the [album](../game/verification/arda-worlds/lantern/index.html) offline.

Use .NET 10 SDK, Python 3, Playwright, Pillow and Chrome. These optional QA commands assume separate profiles and two builds. Serve Lantern on 5081 and Marquee (`b2162ba`) on 5082. Launch the latter from a separate checkout. Run the following from the Lantern root. For the moving sight comparison publish the old server into the absolute path of the Lantern checkout's `.local-check/old` directory first.

```powershell
python tools/run_local.py --check-drafts
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
$runner = 'game/qa/BotNavigationChecks/bin/Release/net10.0/BotNavigationChecks.dll'
$report = '.local-check/lantern-tour'
New-Item -ItemType Directory -Force -Path $report | Out-Null
dotnet $runner --ferry-return .local-check/review game/work/full-game/checks/CityDistrictRoutes/place-routes.json "$report/ferry-return.json"
dotnet $runner --moving-sight stockholm .local-check/old .local-check/review "$report/sight.json"
$old = 'http://127.0.0.1:5082'
$new = 'http://127.0.0.1:5081'
python game/qa/ferry_tour_check.py $new $report
python game/qa/ferry_signal_check.py $old $new $report
python game/qa/ferry_lock_check.py $old $new $report
python game/qa/frontline_crossings_check.py $new $old $report --phase frames --both-sides
Copy-Item game/verification/arda-worlds/capstan/districts.json $report
foreach ($name in 'cover','crew','machine') {
    Copy-Item "game/verification/arda-worlds/lantern/$name.json" $report
}
foreach ($size in 'desktop','phone') {
    python game/qa/frontline_crossings_check.py $new $old $report --phase $size --districts --covers --crew --reference $report --machines --crew-reference $report
}
```

The shared art modules change the revision for all 24 sectors. Regenerate all crossings. The two southern test lines are samples of one corridor. The [baseline controls](../game/verification/arda-worlds/lantern/ferry-controls.json) and [current circuits](../game/verification/arda-worlds/lantern/ferry-return.json) identify their respective server binaries. The selected scene hash in the city draft manifest follows the release. The saved house variants retain their original contents.

### Marquee checks

Open [Rosevault](http://127.0.0.1:5081/?world=yerevan) and follow **Explore world → Visit front line → Visit crossing → Cover view → Next sign**. The first click after the clock frames the overhead name. Use **2×** and **Save postcard**. Choose **Back to route**, **Other side** and **Cover view** to see the opposite faces. The [offline album](../game/verification/arda-worlds/marquee/index.html) includes both approaches and a control facing away.

The optional checks below use .NET 10 SDK, Python 3, Playwright and Chrome. Use two separate local profiles, the current build on 5081 and Porter (`ebeeb61`) on 5082. The tour and Opal tests can run with the current build alone.

```text
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
dotnet test game/qa/BotNavigationChecks -c Release --no-build
dotnet run --project game/qa/BotNavigationChecks -c Release --no-build -- --opal-return .local-check/review .local-check/opal-return.json
python game/qa/platform_tour_check.py http://127.0.0.1:5081 .local-check/panels
python game/qa/station_sign_check.py http://127.0.0.1:5082 http://127.0.0.1:5081 .local-check/sign
python game/qa/platform_cover_check.py http://127.0.0.1:5082 http://127.0.0.1:5081 .local-check/platform --sign-update
python game/qa/frontline_crossings_check.py http://127.0.0.1:5081 http://127.0.0.1:5082 .local-check/station-tour --phase frames --both-sides --changed yerevan
```

The crossing checker visits every sector. With `--changed yerevan` it requires only the station revision to change. Both native images in every other sector must match, and the report omits duplicate image files. For the keyboard and touch passes follow the Porter commands below with the new output directory. The earlier cover, crew, district and machine poses remain valid. The platform check keeps its original default for the Brass to Porter comparison. The sign update mode requires both a changed departure board frame and an unchanged control.

The [Opal return check](../game/qa/BotNavigationChecks/OpalReturn.cs) uses the DLL from the publication being tested. It turns and aims players from both teams, checks torso sight against the pulse, changes stance during the middle 20 ticks of a one-second hold and verifies exact transition ticks. [Results and limitations](../game/verification/arda-worlds/marquee/README.md).

### Porter checks

In [Rosevault](http://127.0.0.1:5081/?world=yerevan) open **Explore world → Visit front line → Visit crossing → Cover view**. Both directions lead to the clock at four. Back to route restores the entrance you selected. The [two-sided album](../game/verification/arda-worlds/porter/index.html#5) works offline. [Porter results](../game/verification/arda-worlds/porter/README.md) cover the station, the truck and the survey cabinet under the bridge.

The following examples run from the repository root with the .NET 10 SDK. For the optional Python browser checks install the Playwright package and Chrome. Use a separate directory for each publication. Serve the current build on 5081 and the preceding Brass checkout (`50d566a`) on 5082 with its own data. The examples use `.local-check/review` for Porter and `.local-check/brass-player` for the previous publication.

```text
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet build game/qa/BotNavigationChecks -c Release
dotnet run --project game/qa/BotNavigationChecks -c Release --no-build -- .local-check/review/wwwroot .local-check/navigation.json
dotnet run --project game/qa/BotNavigationChecks -c Release --no-build -- --moving-sight opal-viaduct .local-check/brass-player .local-check/review .local-check/moving-sight.json
dotnet run --project game/qa/BotNavigationChecks -c Release --no-build -- --openings --suite openings game/verification/arda-worlds/porter/races.json .local-check/races.json .local-check/review .local-check/navigation.json
dotnet run --project game/qa/BotNavigationChecks -c Release --no-build -- --openings --suite dispatch game/verification/arda-worlds/porter/truck-races.json .local-check/dispatch.json .local-check/review .local-check/navigation.json
python game/qa/platform_cover_check.py http://127.0.0.1:5082 http://127.0.0.1:5081 .local-check/platform-check
python game/qa/coil_rack_check.py http://127.0.0.1:5082 http://127.0.0.1:5081 .local-check/truck-check
python game/qa/frontline_crossings_check.py http://127.0.0.1:5081 http://127.0.0.1:5082 .local-check/porter-tour --phase frames --both-sides
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/station-replay --world yerevan --output .local-check/porter-tour/performance.json --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

The moving sight check uses the candidate server for both maps. It tests 360 ticks at 60 Hz across 64 pairs, two deck assignments and two sight directions. It writes the result before failing any added sight or changed player position. Compare the screened count to the saved receipt as well. Use `yerevan` and `tokyo` for unchanged movement and sight controls. For separate before and after server binaries follow the opening race protocol below.

Use the new cover reference with the existing instrument, outpost and district stops. The commands below use the tour directory created by the frames pass.

```text
python -c "from pathlib import Path; import shutil; p=Path('.local-check/porter-tour'); root=Path('game/verification/arda-worlds'); [shutil.copyfile(root/v/name,p/name) for v,name in [('porter','cover.json'), ('brass','machine.json'), ('capstan','districts.json')]]"
python game/qa/frontline_crossings_check.py http://127.0.0.1:5081 http://127.0.0.1:5082 .local-check/porter-tour --phase desktop --districts --covers --crew --crew-reference game/verification/arda-worlds/enamel --machines
python game/qa/frontline_crossings_check.py http://127.0.0.1:5081 http://127.0.0.1:5082 .local-check/porter-tour --phase phone --districts --covers --crew --crew-reference game/verification/arda-worlds/enamel --machines
```

### Brass checks

[Brass](../game/verification/arda-worlds/brass/README.md) adds a machine stop to the opposite end of the tour from the crew stop. The 24 [instrument diagrams](../game/work/full-game/PrismYard.Server/wwwroot/assets/machine-panels.js) sit in the existing solid. [Machine log](../game/work/full-game/PrismYard.Server/wwwroot/frontline-tour.js) and Crew mark use the same zoom framing. Both are optional detours in Explore. The [two Switchyard panels](../game/verification/arda-worlds/brass/switch.json) retain their west edge. The interlock camera still aims at the centre of panel 7, so its heading changes by about 1.44°. Use the new cover reference.

Start the local game on 5081 and run the following from the project root. Use Python, Playwright and Chrome for browser checks. The saved views allow a single current checkout to exercise all 24 tours. Store fresh results under `.local-check`.

```text
python -c "from pathlib import Path; import shutil; p=Path('.local-check/brass-tour'); p.mkdir(parents=True,exist_ok=True); root=Path('game/verification/arda-worlds'); [shutil.copyfile(root/'brass'/name,p/name) for name in ('crossings.json','machine.json','cover.json')]; shutil.copyfile(root/'capstan'/'districts.json',p/'districts.json')"
python game/qa/frontline_crossings_check.py http://127.0.0.1:5081 http://127.0.0.1:5081 .local-check/brass-tour --phase desktop --districts --covers --crew --crew-reference game/verification/arda-worlds/enamel --machines
python game/qa/frontline_crossings_check.py http://127.0.0.1:5081 http://127.0.0.1:5081 .local-check/brass-tour --phase phone --districts --covers --crew --crew-reference game/verification/arda-worlds/enamel --machines
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet run --project game/qa/BotNavigationChecks -c Release -- .local-check/review/wwwroot .local-check/navigation.json
dotnet run --project game/qa/BotNavigationChecks -c Release -- --openings --suite folio game/verification/arda-worlds/brass/races.json .local-check/folio.json .local-check/review .local-check/navigation.json
dotnet run --project game/qa/BotNavigationChecks -c Release -- --openings --suite dispatch game/verification/arda-worlds/brass/truck-races.json .local-check/dispatch.json .local-check/review .local-check/navigation.json
dotnet run --project game/qa/BotNavigationChecks -c Release -- --encounters .local-check/review .local-check/encounters.json
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/coil-replay --world tokyo --output .local-check/brass-tour/performance.json --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

For paired photos serve Enamel (`d5e92ea`) on 5082 with separate local data. The next commands check the active build against those cameras. The last command needs an isolated Enamel publication on 5083 whose only change is the current `wwwroot/assets/dispatch-yard.js`. This separates the parcel rack from the new machine display, which also affects the shadow map.

```text
python game/qa/crew_mark_check.py http://127.0.0.1:5081 http://127.0.0.1:5082 .local-check/brass-tour --machine
python game/qa/frontline_crossings_check.py http://127.0.0.1:5081 http://127.0.0.1:5082 .local-check/brass-tour --phase frames --both-sides
python game/qa/coil_rack_check.py http://127.0.0.1:5082 http://127.0.0.1:5083 .local-check/brass-tour
```

### Enamel checks

[Enamel photographs and results](../game/verification/arda-worlds/enamel/README.md) cover all 24 sectors. Visit the human outpost on the first or third leg. **Crew mark** brings the visitor to the plate. At that spot **2×** frames it from a crouch. Moving away restores the normal view. The original tour, camera and magnification return with **Back to route**.

[crew-marks.js](../game/work/full-game/PrismYard.Server/wwwroot/assets/crew-marks.js) stamps two metal plates on the existing relief model. Coordinates are local to the server cover solid. Use the long axis for the artwork, keep both face normals pointing outwards and update the [tour poses](../game/work/full-game/PrismYard.Server/wwwroot/frontline-tour.js) if a door moves. All maps include this shared module in their visual revision. The layout file, player controls and bot rules stayed byte-identical.

Run the Capstan navigation and access commands below on the new checkout. The saved opening reports in `game/verification/arda-worlds/enamel` use Capstan as their baseline. Pass those reports as the first JSON arguments to compare new openings with Capstan. To check navigation in the browser with a single checkout, start the current game on 5081 and use a fresh folder. Use Playwright for Python and Chrome.

```text
python -c "from pathlib import Path; import shutil; p=Path('.local-check/enamel-tour'); p.mkdir(parents=True,exist_ok=True); [shutil.copyfile(Path('game/verification/arda-worlds/enamel')/name,p/name) for name in ('crossings.json','crew.json')]"
python game/qa/frontline_crossings_check.py http://127.0.0.1:5081 http://127.0.0.1:5081 .local-check/enamel-tour --phase desktop --districts --covers --crew --reference game/verification/arda-worlds/capstan
python game/qa/frontline_crossings_check.py http://127.0.0.1:5081 http://127.0.0.1:5081 .local-check/enamel-tour --phase phone --districts --covers --crew --reference game/verification/arda-worlds/capstan
```

For a paired run, start a separate copy of Capstan (`acd7fdb`) on 5082 with its own data directory. The trolley test takes the older URL first and requires Pillow. The plate and crossing tests take the current URL first. Use the historical Capstan poses for district and cover stops. The Kiln replay compares WebGL submission methods on the same build. Publish the package to `.local-check/review` first.

```text
python game/qa/crew_mark_check.py http://127.0.0.1:5081 http://127.0.0.1:5082 .local-check/enamel-tour
python game/qa/kiln_contrast_check.py http://127.0.0.1:5082 http://127.0.0.1:5081 .local-check/enamel-tour
python game/qa/frontline_crossings_check.py http://127.0.0.1:5081 http://127.0.0.1:5082 .local-check/enamel-tour --phase frames --both-sides
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/kiln-replay --world kiln-arcade --output .local-check/enamel-tour/performance.json --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

### Capstan checks

The [Capstan review](../game/verification/arda-worlds/capstan/README.md) covers all 24 sectors. The [shared layout](../game/work/full-game/PrismYard.Server/wwwroot/assets/frontlines.json) changes collision only in Saffron Tideworks and Kiln Arcade. The new [cover views](../game/work/full-game/PrismYard.Server/wwwroot/frontline-tour.js) use a camera position and the index of a cover block. Keep those indices aligned when reordering geometry. Use the [cover check](../game/qa/frontline_cover_tour_check.py) after a layout change.

Use a fresh output directory from the repository root. The two .NET projects build against the local server. Both race commands take the Sill baseline from Capstan’s reports and recompute the current results locally. This avoids needing a previous binary or local database. Never compare DLL hashes across unrelated builds as a proxy for map parity. Check the world revisions in the HTTP catalogue against [crossings.json](../game/verification/arda-worlds/capstan/crossings.json).

```text
dotnet publish game/work/full-game/PrismYard.Server -c Release -o .local-check/review
dotnet run --project game/work/full-game/checks/CityDistrictRoutes -c Release -- --frontlines .local-check/review .local-check/routes.json
dotnet run --project game/work/full-game/checks/CityDistrictRoutes -c Release -- --folio-access .local-check/review .local-check/pier.json
dotnet run --project game/work/full-game/checks/CityDistrictRoutes -c Release -- --canopy-access .local-check/review .local-check/access.json
dotnet run --project game/qa/BotNavigationChecks -c Release -- .local-check/review/wwwroot .local-check/navigation.json
dotnet run --project game/qa/BotNavigationChecks -c Release -- --openings --suite saffron game/verification/arda-worlds/capstan/races.json .local-check/races.json .local-check/review .local-check/navigation.json
dotnet run --project game/qa/BotNavigationChecks -c Release -- --openings --suite canopy game/verification/arda-worlds/capstan/kiln-races.json .local-check/kiln-races.json .local-check/review .local-check/navigation.json
dotnet run --project game/qa/BotNavigationChecks -c Release -- --encounters .local-check/review .local-check/encounters.json
```

The last command observes three bots and a stationary host in two 90-second classic rooms per sector for Cinder Library and Dyer’s Cut. Wall-clock event times vary. The first sight sample is an unrestricted torso ray. The first impact requires a server event. The saffron suite checks the clinic winch. The canopy suite includes the casting trolley. The separate encounter command is optional. The activity section of the encounter report counts horizontal advances over 1 cm and up to 1.5 m between snapshots. Archive the initial build and its timings separately when the server assembly changes.

For a browser check, start the Python launcher on 5081 and install Playwright for Python with Chrome available. Run these from the root. Both tour phases use the committed poses as an independent reference. The second URL is only used for paired image capture in the frames phase. The commands write new receipts locally.

```text
python -c "from pathlib import Path; import shutil; p=Path('.local-check/tour'); p.mkdir(parents=True,exist_ok=True); [shutil.copyfile(Path('game/verification/arda-worlds/capstan')/name,p/name) for name in ('crossings.json','districts.json','cover.json')]"
python game/qa/frontline_crossings_check.py http://127.0.0.1:5081 http://127.0.0.1:5081 .local-check/tour --phase desktop --districts --covers
python game/qa/frontline_crossings_check.py http://127.0.0.1:5081 http://127.0.0.1:5081 .local-check/tour --phase phone --districts --covers
```

To regenerate crossing pairs against a local pre-Frontlines build on 5082, run `python game/qa/frontline_crossings_check.py http://127.0.0.1:5081 http://127.0.0.1:5082 .local-check/tour --phase frames --both-sides --original`. Without that second build, the keyboard and touch checks above use the committed pairs. Use separate scratch folders for gallery regeneration and comparisons with Loom.

For a direct comparison with Sill, publish commit `315a584` to `.local-check/sill` and run it on 5083 with separate test data. Use Node.js for recorded paths. The cover check compares both sides of the former spawn lines, then checks the cover position and a short walk on every map. Append `--original http://127.0.0.1:5082` for pre-Frontlines photographs. The full room replay compares two submission methods on the same current build. Run it in a fresh scratch directory.

```text
node game/work/full-game/checks/CityDistrictRoutes/frontline-paths.mjs .local-check/sill/wwwroot .local-check/review/wwwroot .local-check/paths.json --all
node game/work/full-game/checks/CityDistrictRoutes/frontline-walks.mjs .local-check/review/wwwroot
python game/qa/frontline_cover_tour_check.py http://127.0.0.1:5081 http://127.0.0.1:5083 .local-check/cover
python game/qa/frontline_static_check.py http://127.0.0.1:5081 http://127.0.0.1:5083 .local-check/static.json --compare-poses .local-check/views.json
python game/qa/frontline_replay_check.py .local-check/review --scratch .local-check/bench --world saffron-tideworks --output .local-check/performance.json --rounds 2 --block-frames 12 --check-load --toggle-multi-draw --fixed-range-audit
```

### Sill checks

The [Sill release](../game/verification/arda-worlds/sill/README.md) adds one full-height cabinet beside the central rail at Switchyard. See the [server layout](../game/work/full-game/PrismYard.Server/wwwroot/assets/frontlines.json) and the [tram workshop](../game/work/full-game/PrismYard.Server/wwwroot/assets/relay-yard.js). The shared layout changes every map revision. At that release only Switchyard changed collision. Use [the player visibility check](../game/qa/switchyard_cover_check.py) to audit silhouettes on all three detail settings.

### Transfer checks

The [Transfer report](../game/verification/arda-worlds/transfer/README.md) compares Transfer with Loom at `92f7d23`. [Outer works](../game/work/full-game/PrismYard.Server/wwwroot/assets/outer-works.js) adds 11 installations outside ten arenas. [Station mesh finishing](../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/yerevan/station-meshes.js) runs once on import. Measure it separately from rendering and network time. The [perimeter test](../game/qa/frontline_perimeter_check.py) compares original platform clutter with the cleared lane and checks both market views for visual equality.

### Loom checks

The [Loom release](../game/verification/arda-worlds/loom/README.md) adds both crossing approaches to every [tour](../game/work/full-game/PrismYard.Server/wwwroot/frontline-tour.js). Dyer’s Cut has two wall markers in [canopy-works.js](../game/work/full-game/PrismYard.Server/wwwroot/assets/canopy-works.js), a deck at (−20.125, −1.75) in the [shared layout](../game/work/full-game/PrismYard.Server/wwwroot/assets/frontlines.json) and a 0.75 m return run-up. The last metre beyond this ramp ends beside a house. The [route checker](../game/work/full-game/checks/CityDistrictRoutes/FrontlineRoutes.cs) validates grid anchors and still walks to the exact off-grid entrance and exit.

### Folio checks

The [previous release](../game/verification/arda-worlds/folio/README.md) shipped the Cinder Library prototype and three Breakwater moorings. For Cinder, use `--openings --suite folio` with the [Folio baseline receipt](../game/verification/arda-worlds/folio/races.json).

### Movement and city checks

For the retained movement regression:

```text
dotnet publish game/work/full-game/PrismYard.Server -o .local-check/published
dotnet run --project game/qa/FlatWorldChecks -- .local-check/published .local-check/flat-world.json
dotnet run --project game/qa/FlatWorldChecks -- --stances .local-check/published
dotnet run --project game/work/full-game/checks/CityDistrictRoutes -- --houses .local-check/published
dotnet run --project game/work/full-game/checks/CityDistrictRoutes -- --places .local-check/published
```

The checks cover walking, braking, jumping, landing, crouch/sprint precedence and the knife movement bonus. In a room or in Explore, hold Shift while moving to sprint and hold Ctrl or C to crouch. For individual city route probes see [CityDistrictRoutes](../game/work/full-game/checks/CityDistrictRoutes). The history includes earlier test results for modes, account access, economy, cosmetics, first/third-person feedback and multiplayer. Those historical results identify useful regression cases; a new acceptance requires a run against the exact proposed build.

The residential fixture exercises both the main entrance and a second street exit in Yerevan and Lisbon. The second path continues from the previous upper-floor stop. The fixture marks the doorway on the combined walk, since Lisbon's upper stop is already on the balcony. Each stop uses server movement, collision and ground-height checks. In Yerevan the fixture also follows the residential walk stored in the map. Its turn at the foot of the stair now begins 22 cm farther onto the level landing.

The places fixture walks both teams from spawn through destinations in eleven cities and back to the street. Four additional routes follow the painted signs from both spawns in Cape Town and Montreal. It checks interior floor height and collision with furniture. Browser playtests record the same player's position on both clients at each shared stop. [Initial three-city playtest](../game/verification/arda-cities/neighborhood-places/routes.json) · [Five-city playtest](../game/verification/arda-cities/field-journal/playtest.json) · [Cape Town, Montreal and Marrakesh](../game/verification/arda-cities/harbour-workshops/playtest.json) · [Stations and street signs](../game/verification/arda-cities/station-streets/playtest.json)

Explore matches a journal entry to its room in `GET /api/arena` and checks the camera's actual position and floor after movement. Each stamp has its own local storage key for this origin. To check touch movement with Python Playwright and an installed Chrome, run `python game/qa/explore_touch_check.py http://127.0.0.1:5081 --channel chrome`. The check earns a Seoul stamp with touch input, exercises simultaneous movement and turning, ends and cancels a gesture, and opens the journal at three viewport sizes.

The draft manifest records the archived file under `draft`. If the integrated city has evolved, `release` records the expected live bytes for that file. `--city-draft lisbon` still opens the archived balcony layout. Ordinary play opens the version with the exterior stair.

Cape Town has nine fixed height samples along the two ramps and loft. For journal travel, run `python game/qa/journal_travel_check.py http://127.0.0.1:5081 --channel chrome` using Python Playwright. It exercises keyboard and touch entry, the previous five-place save format, the empty and previously stamped photo album, the remaining-places filter, a delayed city response and focus when returning to the lobby. Each postcard captures the rendered canvas on activation and appends the city footer before PNG encoding. [Downloaded postcard](../game/verification/arda-cities/harbour-workshops/quay-sail-loft.png)

Map revisions are computed when the server starts. The earlier Rio and Stockholm playtest used a running instance from before end-of-file whitespace was cleaned up in their art modules. The five-city field journal playtest records the revisions served after a fresh start. Comparing fresh starts of those two releases shows changes to the Seoul and Melbourne map revisions only.

### Guided city walks

In Yerevan, **Station walk** starts the Explore camera on the platform. In Tokyo, **Market walk** starts at the fish hall. The guide checks that the room exists in the loaded city edition before offering the route. Each stop advances only after horizontal movement within its own radius at the correct floor height. Intermediate corners guide the visitor around walls. Hiding the directions preserves the camera and an active walk. Re-entering Explore in the same tab restores the last reached landmark when the visitor selects **Resume walk**. Each itinerary has its own session storage key. Yerevan continues to use its original key. Field journal stamps remain in local storage.

Run `python game/qa/station_walk_check.py http://127.0.0.1:5081 --channel chrome` to follow the visible turn indicator with keyboard input, close and resume the guide, and replay the route. The Lisbon check walks both directions between the shelter and the upstairs sewing room and captures the painted arrows from both approaches. Run `python game/qa/lisbon_wayfinding_check.py http://127.0.0.1:5081 .local-check/lisbon-directions --channel chrome`. The journal travel check also verifies dismissal, focus, portrait controls and late or unavailable arrivals. [Walk and multiplayer results](../game/verification/arda-cities/station-walk/playtest.json)

For the Tokyo walk, pass `--world tokyo` to `game/qa/station_walk_check.py`. The check walks to the fish counter, opens a saved Yerevan walk, returns to Tokyo and finishes the kitchen route on desktop and phone. The journal travel check exercises a return to the previous city, including position and heading. If the previous map revision changed during a visit, the game uses the updated starting point and explains the move. An invited browser pair walked both Tokyo approaches and the side exit, and a second pair followed the Stockholm quay in opposite directions. [Market and quay playtest](../game/verification/arda-cities/market-walk/playtest.json)

The same walk check accepts `--world melbourne` and `--world rio-de-janeiro`. The Melbourne itinerary visits the workroom, book exchange and green tram. Its server regression circles the bench on all four sides. Rio’s path visits both chairs and the score, crosses the stamped room centre and exits to the west. In the `--places` fixture a route can name its city explicitly, allowing a second venue or route in that city.

Run `python game/qa/place_postcard_check.py http://127.0.0.1:5081 --channel chrome` to compare downloaded PNGs against the camera on both renderers. Use `--evidence DIRECTORY` to retain the images and their checksums. Place captions use the last rendered Explore pose and the loaded rooms. Each journal venue and the Melbourne book exchange have a horizontal footprint and floor and roof heights. A visitor who steps outside gets the original city footer. The PNG keeps the original canvas pixels above the footer. [Downloaded book exchange postcard](../game/verification/arda-cities/books-and-music/book-exchange-postcard.png) · [Both city walks](../game/verification/arda-cities/books-and-music/playtest.json)

For Lisbon and Cape Town, use `--world lisbon` or `--world cape-town` with the station walk check. Its portrait run presses the four production touch controls and retains the phone trace separately under `portrait/` when given an evidence directory. At Cape Town the second stop is at the loft elevation of 1.6 m. Two-player tests cover both ramps and the bakery’s two doors. [Playtest results](../game/verification/arda-cities/bakery-harbour/playtest.json)

Run `python game/qa/journal_find_walks_check.py http://127.0.0.1:5081 --channel chrome` to exercise the walk directory, an archived room and a failed city request. The journal’s **Guided walks** filter uses the same walk definitions and tab-scoped progress as Explore. Select **Go to entrance** for a sightseeing visit, or select the named walk for its route. **Back to** returns visitors to their previous city and camera. The Lisbon bakery adds a twelfth place caption to postcards and uses its street and delivery door planes to determine when the visitor is indoors. [Bakery postcard](../game/verification/arda-cities/bakery-harbour/bakery-postcard.png)

The Stockholm and Marrakesh walks use `--world stockholm` and `--world marrakesh` in the station walk check. The latter resumes from three reached stops and checks the fourth stop on foot. Server place fixtures can specify `reverseApproaches` per team to enter at the far end of a route and traverse the waypoints in reverse. [Routes and player positions](../game/verification/arda-cities/ferry-and-indigo/playtest.json)

Explore retains one full-resolution PNG for **Latest postcard** until the visitor exits. The image and caption come from the same capture as the download. Run `python game/qa/journal_postcard_preview_check.py http://127.0.0.1:5081 --channel chrome` to check replacement, delayed encodes, city changes, keyboard focus, both renderers and portrait sizing. [Postcard opened from another city](../game/verification/arda-cities/ferry-and-indigo/preview-on-trip.png)

Run `python game/qa/gyumri_journal_check.py http://127.0.0.1:5081 --channel chrome` to load the ten existing stamps, earn the eleventh in Gyumri and travel back to Yerevan. Use `--world gyumri` in the station walk check for the carriage arch, wheel and apricot courtyard. The city catalog supplies the lobby country and ground palette. Set `residentialHouse` to `false` for a district with no furnished residence. The house check covers every other catalog entry. The server registers the city after validating the map and all sixteen spawn positions at startup. [Gyumri playtest](../game/verification/arda-cities/gyumri-yard/playtest.json)

Run the station walk check with `--world montreal` to follow the four stops from the covered market to the delivery yard. The `montreal-market-ride` place fixture exercises the workshop doors in both directions from both teams. [Montreal playtest](../game/verification/arda-cities/montreal-bicycle-walk/playtest.json)

For Seoul, pass `--world seoul` to the station walk check. The route passes through the paper hall and the moon-jar studio before visiting the drying rack and exiting to the courtyard. All eleven cities now have a guided walk in the field journal. The saved Seoul house predates the studio. In that edition the journal marks the Kiln walk unavailable and Explore opens the original house. [Seoul playtest](../game/verification/arda-cities/seoul-kiln-walk/playtest.json)

### Harbor net mending shed

Harbor loads its authored map in the original catalog slot. A release without the Harbor map uses the original three colliders and sixteen spawn poses. The shed’s doors line up with the existing pier lane at x = 10. The space east of the display wall is wide enough to follow the guardrail. Both nets share their original strands. On the mended panel one continuous cord runs through the gap and returns to the surviving knots. [Net geometry](../game/verification/arda-worlds/harbor-net-mending-shed/net-match.json) · [Release and archive checks](../game/verification/arda-worlds/harbor-net-mending-shed/playtest.json)

### Reedline Sedge Mounting House

The mounting house has a signed footpath from the seed-library garden, a vaulted room with two doors, and a north exit to the meadow. The walls and the raised planting bed use map-authored collision. Both the mounted and growing sedges derive their heads, stems and leaves from the same specimen geometry. Explore labels a photograph inside the house by the player's position. The Bird Hide remains the original Visit destination and the Scenic view button still opens the original pressed-reed exhibit. [Specimen geometry](../game/verification/arda-worlds/reedline-sedge-herbarium/specimen-match.json) · [Player and route checks](../game/verification/arda-worlds/reedline-sedge-herbarium/playtest.json)

### Player-pinned postcards

The Explore download and its latest preview share the same PNG Blob. A player can pin that Blob with its world, city and place in the field journal. IndexedDB stores the original bytes in the browser for the current game origin. The journal restores those bytes and their captured caption on reopening. The download completes before pinning is offered. Run `python game/qa/pinned_postcards_check.py http://127.0.0.1:5081 --channel chrome` for the desktop and portrait flows, or add `--software` for the Canvas renderer. The check walks to a calendula bed, compares a 2× frame and a Yerevan postcard after a reload, removes one pin, fills the test origin's quota and downloads again. [All-world and storage checks](../game/verification/arda-worlds/pinned-postcards/playtest.json)

### Tideglass Works gauging channel

The two tank colliders leave a 1.65 m wide path along the wooden crossing. Two 1.2 m ramps join its 0.24 m deck to the float hall and quay. The renderer builds the timber from the map’s three walk surfaces. Explore uses the same local elevation to decide when a captured frame carries the Float Gauging Channel caption. The water plane, bronze float equator, cast pointer and enamel staff line share the same elevation in each tank. [Gauge measurements](../game/verification/arda-worlds/tideglass-float-channel/float-match.json) · [Routes, player views and exact-frame checks](../game/verification/arda-worlds/tideglass-float-channel/playtest.json)

### Salt Archive core gallery

The new gallery pairs the cut faces of three halite cores with a section drawing. The exhibit builds the rust band on each specimen and the corresponding marked section from a shared profile. The map defines four furniture solids. The paved outline determines where postcards carry the gallery’s name. Outside the south and north entries the ordinary world caption returns. [Section measurements](../game/verification/arda-worlds/salt-core-gallery/section-match.json) · [Player and route checks](../game/verification/arda-worlds/salt-core-gallery/playtest.json)

### Standalone world links

A single `world` query value on a URL without a room initializes the lobby’s world preference. The catalog validates the key, and the existing mode filter chooses an eligible world. Archive selection expands automatically. Room invitations keep their host-controlled configuration, and the account-return draft restores a manually changed selection. Run the focused check with `python game/qa/world_link_check.py http://127.0.0.1:5081`. [Verification](../game/verification/arda-worlds/world-lobby-links/playtest.json)

### Rain Gardens seed exchange

The seed hall’s north exit leads to a cabinet and three trial beds on the east side of the nursery. The game uses the map’s four furniture footprints for player movement. The postcard caption follows the paved outline and clears at both exits. Packet embossing and flower heads use the same petal patterns. Players can match the plants by shape and tally mark as well as color. [Packet and bed comparison](../game/verification/arda-worlds/rain-gardens-seed-exchange/flower-match.json) · [Release checks](../game/verification/arda-worlds/rain-gardens-seed-exchange/playtest.json)

The pavilion builder now selects walls and partitions before adding plaster, slate bases and timber trim. The cabinet and bed models provide their own visible geometry. A standing camera can see all three packet embossings and their matching plants. The same five original meshes and placements still render the stilling well, with an identical 920 × 600 reference frame. [Two-player views](../game/verification/arda-worlds/rain-gardens-seed-exchange/two-players.jpg)

### Kiln Arcade glaze test yard

Follow the ceramic sign on the north cooling door to the greenware board, fired samples and open sagger crate. Each of the three exhibits uses the footprint in the map. Explore uses the paved perimeter, player height and furniture footprints to select the yard postcard caption. The raw and fired samples share stamp designs. The celadon tile also has a fine network of cracks that can be inspected with the Explore magnifier. [Stamp and relief comparison](../game/verification/arda-worlds/kiln-glaze-test-yard/stamp-match.json) · [Yard views](../game/verification/arda-worlds/kiln-glaze-test-yard/yard-walk.jpg) · [Playtest](../game/verification/arda-worlds/kiln-glaze-test-yard/playtest.json)

The raw and fired tiles use the same relief grid. Merging the flat patches brought the sample exhibit from 13,500 faces to 4,204. In a 390 × 650 Chromium Canvas benchmark, the median frame draw time while turning at the green tile fell from 27.85 ms to 14.35 ms over 24 samples per version. The two clients agreed on both players' positions at 19 stops. The players photographed each other at the fired samples. [Two player views](../game/verification/arda-worlds/kiln-glaze-test-yard/two-players.jpg)

### Mosaic setter’s workshop

The Kiln scene adds the workshop when its room, counter, walls and both doors are present in the loaded map. Only the 26 faces of the loose petal change between the two workboard positions. The other 3,902 bench faces include the finished reference rosette. The new Kiln edition hashes the Lisbon brush lettering used on its door plaques. Earlier Kiln publications keep their original revision. [Geometry and archived views](../game/verification/arda-worlds/kiln-mosaic-setters-workshop/petal-fit.json) · [Physical player checks](../game/qa/mosaic_petal_check.py)

Players can download the original PNG from the latest or a pinned postcard’s preview. The pinned action reads the Blob and world key saved with that card in IndexedDB. The latest action keeps the same pair from the original capture. Run the [all-world postcard check](../game/qa/postcard_shortcut_check.py) and the [persistent journal check](../game/qa/pinned_postcards_check.py) against the local player to compare the downloads byte for byte.

### Glaze walk and landmark travel

Glaze walk uses the workshop room as its edition gate and its own session key. It starts at the public glaze-yard visit and ends inside the petal control’s standing area. On short desktop windows the open guide lets the canvas shrink so the compass and exhibit control stay reachable. [Walk definition](../game/work/full-game/PrismYard.Server/wwwroot/kiln-glaze-walk.js) · [Route and control checks](../game/verification/arda-worlds/kiln-glaze-walk/player-checks.json)

The journal reads landmark names from the existing arena and city scenic-view definitions and uses the world choices available to the visitor. The 24 WebP thumbnails come from the camera rectangle of native 2× postcards. Cross-world landmark travel resolves the camera and clue from the loaded scene. Returning to the same world revision restores the departure pose and magnification. [Directory checks](../game/qa/journal_landmarks_check.py) · [Release evidence](../game/verification/arda-worlds/kiln-glaze-walk/playtest.json)

### Cinder Library endpaper court

The bindery west door opens onto a chamfered paved yard. Its three furniture footprints define the marbling bath and the drying racks in both authoritative movement and Explore. The shared outline determines the edge of the paving and the postcard caption. **Visit Marbled Endpaper Court** places the camera on the approach facing the bath. **Scenic view** returns to the original *Bindery sewing frame*.

The bath and the four hanging leaves use the same pigment boundaries. Each pair of sheets takes the left and right halves of the bath. One leaf faces the north exit, so the return walk reveals the print on its other side. [Court and rack views](../game/verification/arda-worlds/cinder-endpaper-court/court-walk.jpg) · [Playtest](../game/verification/arda-worlds/cinder-endpaper-court/playtest.json)

### Explore magnifier across all worlds

The **2×** toggle doubles the projection focal length around the canvas centre. The sky, ground and scene backdrop scale around the same axis. In both renderers the camera keeps its current position and heading. Switching magnification draws immediately so the next saved postcard uses the visible view. Scenic, Visit and journal travel start at the wide angle. The 11 city revisions include the shared renderer file. The 13 archived world revisions use the historical renderer hash. [In-game comparisons](../game/verification/arda-worlds/explore-magnifier/wide-to-close.jpg) · [World and postcard checks](../game/verification/arda-worlds/explore-magnifier/playtest.json)

### Opal Viaduct camera obscura

The pavilion stands east of the bridge passage. Its two 2.2 m doors lead through offset light screens to a sloping receiving table. The native scene samples the north arcade just in front of the roof objective. It represents the inverted image with 28 material colours on the table, so both renderers can show the same projection. From the bronze floor marks outside the north door, the player can compare the upright skyline through an open frame. The chamber postcard uses both thresholds and the room height to clear the caption outdoors. **Scenic view** returns to *Bridge bearing*.

The release checks include both entry directions from each spawn, sustained collision at the furniture and rail, the traversable width of each door, and a two-player meeting at the table. The rotation check compares 8,160 rectified points from the portrait rendering against the roof view. [Optical orientation](../game/verification/arda-worlds/opal-camera-obscura/optical-orientation.json) · [Playtest](../game/verification/arda-worlds/opal-camera-obscura/playtest.json)

### Cloudbell Rain Chain Court

The northeast garden entrance is at (21.8, 13.5). Both paths wind between three solid vessels. Two recessed channels slope from the copper bowl toward the cistern and spill trough. Bronze grates cross the channels at the walking route. The postcard caption uses the paving outline and excludes the vessels, approach paths and airborne poses. **Scenic view** returns to the Fog chimes. [Court geometry](../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/cloudbell-conservatory/rain-chain-court.js) · [Route, contact and postcard checks](../game/verification/arda-worlds/cloudbell-rain-chain-court/playtest.json)

Droplets use the render timestamp and the free-fall gaps between the three cups. Surface rings start when the lowest drop reaches the bowl. The reduced-motion preference fixes the rings at one phase. A distance check skips water effects more than 17 m from the bowl. [Water animation](../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/cloudbell-conservatory/rain-chain-water.js)

### Kestrel inspection carrier

The carrier stands in the northeast yard at (28.1, 14.2). Its two 1.2 m drop plates rise to a 0.24 m deck, with a 2 m doorway at each end. The postcard uses **Parked Inspection Carrier** inside the doorways at deck height. The west guard frames the winding drum and red drive sheave. The folding seat and wire samples are on the opposite wall. The east hall exit and the five yard arrows mark the walking route from the original **Haul-rope splice**. **Visit** opens at the south approach. [Carrier shell](../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/kestrel-cableway/inspection-carrier.js) · [Published playtest](../game/verification/arda-worlds/kestrel-inspection-carrier/playtest.json)

The district route fixture accepts an optional `additionalSolids` array. The carrier uses it to check both the folding seat and the observation guard alongside the two-team route. [Place route harness](../game/work/full-game/checks/CityDistrictRoutes/PlaceRoutes.cs)

### Saffron drying pans and Explore headings

In Archive, **Visit Salt Pan Footbridge** opens on the east bank of Saffron Tideworks at (−16.5, −12), facing west. Two 6 m ramps climb 2 m to a 9 m deck. Its south rail carries an enamel plan of the pans. The western gatewheel stands beyond the deck centerline. The deck caption is limited to the flat walking surface at deck height. The gauge hall keeps its tide tracing drum and its view-dependent reflections. [Bridge, rails and ramps](../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/saffron-tideworks/salt-pan-bridge.js) · [Team walks, phone and renderer checks](../game/verification/arda-worlds/saffron-salt-pan-bridge/playtest.json)

Explore displays the camera’s eight-point heading in all 24 worlds. Yaw zero faces north (+z), and a quarter turn right faces east (+x). The indicator follows turning, Visit, Scenic view and journal return. The postcard captures the game canvas. [All-world scenic and heading checks](../game/qa/world_scenic_check.py)

### Reedline boardwalk and bird hide

Reedline Conservatory is in the lobby’s Archive. The **Visit Sedge Pool Bird Hide** button opens the south boardwalk spur at (7.8, 32.8). The original **Scenic view** still visits the pressed reed herbarium. Both destinations render immediately when the player presses the button, so a postcard saved on arrival captures the new view. Visiting the hide leaves the eleven city stamps intact.

The map supplies the timber shell’s collision geometry. Its 1.19 m sill stops the player while the open north shutters frame a heron on the sedge pool. The field shelf and both doorways have collision checks. The original conservatory still uses its three portals. Run the district `--places` check for both teams and `game/qa/world_scenic_check.py` for the Visit and Scenic controls. [Release playtest](../game/verification/arda-worlds/reedline-bird-hide/playtest.json)

### Melbourne Colour Works

Melbourne’s map defines the two door openings and the footprint of the pigment bench. The shop shell adds its square frontage, ceiling and ink sample rail. The bench is a separate mesh. The double arrow across the delivery lane points to the ink room and Feather Press. The existing west mural and roof cap match their previous geometry.

The district `--places` check walks from each spawn through both doors in either direction. The browser postcard check covers both thresholds, names the ink room on the inside and recovers the Feather Press caption after crossing the lane. [Playtest and capture checks](../game/verification/arda-cities/melbourne-colour-works/playtest.json)

### Marrakesh weaving room

The souk and courtyard doors are 2.4 m wide and 2.7 m high. The collision map defines the walls and loom footprint. The ceiling mesh starts at 3.36 m. The live scene draws the shell and fittings from separate meshes. The archived city scenes still use the original facade in `route-art.js`. Two LOOM arrows continue the Dyers’ walk from the service gate, after the Indigo Dye Court stamp is awarded.

Run the district `--places` and `--houses` checks above for both teams’ weaving room approaches and the riad terrace. Run `python game/qa/place_postcard_check.py --help` for the browser regression covering both doorway boundaries, camera captures and the room caption. [Release measurements and browser results](../game/verification/arda-cities/marrakesh-souk-loom/playtest.json)

### Field journal photographs

The eleven stamp cards use 552 × 260 thumbnails. Opening a card loads the original game photograph from `assets/field-journal/full/`. **Actual size** lets visitors pan photographs on smaller displays. Stamps use the existing per-room local storage keys. The latest saved postcard belongs to the active Explore visit. Run `python game/qa/journal_album_photo_check.py http://127.0.0.1:5081 --channel chrome` to check photo loading, zoom, dismissal and the saved postcard. [Album playtest](../game/verification/arda-cities/journal-album-photo/playtest.json)

The Yerevan waiting room is an optional platform-to-market passage. The places check walks both spawns through the two doors in both directions. Run the original station walk with `--world yerevan` and the venue postcard check for the platform door, room and market exit. [Waiting room playtest](../game/verification/arda-cities/yerevan-waiting-room/playtest.json)

The Gyumri carriage arch has a pan pointing west to the coppersmith and a jar pointing east to the pottery. The lobby preview character stands by the fountain so visitors can read the arch plaque. The coppersmith has a named postcard volume and two ground-level doors. Run the places check for the two-team routes and the Gyumri walk and journal checks for the original pottery itinerary. [Coppersmith playtest](../game/verification/arda-cities/gyumri-coppersmith/playtest.json)

Cape Town’s Harbour walk ends at its original quay landing. Two ICE arrows on the parapet mark the optional continuation to the ice house. The places check walks both teams through the scale and bin room in both directions. The postcard check crosses both doorway planes and compares the downloaded image to the rendered frame. [Ice house playtest](../game/verification/arda-cities/cape-ice-house/playtest.json)

The Lisbon tile studio occupies the ground floor of market frontage 12. The upper floors retain their balcony geometry. The two OFICINA arrows share one mesh. The places check exercises the market and lane doors from both spawns. The postcard check covers the studio ceiling and both outer doorway faces. Run the original Bakery walk with `game/qa/station_walk_check.py --world lisbon` and pass the local origin. [Lisbon playtest](../game/verification/arda-cities/lisbon-tile-painter/playtest.json)

Each of the 24 released scenes provides a walkable scenic camera and a modeled landmark. The lobby card uses the scenic camera when it has no dedicated composition. In Explore, **Scenic view** visits the landmark. The postcard uses its name until the visitor moves more than 1.25 m or turns more than 30 degrees from the chosen view. A same-revision journal return restores the selected view. The browser check exercises all worlds with WebGL and Canvas on desktop and a portrait touch viewport. Run `python game/qa/world_scenic_check.py http://127.0.0.1:5081 --channel chrome`. [Release checks](../game/verification/arda-worlds/scenic-views/playtest.json)

### Editing the trailer

The live player and Replay load the in-game [Last Hope MP4](../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/trailer/arda-last-hope.mp4). The [Studio folder](../tasks/commercial/evidence/ARDA-TRAILER-NEW/last-hope-review) contains the shot edit, timing, performances and stereo mix; its credits name the external footage. For re-editing, provide the credited source media and ffmpeg to the edit script. Watching the finished film in the game requires no video tools. Keep the script, timing, source credits, selected file and the in-game player aligned.

The [Team Desk guide](../plugins/team-desk/skills/team-desk/SKILL.md) and [role definitions](../.codex/agents) are in the repository. They can be read as ordinary files even when the original desktop plugin is unavailable. The old machine's optional plugin settings are retained as an [example](team/original-config.toml.example).



## On-foot scenic observations and the Observatory plate cabinet

Explore reads the observation from each entry in the city and arena scenic-view tables. Walking into the viewing position, or turning toward the landmark there, activates the same landmark caption as the Scenic view shortcut. Entry uses a 0.9 m horizontal radius and a 20° heading tolerance. Leaving the 1.25 m radius, looking more than 30° away or changing level by more than 0.45 m clears it. Dismissing the text leaves the postcard name active until departure. [World discovery checks](../game/verification/arda-worlds/scenic-field-notes/playtest.json)

The Observatory loads its authored map when present. Its archived layout still resolves from the original world definition. The reading aisle exposes two complete scenes with the same geometry apart from the moving point on the left plate. Switching redraws the existing Explore pose and zoom immediately on either renderer. Leaving the aisle or exiting Explore resets the plate. [Plate registration](../game/verification/arda-worlds/observatory-plate-cabinet/registration-match.json) · [Route, snapshot and album checks](../game/verification/arda-worlds/observatory-plate-cabinet/playtest.json)

## Melbourne tram destination blind

The blind and the Observatory plates share the Explore scene-switch controller. Switching redraws the same pose and zoom immediately, including a postcard taken on the same browser event. Each world checks its own operating position. In Melbourne the caption covers the workshop's walkable interior and the control appears in front of the display or next to its crank. Both scenes share the shell, street art, prepared background and every collision shape. The original three-stop Book walk still ends at the tram. Its final clue points to the new door when the current layout has the workshop. [Melbourne player checks](../game/verification/arda-worlds/melbourne-destination-blind/playtest.json)

## Tokyo umbrella yard

The Tokyo scene attaches the yard only when its layout contains the two exhibit stands and the matching enclosure. The prepared city keeps its scenic lighting, tea-house view and Lantern Court Visit. The exhibit meshes align the bare bamboo ribs with the paper ridges on the second stand. The yard caption uses the interior and both physical gate planes. The draft launcher verifies the current Tokyo and Melbourne map and scene files against the manifest before restoring the archived versions for a preview. [Rib registration](../game/verification/arda-worlds/tokyo-umbrella-yard/rib-match.json) · [Keyboard, touch and multiplayer checks](../game/verification/arda-worlds/tokyo-umbrella-yard/playtest.json)

## Scenic return and the Yerevan karas yard

Scenic view keeps the exploration camera at the departure point while the visitor looks around the landmark. Returning restores that camera, its zoom and the active route turn. The guide tracks the last heading as a number so turning in place updates the bearing immediately. Selecting a journal destination, visiting another entrance, starting another walk or closing exploration clears the return point. [Scenic return checks](../game/verification/arda-worlds/scenic-return/playtest.json)

The potters' lane has two openings cut into its original walls. The shelf remains recessed in the workshop wall, and the old house still opens onto the lane. The original unsplit map selects the earlier masonry and shelf. The yard exhibit uses the same lower vessel profile for wet and fired clay. [Vessels and door clearances](../game/verification/arda-worlds/yerevan-karas-yard/vessel-match.json) · [Player and postcard checks](../game/verification/arda-worlds/yerevan-karas-yard/playtest.json)

## Rio luthier’s workshop and touch movement

The Rio workshop scene reads the bench, walls, shared courtyard wall and two door openings from the same map as the server. The original map loads its original rehearsal clue and scene. Both the prepared bay background and the fallback scene include the workshop on the new map. The postcard caption follows the room interior through both gates. [Geometry and door clearances](../game/verification/arda-worlds/rio-instrument-makers-bench/instrument-match.json) · [Two-player route](../game/verification/arda-worlds/rio-instrument-makers-bench/release-walk.json) · [Release checks](../game/verification/arda-worlds/rio-instrument-makers-bench/playtest.json)

Explore reads the selected touch pace on each camera step. Touch and keyboard use the same walk, sprint and crouch calculations. The selection survives visits during an exploration and resets to Walk on opening the next one. Touch controls retain pointer capture for simultaneous movement and turning. The touchscreen regression exercises cancellation, release, the journal, the physical stride and the lowered camera. [Browser test](../game/qa/explore_touch_check.py) · [24-world movement measurements](../game/verification/arda-worlds/explore-touch-movement/playtest.json)

## Stockholm print room and Explore drag controls

The Stockholm scene uses the pavilion gable as the back wall of the print room. The two signs and their door linings take their position from the physical map. The wood and paper meshes use mirrored island outlines, scale marks and registration crosses. The Ferry walk keeps its original three stops and saved progress. It selects the TRYCK direction only when the loaded map includes the print room. Both archived Stockholm launcher variants still use their signed maps and pilot houses. [Print geometry and images](../game/verification/arda-worlds/stockholm-chart-print-room/print-match.json) · [Player checks](../game/verification/arda-worlds/stockholm-chart-print-room/playtest.json)

Explore converts horizontal pointer movement into a change of heading relative to the canvas width. Dragging half its width turns 90° at 1× and 45° at 2×. Only the active look pointer steers. The movement arrows accept a separate finger, and travel, release, cancellation and loss of focus end the gesture. The touchscreen handler suppresses browser flings over the camera so the next toolbar tap takes effect immediately. [All-world browser test](../game/qa/explore_drag_check.py) · [Recorded mouse and touch runs](../game/verification/arda-worlds/explore-drag-look/playtest.json)

## Saffron grading shed and Salt walk

The original measuring hall builds lintels for its south entrance and east return. The grading shed uses its own lower doorways with PANS and HALL return signs. Its shell and sorting bench load when the map contains the grading equipment and both openings. The original footbridge Visit opens at the east ramp. The tide drum remains the scenic destination. [Native routes](../game/verification/arda-worlds/saffron-salt-grading-shed/release-walk.json) · [Screens and trays](../game/verification/arda-worlds/saffron-salt-grading-shed/grading-match.json)

The journal’s Guided walks list reads the route registry in its existing city order, followed by the archive walks for Saffron, Kestrel and Reedline. Stamp and album entries still come from the eleven authored city places. Salt walk loads when the map contains the grading shed. Its independent session key records four stops. Resuming at the deck uses its walking surface to restore the camera at 2 m. The HALL turn points into the lane once the player clears the east door. [Keyboard approaches through the exit](../game/qa/salt_walk_exit_check.mjs) · [Journal travel tests](../game/qa/journal_find_walks_check.py) · [Release measurements](../game/verification/arda-worlds/saffron-salt-grading-shed/playtest.json)

## Lisbon calçada yard and magnifier gestures

The paving exhibit and both gate signs follow the yard’s collision geometry on the 3.6 m terrace. Moving the yard 0.90 m south of its study position keeps both original standing places for the ASCENSOR / ESCADA DA COSTURA sign accessible across the square. The Bakery walk retains its three stops and checkpoint key. Its final clue points to the yard in editions that contain it. The signed Lisbon draft keeps the earlier Casa balcony and its original return through the house. [Paving geometry](../game/verification/arda-worlds/lisbon-calcada-pavers-yard/stone-match.json) · [Yard, wayfinding and archive checks](../game/verification/arda-worlds/lisbon-calcada-pavers-yard/playtest.json)

The Explore canvas uses two contacts on the view to switch magnification. A contact on the movement controls still allows one-finger turning. Vertical mouse-wheel input over the view uses the same 1× and 2× framing as the button. Both paths redraw the displayed pose before the next postcard. [All-world input test](../game/qa/explore_drag_check.py) · [Bakery and Salt walk exits](../game/qa/guided_walk_exit_check.mjs)

## Gyumri’s spoke-fitting bench

The two wheel states share the yard, other city meshes, materials and placements. The loose spoke moves rigidly from its supports into the left hub. The right wheel stays assembled. Both states keep the city’s lighting and street detail. The wheel button appears by the unfinished wheel only in layouts with the yard. It switches the displayed frame at the current camera pose and lens. Walking away, revisiting the scenic view or leaving Explore resets the workbench. The Courtyard walk retains its three stops, pottery stamp and progress key. The loaded yard adds a WHEELS direction at the apricot courtyard. [Wheel geometry](../game/verification/arda-worlds/gyumri-wheelwrights-yard/spoke-match.json) · [Native postcards, return routes and controls](../game/verification/arda-worlds/gyumri-wheelwrights-yard/playtest.json)

Z changes the Explore magnifier while the canvas has keyboard focus. The handler ignores key repetition and leaves Ctrl+Z to the browser. It uses the same redraw as the existing 2× button. [All-world input check](../game/qa/explore_drag_check.py) · [Spoke operation on keyboard and touch](../game/qa/wheelwright_spoke_check.py)

## Kestrel dispatch office and Carrier walk

The room connects the north carrier ramp to the winch apron. The original hall draws its two portals. The office owns its two doorways and route counter. Both station silhouettes and the cable stay fixed while the brass car moves 2.30 m across and 0.25 m up. The switch redraws the current camera, lens and frame time. Leaving the counter or taking a scenic detour parks the model at the valley again. The previous map retains its original inspection car and rope-splice view. [Model and rendering checks](../game/verification/arda-worlds/kestrel-cableway-dispatch-office/carrier-match.json) · [Native postcards and archived edition](../game/verification/arda-worlds/kestrel-cableway-dispatch-office/player-route.json)

Carrier walk joins the journal’s Guided walks list when Kestrel is available. Its three checkpoints use their own session key. Resuming inside the original inspection car puts the player back on its 0.24 m deck. The guide uses the camera’s current pose to set its arrow as soon as it opens. On narrow touchscreens the shorter title and compass layout leave room for movement while the completed guide and dispatch button are visible. [Walk definition](../game/work/full-game/PrismYard.Server/wwwroot/kestrel-carrier-walk.js) · [Routes and player checks](../game/verification/arda-worlds/kestrel-cableway-dispatch-office/playtest.json)

## Reedline rush-weaving shelter and Explore compass

The east gate connects the shelter bench to the bird hide boardwalk. The southern path passes west of the reed fan toward the sedge mounting house. Both mats use alternating reed faces. Weaving moves the free end of the left strip across five warp strips. The fixed sample stays in place. The exhibit switch redraws the current frame with the same pose and magnification. Moving to the right sample or returning from a scenic detour resets the loose end. [Weaving geometry](../game/verification/arda-worlds/reedline-rush-weavers-shelter/weave-match.json) · [Two-team walks](../game/verification/arda-worlds/reedline-rush-weavers-shelter/release-walk.json)

Weaver walk starts at the original bird hide, goes through its side door and ends at the unfinished mat. Its three checkpoints have their own session key. The compass button and the focused canvas’s N shortcut set the heading to north, update the walk bearing and reconcile the scenic caption before redrawing. Facing away from the mounted herbarium sheet drops its scenic caption even when a postcard is saved in the same browser task. [Walk definition](../game/work/full-game/PrismYard.Server/wwwroot/reedline-weaver-walk.js) · [Player and camera checks](../game/verification/arda-worlds/reedline-rush-weavers-shelter/playtest.json)

## Harbor pilot landing

The north gangway rises 0.54 m over 4 m. A level deck joins it to a 3.8 m return ramp onto the eastern quay. The deck carries the Pilot Landing postcard caption while the approaches keep their quay caption. The room, level surface and tide-staff fitting identify the deck. The sea pile and raised staff carry matching marks, displaced vertically by 3 m. The map edition controls whether the landing and original net shed are drawn. [Native tide marks and previous editions](../game/verification/arda-worlds/harbor-pilot-landing/tide-match.json) · [Elevation and shared-player checks](../game/verification/arda-worlds/harbor-pilot-landing/release-walk.json)

Quay walk has three stops. The journal resumes it at the last reached stop using its own session key. The final checkpoint checks the raised floor beside the tide staff. [Quay walk](../game/work/full-game/PrismYard.Server/wwwroot/harbor-quay-walk.js) · [Release playtest](../game/verification/arda-worlds/harbor-pilot-landing/playtest.json)

## Cloudbell fern nursery and postcard shortcut

The overflow path starts at the existing trough and crosses the nursery's east gate. Its second gate returns to the original hall path. The hall uses the two original doorway IDs to place its glass transoms. The open-air gates have their own markers. The same moving drops, bowl ripples and fog chimes remain visible on the visit to Rain Chain Court. [Release geometry and player views](../game/verification/arda-worlds/cloudbell-fern-nursery/fern-match.json) · [Server and two-player walks](../game/verification/arda-worlds/cloudbell-fern-nursery/release-walk.json)

Overflow walk has three stops and an independent journal checkpoint. With the camera focused in any Explore world, P activates the existing postcard button. The download and journal preview use the frame and caption at keypress. A held key creates a single PNG. Walking and the selected magnification continue. [Walk definition](../game/work/full-game/PrismYard.Server/wwwroot/cloudbell-overflow-walk.js) · [Release checks](../game/verification/arda-worlds/cloudbell-fern-nursery/playtest.json)

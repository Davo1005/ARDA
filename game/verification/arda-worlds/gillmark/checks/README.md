# Gillmark paired checks

[The report](regression.json) compares [Skythread](../../skythread/checks/regression.json) and Gillmark. Coil Market is the only world with a new revision, `01633c603edf` → `59d0ea6d8757`. The 144 atlas photos, 144 station photographs and 720 station actor masks agree. The final release was tested on port 7211. The earlier printed-eye position on 7210 (`5c9aa64c852c`) serves as a separate control. The body, doorway, equipped and aim-line measurements agree on both.

## Seeing a courier

At 480 × 270, the camera follows the native heading on 860 Coil Market poses. The browser draws the rival without the held item, retaining the same pose and courier mantle. An additional pass includes the held item on the 38 kitchen doorway offsets. WebGL counts pixels, while the software renderer also counts extra samples near the centre. A positive count indicates at least part of the rival was visible.

* Targets remain visible on all 38 accepted doorway shots in both renderers, with and without held equipment. The sample counts on these 38 lines match Skythread.
* All 576 accepted shots have a visible body in both renderers. Among the 284 blocked shots, 151 still show a partial target in both renderers. One shows two pixels in WebGL only. All ten changes are gains on the `return/0/cyan` line. Two heading 103 hits at tick 16 gain 23 and 32 software samples. The other eight increases occur on blocked centre shots. No body disappears or loses visible samples.
* The equipped controls cover the counter, kitchen, yard and both yard entrances. All 3,888 WebGL counts match. Twelve masks at `return/1/amber` change their coverage fingerprint while keeping the same pixel count. Of 1,296 software counts, eight increase by a combined 142 samples and the rest match. Another 768 print room controls are unchanged. The 108 east gap headings cover 432 additional samples.

The 546 successful lines tested against opaque scenery include 400 direct, 108 angled gap and 38 doorway lines. Each remained clear up to entry into the target radius. The exact aim intersects posed body triangles on 400, 78 and 26 of those lines respectively. A hit inside the server’s 450 mm radius can miss all rendered body triangles. A visible shoulder beside a barrier does not guarantee a shot at the centre.

The stationary room sweep compares 523,200 shots using three models, four stance pairs and 109 headings, counting the repeated spawn sweep once. All 16 courier circuits, 16 shelter walks and 92,160 moving sight samples agree.

## Routes and sound

All 24 worlds retain both teams’ 384 starts, 150 cover spots, 2,368 bot visits, 384 pursuits, 3,072 opening races and 196,788 frames on 286 movement paths. Each run includes 31 live rooms. Scores and event timing in these rooms can vary.

The 22 guides retain 76 stops, 9,002 camera frames and 98 saved states. Keyboard and emulated touch reach Fish counter, Indigo curtains and Soba kitchen, including hiding and resuming the guide, reloading a completed walk, replay and restoring a prior Rosevault checkpoint. Carry mail still covers all 43 visits at each width. Locker row and Sorting tray save four postcards per build and restore the magnified and moved views. Forward motion is held until the browser detects more than 18 cm, so distances can vary with frame scheduling.

Ambience and footsteps start off. Saved choices, footsteps alone, muted sound, hidden-page cutoff and closing Explore in a waiting room pass.

## Replay

Use .NET 10 SDK, PowerShell, Node, Python with Playwright and Pillow, and Chrome. Serve both published builds separately with independent local data directories. Run from the repository root.

```powershell
./game/qa/gillmark_checks.ps1 -Before .local-check/skythread-sky-live -Old http://127.0.0.1:7101 -After .local-check/gillmark-key-live -New http://127.0.0.1:7211 -Scratch .local-check/gillmark-repeat
```

The script rebuilds both sets of measurements and writes `verified/regression.json` under the scratch folder. This comparison reused Skythread's general movement, pursuit, route, audio, direct entry and station records after matching the full client manifest and server DLL. The earlier Coil Market revision was identical to [Reedtip](../../reedtip/checks/regression.json). Its body, equipped and print room controls were reused after matching revision and measurement hashes. Both games ran room shots, live encounters, bot races, guided market walks, the mail story and the 108 east gap headings.

The optional pilot check compares the final 860 body samples with the earlier print. To repeat that check, run `python -B game/qa/pinwing_checks_rays.py http://127.0.0.1:7210 .local-check/gillmark-repeat/pilot-rays.json` against the pilot before the main command, creating the scratch folder first. All final browser measurements were taken from port 7211.

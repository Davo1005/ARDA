# Fanlight gameplay checks

[Paired results](regression.json) compare Quillfire with Fanlight. Only Cerulean Lift changed revision, from `cac332388181` to `cc66ad236f63`. The only changed client files are `wickglass.js`, `fanlight.js`, their compressed copies, and `16-front-now.webp`. The final server returned the exact new photograph. The other 143 atlas files are byte-identical.

## Cerulean Lift

* **Light path** covered all 22 choices, including incorrect answers, retry and replay. Both the direct entrance and the handoff from Carry supplies worked. The two games matched across 42 visits per layout, including cameras, cue text, lens settings and reduced motion. Leaving during a ride, changing worlds and returning cleared the tram state.
* **Carry supplies** matched across 27 visits per layout, including the brake, stairs, sling, lowering, both upward stages and handover. Each layout tested keyboard or emulated touch in Chrome. The Clinic pulleys and Brake drum panels returned to the magnified and the moved views. All four postcard downloads per release completed with the expected filename and caption.
* **Bakery walk** reached Market street, Bread counter and Delivery lane on both layouts. Hiding, resuming, reloading after completion, restarting and loading an earlier Rosevault checkpoint all passed.
* The two-way shelter walk matched at 16 points each way. Three lanes, two directions and three paces gave 18 traversals over 24 treads. All 5,250 samples matched. On the right rail the landing lamp still stopped the walk at z = 17.43 m. Eight inputs left and 25 forward took the player to z = 19.93 m at the 3.6 m landing.
* Both sides completed 144 bot visits and retained both cover positions. The 128 races split 63 first deck arrivals for Cyan and 65 for Amber. The moving checks agreed on all 92,160 samples, including 47,222 clear lines. The 137,776 **stationary** attempts on each build produced zero hits. They cover 109 aim offsets and four stance combinations, full Wayfinder and Fitter starts, nine model combinations for C8 against A3, A6 and A8 in both directions, and isolated duels. This does not predict contact after the players start moving.
* Two 90-second Classic rooms and two Gun Game rooms per build all recorded three device users and bot-to-bot impacts. Room event counts vary with scheduling.

## All 24 worlds

The paired controls retained 384 starts, 150 cover positions, 2,368 bot visits, 384 successful pursuits, 3,072 opening races and 31 live room checks. The 1,963,072 movement ticks included 59 wall contacts across 46 visits. Seven pursuit contacts also carried through unchanged. All 286 directed paths agreed over 196,788 frames. The 22 guided walks retained 76 stops, 9,002 frames and 98 saved states.

The 144 fixed station renders, 720 visible masks and their clear-depth references, 480 static frames, 139,152 floor checks and 48 lighting headings passed. The station renders use different camera and capture settings from the atlas. The front photograph was checked separately. Ambience and footsteps start off, saved choices survive, and footsteps alone do not start the background bed. Muting, hiding the page and closing Explore in a waiting room all silenced the relevant sources.

## Reproduce

Use Python with Playwright and Pillow, Chrome, Node, PowerShell and the .NET 10 SDK. Serve each publication on its own local port and database. From the repository root, substitute the local folder names and ports.

```powershell
./game/qa/fanlight_checks.ps1 -Before .local-check/quillfire-live -After .local-check/fanlight-atlas-live -Old http://127.0.0.1:7101 -New http://127.0.0.1:7201 -Scratch .local-check/fanlight-repeat
```

The script reruns both versions and writes `verified/regression.json` under the scratch directory. The recorded run reused [Quillfire’s prior checks](../../quillfire/checks/regression.json) for the general browser, movement, pursuit and route controls after matching the assembly, client manifest and stored measurements. Both Cerulean Lift story suites, all opening races, the live rooms and local checks ran against both games. We ran the candidate controls before refreshing the atlas photo, then verified the complete client file list, identical server DLL and the refreshed WebP over HTTP.

The two viewport sizes were 320 × 568 and 1120 × 790 CSS pixels. Touch was emulated. The UI releases the forward key when the browser observes more than 18 cm of travel. That produces small timing differences between runs, up to 12 mm here. Each return had to restore its own saved camera exactly, allowing only rounding in the yaw. The fixed-step probes checked movement separately.

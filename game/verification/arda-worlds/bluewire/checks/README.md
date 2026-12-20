# Bluewire gameplay checks

[The paired report](regression.json) compares Gillmark with Bluewire. Only Cerulean Lift changed revision, from `cc66ad236f63` to `4f36591b3c25`. The published client changes were `assets/worlds/lisbon/fanlight.js`, its two compressed copies and `16-front-now.webp`. The server returned the exact new front photograph. The other 143 atlas images match Gillmark.

## Cerulean Lift

- **Light path** matched all 42 visits per layout, covering 22 choices through both the direct entry and the Carry supplies handoff. The checks include wrong answers, retries, replay, reduced motion, leaving a ride and changing worlds.
- **Carry supplies** retained 27 visits per layout including the brake, stairs, lowering, ascent and handover. The Clinic pulleys and Brake drum panels saved four postcards per build and returned to the moved and magnified views. The browser releases forward input once it observes more than 18 cm of travel. Movement in the two runs differed by at most 6 mm. Each return restored its own saved camera.
- **Bakery walk** reached Market street, Bread counter and Delivery lane on keyboard and emulated touch. Hiding the guide, resuming, reloading after completion, restarting and restoring the earlier Rosevault checkpoint all passed. The guide advances inside the arrival area. Browser frame timing affects the feet sampled there. Every observation remained within 0.65 m of the stop, inside the 1.7 m limit.
- The shelter walk matched 16 positions in each direction. All 5,250 samples on 18 stair traversals matched across three lanes, three paces and both directions. The lamp still stopped forward travel on the right rail at z = 17.43 m. Eight left inputs followed by 25 forward cleared the post and reached z = 19.93 m on the 3.6 m landing.
- The 144 bot visits and both cover points remained accessible. Of 128 races, Cyan reached the deck first 63 times and Amber 65 times. Of 92,160 moving sight checks, 47,222 were clear. No line changed state or position.
- The stationary room sweep tested 109 aim offsets across four stance pairs, full Wayfinder and Fitter lineups, mixed models and isolated pairs. All 137,776 attempts on each release remained non-damaging. These are fixed starting poses. Four additional 90-second rooms per release had active player inputs and bot impacts. Scores and event counts can vary.

## All 24 worlds

Both teams retained 384 starts, 150 cover points, 2,368 bot visits, 384 pursuits and 3,072 opening races. Each release also ran 31 live room checks. The 286 directed paths matched across 196,788 frames. The 22 guides retained 76 stops, 9,002 camera frames and 98 saved states.

The 144 station frames and 720 actor masks match. Those fixed views use different captures from the atlas. Checks also passed for 480 static frames, 139,152 floor samples and 48 lighting headings. Ambience and steps start silent. Player choices persist. Steps alone leave ambience off, and muting, hiding the page or returning to the waiting room stops the mix.

## Reproduce

Use PowerShell, the .NET 10 SDK, Node, Python with Playwright and Pillow, and Chrome. Serve each package separately with an isolated data directory. From the repository root, for example

```powershell
./game/qa/bluewire_checks.ps1 -Before .local-check/gillmark-key-live -Old http://127.0.0.1:7101 -After .local-check/bluewire-lift-live -New http://127.0.0.1:7221 -Scratch .local-check/bluewire-repeat
```

The script runs both releases and writes `verified/regression.json` in the scratch folder. Chrome used 320 × 568 and 1120 × 790 CSS pixels. Touch was emulated on desktop.

For the archived run, [Gillmark’s earlier measurements](../../gillmark/checks/regression.json) supplied movement, pursuit, route, audio, direct-entry and station files after verification against the server assembly, complete client manifest and saved measurements. Both publications ran the local stories, stair checks, rooms and opening races. The Bluewire browser controls used port 7220. The final build on port 7221 supplied the refreshed atlas photograph and the final all-world bot and race checks. The verifier compared the full client manifests and server assembly. The front photograph was the sole difference between those two builds.

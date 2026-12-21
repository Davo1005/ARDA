# Slingpost · Cerulean Lift and 24 worlds

The [paired results](regression.json) compare [Quillmark](../../quillmark/checks/regression.json) with Slingpost. Only Cerulean Lift changed revision, from `da5156b3e4f0` to `38897772decb`. All 24 arena layouts matched. Among 3,097 web files, only `handline.js`, `scene.js`, `client.js`, `yard.css` and their compressed copies changed. All 144 atlas photos, 814 meshes, 664,237 static faces and 966 placements matched. A separate comparison matched 3,987 compiled server methods with digest `26c2ce7f6c7c64d39b710ef21d5f81a30ec1af58f548be7786ead90926355fb4`.

## Clinic pulleys

The checks use the clinic camera at x 21.75, z −30, yaw −0.76093. The story framing raises the camera by 4.45 m and uses 2×. We compared seven states in Chrome at 480 × 270 on WebGL and Canvas.

| State | Additional faces during inspection | Additional faces in active matches |
|---|---|---|
| No order | 0 | 0 |
| Low, rising, halfway, nearing the landing and top | 253 each | 0 |
| Delivered, with the hook left in view | 127 | 0 |

The seven inspection frames had distinct hashes in both renderers. The tests used the scene before and after the painted horizon loaded. For five journeys, nine times per journey checked interpolation, immediate reduced motion and reversing back to the lower stop. Timer probes include values outside the 640 ms pull.

For the active match probe, we deliberately retained each story state on an Amber observer. A Cyan Fitter stood 1.4 m down the signed approach. All 28 active frames with and without the Fitter matched the original game. All 42 WebGL masks and depth controls matched for standing and crouching at three levels of detail. A synthetic inspection with both an order and an actor still shows the hoist with the match flag off. Setting the active match flag suppresses the hoist, even with the same order.

## Routes and controls

Eight starts per team reached cover and crossed the 1.15 m deck. Minimum cover clearance was 5.425 m for Cyan and 5.455 m for Amber. Both teams walked the full return circuit standing and crouching, covering 200 routes, 28 room visits and 16 crossings. The largest return error was 2 mm. Each of 26 patrol legs used one plan. All 144 fixed visits and 16 pursuits completed without wall contact. Of 92,160 moving sight checks, 47,222 stayed clear.

The 32 timed walks matched at all 27,519 samples. Amber reached the deck first 65 times and Cyan 63. The 137,776 stationary opening shots caused no damage. A separate 7,808 moving shots preserved the recipients in duels, occupied rooms and individual bystander omissions. The parked Amber 3 still intercepted Cyan 8's shots aimed at Amber 6 on ticks 28 and 36–38.

Both widths, 320 and 1,120 pixels, completed 27 Carry supplies stops and 42 Wickglass stops. The gameplay check uses the same Handline transcripts captured in the story pass. All 22 signal frames matched the Chalkline archive. Keyboard and touch completed Market street, Bread counter and Delivery lane. Clinic pulleys and Brake drum kept their signed returns and postcards. Eighteen stair trials covered three lanes in both directions while walking, crouching and running. Contact stayed at z 17.43 and the bypass reached z 19.93.

Each of the four independent 90-second room sessions per build recorded three device users. Gun Game bot impacts were 19 and 20 before, 21 and 16 after. Classic recorded 16 and 16 before, 15 and 11 after. The live rooms sampled independent clocks, so these counts are activity checks. The fixed arrival and firing replays are the direct comparison.

## All 24 worlds

| Matched check | Result per build |
|---|---|
| Access | 384 starts, 150 cover positions, 96 deck rays and 31 active rooms |
| Fixed visits | 2,368 arrivals in 1,963,292 updates and zero wall contacts |
| Pursuits | 384 arrivals, six existing contacts and no empty plans |
| Opening races | 3,072 outcomes |
| Moving sight | 276,480 positions and 2,211,840 checks with 596,852 clear |
| Guided walks | 22 walks, 76 stops, 9,002 matching frames and 98 saved states |
| Travel | 286 paths, 196,788 matching frames and 24 story returns |
| Renderer | 480 fixed views, 139,152 floor checks and 48 lighting headings |

Ambience and footsteps started off in Chrome. Saved choices returned on reload. We checked footsteps alone, silent turns, mute, hiding the tab and closing the waiting room preview.

The 160 Spindle Quay loft visits and 38,720 Frostwheel schedules matched without contact. Salt Archive retained six timing traces and 256 shelf orders, including the existing cabinet contact on step 47.

## Repeat

Use Python 3.10+ with assertions, Chrome, Playwright, Pillow, Node 22+ and .NET 10. Run the [driver](../../../../qa/slingpost_checks.py) from the checkout root with two local publications. The browser runs use isolated data on ports 7256–7259, 7266–7269, 7271, 7272 and 7288–7289.

```powershell
python -B game/qa/slingpost_checks.py .local-check/quillmark-touch-live .local-check/slingpost-live .local-check/slingpost-repeat
dotnet run --file game/qa/daypost_checks_methods.cs -- .local-check/quillmark-touch-live .local-check/slingpost-live
```

For split runs, supply `--stage before` and then `--stage after`. The local suite requires the native bot fixture. It includes both story checks, the public walk, wayfinding and the arrival and shot tests. The `explore` suite renders the clinic in both game modes. Use `--suite verify` to write the paired report to `verified/regression.json` inside scratch. Keep Chrome version and renderer consistent for pixel comparisons.

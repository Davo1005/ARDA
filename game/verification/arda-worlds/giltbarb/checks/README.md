# Giltbarb · Dyer’s Cut and 24 worlds

The [paired results](regression.json) compare [Slingpost](../../slingpost/checks/regression.json) with Giltbarb. Only Dyer’s Cut changed revision, from `faca62f9a39a` to `97e4633fbb86`. All 24 arena layouts matched. Among 3,097 web files, only `quill.js`, `yard.css` and their compressed variants changed. A separate comparison of both server assemblies matched 3,987 method bodies with digest `26c2ce7f6c7c64d39b710ef21d5f81a30ec1af58f548be7786ead90926355fb4`.

Of 3,104 published files, only the stylesheet, its two compressed copies and the generated endpoints manifest changed in the final inset adjustment. The final comparison checked the server binary, served arena data, client files and six local atlas images. We kept the gameplay and camera runs from the first publication. Skiff layout checks are separate. If the first publication is available in the sibling `.local-check/giltbarb-live`, the driver also verifies the package comparison.

## A genuine jar

Only the jar token on the positive Z face of `frontline-screen-0` changed across 814 meshes. The placement, 1,304 other faces and their 2,253 vertices matched. The jar token grew from 47 faces and 185 vertices to 63 faces and 253 vertices. All colours use existing materials.

The first wider backing crossed its facet by 8.755 mm at one corner. The corrected inlay passes a check of every vertex, including the backing and dark eye. It has 1.8271 mm minimum lateral clearance. The gap to the clay ranges from 0.67 to 2.365 mm. No polygon bridges a change in slope at either height of the vessel profile.

All 144 atlas photos, 144 station frames, 720 actor masks and their depth controls matched. The extra 30 close views at 480 × 270 include both faces, approaching from either side, the original carving and the machine copy. A Cyan Fitter stands 1.2 m along the signed carving and copy routes and 1.7 m on the other routes. Standing and crouched masks at three detail levels matched throughout.

| Changed pixels, empty / occupied | WebGL | Canvas |
|---|---|---|
| Hidden jars crouched 1× | 150 / 145 | 79 / 75 |
| Hidden jars crouched 2× | 481 / 464 | 330 / 320 |
| Jar carving at the story height, 2× | 1,830 / 718 | 1,655 / 624 |
| Dyed screens, Heron seal and Machine copy | 0 / 0 | 0 / 0 |

At the story height, pixel (230, 144) changed only with the actor present. It lies on the edge of the Fitter next to changed paint, with WebGL coverage 191/255. The silhouette stayed identical. A synthetic 1× view held at the 2× camera height produced different background hashes in the long and short capture sequences. The exact changed pixel positions matched within both sequences. Two short repeats agreed. The report keeps both hash sets.

## Movement and combat

Both teams reached cover and crossed the 1 m deck. Minimum cover clearances for the eight seats per team were 2.027 m for Cyan and 4.305 m for Amber. We checked 168 routes, 24 room visits, 40 crossings, 288 door returns and 96 shelter returns. The largest return error was 2 mm. Each of the 86 patrol legs used one plan. All 128 fixed visits were contact-free. All 16 pursuits arrived, retaining one existing contact on Cyan slot 4. Moving sight retained 7,938 clear samples out of 92,160.

The 32 timed paths matched across 28,402 samples. Amber reached the deck first 65 times and Cyan 63. All 256 centre-line checks remained protected. The wider aim sweep retained 1,424 damaging shots among 124,696 samples. Each reached the intended target. No new hit or interception appeared. A separate 7,808 moving shots also matched across duels, occupied rooms and individual bystander omissions.

All four 90-second rooms per build recorded three device users. Classic had four bot impacts in each run. Independent Gun Game rooms recorded six and 18 before, six and four after. We crossed both assemblies with both content trees at eight fixed schedules per mode. All 64 runs matched their counterparts at each schedule, including the full tick and impact histories. The free-running clocks were not recorded.

Keyboard and touch completed Market arch, Hanging indigo, Dye vats and Service lane. Hidden jars and Census lens retained both returns, postcards and exits at widths 320 and 1,120. The story pass supplied matching 18-step transcripts at both widths, including the wrong answer, review, retry and direct comparison.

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

Use Python 3.10+ with assertions, Chrome, Playwright, Pillow, Node 22+ and .NET 10. Run the [driver](../../../../qa/giltbarb_checks.py) from the checkout root with two local publications. The browser runs use isolated data on ports 7256–7259, 7268–7269, 7271 and 7288–7289.

```powershell
python -B game/qa/giltbarb_checks.py .local-check/slingpost-live .local-check/giltbarb-inset-live .local-check/giltbarb-repeat
dotnet run --file game/qa/daypost_checks_methods.cs -- .local-check/slingpost-live .local-check/giltbarb-inset-live
```

For split runs, supply `--stage before` and then `--stage after`. The local suite requires the native bot fixture. It includes both story inputs, the public walk, both panels and the arrival and shot tests. The `explore` suite renders both sides of the screen and the comparison poses. Use `--suite verify` to write the paired report to `verified/regression.json` inside scratch. Keep Chrome version and renderer consistent for pixel comparisons.

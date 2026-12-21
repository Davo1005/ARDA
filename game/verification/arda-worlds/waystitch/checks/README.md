# Waystitch · Frostwheel and 24 worlds

The [paired results](regression.json) compare [Presswell](../../presswell/checks/regression.json) with Waystitch. Frostwheel changed from `7fc75cba2971` to `c11f2a2bdda5`. The shared tour script also refreshed ten other revision identifiers. All 24 served layouts matched. The only changes among 3,097 web files were `spokeline.js`, `frontline-tour.js`, `client.js`, `arena.js`, `yard.css` and their compressed copies. A separate comparison matched 3,987 server method bodies with digest `26c2ce7f6c7c64d39b710ef21d5f81a30ec1af58f548be7786ead90926355fb4`.

## The bakery mural

Only `spokeline-cues` changed across 814 meshes. The mural retains its 110 existing faces, with 49 additions. The other 266 faces in that mesh are unchanged. The new polygons face the street and remain 230 mm or more inside the mural border. Their offsets from the wall span 10.97 to 33.74 mm. Three rays of the shutter originally overlapped a blue stripe at the same depth. Placing the rays half a layer forward removed those conflicts. The final check found no overlap between added polygons and different colours on their planes.

All 144 atlas photos, 144 station frames, 720 actor masks and 720 depth controls matched. Another 50 views at 480 × 270 include both coats, standing and crouched approaches, the three elevated story cameras and nearby market controls. A Cyan Fitter walked 1.4 m from each ground camera. For the elevated views the actor walked 11.1 m at Bakery, 7.1 m at Rear pole and 5.9 m at Brass clasp. The tests checked standing and crouched silhouettes at three levels of detail.

| Changed pixels without / with the actor | WebGL | Canvas |
|---|---|---|
| Bakery from the ground, 1× | 1,353 / 342 | 1,151 / 281 |
| Bakery at story height, 2× | 4,990 / 4,845 | 4,472 / 4,330 |
| Rear pole at story height, 2× | 10,044 / 9,835 | 9,493 / 9,315 |
| Brass clasp at story height, 2× | 14,546 / 13,161 | 13,571 / 12,261 |
| Blue coat, 2× | 14,709 / 6,683 | 14,433 / 6,456 |
| Red coat, 2× | 8,917 / 5,936 | 8,484 / 5,770 |

The actor masks matched exactly. Every changed occupied pixel also changed in the empty frame. WebGL changes touching the silhouette occurred only on partially covered pixels.

## Access and combat

Both teams reached cover and traversed the 1.4 m deck. Minimum cover clearance across eight seats per team was 3.750 m for Cyan and 4.554 m for Amber. Four team and stance circuits covered 112 routes, 20 room visits, 16 deck crossings, 256 door returns and 96 shelter returns with at most 2 mm return error. Each of the 22 patrol turns used a single plan. No wall contacts occurred in the 112 fixed visits or 16 pursuits.

The 32 tracked paths matched over 20,441 positions. Amber reached the deck first 66 times and Cyan 62. Every pairing gained sight before entry. Holding the first arrival changed none of the 128 first contacts. All 256 starting directions remained protected. Moving sight matched at 92,160 samples, including 7,300 clear ones.

The 252,008 shots per build comprised 167,424 opening shots and 84,584 local shots. The latter yielded the same 56,376 intended hits, 25,520 misses and 2,688 interceptions. Across 776 centre shots, the 28 previously intercepted shots kept the same recipients. Separate occupied checks detected both intended and actual recipients. All 472 local and moving poses matched across WebGL and Canvas, along with 152 floor samples.

At the workshop 128 centre rays passed and 72 met both cover and visible geometry. The direct ray checks retain the repairs from [Spokeguard](../../spokeguard/checks/README.md) and [Ferrule](../../ferrule/checks/README.md). The older Goldspoke count of 42 blocked rays through visible gaps predates those repairs.

| Independent 90-second rooms | Presswell bot impacts | Waystitch bot impacts |
|---|---|---|
| Classic | 11, 12 | 16, 16 |
| Gun Game | 20, 11 | 17, 17 |

All three bots used their devices in every room. The real-time runs did not record individual tick schedules. We crossed both assemblies and content trees at eight fixed schedules per mode. All 64 runs matched their counterparts, including complete tick and impact histories.

## Bicycle walk and rescue

Keyboard and touch completed Market aisle, Workshop lane, Repair stand and Delivery yard. Saved walks resumed from the first stop and the journal. Market stoops and Rescue steps retained their postcards, returns and exits. At widths 320 and 1,120, all 60 story steps per device retained their choices and cameras. Only the four Bakery and Rear pole clue texts changed.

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

Use Python 3.10+ with assertions, Chrome, Playwright, Pillow, Node 22+ and .NET 10. Run the [driver](../../../../qa/waystitch_checks.py) from the checkout root with two local publications. The browser runs use isolated data on ports 7256–7261, 7268–7269, 7271 and 7288–7289.

```powershell
python -B game/qa/waystitch_checks.py .local-check/presswell-live .local-check/waystitch-final-live .local-check/waystitch-repeat
dotnet run --file game/qa/daypost_checks_methods.cs -- .local-check/presswell-live .local-check/waystitch-final-live
```

For split runs, supply `--stage before` and then `--stage after`. The local suite requires the native bot fixture. It includes both story inputs, the public walk, both panels and the arrival and shot tests. The `explore` suite renders the rescue mural and the comparison poses. The Frostwheel transcripts here came from the parallel public story run. The local suite can reproduce them independently. Use `--suite verify` to write the paired report to `verified/regression.json` inside scratch. Keep Chrome version and renderer consistent for pixel comparisons.

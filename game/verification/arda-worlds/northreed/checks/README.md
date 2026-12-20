# Northreed gameplay checks

[The comparison](regression.json) records all 24 sectors on Bluewire and Northreed. Only Cerulean Lift changed revision, from `4f36591b3c25` to `87f583dd0f2c` with the 8 mm north tie. The complete client file comparison identified `assets/worlds/lisbon/fanlight.js` and its two compressed copies. All 144 atlas photographs and 144 fixed station renders matched.

## Cerulean Lift

The lamp still stopped a direct climb on the right at z = 17.43 m. Eight left inputs and 25 forward reached z = 19.93 m at the 3.6 m landing. The three stair lanes, both directions and three paces produced **5,250 matching samples in 18 runs**. The shelter approach and return retained 16 positions each.

* **Light path** kept all 22 choices across 42 visits per layout, including direct and Carry supplies entry, wrong answers, retry, reduced motion, replay and leaving during a ride.
* **Carry supplies** kept the same 27 visits per layout through the brake, stairs, lowering, ascent and handover. Clinic pulleys and Brake drum each saved a postcard at both widths. Each panel restored its magnified and moved views. The measured movement before opening a panel differed between runs by at most 7.8 mm because the browser releases the key after observing more than 18 cm of travel.
* **Bakery walk** reached Market street, Bread counter and Delivery lane on keyboard and emulated touch. Hiding and reopening, resuming, reloading after completion, replay and restoring the prior Rosevault checkpoint passed. The measured stop positions were within 0.46 m of the destinations. The test requires arrivals within 1.7 m.

Both teams completed 144 combined visits and retained access to both cover points. Cyan reached the deck first in 63 of 128 races, Amber in 65. Of 92,160 moving sight samples, 47,222 were clear on both releases. None changed. The stationary room sweep used 109 aim offsets and four stance pairs with Wayfinder, Fitter, mixed and isolated lineups. None of 137,776 stationary attempts in either release caused damage. Four extra 90-second live rooms per build confirmed bot impacts in motion.

## All sectors

The suite checked 384 starts, 150 cover sites, 2,368 bot visits, 384 pursuits, 3,072 opening races and 31 live rooms per build. Event counts and scores in live rooms can vary. The 286 movement paths agreed on 196,788 frames. All 22 guides retained 76 stops, 9,002 camera frames and 98 saved states.

The 720 station actor masks, 480 renderer comparisons, 139,152 floor samples and 48 lighting headings passed. Ambience and footsteps start off and saved choices persist. Footsteps alone leave the ambience silent. Mute, hidden-page cutoff and return to the waiting room passed.

## Replay

From the repository root, use .NET 10 SDK, Node, PowerShell, Chrome and Python with Playwright and Pillow. Serve the two builds on different ports with isolated data directories. The script regenerates both records and writes `verified/regression.json` under the scratch directory.

```powershell
./game/qa/northreed_checks.ps1 -Before .local-check/bluewire-lift-live -Old http://127.0.0.1:7101 -After .local-check/northreed-eight -New http://127.0.0.1:7232 -Scratch .local-check/northreed-repeat
```

The archived run used [Bluewire’s verified measurements](../../bluewire/checks/regression.json) for its general movement, pursuit, route, audio, direct entry and station records after matching the assembly, published client manifest and saved results. Both builds ran the opening races, live rooms, stories and local walk controls. Desktop Chrome tested 1120 × 790 and 320 × 568 CSS pixels with emulated touch at the smaller size.

The final checks on port 7232 matched the served map revision, lamp module and front photograph against the package. All Northreed results above were measured again on the 8 mm release. As a separate control, the report compares routes, visits, pursuits, opening races, story paths, damage, moving sight and stair trials to the earlier 4 mm pilot (`853b0d614296`). To repeat this additional check, place the pilot report under the name `four.json` in the new scratch folder before running the command. The fixed station views do not measure the tie’s visibility at every frame in motion.

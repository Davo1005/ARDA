# Sailcloth gameplay checks

[The paired report](regression.json) compares Northreed and Sailcloth. The only revision change was Spindle Quay, from `68c4a8b2e33c` to `e3fa6aabbc20`. The client manifest changed in `assets/worlds/cape-town/repair-loft.js` and its two compressed copies. All 144 atlas photos matched. The script checked the three current Quay photos, loft module and map revision against the served package.

## Two separate lofts

* **Western sail repair loft** at x −17.9, z −14. All 16 bot starts arrived on a single plan, with no wall contacts and a maximum miss of 0.154 m. Both teams walked both ramps, standing and crouched. All 72 height samples matched the prior build, including the 1.6 m landing.
* **Eastern sailmakers’ loft** at x 20.2, z 18.95. All 16 bot starts arrived on a single plan, but every approach touched a wall once or twice. Both builds recorded **29 contacts** with the same tick counts and paths. The largest miss was 0.219 m. The `spindle.lofts.east.arrivals` rows list these cases by team and zero-based slot for a separate steering investigation. To locate the underlying traces, filter the two `*-motion.json` files in scratch to `world == "cape-town"` and `target == "sailmakers-loft"`. The western target has the separate identifier `harbour-sail-repair-loft`.

## Spindle Quay

All 256 opposing start pairs across directions and postures blocked sight and direct fire. The 32 starting seat and posture combinations crossed each of seven doors and returned to spawn within 2 mm. The four longer circuits covered 136 directed routes, 24 room entries and 360 height samples. Of the 40 close-range lines, 16 through openings were clear and 24 across cover stopped. Two bot circuits completed 70 legs.

All 128 deck races matched, with first entries split evenly. All 92,160 moving sight samples matched, including 15,936 clear samples. Four additional 90-second rooms per build recorded bots using devices and hitting opponents in Classic and Gun Game. These observations use wall time and their event counts can vary.

The **Harbour walk** reached Market ramp, Stitched sail and Quay landing on keyboard and emulated touch. Each run restored the exact loft location after a journal detour to Coil Market. Hide and reopen, resume after the first stop, completion across reload, restart and legacy checkpoint restoration passed. Stop distances vary with input timing and stayed within 0.407 m of the goals.

At each width, **Pass the scan** preserved 61 visits, **Guide tug** preserved 42 visits across 20 choices and **Gull Hall** preserved 34 visits across 16 choices. Sail patches and Crane sling returned to their saved views and downloaded postcards on both layouts. The panel test holds movement until it observes more than 18 cm of travel. Release timing can differ between runs, so each one checks the exact return to its own saved position.

## Other checks

The 24 sectors retained 384 starts, 150 cover sites, 2,368 completed visits, 384 pursuits and 3,072 opening races. Each build ran 31 live rooms. The 286 paths matched on 196,788 movement frames. All 22 guided walks retained 76 stops, 9,002 camera frames and 98 saved states.

The fixed inspections compared 144 station frames and 720 actor masks. The static rendering suite checked 480 rendering cases, 139,152 floor samples and 48 lighting headings. Ambience and steps started off, saved settings persisted and steps alone left ambience silent. Mute, hidden-page cutoff and return to the waiting room passed.

## Replay

From the repository root, use .NET 10 SDK, Node, PowerShell, Chrome and Python with Playwright and Pillow. Serve each publication on its own port with isolated game data. The script regenerates both sets of readings and writes `verified/regression.json` under scratch.

```powershell
./game/qa/sailcloth_checks.ps1 -Before .local-check/northreed-eight -Old http://127.0.0.1:7101 -After .local-check/sailcloth-live -New http://127.0.0.1:7240 -Scratch .local-check/sailcloth-repeat
```

The archived comparison used [Northreed’s prior readings](../../northreed/checks/regression.json) for its global movement, pursuit, route, guide, audio, direct entry and station records after matching the assembly, published client manifest and saved results. Both publications ran the live rooms, races, local circuits, walk and story checks. Browser input tests used desktop Chrome with a keyboard and a 320-pixel-wide portrait touch emulation.

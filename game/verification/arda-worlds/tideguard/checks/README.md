# Tideguard gameplay checks

[The paired report](regression.json) compares Sailcloth and Tideguard. The only revision change was Spindle Quay, from `e3fa6aabbc20` to `53e1a98c55bd`. The client manifest changed in `assets/worlds/cape-town/repair-loft.js` and its two compressed copies. All 144 atlas photos matched. The three current Quay photos, loft module and revision matched the served game.

## Eastern and western lofts

The eastern residential loft and the western workshop are separate bot destinations. On each publication, the `tideguard_checks.cs` visitor starts from rest in each of the 16 seats and follows a fixed goal with the published bot controller and movement physics. The runner calls both once per step at 20, 30, 40, 50 and 60 Hz. It records a contact only when the player's contact sequence increments. The wall numbers below are zero-based indices into the published block list.

| Destination | Visits per rate | Wall 20 | Wall 21 | Total contacts | Arrived on first plan |
|---|---:|---:|---:|---:|---:|
| Western sail repair loft (−17.9, −14) | 16 | 0 | 0 | 0 | 16 |
| Eastern sailmakers’ loft (20.2, 18.95) | 16 | 16 | 13 | 29 | 16 |

These counts repeat at each rate in both games. The 32 trajectories at 60 Hz also reproduce the full Wheeltrack hashes. This excludes a 60 Hz sampling artefact as the sole explanation for the eastern contacts. Constant-rate visitors do not model frame jitter or encounters with other players.

All 16 eastern visitors touched wall 20 at z = 14.79 m while aiming along z = 14.8 m. Thirteen touched wall 21 at z = 19.21 m while aiming along z = 19.2 m. The exceptions were Cyan slots 0, 5 and 6. The waypoints therefore leave 10 mm between the planned line and each contact plane. All visits finished on one plan. Counts remained constant but the exact contact locations and arrival times varied by rate.

See `spindle.cadence.hz` for arrival and event rows, including the zero-based tick, wall and resolved x, y, z in metres. The scratch `before-edge.json` and `after-edge.json` files also give the preceding position, cursor and aim. The per-rate comparisons require identical rows and hashes across publications.

## Spindle Quay

All 256 opposing start pairs across directions and postures blocked sight and direct fire. The 32 starting seat and posture combinations crossed each of seven doors and returned to spawn within 2 mm. The four longer circuits covered 136 directed routes, 24 room entries and 360 height samples. Of the 40 close-range lines, 16 through openings were clear and 24 across cover stopped. Two bot circuits completed 70 legs.

All 128 deck races matched, with first entries split evenly. All 92,160 moving sight samples matched, including 15,936 clear samples. Four additional 90-second rooms per build recorded bots using devices and hitting opponents in Classic and Gun Game. These observations use wall time and their event counts can vary.

The **Harbour walk** reached Market ramp, Stitched sail and Quay landing on keyboard and emulated touch. Each run restored the exact loft location after a journal detour to Coil Market. Hide and reopen, resume after the first stop, completion across reload, restart and legacy checkpoint restoration passed. Stop distances vary with input timing and stayed within 0.56 m of the goals.

At each width, **Pass the scan** preserved 61 visits, **Guide tug** preserved 42 visits across 20 choices and **Gull Hall** preserved 34 visits across 16 choices. Sail patches and Crane sling returned to their saved views and downloaded postcards on both layouts. The panel test holds movement until it observes more than 18 cm of travel. Release timing can differ between runs, so each one checks the exact return to its own saved position.

## Other checks

The 24 sectors retained 384 starts, 150 cover sites, 2,368 completed visits, 384 pursuits and 3,072 opening races. Each build ran 31 live rooms. The 286 paths matched on 196,788 movement frames. All 22 guided walks retained 76 stops, 9,002 camera frames and 98 saved states.

The fixed inspections compared 144 station frames and 720 actor masks. The static rendering suite checked 480 rendering cases, 139,152 floor samples and 48 lighting headings. Ambience and steps started off, saved settings persisted and steps alone left ambience silent. Mute, hidden-page cutoff and return to the waiting room passed.

## Replay

From the repository root, use .NET 10 SDK, Node, PowerShell, Chrome and Python with Playwright and Pillow. Use separate loopback ports with isolated `ECONOMY_DB_PATH` and `SOCIAL_DB_PATH` values. Set `Identity__Mail__Mode=loopback` before launching each process so the waiting room runs with local test mail. The script regenerates both sets of readings and writes `verified/regression.json` under scratch.

```powershell
./game/qa/tideguard_checks.ps1 -Before .local-check/sailcloth-live -Old http://127.0.0.1:7256 -After .local-check/tideguard-trim -New http://127.0.0.1:7259 -Scratch .local-check/tideguard-repeat
```

The final candidate was `tideguard-trim` on port 7259. The pilot was kept in a separate scratch record. The archived comparison used [Sailcloth’s prior readings](../../sailcloth/checks/regression.json) for its global movement, pursuit, route, guide, audio, direct entry and station records after matching the assembly, published client manifest and saved results. Both publications ran the live rooms, races, local circuits, walk and story checks. Browser input tests used desktop Chrome with a keyboard and a 320-pixel-wide portrait touch emulation.

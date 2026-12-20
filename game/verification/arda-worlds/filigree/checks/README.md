# Filigree · Cerulean Lift gameplay checks

The [report](regression.json) compares [Spoke](../../spoke/checks/README.md) with the 14 mm south upright. The visible change marks an existing obstruction. All 92,160 moving sight samples in Cerulean Lift retained their positions and decisions, including 47,222 clear lines. The [separate test of moving fire](../routes/README.md) covers shots along the upright.

## Cerulean Lift

Both teams reached the two cover positions, both ramp approaches and the ground bypass. All 144 fixed visits and 16 pursuits finished without contact. In the same 128 opening races Cyan arrived first 63 times and Amber 65 times.

Standing and crouching from both teams’ starts produced four matching circuits at 60 Hz. They covered 200 player routes, 28 room entries, 16 crossings and 24 sight tests. Characters returned to within 2 mm of their starts. Both patrols completed 13 turns apiece. All 18 stair trials matched foot placement over the 24 treads in both directions.

Neither build dealt damage in the 137,776 accepted shots at occupied starting positions. This test used 109 aim angles and standing bystanders. In separate live play each build ran two Classic and two Gun Game samples of 90 seconds each. Bots used their devices and hit one another in every room. The counts vary with scheduling.

On keyboard and touch, the Bakery walk reached all three stops, resumed from a checkpoint and survived reload. Each screen size covered 42 visits in Light path and 27 in Carry supplies. The Clinic pulleys and Brake drum views both restored the camera on return.

## All 24 worlds

| Check | Result per build |
|---|---|
| Access | 384 starting seats, 150 cover positions, 96 deck rays and 31 live rooms |
| Bot movement | 2,368 visits, 1,963,292 updates and no wall contacts |
| Pursuits | 384 arrivals with the same six existing contacts |
| Openings and loft | 3,072 matching race outcomes and 160 fixed-rate loft visits |
| Moving sight | 276,480 positions, 2,211,840 decisions and 596,852 clear lines |
| Camera guides | 22 walks, 76 stops, 9,002 matching frames and 98 saved states |
| Other paths | 286 directed routes, 196,788 matching frames and 24 story exits |
| Stations | 720 actor masks and 720 depth controls matched, plus 144 background frames and 48 colour frames per renderer |
| Scene checks | 480 static views, 139,152 floor samples and 48 lighting headings |

Chrome started with ambience and footsteps off. Saved choices persisted. Independent steps, turning in place, mute, hiding the tab and closing the waiting-room preview passed.

## Publications

Only the Cerulean Lift revision changed. Both servers returned the same 24 layouts after excluding their revision labels. Of 3,097 web files, four changed from Spoke to the final build. They are the lamp module, its Brotli and gzip versions and the [Signal relay atlas image](../plates.json).

Gameplay captures preceded the final atlas export. The captured build and the final release have identical server binaries. The only browser file that changed between them was Signal relay. The generated endpoint manifest also updated. The verifier fetched the final lamp module and atlas image from the sealed server and checked their hashes against the publication.

## Repeat

From the repository root use the [driver](../../../../qa/filigree_checks.py) with Python 3.10+, Playwright, Pillow, Chrome, Node 22+ and the .NET 10 SDK. Supply the recorded Spoke publication, the final candidate and a fresh scratch directory. The two isolated servers use ports 7256 and 7259, separate databases and local mail.

```powershell
python -B game/qa/filigree_checks.py .local-check/spoke-live .local-check/filigree-sealed .local-check/filigree-repeat
```

The result is `verified/regression.json` under the scratch directory. For separate sessions use `--stage before` then `--stage after`. The `native` suite builds the runner for `local`. Run `browser` independently and use `--suite verify` once all captures exist. To check the original captures, supply the pre-export build as the second argument and append `--sealed .local-check/filigree-sealed`. Historical binary and pixel comparisons require the recorded builds and browser.

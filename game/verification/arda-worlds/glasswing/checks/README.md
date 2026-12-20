# Glasswing · gameplay checks

The [paired results](regression.json) compare [Keelson](../../keelson/checks/README.md) and Glasswing. The clinic frame gained a 16 mm upright on the right. The [signal recording](../signal.json) uses the same camera and spark times as [Filigree](../../filigree/signal.json). Chrome rendered eleven instants from the first spark through the held signal at four seconds. All 22 images matched the earlier frames exactly, with eight distinct images in each renderer.

## Cerulean Lift

Cyan and Amber could reach both cover positions, the two ramp approaches and the ground bypass. All 144 fixed visits and 16 pursuits finished without contact. The 128 opening races kept their previous split with 63 first entries for Cyan and 65 for Amber. Of 92,160 moving sight decisions, the same 47,222 were clear. Target positions also matched.

Both teams completed standing and crouching circuits at 60 Hz. Together these covered 200 player routes, 28 room entries, 16 crossings and 24 sight tests. Characters returned within 2 mm of their starting seats. Two bot patrols completed 13 turns apiece. The 18 stair tests reproduced foot placement across all 24 treads in both directions.

The stationary test accepted 137,776 shots at occupied starts on each build. None dealt damage. This test samples 109 aim angles with standing bystanders. In live play, each build ran two Classic rooms and two Gun Game rooms for 90 seconds apiece. Bots used their devices and hit one another in every room. Counts vary with scheduling.

The Bakery walk reached all three stops, resumed and survived reload on keyboard and touch. Each screen size reproduced 42 visits in Light path and 27 in Carry supplies. The Clinic pulleys and Brake drum views restored their cameras on return.

## All 24 worlds


| Scope | Result per build |
|---|---|
| Access | 384 starting seats, 150 cover positions, 96 deck rays and 31 active rooms |
| Fixed bot movement | 2,368 arrivals over 1,963,292 updates without wall contact |
| Pursuits | All 384 arrived with the same six existing contacts |
| Openings | 3,072 matching race outcomes |
| Moving sight | 276,480 positions and 2,211,840 decisions, 596,852 clear |
| Guides | 22 walks, 76 stops, 9,002 camera frames and 98 saved states |
| Other routes | 286 directed paths, 196,788 matching frames and 24 story returns |
| Stations | 720 actor masks, 720 depth controls, 144 background frames and 48 colour frames per renderer |
| Rendering | 480 static views, 139,152 floor samples and 48 lighting headings |

Chrome started with ambience and footsteps off. Saved settings survived a reload. Footsteps alone, turning in place, mute, hiding the tab and closing the waiting room preview all passed.

## Publications

Only the Cerulean Lift revision changed. The two servers returned matching layouts in all 24 worlds once the revision labels were removed. Four of the 3,097 web files changed. They were the lamp module, its two compressed copies and the current Signal relay atlas image. The other 143 atlas images matched. The gameplay and browser tests used the final atlas. The driver checked the served lamp module and all six Cerulean Lift atlas images against each web directory. Both the Brotli and gzip copies expanded to exactly the original JavaScript on each build.

## Repeat

Run the [driver](../../../../qa/glasswing_checks.py) from the repository root with Python 3.10+, Playwright, Pillow, Chrome, Node 22+ and the .NET 10 SDK. Supply the recorded Keelson publication, the final candidate and a fresh scratch directory. Isolated servers use ports 7256–7259 and separate local databases.

```powershell
python -B game/qa/glasswing_checks.py .local-check/keelson-live .local-check/glasswing-live .local-check/glasswing-repeat
```

For separate passes use `--stage before` then `--stage after`. Finish each stage’s `native` suite before `local`. The `browser` and `signal` suites run independently. Use `--suite verify` after collecting both sets. It writes `verified/regression.json` and `verified/signal.json` under the scratch directory. Exact comparisons need the original Keelson assembly and the recorded browser.

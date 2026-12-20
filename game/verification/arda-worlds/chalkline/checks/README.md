# Chalkline · gameplay and signal

The [paired report](regression.json) compares [Fairlead](../../fairlead/regression/README.md) with Chalkline. The served lamp module matches the three substitutions in [Fairlead’s chalk bands trial](../../fairlead/lift/paint/README.md). The frame still has 310 faces.

## Clinic signal

**Paint did not obscure the signal in either renderer.** The [pixel comparison](signal.json) covers the same 960 × 540 camera and eleven instants used in [Glasswing](../../glasswing/signal.json), from the first spark to the held signal at four seconds.

| Renderer | Pixels changing during the signal | Pixels changed by paint | Overlap |
|---|---:|---:|---:|
| WebGL | 7,487 | 6,645 | 0 |
| Canvas | 8,458 | 6,864 | 0 |

Each renderer produced eight distinct frames per build. The checker compares decoded RGB at every position. It tracks all pixels that varied from the first frame in either build and all pixels that differed between builds. The paint affected the same positions on every frame. Every pixel that changed during the animation matched the old signal at all eleven instants.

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

The 160 fixed loft visits in Spindle Quay matched. All 38,720 [Frostwheel records](../../fallboard/sweep/README.md) matched without wall contact. Salt Archive retained all [256 shelf orders and six Amber 1 traces](../../undertow/checks/README.md), including the original contact on step 47.

## Publications

Only the Cerulean Lift revision changed. The two servers returned matching layouts in all 24 worlds once the revision labels were removed. Four of the 3,097 web files changed. They were the lamp module, its two compressed copies and the current Signal relay atlas image. The other 143 atlas images matched. The final atlas export followed the first captures. Both publications were checked again after the export. The driver checked the served lamp module and all six Cerulean Lift atlas images against each web directory. Both the Brotli and gzip copies expanded to exactly the original JavaScript on each build.

## Repeat

Run the [driver](../../../../qa/chalkline_checks.py) from the repository root with Python 3.10+, Playwright, Pillow, Chrome, Node 22+ and the .NET 10 SDK. Supply the recorded Fairlead publication, the final candidate and a fresh scratch directory. Isolated servers use ports 7256–7259 and separate local databases.

```powershell
python -B game/qa/chalkline_checks.py .local-check/fairlead-live .local-check/chalkline-live .local-check/chalkline-repeat
```

For separate passes use `--stage before` then `--stage after`. Finish each stage’s `native` suite before `local`. The `browser` and `signal` suites run independently. Use `--suite verify` after collecting both sets. It writes `verified/regression.json` and `verified/signal.json` under the scratch directory. Exact comparisons need the original Fairlead assembly and the recorded browser.

# Fairlead · paired gameplay checks

The [report](regression.json) compares [Undertow](../../undertow/regression/README.md) with Fairlead across 24 worlds. The separate [eastern loft test](../../../../qa/fairlead_sweep.py) varies the time between steering updates near wall 40.

## Fixed controls

| Test | Result per build |
|---|---|
| Access | 384 starting seats, 150 cover positions and 96 deck rays |
| Movement | 2,368 visits over 1,963,292 updates without wall contact |
| Pursuits | All 384 arrived with the same six existing contacts |
| Openings | 3,072 matching races and 31 active rooms |
| Sight | 2,211,840 decisions across 276,480 positions, 596,852 clear |
| Guides | 22 walks, 76 stops, 9,002 frames, 98 saved states and 24 story exits |
| Other paths | 286 directed routes across 196,788 matching frames |
| Rendering | 720 actor masks, 720 depth controls, 480 static views, 139,152 floor samples and 48 headings |

Both publications returned the same 24 layouts and revisions. All 3,097 client files matched. Chrome started with ambience and footsteps off. Saved choices, independent footsteps, quiet turns, mute, hiding the tab and leaving the waiting room passed.

## Three local checks

**Spindle Quay.** Both teams reached both lofts in 160 fixed visits at 20, 30, 40, 50 and 60 Hz. All 224 door returns finished within 2 mm of spawn. The same 15,936 of 92,160 moving sight decisions were clear. All 2,310 moving and ramp masks matched. None of 669,696 sampled shots at stationary starts dealt damage.

**Frostwheel.** All [Fallboard records](../../fallboard/sweep/README.md) matched, including 4,736 standard visits, 25,344 repeating clocks and 8,640 individual changes near the ledge and finish. No visit touched a wall. Amber 2 still arrived in 10,877 ms on the 100/63 clock at phase five. Both here and at Spindle Quay, Classic and Gun Game each ran twice per build for 90 seconds. Bots used devices and hit one another in every sample. Event counts vary with scheduling.

**Salt Archive.** Both builds reproduced all 256 [shelf orders](../../undertow/checks/README.md) and six Amber 1 traces. The single shelf 19 contact came on step 47, followed by a replan at 121 and arrival at 606. In the replay that reverses at 1,300 ms and restores the shelf order at 1,350 ms, arrival came on step 136 at 20 Hz and step 442 at 60 Hz.

## Repeat

Run the [driver](../../../../qa/fairlead_regression.py) from the repository root with Python 3.10+, Playwright, Pillow, Chrome, Node 22+ and the .NET 10 SDK. It uses local databases and ports 7271–7272 and 7280–7283.

```powershell
python -B game/qa/fairlead_regression.py .local-check/undertow-live .local-check/fairlead-live .local-check/fairlead-repeat
```

For separate passes run `--stage before` then `--stage after`. When splitting suites, finish `native` before `local` and `market`. Use `--suite verify` after all captures to write `verified/regression.json` under the scratch directory. Exact comparisons require the recorded Undertow assembly and browser.

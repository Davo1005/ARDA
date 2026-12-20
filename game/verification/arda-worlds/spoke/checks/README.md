# Spoke · gameplay outside the irregular turn

The [paired report](regression.json) covers the published Caprail and Spoke servers. The separate [timing study](../traces/README.md) follows the Amber runner through Frostwheel’s ledge exit with variable time steps. The movement measurements below use the game’s normal clock unless specified.

## Frostwheel

At 60 Hz all 112 fixed visits and 16 pursuits matched the [Caprail controls](../../caprail/checks/README.md). Both runner and pursuer records for the second seat are retained under `frostwheel` with their trajectory hashes. The indices below start at zero. A pursuit ends when its moving target reaches the deck and the pursuer arrives.

| Seat | Arrival at opposing spawn | End of pursuit |
|---|---:|---:|
| Cyan 2 | 858 | 952 |
| Amber 2 | 691 | 849 |

Both teams completed the circuit standing and crouched. Together they covered 112 player routes, 20 room entries, 16 platform crossings and eight sight checks. Both patrols kept all 22 bot legs. The trail comparison included 12,212 matching frames from 24 two-way trials.

On keyboard and touch the guide reached Market aisle, Workshop lane, Repair stand and Delivery yard. It resumed from the first stop and from the journal. Hiding the guide, reopening it, reloading and restarting the walk also passed. The two screen sizes recorded 60 visits each in Find the medics, including both clue orders, retries and zoom.

Classic and Gun Game each ran two 90-second samples per build. Every sample recorded bots using their devices and hitting one another. Snapshot and impact totals can vary with scheduling. The report retains the counts for each sample.

## Other checks

| Scope | Result per publication |
|---|---|
| Access | 24 worlds, 384 starting seats, 150 cover positions and 96 deck rays |
| Fixed movement | 2,368 arrivals, 1,963,292 updates and zero wall contacts |
| Pursuits | All 384 arrived with the same six pre-existing contacts |
| Openings | 3,072 race results, both team assignments |
| Moving sight | 276,480 positions and 2,211,840 sight decisions, 596,852 clear |
| Ink Junction | 1,184 main visits and 444 offsets matched [Typebar](../../typebar/traces/README.md) |
| Spindle Quay | 160 loft visits at five fixed rates, both ramps, 224 doorway returns and touch and keyboard checkpoint recovery |
| Guides | 22 walks, 76 stops, 9,002 camera frames and 98 saved states |
| Routes and stories | 286 paths, 196,788 matching frames and 24 returns to the original camera |

The 720 visible actor masks and 720 clear-depth controls matched across the 24 worlds. The same holds for the 144 station captures, 48 colour frames per renderer, 480 static views, 139,152 floor samples and 48 lighting headings. Chrome started with ambience and footsteps silent. Saved choices persisted. Independent steps, turning in place, mute, hidden-page cutoff and closing the waiting-room preview all passed.

The published servers returned the same layouts and map revisions. All 3,097 web files, including compressed variants, matched. The report’s `assemblies` field records each server binary’s SHA-256.

## Repeat

From the repository root, run the [driver](../../../../qa/spoke_checks.py) with Python 3.10+, Playwright, Pillow, Chrome, Node 22+ and the .NET 10 SDK. Supply the Caprail publication, the candidate and a fresh scratch folder. Ports 7256 and 7259 host isolated QA servers with separate databases and local mail.

```powershell
python -B game/qa/spoke_checks.py .local-check/caprail-live .local-check/spoke-live .local-check/spoke-repeat
```

The driver writes `verified/regression.json` under the scratch folder. For separate runs, use `--stage before` and then `--stage after`. The `native` suite builds the runner used by `encounters`. The `intervals` and `browser` suites can run independently. Use `--suite verify` to validate completed captures and served responses. Historical comparisons require the recorded Caprail binary and browser.

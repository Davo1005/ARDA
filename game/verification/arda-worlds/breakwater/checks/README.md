# Breakwater gameplay checks

[Paired measurements](regression.json) compare the Bluewake and Breakwater servers. Each test loaded its publication’s server DLL. The package check required identical hashes for every published client file, including compressed variants and the 144 atlas photographs. All 24 served revisions matched on the two isolated ports.

## Movement

All 2,368 fixed-goal visits, 384 pursuits and 3,072 opening races matched Bluewake. The visitor comparisons cover planned cells, heading, position, controller cursor, contact counters and sampled visibility. All 27 previous visits with contact also matched step by step. The six pursuit contacts remained. No other paths gained contacts.

Each of the 16 seats approached the eastern sailmakers’ loft and western sail repair loft from rest at 20, 30, 40, 50 and 60 Hz. All 160 fixed-rate visits required one plan and finished without a wall contact. Each trajectory reproduced the [Keelturn reference](../../keelturn/checks/regression.json) and its corresponding Bluewake run. All 32 visits at 60 Hz also matched the independent 24-world visitor test.

These controls keep a constant step interval. The separate burst test covers irregular intervals.

## Sight, movement and rooms

The six-second approach follows both teams at 60 Hz under both deck assignments. All 276,480 sampled positions and 2,211,840 directed sight decisions matched, including 596,852 clear samples. The server checks torso sight and whether an aimed pulse can reach the opposing player.

| Control | Result per build |
|---|---|
| World access | 384 starting seats, 150 cover sites, 96 deck probes, 22 pulse geometry checks |
| Quay access | 136 directed routes, 24 room entries, 224 door returns and 70 bot legs |
| Quay cover | 256 protected spawn probes, 16 clear paths and 24 blocked lines at close range |
| Live play | 31 general rooms and four additional 90-second Quay rooms |
| Directed paths | 286 paths and 196,788 matching movement frames |
| Guided walks | 22 walks, 76 stops, 9,002 matching camera frames and 98 saved states |
| Station controls | 144 fixed frames, 720 actor masks and 720 unoccluded controls |
| Static rendering | 480 frames, 139,152 floor samples and 48 lighting headings |

Live rooms use elapsed time. Each extra Classic and Gun Game room showed device use and bot-on-bot impacts. Scores, snapshots and event counts can differ between runs. All 24 story entry checks returned to the original camera. Ambient sound and steps began off. Saved choices, footsteps alone, turning in place, mute, hidden-page cutoff and silence on return to the waiting room passed in Chrome.

## Repeat

Use the .NET 10 SDK, Python 3.10+, Node 22+, PowerShell 7, Chrome, Playwright and Pillow. Serve both published builds on separate loopback ports with isolated absolute `ECONOMY_DB_PATH` and `SOCIAL_DB_PATH` values and `Identity__Mail__Mode=loopback`. Use 7256 for Bluewake and 7259 for Breakwater in this example.

```powershell
./game/qa/breakwater_checks.ps1 -Before .local-check/bluewake-live -After .local-check/breakwater-live -Old http://127.0.0.1:7256 -New http://127.0.0.1:7259 -Scratch .local-check/breakwater-repeat
```

For a shorter comparison that needs neither servers nor a browser, add `-MotionOnly`. It runs the visits, pursuits, fixed-rate lofts, contact paths and moving sight. The scratch file `motion-comparison.json` lists differences before the check fails. The full run also writes `verified/regression.json`.

The short driver was first tested by running Bluewake against itself. The baseline was measured again and compared with the [Bluewake receipt](../../bluewake/checks/regression.json). The archived checks ran independent jobs in parallel with separate copies of the server binaries. The replay script runs them in sequence.

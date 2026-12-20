# Freewheel gameplay checks

[Recorded results](regression.json) compare Typebar with Freewheel. Both published servers used separate scratch data. The report includes their assembly hashes and the digest of the [previous report](../../typebar/checks/regression.json). Both returned the same 24 layouts, including revision numbers. All 3,097 client files matched, including 144 atlas images.

## Access and visibility

Both teams used all 384 starting positions. The 2,368 fixed visits match across 1,963,292 steps, with a single plan per visit and zero contacts. The 660,340 sight checks included 167,578 clear views. All 3,072 opening race results and all 2,211,840 moving sight decisions match, including 596,852 clear samples. The cover checks include ramps and decks, with 96 deck rays. Frostwheel retained 112 routes, 20 room entries and 16 deck crossings.

All 384 pursuits finished on both servers. The same six contacts remain, two each in Opal Viaduct and Rosevault, one in Resonance and one in Dyer’s Cut. The report records the affected seats in `existingPursuitContacts`. Keep those separate from stationary destinations and from the [irregular Frostwheel trials](../traces/README.md).

| Other route controls | Trials | Result |
|---|---:|---|
| Ink Junction deck | 1,184 | Same paths and times |
| Ink Junction starting offsets | 444 | Same paths and times |
| Spindle Quay lofts at five fixed rates | 160 | Same paths and times |
| Spindle Quay irregular schedules | 2,048 | Same paths and times |

## Presentation and sound

The two releases agree on 720 actor masks and their 720 depth controls, 144 station frames and 480 static frames. The suite checked 139,152 floor samples and 48 lighting directions. All 24 story exits returned to the original view. The walk checks covered 22 guides, 76 stops, 9,002 frames and 98 saved states. Chrome started with ambience and footsteps silent. Saved choices persisted. Footsteps alone, turning in place, mute, a hidden page and the waiting room all passed.

## Repeat

Use the .NET 10 SDK, Chrome, Python 3.10+ with Playwright and Pillow, Node 22+ and PowerShell. Run the two published servers with distinct scratch databases using absolute `ECONOMY_DB_PATH` and `SOCIAL_DB_PATH` values, with `Identity__Mail__Mode` set to `Loopback`. Run the following from the project root. The suite writes `verified/regression.json` under the scratch directory. Real-time room event counts can vary.

```powershell
./game/qa/freewheel_checks.ps1 -Before .local-check/typebar-live -After .local-check/freewheel-live -Old http://127.0.0.1:7256 -New http://127.0.0.1:7259 -Scratch .local-check/freewheel-repeat
```

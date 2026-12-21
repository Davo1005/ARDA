# Five seconds on the deck

All 384 opening races preserved their original first contact and entry ticks. Both runners reached the raised deck within the same five-second window in **368 races**. Every remaining case involved Breakwater seat six arriving late. Cyan was alone throughout ten windows against A6. Amber was alone throughout six against C6.

| Sector | First entries C / A / tied | Mean seconds Cyan alone | Amber alone | Together | Races together at least once |
|---|---:|---:|---:|---:|---:|
| Rosevault | 64 / 64 / 0 | 0.94 | 0.62 | 3.45 | 128 of 128 |
| Breakwater | 63 / 63 / 2 | 1.26 | 1.13 | 2.61 | 112 of 128 |
| Rime Ferry | 64 / 64 / 0 | 0.65 | 0.66 | 3.69 | 128 of 128 |

Each mean includes all races in that sector. Values round independently. Neither runner left the deck after entry in any measured window. Under this steering policy the arrival gap alone predicted every interval. The tie in Rosevault first entries still leaves Cyan with 7,182 solo ticks against Amber's 4,750.

## Where Breakwater seat six loses time

Each seat records the same first two stage times for both marks. The table gives ticks spent in each stage at 60 Hz, measured from the first sample to reach each successive horizontal distance. The final stages use the first sample above ground level and the first grounded entry on the flat deck.

| Seat and mark | 0–4 m | 4–8 m | 8–12 m | 12–16 m | 16–20 m | To rise | To deck | Total ticks | Metres |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| C6 A | 115 | 59 | 121 | 137 | 90 | 54 | 55 | 631 | 24.432 |
| C6 B | 115 | 59 | 121 | 137 | 90 | 54 | 54 | 630 | 24.466 |
| A6 A | 127 | 126 | 102 | 121 | 112 | 51 | 72 | 711 | 24.234 |
| A6 B | 127 | 126 | 102 | 122 | 119 | 51 | 73 | 720 | 24.202 |

The largest difference is **67 ticks between four and eight metres**. A6 changes heading by more than 45° five times in that segment and never reaches 5 m/s. C6 changes heading that sharply once and reaches at least 5 m/s for 30 ticks. All four runs have zero wall contacts. Inspect the turns from (−10.809, 9.934) to (−8.940, 7.588) before changing any route. The timing alone cannot establish why those turns are necessary.

## Measurement and scoring

The [offline checker](../../../../qa/claylight_control.py) compiles a disposable copy of the existing [opening racer](../../../../qa/BotNavigationChecks/OpeningRaces.cs) with a [second observation pass](../../../../qa/claylight_control.cs). Each of the 64 seat pairs runs under both mark assignments. At the first grounded entry it starts recording 300 intervals, using the pose at the start of each. Both runners keep steering. Occupancy requires grounded feet within the raised flat footprint at deck height. The [report](presence.json) covers 115,200 intervals and includes per-sector hashes. It matches the [earlier openings](../../amberfold/starts/races.json) apart from release revisions.

These three sectors reject Zone Control. The occupancy times award no points. The runners never fire and move independently. In 184 races their horizontal centres came within two player radii for at least one interval. Human decisions, body blocking and live outcomes require separate tests.

An independent check used Opal Viaduct’s supported circular zone and the server's hold clock. Both teams earned zero points when interrupted at 999 ms and one at 1,000 or 1,001 ms. A 1,100 ms contest awarded no points. Reacquiring the zone required a fresh full second.

Run the first command to check the archive. The second uses the .NET 10 SDK and the published Claylight folder. Add `--scratch` with a new directory to retain every tick.

```powershell
python -I -B game/qa/claylight_control.py
python -I -B game/qa/claylight_control.py .local-check/claylight-live
```

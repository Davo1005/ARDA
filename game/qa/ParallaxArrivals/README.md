# Parallax deck entry and first contact

Run from ARDA with Python 3.10+ and the .NET 10 SDK. Each publication needs its own server assembly and wwwroot. The commands compile independent checkers under the chosen output directory and write their records to `sealed`.

```powershell
python game/qa/ParallaxArrivals/run.py before .local-check/highbeam-player .local-check/sunletter-nav Highbeam
python game/qa/ParallaxArrivals/run.py after .local-check/sunletter-player .local-check/sunletter-nav Sunletter
```

## What the runners measure

Each of the 64 Cyan and Amber starting pairs heads for opposite deck marks and then swaps marks. Every trial starts standing. Time advances in 60 Hz steps until both players have entered the flat deck on the ground. The early entrant keeps receiving normal steering inputs. In the separate stopped trial, the first player stays at the exact position of first deck entry. Both trials check the torso line and a centre-aimed pulse in each direction on every tick. The players do not fire. Neither trial includes other occupants, reaction time or network delay.

The first contact is the earliest tick with a clear torso line and a pulse that reaches the opposing player. Both directions have the same contact windows on these two releases. A body part can appear on the screen earlier or later than this centre-line test. The first time a player sees body colour depends on where the camera points and on the displayed pose.

The checker compares each first contact and arrival with the [Highbeam archive](../../verification/arda-worlds/highbeam/dispatch-races.json) and with a fresh run of the standard opening suite. It compares both releases’ movement, inputs to the visibility check, focus rays and physical routes. A changed observation aborts certification.

## Reading the files

- `*-parallax-openings.json` contains all 128 assignments. Each entry in `contacts` has both arrival ticks and the full sight windows up to and including the later arrival. The `stopped` field holds the second trial. All window endpoints are inclusive.
- `*-parallax-tracks.json.gz` holds the 32 movement tracks keyed by team initial, slot and destination. Each row is one tick beginning at zero, with columns in `fields`. Tracks continue after first arrival to the latest opposing arrival needed for that assignment. Repeated traces must agree at every shared tick. For stopped playback use the earlier of the current and entry ticks for each player.
- `*-parallax-contact.json` contains both assignments for Cyan 7 and Amber 4, including the original heading, the target-facing heading and blocking faces. `*-parallax-parked.json` gives the separate Cyan 7 to B and Amber 4 to A control. It repeats Amber’s unmodified entry pose after tick 125. A visual replay should mark Amber stationary after that tick.
- `*-parallax-returns.json` captures the two stance checks, 32 doorway starts, four signed circuits and both patrols. The separate production room observations measure real bot activity.
- `comparison.json` records both release identities and the fingerprints of the matched data. The [offline viewer](../../verification/arda-worlds/sunletter/ramps.html) compares timing and recorded views. Keep its adjacent `motion/photos` directory for the 50 camera frames.

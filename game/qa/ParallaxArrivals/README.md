# Deck entry and first contact at Parallax, Switchyard and Rime Ferry

Run from ARDA with Python 3.10+ and the .NET 10 SDK. Each publication needs its own server assembly and wwwroot. The commands compile independent checkers under the chosen output directory and write their records to `sealed`.

### Parallax

```powershell
python game/qa/ParallaxArrivals/run.py before .local-check/highbeam-player .local-check/sunletter-nav Highbeam
python game/qa/ParallaxArrivals/run.py after .local-check/sunletter-player .local-check/sunletter-nav Sunletter
```

### Switchyard

```powershell
python game/qa/ParallaxArrivals/run.py before .local-check/sunletter-player .local-check/bellcord-nav Sunletter --world switchyard
python game/qa/ParallaxArrivals/run.py after .local-check/bellcord-player .local-check/bellcord-nav Bellcord --world switchyard
```

### Rime Ferry

```powershell
python game/qa/ParallaxArrivals/run.py before .local-check/bellcord-player .local-check/seedwake-nav Bellcord --world rime
python game/qa/ParallaxArrivals/run.py after .local-check/seedwake-player-final .local-check/seedwake-nav Seedwake --world rime
```

Use a separate output directory for each map. The Rime Ferry run checks the [Bellcord archive](../../verification/arda-worlds/bellcord/races.json). The Switchyard run checks the [Sunletter archive](../../verification/arda-worlds/sunletter/relay-races.json). The default Parallax run checks the [Highbeam archive](../../verification/arda-worlds/highbeam/dispatch-races.json).

## What the runners measure

Each of the 64 Cyan and Amber starting pairs heads for opposite deck marks and then swaps marks. Every trial starts standing. Time advances in 60 Hz steps until both players have entered the flat deck on the ground. The early entrant keeps receiving normal steering inputs. In the separate stopped trial, the first player stays at the exact position of first deck entry. Both trials check the torso line and a centre-aimed pulse in each direction on every tick. The players do not fire. Neither trial includes other occupants, reaction time or network delay.

The first contact is the earliest tick with a clear torso line and a pulse that reaches the opposing player. Both directions have the same contact windows in these runs. A body part can appear on the screen earlier or later than this centre-line test. The first time a player sees body colour depends on where the camera points and on the displayed pose.

The checker compares each first contact and arrival with its signed archive and with a fresh run of the standard opening suite. It compares both releases’ movement, inputs to the visibility check, focus rays and physical routes. A changed observation aborts certification.

## Reading the Parallax files

- `*-parallax-openings.json` contains all 128 assignments. Each entry in `contacts` has both arrival ticks and the full sight windows up to and including the later arrival. The `stopped` field holds the second trial. All window endpoints are inclusive.
- `*-parallax-tracks.json.gz` holds the 32 movement tracks keyed by team initial, slot and destination. Each row is one tick beginning at zero, with columns in `fields`. Tracks continue after first arrival to the latest opposing arrival needed for that assignment. Repeated traces must agree at every shared tick. For stopped playback use the earlier of the current and entry ticks for each player.
- `*-parallax-contact.json` contains both assignments for Cyan 7 and Amber 4, including the original heading, the target-facing heading and blocking faces. `*-parallax-parked.json` gives the separate Cyan 7 to B and Amber 4 to A control. It repeats Amber’s unmodified entry pose after tick 125. A visual replay should mark Amber stationary after that tick.
- `*-parallax-returns.json` captures the two stance checks, 32 doorway starts, four signed circuits and both patrols. The separate production room observations measure real bot activity.
- `comparison.json` records both release identities and the fingerprints of the matched data. The [offline viewer](../../verification/arda-worlds/sunletter/ramps.html) compares timing and recorded views. Keep its adjacent `motion/photos` directory for the 50 camera frames.

## The two rail assignments at Switchyard

The equivalent files use `switchyard` in place of `parallax`. The physical runner checks both teams, standing and crouching, on the central track, the offset track, both outer rails and the raised crossing. Its 68 individual rail walks include the return trip. The parked and moving records both contain two assignments for Cyan 7 and Amber 2. Amber reaches the deck first in each. In the parked record, the entry pose repeats until Cyan arrives. Suppress the walking animation for a stationary visual replay.

In the [camera comparison](../../verification/arda-worlds/bellcord/ramps.html), select Cyan 7 to B and Amber 2 to A. The [cabinet detail](../../verification/arda-worlds/bellcord/ramps.html#lip) shows the end of the first clear interval. The native checker derives each signed gap from the recorded torso coordinates and the selected publication’s cover. Positive gaps clear the edge. The measurements in `comparison.json` under `windowEdges` use three different edges.

- Ticks 120–121 measure west of the barrier at its south face. The centre line first clears it at tick 121.
- Ticks 173–174 measure height above the rail cabinet at its east face. The line changes from 0.8966 mm above the cabinet to 0.1223 mm below it.
- Ticks 510–515 measure west of the rail cabinet at its south face. The line opens again on tick 511.

Stopping Amber on the first deck step delays first contact from tick 121 to 515. Both runners’ steering and the live game remain unchanged.

## The channel at Rime Ferry

The `rime` files follow the Switchyard format. The return trial also covers the two banks, four hand releases, 32 starting poses with seven doors each and two 38-leg patrols. The [offline viewer](../../verification/arda-worlds/seedwake/ramps.html) uses the adjacent `motion/photos` directory for its 120 camera views.

For Cyan 7 and Amber 8, both assignments reach the deck at ticks 187 and 405. The channel blocks centred pulses in both directions through tick 320. Continuing across the deck gives the first clear line on tick 321. Holding Cyan on the first step postpones it to tick 322. The `windowEdges` values in `comparison.json` measure the horizontal gap east of the channel’s corner where the line crosses its south face. A positive value clears the edge.

The server tests the whole footprint of legacy block 19. A player can be visible above its surface while the line between torsos remains blocked. The `*-rime-channel.json` diagnostic repeats the sight and pulse probes at exactly the same positions using the height-aware cover rule for that block alone. Movement, steering and the released world stay unchanged. The `channelProbe` counts in `comparison.json` measure the paired ticks that would become available, counted once for both directions. They do not measure visible pixels.

The height test makes a centre line available at spawn in 55 of the 64 pairs. All pairs start screened in the release. The check keeps this distinction explicit to protect spawn cover.

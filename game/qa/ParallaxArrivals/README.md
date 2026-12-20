# Deck entry and first contact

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

### Kiln Arcade

```powershell
$nav = ".local-check/slipmark-nav"
python game/qa/ParallaxArrivals/run.py before .local-check/icewire-game $nav Icewire --world kiln
python game/qa/ParallaxArrivals/run.py after .local-check/slipmark-game $nav Slipmark --world kiln
```

The runner checks all 128 first contacts against the [Icewire archive](../../verification/arda-worlds/icewire/canopy-races.json). It then compares every movement track, sight interval and sampled ray against the fingerprints in [Kiln’s three reference pairs](../../verification/arda-worlds/icewire/kiln-seed.json).

Run the moving sight comparison and four live rooms separately. The following commands build a private copy of the standard checker under the same output folder. A room observation takes 90 seconds. The four rooms run together.

```powershell
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$nav/check-artifacts" -o "$nav/runner"
Copy-Item -LiteralPath .local-check/slipmark-game/PrismYard.Server.dll -Destination "$nav/runner/PrismYard.Server.dll"
$check = "$nav/runner/BotNavigationChecks.dll"
dotnet $check --moving-sight kiln-arcade .local-check/icewire-game .local-check/slipmark-game "$nav/sealed/sight.json"
dotnet $check --kiln-encounters .local-check/slipmark-game "$nav/sealed/kiln-rooms.json"
```

### Ink Junction

```powershell
$nav = ".local-check/register-nav"
$prior = ".local-check/slipmark-game"
$next = ".local-check/register-final"
python game/qa/ParallaxArrivals/run.py before $prior $nav Slipmark --world ink
python game/qa/ParallaxArrivals/run.py after $next $nav Register --world ink
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$nav/check-artifacts" -o "$nav/runner"
Copy-Item -LiteralPath "$next/PrismYard.Server.dll" -Destination "$nav/runner/PrismYard.Server.dll"
$check = "$nav/runner/BotNavigationChecks.dll"
dotnet $check --moving-sight melbourne $prior $next "$nav/sealed/sight.json"
dotnet $check --ink-encounters $next "$nav/sealed/ink-rooms.json"
```

The reference data are Slipmark’s [opening races](../../verification/arda-worlds/slipmark/signal-races.json) and [four detailed pairs](../../verification/arda-worlds/slipmark/ink-seed.json). The standing trial runs through the second player's entry. Holding the first player changes some later sight intervals even when the initial opening stays the same.

### Saffron Tideworks

```powershell
$nav = ".local-check/tideprint-nav"
$prior = ".local-check/register-final"
$next = ".local-check/tideprint-final"
python game/qa/ParallaxArrivals/run.py before $prior $nav Register --world saffron
python game/qa/ParallaxArrivals/run.py after $next $nav Tideprint --world saffron
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$nav/check-artifacts" -o "$nav/runner"
Copy-Item -LiteralPath "$next/PrismYard.Server.dll" -Destination "$nav/runner/PrismYard.Server.dll"
$check = "$nav/runner/BotNavigationChecks.dll"
dotnet $check --moving-sight saffron-tideworks $prior $next "$nav/sealed/sight.json"
dotnet $check --saffron-encounters $next "$nav/sealed/saffron-rooms.json"
```

The reference data are Register’s [opening races](../../verification/arda-worlds/register/saffron-races.json) and [four detailed pairs](../../verification/arda-worlds/register/saffron-seed.json). The runner also checks the eight single-tick windows across the 128 moving assignments. Only two are first openings.

### Reedline Conservatory

```powershell
$nav = ".local-check/wildleaf-nav"
$prior = ".local-check/tideprint-final"
$next = ".local-check/wildleaf-mat"
python game/qa/ParallaxArrivals/run.py before $prior $nav Tideprint --world reedline
python game/qa/ParallaxArrivals/run.py after $next $nav Wildleaf --world reedline
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$nav/check-artifacts" -o "$nav/runner"
Copy-Item -LiteralPath "$next/PrismYard.Server.dll" -Destination "$nav/runner/PrismYard.Server.dll" -Force
$check = "$nav/runner/BotNavigationChecks.dll"
dotnet $check --moving-sight reedline-conservatory $prior $next "$nav/sealed/sight.json"
dotnet $check --reedline-encounters $next "$nav/sealed/reedline-rooms.json"
```

The runner checks 128 assignments against Tideprint’s [opening races](../../verification/arda-worlds/tideprint/exposed-approaches-races.json). It compares the full paths and both sets of sight intervals against the [four reference pairs](../../verification/arda-worlds/tideprint/reedline-seed.json) and verifies the signed gaps against the actual map geometry.

To reproduce the Cinder Library reference measurements with the same binaries, run the following commands after the two Reedline passes.

```powershell
dotnet "$nav/bin-before/BotNavigationChecks.dll" $prior "$nav/cinder-data/before" Tideprint cinder
dotnet "$nav/bin-after/BotNavigationChecks.dll" $next "$nav/cinder-data/after" Wildleaf cinder
dotnet $check --cinder-return $next "$nav/sealed/cinder-return.json"
dotnet $check --moving-sight cinder-library $prior $next "$nav/sealed/cinder-sight.json"
```

For C6 to A against A8 to B, the torso line passes the southeast corner of cover 19 at tick 202. Cover 20 interrupts it on tick 221 at the northwest corner. It opens again at the southeast corner on tick 245. Swapping marks moves those transitions to ticks 281, 299 and 320. The signed gaps use horizontal distance at each corner’s Z coordinate. Positive values clear the respective east or west edge.

### Cinder Library

```powershell
$nav = ".local-check/vellum-nav"
$prior = ".local-check/wildleaf-mat"
$next = ".local-check/vellum-keys"
python game/qa/ParallaxArrivals/run.py before $prior $nav Wildleaf --world cinder
python game/qa/ParallaxArrivals/run.py after $next $nav Vellum --world cinder
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$nav/check-artifacts" -o "$nav/runner"
Copy-Item -LiteralPath "$next/PrismYard.Server.dll" -Destination "$nav/runner/PrismYard.Server.dll" -Force
$check = "$nav/runner/BotNavigationChecks.dll"
dotnet $check --moving-sight cinder-library $prior $next "$nav/sealed/sight.json"
dotnet $check --cinder-encounters $next "$nav/sealed/cinder-rooms.json"
```

Compare all 128 assignments against Wildleaf’s [opening races](../../verification/arda-worlds/wildleaf/folio-races.json) and [four Cinder reference pairs](../../verification/arda-worlds/wildleaf/cinder-seed.json). To build the Salt Archive reference from the same two publications, continue with the binaries above.

```powershell
dotnet "$nav/bin-before/BotNavigationChecks.dll" $prior "$nav/salt-data/before" Wildleaf salt
dotnet "$nav/bin-after/BotNavigationChecks.dll" $next "$nav/salt-data/after" Vellum salt
dotnet $check --salt-return $next "$nav/sealed/salt-return.json"
dotnet $check --moving-sight salt-archive $prior $next "$nav/sealed/salt-sight.json"
python -B game/qa/ParallaxArrivals/salt_seed.py $nav $next
```

`salt-seed.json` records five pairs on both assignments. C5 to A against A3 to B first clears cover 14 on tick 236. Cover 18 interrupts the line at 264. It reopens at 376. Swapping the two marks postpones first contact to tick 413. Another pair shows why the held trial gets its own measurements. C5 to B against A2 to A clears cover 18 on tick 268 when both move. Holding Amber on the first deck step at tick 239 delays that reopening to 314.

### Salt Archive

```powershell
$nav = ".local-check/brinefold-nav"
$prior = ".local-check/vellum-keys"
$next = ".local-check/brinefold-fox"
python game/qa/ParallaxArrivals/run.py before $prior $nav Vellum --world salt
python game/qa/ParallaxArrivals/run.py after $next $nav Brinefold --world salt
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$nav/check-artifacts" -o "$nav/runner"
Copy-Item -LiteralPath "$next/PrismYard.Server.dll" -Destination "$nav/runner/PrismYard.Server.dll" -Force
$check = "$nav/runner/BotNavigationChecks.dll"
dotnet $check --moving-sight salt-archive $prior $next "$nav/sealed/sight.json"
dotnet $check --salt-encounters $next "$nav/sealed/salt-rooms.json"
```

The runner checks all 128 assignments against [Vellum’s opening races](../../verification/arda-worlds/vellum/sightlines-races.json) and checks five detailed pairs against the [Salt reference](../../verification/arda-worlds/vellum/salt-seed.json). Use the same publications and binaries to build the Opal Viaduct reference.

```powershell
dotnet "$nav/bin-before/BotNavigationChecks.dll" $prior "$nav/opal-data/before" Vellum opal
dotnet "$nav/bin-after/BotNavigationChecks.dll" $next "$nav/opal-data/after" Brinefold opal
dotnet $check --opal-return $next "$nav/sealed/opal-return.json"
dotnet $check --moving-sight opal-viaduct $prior $next "$nav/sealed/opal-sight.json"
python -B game/qa/ParallaxArrivals/opal_seed.py $nav $next
```

`opal-seed.json` follows six pairs across both assignments. C8 against A3 first opens for a single tick at 105. A second single-tick opening at 112 clears the east side of cover 30 by 0.7527 mm. The southeast wall screens the line again on tick 113. The next opening comes at 434. C6 against A7 has a single-tick reopening at 389, between covers 26 and 30. Both tests measure each limiting corner separately, so a tick can have two entries.

### Opal Viaduct

```powershell
$nav = ".local-check/waypost-nav"
$prior = ".local-check/brinefold-fox"
$next = ".local-check/waypost-signal"
python game/qa/ParallaxArrivals/run.py before $prior $nav Brinefold --world opal
python game/qa/ParallaxArrivals/run.py after $next $nav Waypost --world opal
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$nav/check-artifacts" -o "$nav/runner"
Copy-Item -LiteralPath "$next/PrismYard.Server.dll" -Destination "$nav/runner/PrismYard.Server.dll" -Force
$check = "$nav/runner/BotNavigationChecks.dll"
dotnet $check --moving-sight opal-viaduct $prior $next "$nav/sealed/sight.json"
dotnet $check --opal-encounters $next "$nav/sealed/opal-rooms.json"
```

The runner compares 128 assignments with [Brinefold’s opening races](../../verification/arda-worlds/brinefold/dispatch-races.json) and checks six pairs against the [Opal reference](../../verification/arda-worlds/brinefold/opal-seed.json). To reproduce the Rain Gardens measurements, continue with the same publications and binaries.

```powershell
dotnet "$nav/bin-before/BotNavigationChecks.dll" $prior "$nav/rain-data/before" Brinefold rain
dotnet "$nav/bin-after/BotNavigationChecks.dll" $next "$nav/rain-data/after" Waypost rain
dotnet $check --rain-return $next "$nav/sealed/rain-return.json"
dotnet $check --moving-sight rain-gardens $prior $next "$nav/sealed/rain-sight.json"
python -B game/qa/ParallaxArrivals/rain_seed.py $nav $next
```

`rain-seed.json` follows six pairs across both assignments. C8 to A against A7 to B first opens on ticks 424–427, then on 442–467 and from 562. All those transitions run along the west side of cover 17. At tick 427 the line clears that edge by 0.1124 mm. Swapping marks gives uninterrupted sight from 270. C2 against A3 has a single-tick opening between covers 16 and 17 at 214.

### Rain Gardens

```powershell
$nav = ".local-check/dewmark-nav"
$prior = ".local-check/waypost-signal"
$next = ".local-check/dewmark-tray"
python game/qa/ParallaxArrivals/run.py before $prior $nav Waypost --world rain
python game/qa/ParallaxArrivals/run.py after $next $nav Dewmark --world rain
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$nav/check-artifacts" -o "$nav/runner"
Copy-Item -LiteralPath "$next/PrismYard.Server.dll" -Destination "$nav/runner/PrismYard.Server.dll" -Force
$check = "$nav/runner/BotNavigationChecks.dll"
dotnet $check --moving-sight rain-gardens $prior $next "$nav/sealed/sight.json"
dotnet $check --rain-encounters $next "$nav/sealed/rain-rooms.json"
```

The runner checks all 128 assignments against [Waypost’s races](../../verification/arda-worlds/waypost/canopy-races.json) and six pairs against the [Rain Gardens reference](../../verification/arda-worlds/waypost/rain-seed.json). Use the same binaries to measure Cloudbell Conservatory.

```powershell
dotnet "$nav/bin-before/BotNavigationChecks.dll" $prior "$nav/cloudbell-data/before" Waypost cloudbell
dotnet "$nav/bin-after/BotNavigationChecks.dll" $next "$nav/cloudbell-data/after" Dewmark cloudbell
dotnet $check --cloudbell-return $next "$nav/sealed/cloudbell-return.json"
dotnet $check --moving-sight cloudbell-conservatory $prior $next "$nav/sealed/cloudbell-sight.json"
python -B game/qa/ParallaxArrivals/cloudbell_seed.py $nav $next
```

In `cloudbell-seed.json`, C6 against A6 reaches first contact after Amber has entered the deck at tick 885. The line first clears the west edge of the north wall at tick 950 when Cyan heads to A and 941 when Cyan heads to B. Holding Amber on the first step delays the opening to tick 954 in both assignments. C6 against A4 also opens after the first arrival. The moving line clears the wall on tick 953 and the held line on tick 954.

### Cloudbell Conservatory

```powershell
$nav = ".local-check/petal-nav"
$prior = ".local-check/dewmark-tray"
$next = ".local-check/petal-pressure"
python game/qa/ParallaxArrivals/run.py before $prior $nav Dewmark --world cloudbell
python game/qa/ParallaxArrivals/run.py after $next $nav Petal --world cloudbell
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$nav/check-artifacts" -o "$nav/runner"
Copy-Item -LiteralPath "$next/PrismYard.Server.dll" -Destination "$nav/runner/PrismYard.Server.dll" -Force
$check = "$nav/runner/BotNavigationChecks.dll"
dotnet $check --moving-sight cloudbell-conservatory $prior $next "$nav/sealed/sight.json"
dotnet $check --cloudbell-encounters $next "$nav/sealed/cloudbell-rooms.json"
```

The runner checks all 128 assignments against [Dewmark’s races](../../verification/arda-worlds/dewmark/canopy-races.json) and six pairs against the [Cloudbell Conservatory reference](../../verification/arda-worlds/dewmark/cloudbell-seed.json). Use the same binaries to measure Frostwheel.

```powershell
dotnet "$nav/bin-before/BotNavigationChecks.dll" $prior "$nav/frostwheel-data/before" Dewmark frostwheel
dotnet "$nav/bin-after/BotNavigationChecks.dll" $next "$nav/frostwheel-data/after" Petal frostwheel
dotnet $check --frostwheel-return $next "$nav/sealed/frostwheel-return.json"
$frostwheel = (Get-Content "$nav/sealed/frostwheel-return.json" -Raw | ConvertFrom-Json).world
dotnet $check --moving-sight $frostwheel $prior $next "$nav/sealed/frostwheel-sight.json"
python -B game/qa/ParallaxArrivals/frostwheel_seed.py $nav $next
```

In `frostwheel-seed.json`, `corner` and `heldCorner` give the signed horizontal gap to each of the market walls. C7 to B against A2 to A clears wall 29 by 0.404 mm at tick 341 while wall 27 still blocks the line. Both ends clear on tick 342. On the other assignment, wall 29 blocks the line until tick 511. The `crossing` and `heldCrossing` arrays measure the vertical clearance over the ramps and deck. The raised crossing interrupts sight on ticks 382–435 in the first case and 536–604 in the second. Intervals include both endpoints.

### Frostwheel

```powershell
$nav = ".local-check/spokeline2-nav"
$prior = ".local-check/petal-pressure"
$next = ".local-check/spokeline-lane"
python game/qa/ParallaxArrivals/run.py before $prior $nav Petal --world frostwheel
python game/qa/ParallaxArrivals/run.py after $next $nav Spokeline --world frostwheel
dotnet build game/qa/BotNavigationChecks -c Release --artifacts-path "$nav/check-artifacts" -o "$nav/runner"
Copy-Item -LiteralPath "$next/PrismYard.Server.dll" -Destination "$nav/runner/PrismYard.Server.dll" -Force
$check = "$nav/runner/BotNavigationChecks.dll"
$frostwheel = (Get-Content "$nav/sealed/after-frostwheel-returns.json" -Raw | ConvertFrom-Json).world
dotnet $check --moving-sight $frostwheel $prior $next "$nav/sealed/sight.json"
dotnet $check --frostwheel-encounters $next "$nav/sealed/frostwheel-rooms.json"
```

The runner checks all 128 assignments against [Petal’s races](../../verification/arda-worlds/petal/sightlines-races.json) and six pairs against the [Frostwheel reference](../../verification/arda-worlds/petal/frostwheel-seed.json). Use the same binaries to measure Spindle Quay.

```powershell
dotnet "$nav/bin-before/BotNavigationChecks.dll" $prior "$nav/spindle-data/before" Petal spindle
dotnet "$nav/bin-after/BotNavigationChecks.dll" $next "$nav/spindle-data/after" Spokeline spindle
dotnet $check --spindle-return $next "$nav/sealed/spindle-return.json"
$spindle = (Get-Content "$nav/sealed/spindle-return.json" -Raw | ConvertFrom-Json).world
dotnet $check --moving-sight $spindle $prior $next "$nav/sealed/spindle-sight.json"
python -B game/qa/ParallaxArrivals/spindle_seed.py $nav $next
```

In `spindle-seed.json`, swapping marks preserves the first sight tick for all 64 pairs. The shelter interrupts C1 against A6 for just five ticks, from 561 through 565. Both the interruption and the reopening occur at its west end. C6 against A3 clears the east end by 0.8353 mm at tick 549. Check both approaches when adding details to this shelter.

### Spindle Quay

```powershell
$nav = ".local-check/tidemark-nav"
$prior = ".local-check/archlight-court"
$next = ".local-check/tidemark-quay"
python -B game/qa/ParallaxArrivals/water_navigation.py $prior $next $nav
```

This runs both builds, four 90-second rooms per build and the Coil Market controls. Keep the detailed captures in the working directory. The compact outputs under `sealed` are `water-navigation.json`, `coil-return.json`, `coil-sight.json` and `coil-seed.json`. Add `--summarize` to recheck existing captures without starting new rooms.

The patrol check starts a bot at each of the 16 seats in turn. Each visits the water point, sails, receiver and carrier, then retraces those stops to the start. The next leg begins at the actual arrival position. The `waterPatrols` check requires one successful plan per leg and matching traces on both builds.

For the two camera timelines alone, use these commands. The files named `contact` follow both runners. Those named `parked` hold the first entrant still.

```powershell
python -B game/qa/ParallaxArrivals/run.py before $prior $nav Archlight --world spindle
python -B game/qa/ParallaxArrivals/run.py after $next $nav Tidemark --world spindle
```

## Archive selection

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

## Reading the Kiln Arcade files

Both `*-kiln-contact.json` and `*-kiln-parked.json` contain six assignments. Select by the IDs in `samples[0].cyan.id` and `samples[0].amber.id`, then by `cyanMark`. In a parked replay, hold the earlier player still after the deck entry tick in `*-kiln-openings.json`.

Each record in `comparison.json` under `windowEdges` has inclusive windows in both trials. The `doorway` measurements give the least horizontal clearance at the two faces of each doorway. The `eastWall` and `heldEastWall` values measure how far east the line passes at the north or south end of the wall. All margins are millimetres. Positive values clear the edge.

- C8 to A and A5 to B first see a clear torso line for one tick. At 171 the line catches the north wall. At 172 it clears all three openings. At 173 the south wall screens it. The line reopens past the southeast corner at 559. Swapping marks gives an early window from 152 through 170.
- C4 to B and A3 to A open from 207 through 229 and again at 580. The other assignment first opens at 579.
- C7 enters the deck at 460 in both assignments. Continuing to B opens the line at 619. Stopping on entry delays it to 626.

The `*-kiln-returns.json` files record both stances, 32 starts with five door returns each, four route circuits and two 41-leg patrols. Each `kiln-rooms.json` observation records three bots and a stationary host.

## Reading the Ink Junction files

Both `*-ink-contact.json` and `*-ink-parked.json` carry eight assignments. Identify the pair using the seats in the first sample and select the destination with `cyanMark`. Each `windowEdges` record in `comparison.json` lists inclusive moving and held intervals. The `corner` samples give horizontal clearance in millimetres east of cover 55 at its north face. Both directions must agree on every measured tick.

- Cyan 1 to A and Amber 6 to B first clear the corner on ticks 410–412. The line reopens at 453. With the marks reversed, ticks 409–413 are clear and the line reopens at 451. Cyan enters the deck at 412 in both cases. Holding that position ends the first window at 412 and delays reopening to 454 in both trials.
- Cyan 5 to B reaches the deck at 349. The first clear line to Amber 4 comes 146 ticks later. Cyan 7 to B opens at 494 on the move and 496 when held.
- Cyan 6 and Amber 4 use a different lane. They first see a clear line at tick 9 either way. Swapping marks changes the earlier entrant from Cyan by 66 ticks to Amber by two ticks.

The return report includes 256 directional spawn checks across both stances. Each of 32 starting poses crosses all ten doorways and returns to its starting point after each crossing. The four district walks include the tower, deck, ground bypass and delivery lane. Two native bot patrols visit the same route in opposite orders. The separate room test records actual play with a stationary host.

## Reading the Saffron Tideworks files

The `*-saffron-contact.json` and `*-saffron-parked.json` files each contain eight assignments. Select by the first sample’s Cyan and Amber seat numbers and by `cyanMark`. The `*-saffron-single.json` files give the moving poses for both C7 and A3 assignments. The `windowEdges` section of `comparison.json` records horizontal gaps east of cover and vertical gaps above ramp or deck surfaces, all in millimetres. Positive values clear the named edge.

- C2 to B and A4 to A open at 83–111, again at 120–142, then at 448. The first two intervals begin as the torso line clears the locker. The second ends as the ramp screens the line. Reversing marks delays first contact to 445, when the line clears the north end of the deck by 1.1569 mm.
- C7 and A3 first open at tick 164 in either assignment. At 163, the line clips cover 21. At 164, it clears both that corner and the north ramp. At 165, the line runs below the ramp surface. It opens again at 561.
- Holding on deck entry preserves all first contacts, but changes five later intervals. The `changedWhenHeld` records include C6 to B against A6 to A. Holding Amber on the first deck step delays the final reopening from 446 to 490.

The return files include both teams and stances, the gauge hall and quay bypass approaches, 32 starting poses with four doorway and three shelter returns each, and both 41-leg bot patrols.

## Reading the Reedline Conservatory files

Select both seat numbers in the first sample and the `cyanMark` destination. C8 appears with two opposing seats. In `comparison.json`, `corner` and `heldCorner` report signed millimetres north of each northwest corner, except for cover 32 where the gap runs east of its southeast corner. A positive gap clears that edge. The checks compare both torso sight and the centred pulse in both directions.

- C8 to A against A6 to B clears the gallery end cap from ticks 156 to 159. At tick 160 the line clips it by 9.3537 mm. The next opening comes at the herbarium on tick 500. Swapping marks skips the gallery opening and clears the herbarium on tick 442. Replacing A6 with A4 gives ticks 500 and 441.
- C7 and A6 clear both screens for one tick on either assignment. At tick 348 the line clears cover 31 by 0.5234 mm. At 349 it clips cover 32 by 0.1009 mm. The next opening comes at 559 for C7 to A or 553 for C7 to B.
- All 128 assignments first open before deck entry. Holding the first entrant changes seven later sets of intervals. All four one-tick windows are first openings, two for C7 and A6 and two for C6 and A3.

The return reports include 32 starting poses, nine door returns and three shelter returns per pose, four team and stance circuits and 53 patrol legs per team. The room test separately records two Classic and two Gun Game sessions.

## Reading the Cinder Library files

The `*-cinder-contact.json` and `*-cinder-parked.json` files each carry eight assignments. Select both seats from the first sample and the destination using `cyanMark`. Each `windowEdges` record in `comparison.json` includes horizontal shelf clearances in `corner` and `heldCorner`. The `crossing` and `heldCrossing` records give vertical gaps above the north ramp and deck where relevant. Gaps are in millimetres. Positive values clear the surface.

- C6 to A against A8 to B first clears cover 19 by 16.3492 mm on tick 202. At tick 221 the line clips the west edge of cover 20 by 34.3937 mm. It clears the east edge at 245. The ramp interrupts the line at tick 391 and the line clears the north edge of the deck by 4.3595 mm on tick 500.
- C6 to B against A8 to A first clears cover 19 at 281. Cover 20 interrupts it at 299. The line reopens on tick 320 and stays clear through second entry. C8 against A6 opens at tick 17 on both assignments.
- All 128 first openings precede deck entry. Holding the earlier runner at first entry preserves every sight interval. Of the 95 assignments with multiple openings, four have one-tick first openings. The complete ledger contains six one-tick windows.

Every standing and crouching start tests four doors and returns. Four circuits cover the reading hall, bindery, open courtyard and marbling court. Both native bot patrols have 17 legs. The room reports record four sessions with three bots and one stationary host.

## Reading the Salt Archive files

In `comparison.json`, select a `windowEdges` entry by both seat numbers and `cyanMark`. Each `corner` or `heldCorner` entry reports a horizontal gap at the limiting face of a block. Each `crossing` or `heldCrossing` entry reports the minimum vertical gap along the torso line above the ramps and deck. Positions are in metres and signed gaps in millimetres. A positive gap clears that edge. All times use 60 ticks per second.

- For C5 to A against A3 to B, the torso line opens between covers 14 and 18 on ticks 236–263. It clears the far side of cover 18 at 376. The deck interrupts the line on tick 489. The line reopens at 502.
- Swapping marks delays first contact to 413. The north ramp screens both directions at 518. The gap above the deck changes from −2.4276 mm at 554 to +9.2536 mm at 555.
- For C5 to B against A2 to A, compare `reopening` at 267–268 and 313–314. On tick 268, continuing past the first deck step clears cover 18 by 18.608 mm. If Amber stops at 239, the line still clips the cover by 619.6783 mm at 268. It clears by 40.7622 mm at 314.

There are 109 assignments with multiple openings, six with a one-tick first opening and four with later changes when held. Each of the 32 starting poses checks five doors and three shelters. Four circuits cover the sample hall, imprint hall and core gallery. Both native patrols have 49 legs. The room test observes two Classic and two Gun Game sessions.

## Reading the Opal Viaduct files

Select a `windowEdges` entry in `comparison.json` by `cyan`, `amber` and `cyanMark`. Each `corner` and `heldCorner` record measures a block at the opening or closing tick and its predecessor. The `post` and `heldPost` arrays track the west and east sides of post 30. All signed gaps are horizontal millimetres. A positive `clearanceMm` gives `postClear` for that side. The `clear` flag requires clear torso sight and a centred pulse both ways, including neighbouring walls. A blocked line names the obstacle in `blocker`.

- C8 against A3 clears post 30 on tick 104, while cover 26 still blocks both rays. Tick 105 clears both corners. The post interrupts the line again at 106. The next opening clears its east side by 0.7527 mm on tick 112. The southeast wall blocks the line on tick 113, even though the gap to the post widens to 75.7823 mm.
- C8 against A8 clears the west edge by 0.0916 mm at 43 and clips it by 7.6568 mm at 44. C6 against A7 clears cover 26 by 3.0957 mm and the post by 3.4564 mm at 389. These transitions repeat on both assignments.
- All first contacts precede the first deck entry. Sixty-four assignments have multiple openings. Two of six single-tick windows are first openings. Holding the earlier runner on the deck preserves every interval.

The return report includes eight lane returns, sixteen cabinet legs, two van approaches and four circuits. Each of 32 starting poses checks six doors and three shelters. Both bot patrols have 45 legs. The room test observes two Classic and two Gun Game sessions.

## Reading the Rain Gardens files

In `comparison.json`, select a `windowEdges` entry by `cyan`, `amber` and `cyanMark`. Read `post` and `heldPost` for the two trials around post 17. Each lists the tick, side and horizontal clearance in millimetres. A positive `clearanceMm` means the ray clears that side of the post. The `clear` flag checks the whole line in both directions. The `blocker` field identifies any intervening object.

- C8 to A against A7 to B first clears the west edge at tick 424. Only 0.1124 mm of clearance remains at 427. At tick 428 the post screens the line again. The next openings are 442–467 and 562 through second entry. With marks reversed, the first opening at 270 lasts through second entry.
- C2 and A3 clear the east side on tick 213, while cover 16 still blocks the line. Both edges clear at tick 214 and the post interrupts the line on 215. This repeats on both assignments.
- C5 to B against A3 to A briefly regain sight through the same gap. The ray clips the east side by 1.4168 mm at 489, clears by 1.1598 mm at 490 and clips it by 0.8177 mm at 491.

Of 128 assignments, 86 have multiple openings. All first contacts precede deck entry. Holding the earlier arrival preserves every sight interval. Each of the 32 starting poses checks five door returns and three shelter returns. Four circuits reach the water measuring hall, seed hall and seed exchange. Each team has a 39-leg bot patrol. The separate room test runs two Classic and two Gun Game sessions.

## Reading the Cloudbell Conservatory files

In `comparison.json`, select `windowEdges` by `cyan`, `amber` and `cyanMark`. The `post` and `heldPost` arrays measure each side of the gap on consecutive ticks. Positive `clearanceMm` clears the listed edge. The `clear` flag checks the entire line both ways. `blocker` gives the first face from Cyan. `cyanFaces` and `amberFaces` preserve simultaneous hits and show where the two directions meet different walls.

- C6 against A6 is still approaching when Amber reaches the deck at tick 885. When Cyan heads to B the line clears wall 5 at tick 941. Heading to A delays it to 950. Holding Amber on the first step delays both openings to 954.
- C6 against A4 first sees an opening at tick 953 on both assignments. Holding Amber at tick 950 delays that opening by one tick. At 949 Cyan hits walls 1 and 5 together. Amber hits wall 5 alone.
- C6 against A7 clears screen 18 on tick 280. The gap at wall 3 narrows to 24.15 mm on tick 285 and closes at 286. Sight returns past wall 5 on tick 1006. The early records use `otherClearanceMm` for wall 3.

Across all 128 assignments, 42 have multiple windows. Only four first contacts follow deck entry and these are the only four that change when held. Each of the 32 starting poses checks four doors and three shelters. The four circuits include 32 routes and six crossings apiece. Both teams complete 41 patrol legs. Room observations cover two Classic and two Gun Game sessions.

## Reading the Frostwheel files

Choose a `windowEdges` row in `comparison.json` by `cyan`, `amber` and `cyanMark`. The `post` and `heldPost` entries share the gallery ticks across both assignments. Read `axis` before comparing `clearanceMm`. Horizontal rows measure the east end of each market wall. Vertical rows measure the tightest gap above the ramp or deck. The `clear` flag requires a clear torso line and a centred pulse both ways.

- C7 to B against A2 to A first clears the market corner on tick 342. The deck interrupts sight at 382. Sight returns at 436, nineteen ticks before Cyan arrives. Reversing the marks moves those same three events to 511, 536 and 605. Here too sight returns nineteen ticks before entry. Holding Cyan at the first step changes the later clearance but preserves the windows.
- C5 to B against A5 to A clears the deck by 0.4032 mm at 513. With marks reversed the deck still blocks the line at 513 and clears at 514.
- C8 to B against A2 to A clears wall 29 by 0.467 mm on tick 494. Wall 27 clears by 24.086 mm on the same tick.

All 128 assignments open before entry. Of these, 109 have two windows. The `-seats.json` files check both teams and both stances from each start. They record the directed sight and pulse matrices, eight door returns and three shelter returns per seat and a walk along the east side of the deck at x = 17.475 m in both directions. The separate `-returns.json` files cover four circuits of 28 routes and two patrols of eleven legs. The room test runs two Classic and two Gun Game sessions.

### Testing the east lane exit

The ordinary walking test covers the centre of the lane at x = 17.475 m. A separate regression stops each bot beside the deck and then asks it to leave. Run these commands after the two Frostwheel builds above.

```powershell
dotnet "$nav/bin-before/BotNavigationChecks.dll" --frostwheel-lane $prior "$nav/sealed/lane/before.json" known
dotnet "$nav/bin-after/BotNavigationChecks.dll" --frostwheel-lane $next "$nav/sealed/lane/after.json" fixed
```

The `known` mode requires the historical failure on Petal. All 16 bots reach the last cell at (17.2, −14) within the steering tolerance of 75 mm. All except Amber seat 8 stop slightly east of its centre. Moving back toward the centre would bring their feet closer to the raised side of the deck. The planner cannot reach a starting cell and returns an empty plan on all 301 attempts over 120 seconds. The `exit` field records these attempts.

The `retry` trial repeats the approach. After an empty plan it lets the planner start from the previous cell if that cell is within the arrival distance, on the same floor and occupiable. The bot stays at its actual position. This diagnostic recovers all 15 blocked exits. The two following legs use ordinary planning.

The `fixed` mode requires all 16 Spokeline exits to succeed without empty plans or diagnostic intervention. Compare `approach` in the two reports to confirm both versions start each exit at the same feet. Compare `exit` in the corrected report with `retry` from Petal to see whether the live planner follows the successful diagnostic path.

## Reading the Spindle Quay files

The replay checks [Archlight’s races](../../verification/arda-worlds/archlight/relay-races.json) and [Spokeline’s corner measurements](../../verification/arda-worlds/spokeline/spindle-seed.json). Each trial includes both opposing marks and uses 60 ticks per second. AB sends Cyan to A and Amber to B. BA swaps those destinations.

- The receiver at block 84 interrupts sight for C1 against A6 from tick 561 through 565. The line meets its west end and clears the same end at tick 566.
- C6 against A3 clears the receiver’s east end by 0.8353 mm at tick 549. C5 against A5 clears the market wall by 5.011 mm at tick 97.
- Of the 128 assignments, 22 have one window, 104 have two and C5 against A7 has three on both assignments. Only C2 against A4 and C2 against A7 have different interruption times when marks swap.

The `receiver` section checks every tick from first sight through the second deck entry. It compares the segment between both torsos with the receiver’s three-dimensional bounds. Both moving and held tests cover 68,013 samples each. The receiver intersects all 8,337 blocked samples and none of the 59,676 clear samples. The `focus` arrays report horizontal clearance in millimetres. Positive values clear the recorded side of the block. Camera images measure rendered silhouettes separately.

### Coil Market reference

C2 against A2 first sees an opening at tick 37 on both assignments. On BA, the line opens again at tick 236 and stays clear through 484 if both players keep moving. If Amber stops at the deck on tick 246, post 109 interrupts the line from 257 through 303 and from 339 through 371. In `coil-seed.json`, compare `corner` and `heldCorner` using each trial’s own transition times.

### Opal Viaduct · Kitewire

Use .NET 10, Python 3 and Node 22 or newer. Run from the checkout root.

```powershell
python -B -X utf8 game/qa/ParallaxArrivals/kitewire.py .local-check/wickglass-final .local-check/kitewire .local-check/kite-nav
```

The command replays all 128 assignments twice to check moving and held sight lines, loads the new guide on both builds and checks four local rooms on each. Add `--summarize` to reuse completed captures and repeat the geometry checks. The output directory’s `sealed` folder includes the navigation summary and `opal-edges.json`, the entry and exit points of blocked lines with no static triangle contact.

Each guide state includes a 0.2 m forward step. The room controls replay C8/A8, C8/A3 and C6/A7 from signed input, checking the actual damage recipient on both marks. Each probe is repeated in a duel, a full room and a room with one parked bystander absent. The contact and recipient files distinguish where a runner was aiming from which body actually took the hit. Renderer timing, antialiasing and visible pixels need separate camera tests.

### Opal Viaduct · Rivetline

Use the same tools and the two publications for this comparison.

```powershell
python -B -X utf8 game/qa/ParallaxArrivals/kitewire.py .local-check/kitewire-final .local-check/rivetline .local-check/rivetline-nav --rivetline
```

The extra checks replay all 135 [Kitewire corner crossings](../../verification/arda-worlds/kitewire/native/opal-edges.json), including the tick before and after each, in a duel and a full room. The two shot directions supply 1,196 additional probes at 299 distinct assignment and tick combinations. Neighboring windows can share a tick. The existing guide and its 828 shots also run on both builds.

In `sealed/rivetline-navigation.json`, compare the moving and held counts for each cover. The static sweep includes painted trim. All 135 original blocked segments still miss the opaque scene. A second index checks the translucent `surveyLights` quads alone. Each of those 135 lines must cross a light on the same cover. Neither the trim nor the lights may cross an open shot. The compact `rivetline-edges.json` preserves the physical entry and exit points and the first light contact from each end. A positive inset measures travel along the torso line after entering the original collision volume. Camera tests measure visible pixels separately.

Append `--summarize` to reuse the native captures and reload the published triangles. Run from the checkout root so the reference file is available.

### Opal Viaduct · Prismline

```powershell
python -B -X utf8 game/qa/ParallaxArrivals/kitewire.py .local-check/rivetline .local-check/prismline .local-check/prismline-nav --prismline
```

This runs the same native, room and projection checks on both publications. Only `sealed/prismline-navigation.json` is needed for the new report. It links the [previous full receipts](../../verification/arda-worlds/rivetline/native/rivetline-navigation.json) by digest. Append `--summarize` to repeat the checks after capture.

To isolate the C6/A7 opening at 640 × 360, `prismline.mjs` reads the [archived cameras and rivals](../../verification/arda-worlds/rivetline/motion/edge-poses.json.gz). The two assignments give identical views at ticks 388–390. Rays through the transformed world and actor triangles give an independent per-sample mask for each eye, tick and equipment state. The checker compares every mask entry against the actual software depth buffers in Node before presentation. At this size Rivetline uses one centre sample per pixel. Prismline also samples at x offsets of −⅓ and +⅓ inside the central 90 × 90 pixels. The extra samples have independent depths. Shadows, first-person equipment and translucent lighting require separate colour checks.

At 389 the gap from C6 spans x = 319.5243 to 320.2669 at y = 180.5. Both pixel centres hit metal. Two off-centre samples can see through the gap. The two original screens alone suffice to hide every centre ray through the rival. The pulse still hits cover at 388 and 390 even where the rival is partly visible.

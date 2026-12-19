# Switchyard fifth-seat step

This fixture checks shots as the shooter leaves the east gantry sightline. It replays the full occupied room at 60 Hz using the specified published server and sends independent, legal pulses from each sampled position. It also checks the signed Switchyard player and bot routes.

Place these files together, for example at `game/qa/SwitchyardStep/`. Use the .NET 10 SDK, Python 3 and Node 22.13 or later. The build links the existing `OpeningRaces.cs`, `SwitchyardReturn.cs`, `CoalclayReturn.cs` and `CoalclayTurn.cs` from the ARDA checkout. The signed return checker reads the Brass race archive already in the checkout. The published client supplies the interpolation module. Use `--repo <checkout>` if the fixture source is located outside the repository.

```powershell
python game/qa/SwitchyardStep/run.py before .local-check/sidelight-player .local-check/switchyard-step-check Sidelight
python game/qa/SwitchyardStep/run.py after .local-check/flagman-player .local-check/switchyard-step-check Flagman
```

The output directory contains uncompressed frames, complete deck tracks, and native route records. The portable `sealed` subdirectory contains compact receipts plus compressed frame bundles. The candidate comparison checks the actual damage, yaw, position and client pose for every primary row, all secondary controls, exact XYZ for 32 deck tracks, 68 rail returns, both 13-leg patrols, all four signed itineraries and the complete paired race records. Differences are counted in the candidate receipt and fail the command. Each receipt fingerprints the entire input publication.

## Repeating a shot at the captured pose

The fixture stops the fresh room clock before players join. Movement advances by explicit ticks. With the clock running, a delay between recording the camera and applying the pulse could move the shooter a second time. The [paired timing check](../../verification/arda-worlds/twinfare/switchyard-clock.json) records the displacement and recipients. The change is confined to this fixture. Run the same publication twice in separate output directories and compare the decompressed frame hashes and all recipients.

## Reading the samples

The primary series runs from tick 0 through 15 inclusive. Choose `sh`, `posture` and `offsetMm` as the series key. Posture SS/SC/CS/CC lists the shooter first. C5 aims at A5 with positive offsets, A5 aims at C5 with negative offsets. The 360 mm control uses a cylinder chord. The 378 and 432 mm checks use their historical target-plane offset. Tick 0 is the original stationary shot. From tick 1 on, the shooter holds full eastward input with the camera trained at the signed offset. All other players remain still at their original seats. The normal standing and crouched acceleration, speed and braking come from the released player controller.

Use `camera` for the local shooter and `renderActors` for the roster at an ideal 20 Hz server snapshot cadence. Omit the camera's own seat from rendering. The `actors` array holds authoritative 60 Hz positions. `shot` is the accepted pulse, actual recipient and total armour plus health damage from a fresh room, so early hits do not shift the following frame.

The compact `controls` array contains the centre and 180 mm interior aims, westward departures, unmodified eastward travel to first wall or seat contact, and a measured return to spawn. For the return the player holds east for 15 ticks, brakes for six, holds west for 15, then releases through tick 43 to verify position and speed. First visible pixels and colour must be read from the companion rendering check.

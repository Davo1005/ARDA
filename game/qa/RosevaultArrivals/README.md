# Rosevault first sight and deck arrivals

From the ARDA root, run with Python 3.10+ and .NET 10. Each run binds to the server DLL and map from the named publication.

```sh
python game/qa/RosevaultArrivals/run.py before .local-check/broadsheet-player .local-check/fourfold-native Broadsheet
python game/qa/RosevaultArrivals/run.py after .local-check/fourfold2-player .local-check/fourfold-native Fourfold
```

Add `--return-control .local-check/rosevault-first-sight-baseline/rosevault-return.json` to validate an independently captured return circuit as well. The runner always checks the checked-in Postbell physical circuits and Broadsheet opening results. All sealed outputs use portable paths.

## Reading the results

- `*-rosevault-tracks.json.gz` contains all 32 walks. Decode the sample arrays with the top-level `fields` list. Tick 0 is spawn. Subsequent rows record each 1/60 s movement step through the first grounded arrival on the flat deck. Each row includes position, actual walking yaw, waypoint and time contributions. An independent replay of the signed walker must reproduce every coordinate.
- `*-rosevault-openings.json` contains all 128 pairings, first access for both sides, and inclusive sight windows through the later first access. The earlier entrant continues to steer while the second approaches.
- `*-rosevault-contact.json` contains C1/A7 and C5/A7 on both assignments through tick 60. The `cyan` and `amber` records have actual movement yaw. The aim records measure the separate centre-directed heading, obstruction and range. Positive clearance at the north face places that ray west of the northern screen corner. The two held controls keep one racer at spawn.
- Each focus frame replays both actors’ original input in four fresh game rooms. Both directions fire an accepted centred slot-19 shot. `duel` has just the two moving racers, `occupied` has all 16 players, `withoutA3` omits Amber 3, and `withoutOtherCyan` omits C5 when C1 is moving or C1 when C5 is moving. Health and armor changes identify the actual recipient. These independent firing opportunities do not model sustained fire or human reaction times.
- `rosterAtSpawn` records all 16 actual occupied-room players. Bystanders remain there during each replay. `otherRecipientPoses` records the actual pose of any bystander damaged. `individualRacerSpawns` describes separately constructed racers in the two-person route tape. `cyanAimBodies` and `amberAimBodies` contain native body-chord, obstruction, range and team eligibility measurements. A cylinder intersected along the ray can belong to a teammate and be ineligible for damage.
- `*-rosevault-returns.json` checks both teams and stances through the signed station approaches, doorways, past the platform screen, and on the optional Radio link and Sorter pause walks. It also records the two autonomous patrols.
- `*-rosevault.json` summarizes timing, mark swaps, sight geometry, recorded damage and the physical checks. For the time comparison, the runner follows the same two median walks per team through all timing components. `comparison.json` requires every path, input, sight window, room recipient, spawn pose, signed trip and patrol turn to match between the two editions.

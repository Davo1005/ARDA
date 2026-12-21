# FRONTLINES-OPENINGS

**Rosevault still fails the zero centre-hit check.** Before anyone moves, Cyan 1 and 5 can aim at Amber 7 and hit Amber 3. The [paired results](openings.json) match on Quaymark and Raincurl, including every sampled victim. Revisions appear in that order. No human matches were recorded.

## Matched deck races

Each of 64 seat pairs switched teams while keeping its numbered seat and assigned deck mark. At 60 Hz the [navigation test](../../../../qa/BotNavigationChecks/OpeningRaces.cs) records first unobstructed torso sight with a valid pulse, then first grounded entry on the raised flat deck. A first entry measures arrival only. The racers walk standing and never fire.

| World | Median contact | Median first entry | First entries C / A / tie | Earliest contact |
| --- | ---: | ---: | ---: | --- |
| Rosevault | 1.992 s | 5.783 s | 64 / 64 / 0 | C1–A7 and C5–A7 at tick 1 |
| Breakwater | 2.150 s | 5.017 s | 63 / 63 / 2 | C2–A3 and C3–A2 at tick 5 |
| Rime Ferry | 3.400 s | 3.733 s | 64 / 64 / 0 | C7–A1 at tick 83 |

At spawn, all 16 seats tied at zero opposing centre sight in each world. To distinguish the most exposed starts, we counted visible opponents at ticks 0 through 119 for each seat. Two opponents visible for one tick add two to that seat's count. The maximum is 960 per assignment. Both assignments produced identical counts. The [six-second traces](../../../../qa/keelturn_checks.cs) showed no one-way sight.

| World | Highest two Cyan counts | Highest two Amber counts |
| --- | --- | --- |
| Rosevault | C1 342, C5 313 | A3 314, A7 291 |
| Breakwater | C2 200, C1 196 | A3 348, A8 221 |
| Rime Ferry | C7 62, C6 19 | A1 55, A4 42 |

## Room damage before movement

These separate fixtures resolve actual room shots across both stances. They sample different angles and rosters, so the counts do not estimate player hit rates.

* [Rosevault](../../../../qa/BotNavigationChecks/RosevaultRoomDamage.cs) recorded 744 damaging shots in 32,256 uniform trials. All 24 hits in 1,536 centre trials struck A3 while aiming at A7. Of 720 additional centre trials, standing or crouched A3 took all 432 hits. The 288 trials with A3 absent or one metre east all missed. Test protection for A3 first, checking for transferred hits and changed deck arrivals before considering a spawn change.
* [Breakwater](../../../../qa/BotNavigationChecks/BreakwaterRoomDamage.cs) had 2,040 damaging shots in 120,336 attempts including mixed crews and isolated pairs. All came from off-centre angles. A3 absorbed 672 and A8 absorbed 336.
* [Rime Ferry](../../../../qa/inkferry_checks.cs) had zero hits in 167,424 spawn trials.

## Testing an eastward move

Keep the original start for now. A [private trial](offsets.json) moved Amber 3 east from (−1.5, 12) in disposable rooms. The first tested offset that cleared every centre hit was 398 mm. It introduced 216 new or transferred damage outcomes. For instance, Cyan 1 aiming at Amber 7 at the two leftmost regular offsets hit Amber 7. This fails the protection rule even with fewer total hits.

| East, mm | Uniform centre hits | Focal hits | All damaging samples | New or transferred |
| --- | ---: | ---: | ---: | ---: |
| 0 | 24 | 432 | 1,176 | 0 |
| 390 | 24 | 432 | 1,008 | 216 |
| 397 | 12 | 216 | 780 | 216 |
| 398 | 0 | 0 | 552 | 216 |
| 450 | 0 | 0 | 480 | 216 |

The [driver](../../../../qa/raincurl_offsets.py) makes a temporary copy of the room checker. Each of the 13 settings repeats 32,256 uniform and 720 focal samples. It verifies the actor is grounded at the requested coordinates. The absent case still removes Amber 3. The one-metre control still ends at (−0.5, 12). Each outcome compares the pose, sampled offset and actual victim with the zero-shift room. These are stationary rooms. The experiment does not measure movement after a spawn change. See also the [existing clearance constraint](../../bobbin/after-grounded-shielding.json) before changing cover.

Run `python -I -B game/qa/raincurl_offsets.py .local-check/raincurl-live` with the Raincurl publication and the .NET 10 SDK. No running service is required.

## Repeat

From the checkout root with the [release check dependencies](../checks/README.md#repeat), use fresh scratch storage. The Rosevault command returns 1 for the existing 456 centre hits across both sets of trials. The summary verifies the failure, rejects transferred damage and checks all paired outcomes.

```powershell
$old = (Resolve-Path .local-check/quaymark-ready).Path
$new = (Resolve-Path .local-check/raincurl-live).Path
$q = ".local-check/raincurl-repeat"
python -B game/qa/raincurl_checks.py $old $new $q --suite native
$bot = "$q/after-bot/BotNavigationChecks.dll"
dotnet $bot --rosevault-room-damage $old $new "$q/frontier-rose.json"
if ($LASTEXITCODE -ne 1) { throw "Review Rosevault centre trials" }
dotnet $bot --breakwater-room-damage $old $new "$q/frontier-break.json"
if ($LASTEXITCODE) { throw "Breakwater replay failed" }
python -B game/qa/inkferry_checks_local.py fixtures "$q/pairs.json"
foreach ($folder in @($old,$new)) {
    $tag = if ($folder -eq $old) { "frontier-rime-old" } else { "frontier-rime" }
    dotnet build game/qa/inkferry_checks.csproj -c Release "-p:Publication=$folder" --artifacts-path "$q/$tag-obj" -o "$q/$tag-room"
    dotnet "$q/$tag-room/BotNavigationChecks.dll" $folder "$q/pairs.json" "$q/$tag-damage.json"
}
python -B game/qa/raincurl_openings.py $q
git diff --no-index game/verification/arda-worlds/raincurl/openings/openings.json "$q/openings.json"
```

# East deck · departure test for the next steering change

**The live build still uses the original steering.** The ordinary playthroughs and races passed. This separate stress test stops at the first cleared plan, before the game has an opportunity to retry. A failed sample means a missed first plan. It cannot establish that the bot would stay stuck.

[Paired results](results.json) cover 149 lateral offsets from −74 to +74 mm around the cell at (17.2, −14), three starting impulses, both axes and 20 or 60 updates per second. The second axis transposes every block and walk surface. The short input pulse lasts 5 ms before planning. A positive pulse moves away from the deck. Keep the extra motion from this pulse when reproducing the +74 mm case.

| First plan | Arrivals | Counted wall contacts |
| --- | ---: | ---: |
| [Spokeguard](original.json.gz) | 1,786 / 1,788 | 658 |
| [Isolated parallel steering](trial.json.gz) | 1,788 / 1,788 | 362 |

On each axis the original plan cleared at tick 69 at 60 Hz with the positive pulse at +74 mm. Among 1,786 pairs that both finished, the trial arrived earlier 890 times and on the same tick 896 times. The 362 remaining contacts all occur after positive lateral input. Contact counts cover the route from planning to its end. Movement during the pulse itself is excluded.

The separate [16 real starts](../../goldspoke/routes/README.md) finished without contact in the trial. The 11 listed Coalclay results matched the prior Punchmark replay after excluding the server assembly digest. The next check is the first physics step with residual lateral speed, followed by the turn off the long run. Replay room steering with facing overrides and the original blocked diagonal before any gameplay release.

## Repeat the baseline

Set $package to the absolute path of the published game. The fixture links to its server assembly. Run these commands from the repository root.

```powershell
$out = '.local-check/east-replay'
dotnet build game/qa/spokeguard_axis.csproj -c Release "-p:GameDir=$package" --artifacts-path "$out/obj" -o "$out/bin"
dotnet "$out/bin/BotNavigationChecks.dll" $package "$out/results.json"
Get-FileHash "$out/results.json" -Algorithm SHA256
```

The digests in the report refer to decompressed JSON. A row records the first cursor, last tick, contact count, arrival flag and final distance to the goal cell. Compare ticks only when both rows reached that cell. The [driver](../../../../qa/spokeguard_axis.cs) throws if a sampled step leaves the ground or enters an invalid position.

## Reconstruct the isolated trial

In a separate scratch copy of [BotRoute.cs](../../../../work/full-game/PrismYard.Server/BotRoute.cs), replace the two lines that reset `Cursor = first` and obtain `next` immediately before `var margin` with the following block. Rebuild the scratch package, keep the physical layout and rerun the fixture. The existing full-run check remains in front of this block.

```csharp
            var next = mesh.Point(Cells[first]);
            if (Cursor + 1 < Cells.Count && !mesh.CanWalk(position, next))
            {
                var parallel = alongX ? end with { Z = position.Z } : end with { X = position.X };
                if (parallel.Distance(end) < ArrivalRadius && mesh.CanWalk(position, parallel) &&
                    mesh.CanWalk(parallel, end) && mesh.CanWalk(parallel, mesh.Point(Cells[Cursor + 1])))
                {
                    turnTarget = parallel;
                    continue;
                }
            }
            Cursor = first;
```

The test does not change the planned cells, the final goal, player speed or hit detection. This probe uses the same server movement sources as Spokeguard. The isolated package was built before the two decorative workshop pieces were introduced.

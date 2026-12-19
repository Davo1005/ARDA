using System.Text.Json;
using PrismYard.Server;

internal static partial class OpeningRaces
{
    private static void WritePairedChoices(WorldDefinition world, BotNavigationMesh mesh, List<Walk> walks,
        Dictionary<string, List<BotPoint>> automatic, string prefix, string release, string dll)
    {
        var cyan = new Player("Cyan sight", "cyan");
        var amber = new Player("Amber sight", "amber");
        var clocks = walks.ToLookup(w => w.Id);
        BotPoint Position(Walk walk, int tick)
        {
            if (walk.Mode == "auto") return automatic[walk.Id][tick];
            if (tick > walk.MarkTick) throw new InvalidDataException("First sight depends on an east return after the mark.");
            var f = walk.Samples[tick];
            return new(f.X, f.Z);
        }
        var pairs = new List<object>();
        foreach (var c in walks.Where(w => w.Team == "cyan" && w.Mode == "auto"))
        foreach (var a in walks.Where(w => w.Team == "amber" && w.Mode == "auto" && w.Mark != c.Mark))
        {
            var choices = new Dictionary<string, object>();
            foreach (Walk cw in clocks[c.Id])
            foreach (Walk aw in clocks[a.Id])
            {
                int through = Math.Min(cw.DeckTick, aw.DeckTick);
                int? cyanFirst = null, amberFirst = null, firstMutual = null;
                object? firstFeet = null;
                var mutual = new List<int[]>();
                int mutualTicks = 0;
                for (int tick = 0; tick <= Math.Max(cw.DeckTick,aw.DeckTick) && (tick <= through || firstMutual == null); tick++)
                {
                    PlaceOnWorld(cyan, Position(cw,tick), world);
                    PlaceOnWorld(amber, Position(aw,tick), world);
                    if (tick <= through && (Math.Abs(cyan.Y - cw.Samples[tick].Y) > 1e-7 || Math.Abs(amber.Y - aw.Samples[tick].Y) > 1e-7))
                        throw new InvalidDataException("Sight query height differs from native walked height.");
                    bool outgoing = Sight(world, mesh, cyan, amber), incoming = Sight(world, mesh, amber, cyan);
                    if (outgoing) cyanFirst ??= tick;
                    if (incoming) amberFirst ??= tick;
                    if (!outgoing || !incoming) continue;
                    if (firstMutual == null)
                    {
                        firstMutual = tick;
                        firstFeet = new { cyan = new[] { cyan.X,cyan.Y,cyan.Z }, amber = new[] { amber.X,amber.Y,amber.Z } };
                    }
                    if (tick > through) continue;
                    mutualTicks++;
                    if (mutual.Count > 0 && mutual[^1][1] == tick-1) mutual[^1][1] = tick;
                    else mutual.Add([tick,tick]);
                }
                string team = cw.DeckTick < aw.DeckTick ? "cyan" : cw.DeckTick > aw.DeckTick ? "amber" : "tie";
                string name = (cw.Mode == "auto" ? "west" : "east") + (aw.Mode == "auto" ? "West" : "East");
                choices.Add(name,new {
                    cyanDeckTick = cw.DeckTick, amberDeckTick = aw.DeckTick, winner = team, throughTick = through,
                    firstCyanSightTick = cyanFirst, firstAmberSightTick = amberFirst,
                    firstMutualSightTick = firstMutual, firstMutualFeet = firstFeet, mutualTicks, mutualWindows = mutual
                });
            }
            pairs.Add(new { cyanId=c.Id, amberId=a.Id, choices });
        }
        var routes = walks.Select(w => new { w.Id, w.Mode, w.Team, w.Mark, w.Seat, w.RampTick, w.DeckTick, w.MarkTick });
        File.WriteAllText(prefix+"-coalclay-choices.json",JsonSerializer.Serialize(new {
            release, world=world.Key, world.MapRevision, serverSha256=dll, tickRate=Rate, routes, pairs,
            window = "Mutual windows include spawn through the first deck entry. First sight is sought through the later deck entry when necessary, with the signed automatic controller continuing after its own entry. West is automatic. The players test sight facing one another."
        }, Json)+"\n");
    }

    private static void PlaceOnWorld(Player player, BotPoint point, WorldDefinition world)
    {
        X(player) = point.X;
        Z(player) = point.Z;
        Physics(player).ResetOnSpawn(world, point.X, point.Z);
    }
}

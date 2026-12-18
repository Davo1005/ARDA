using System.Text.Json.Nodes;
using System.Text.Json;

internal static class CompetitiveBalance
{
    private static readonly JsonSerializerOptions Json = new(JsonSerializerDefaults.Web) { WriteIndented = true };

    // Foundry and Parcel each moved just the first cyan seat clear of the centreline.
    // Compare both real publications and reject any other map edit.
    private static bool SameLayout(string key, byte[] before, byte[] after)
    {
        if (before.SequenceEqual(after)) return true;
        if (key is not ("kiln-arcade" or "tokyo")) return false;
        var market = key == "tokyo";
        var original = JsonNode.Parse(before);
        var seat = original?["spawns"]?["cyan"]?[0];
        if (seat?["x"]?.GetValue<double>() != 0 || seat["z"]?.GetValue<double>() != (market ? -19 : -16))
            return false;
        seat["x"] = market ? 3.6 : 2.25;
        if (market) seat["z"] = -18.4;
        return JsonNode.DeepEquals(original, JsonNode.Parse(after));
    }

    internal static void Measure(string baseline, string publication, string output)
    {
        var currentRoot = Path.Combine(Path.GetFullPath(publication), "wwwroot");
        var baseRoot = Path.Combine(Path.GetFullPath(baseline), "wwwroot");
        var server = Path.Combine(Path.GetFullPath(publication), "PrismYard.Server.dll");
        var bytes = File.ReadAllBytes(Path.Combine(currentRoot, "assets", "frontlines.json"));
        using var layouts = JsonDocument.Parse(bytes);
        var rows = new List<object>();
        foreach (var sector in layouts.RootElement.EnumerateObject())
        {
            var world = new ServerPhysics(server, currentRoot, sector.Name);
            var prior = new ServerPhysics(server, baseRoot, sector.Name);
            var map = Path.Combine("assets", "maps", sector.Name + ".json");
            if (File.Exists(Path.Combine(currentRoot, map)) &&
                !SameLayout(sector.Name, File.ReadAllBytes(Path.Combine(baseRoot, map)), File.ReadAllBytes(Path.Combine(currentRoot, map))))
                throw new InvalidDataException($"Different base maps in {sector.Name}.");
            var deck = sector.Value.GetProperty("walkSurfaces")[1];
            var centre = new FrontlineRoutes.Point(deck.GetProperty("x").GetDouble(), deck.GetProperty("z").GetDouble());
            var baseLines = SpawnLines(prior);
            var sectorLines = SpawnLines(world);
            var distances = new List<double[]>();
            foreach (var team in new[] { "cyan", "amber" })
            {
                var lengths = new double[8];
                for (var slot = 0; slot < lengths.Length; slot++)
                {
                    var p = world.Spawn(team, slot).Feet;
                    var start = new FrontlineRoutes.Point(p.X, p.Z);
                    var path = FrontlineRoutes.FindPath(world, start, centre, levelOnly: false, requireReverse: true);
                    var snapped = path[0];
                    var enterXFirst = world.CanWalkEdge(start.X, start.Z, snapped.X, true) &&
                        world.CanWalkEdge(snapped.X, start.Z, snapped.Z, false);
                    var enterZFirst = world.CanWalkEdge(start.X, start.Z, snapped.Z, false) &&
                        world.CanWalkEdge(start.X, snapped.Z, snapped.X, true);
                    if (!world.CanOccupy(snapped.X, snapped.Z) || (!enterXFirst && !enterZFirst))
                        throw new InvalidDataException($"Disconnected spawn: {sector.Name}, {team} slot {slot}.");
                    lengths[slot] = Math.Abs(snapped.X - start.X) + Math.Abs(snapped.Z - start.Z);
                    var previous = snapped;
                    foreach (var point in path.Append(centre))
                    {
                        lengths[slot] += double.Hypot(point.X - previous.X, point.Z - previous.Z);
                        previous = point;
                    }
                    lengths[slot] = Math.Round(lengths[slot], 2);
                }
                distances.Add(lengths);
            }
            rows.Add(new
            {
                world = sector.Name,
                baseLines,
                sectorLines,
                distances
            });
            Console.WriteLine($"PASS {sector.Name} openings and 16 spawn-to-deck routes");
        }
        File.WriteAllText(output, JsonSerializer.Serialize(rows, Json) + "\n");
    }

    private static int[][] SpawnLines(ServerPhysics world)
    {
        var cyan = Enumerable.Range(0, 8).Select(slot => world.Spawn("cyan", slot)).ToArray();
        var amber = Enumerable.Range(0, 8).Select(slot => world.Spawn("amber", slot)).ToArray();
        var incoming = new[] { new int[8], new int[8] };
        for (var c = 0; c < 8; c++)
        {
            for (var a = 0; a < 8; a++)
            {
                var yaw = Math.Atan2(amber[a].Feet.X - cyan[c].Feet.X, amber[a].Feet.Z - cyan[c].Feet.Z);
                cyan[c].Input(0, yaw);
                amber[a].Input(0, Math.Atan2(-Math.Sin(yaw), -Math.Cos(yaw)));
                var visibleFromCyan = cyan[c].PulseReaches(amber[a]);
                var visibleFromAmber = amber[a].PulseReaches(cyan[c]);
                if (visibleFromCyan != visibleFromAmber) throw new InvalidDataException($"Asymmetric spawn sightline: cyan {c}, amber {a}.");
                if (visibleFromCyan)
                    incoming[1][a]++;
                if (visibleFromAmber)
                    incoming[0][c]++;
            }
        }
        return incoming;
    }
}

using System.Text.Json.Nodes;
using System.Text.Json;

internal static class CompetitiveBalance
{
    private static readonly JsonSerializerOptions Json = new(JsonSerializerDefaults.Web) { WriteIndented = true };

    // Accept only the recorded seat changes, solid terrace, gallery drain and locker trap.
    // All other fields, including yaw and the authored paths, must match.
    private static bool SameLayout(string key, byte[] before, byte[] after)
    {
        if (before.SequenceEqual(after)) return true;
        var original = JsonNode.Parse(before);
        bool Move(string team, double fromZ, double x, double z, double fromX = 0, int index = 0)
        {
            var seat = original?["spawns"]?[team]?[index];
            if (seat?["x"]?.GetValue<double>() != fromX || seat["z"]?.GetValue<double>() != fromZ)
                return false;
            seat["x"] = x;
            seat["z"] = z;
            return true;
        }
        bool SolidTerrace()
        {
            if (original?["walkSurfaces"] is not JsonArray surfaces || surfaces.Count < 3) return false;
            var i = 0;
            foreach (var (z, depth, startY, endY) in new[] { (-8, 12, 0, 3), (2, 8, 3, 3), (11, 10, 3, 0) })
            {
                var expected = JsonSerializer.SerializeToNode(new { x = 8, z, width = 4.8, depth, axis = "z", startY, endY });
                if (!JsonNode.DeepEquals(surfaces[i], expected)) return false;
                surfaces[i++]!["blocksPulse"] = true;
            }
            return true;
        }
        bool GalleryDrain()
        {
            if (original?["blocks"] is not JsonArray blocks || blocks.Count != 29) return false;
            blocks.Add(JsonSerializer.SerializeToNode(new {
                id = "gallery-end-cap", kind = "wall", x = -9.925, z = 15.3065, w = .15, d = .213, h = 4.8
            }));
            return true;
        }
        bool LockerTrap()
        {
            if (original?["blocks"] is not JsonArray blocks || blocks.Count != 16) return false;
            blocks.Add(JsonSerializer.SerializeToNode(new {
                id = "locker-drip-trap", kind = "furniture", x = 7.541, z = -17.0075, w = .2, d = .265, h = 1.85
            }));
            return true;
        }
        var known = key switch {
            "saffron-tideworks" => LockerTrap(),
            "reedline-conservatory" => GalleryDrain(),
            "marrakesh" => SolidTerrace(),
            "kiln-arcade" => Move("cyan", -16, 2.25, -16),
            "tokyo" => Move("cyan", -19, 3.6, -18.4),
            "stockholm" => Move("cyan", -19, -12, -19.5, -12, 6) && Move("amber", -14, 10.5, -13, 10, 4),
            "opal-viaduct" => Move("cyan", -20, -5, -19.25),
            "rio-de-janeiro" => Move("cyan", -14, 5.25, -13.5, 1),
            "harbor" => Move("cyan", -8, -2.35, -7.2) && Move("amber", 8, -4.5, 5.6),
            _ => false
        };
        return known && JsonNode.DeepEquals(original, JsonNode.Parse(after));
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

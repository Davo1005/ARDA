using System.Text.Json;

internal static class PlaceRoutes
{
    private sealed record HeightSample(double X, double Z, double Y);
    private sealed record Visit(string Room, string Solid, double[][] Cyan, double[][] Amber, double[][] Walk,
        HeightSample[]? Heights = null, Dictionary<string, double[][]>? SignApproaches = null, string? City = null,
        Dictionary<string, double[][]>? ReverseApproaches = null, string[]? AdditionalSolids = null,
        double[][]? ExitPath = null, double[][]? ReverseExitPath = null);

    internal static void Check(string publication)
    {
        var root = Path.GetFullPath(publication);
        var webRoot = Path.Combine(root, "wwwroot");
        var fixture = File.ReadAllBytes(Path.Combine(AppContext.BaseDirectory, "place-routes.json"));
        var routes = JsonSerializer.Deserialize<Dictionary<string, Visit>>(fixture, new JsonSerializerOptions(JsonSerializerDefaults.Web))!;
        foreach (var (routeId, visit) in routes)
        {
            var city = visit.City ?? routeId;
            var physics = new ServerPhysics(Path.Combine(root, "PrismYard.Server.dll"), webRoot, city);
            using var map = JsonDocument.Parse(File.ReadAllBytes(Path.Combine(webRoot, "assets", "maps", city + ".json")));
            var room = Find("rooms", visit.Room);
            if (!visit.Walk.Any(point => point[0] == room.X && point[1] == room.Z))
            {
                throw new InvalidDataException($"{city}: the walk must visit the center of {visit.Room}.");
            }
            foreach (var id in (visit.AdditionalSolids ?? []).Prepend(visit.Solid))
            {
                var solid = Find("blocks", id);
                if (physics.CanOccupy(solid.X, solid.Z))
                {
                    throw new InvalidDataException($"{city}: players can stand inside {id}.");
                }
            }
            foreach (var sample in visit.Heights ?? [])
            {
                var height = physics.GroundHeight(sample.X, sample.Z);
                if (Math.Abs(height - sample.Y) > 0.001)
                {
                    throw new InvalidDataException($"{city}: expected floor {sample.Y} at ({sample.X}, {sample.Z}), got {height}.");
                }
            }
            Walk("cyan", visit.Cyan);
            Walk("amber", visit.Amber);
            if (visit.SignApproaches is { } signed)
            {
                foreach (var (team, approach) in signed)
                {
                    Walk(team, approach, "signposted approach");
                }
            }

            if (visit.ReverseApproaches is { } reverseApproaches)
            {
                foreach (var (team, approach) in reverseApproaches)
                {
                    Walk(team, approach, "reverse entrance", reverse: true);
                }
            }

            (double X, double Z) Find(string collection, string id)
            {
                var item = map.RootElement.GetProperty(collection).EnumerateArray()
                    .FirstOrDefault(entry => entry.GetProperty("id").GetString() == id);
                if (item.ValueKind == JsonValueKind.Undefined)
                {
                    throw new InvalidDataException($"{city}: missing {id} in {collection}.");
                }
                return (item.GetProperty("x").GetDouble(), item.GetProperty("z").GetDouble());
            }

            void Walk(string team, double[][] approach, string route = "spawn", bool reverse = false)
            {
                var player = physics.Spawn(team);
                var path = reverse ? visit.Walk.Reverse() : visit.Walk;
                var exitPath = (reverse ? visit.ReverseExitPath : visit.ExitPath) ?? [];
                foreach (var point in approach.Concat(path).Concat(exitPath))
                {
                    var stop = new Stop(visit.Room, point[0], physics.GroundHeight(point[0], point[1]), point[1]);
                    RouteCheck.WalkAndStop(player, stop, physics);
                }
                Console.WriteLine($"PASS {city}: {team} {route} through {visit.Room} to street at {player.Feet}");
            }
        }
    }
}

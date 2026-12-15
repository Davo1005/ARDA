using System.Text.Json;

internal static class ResidentialRoutes
{
    private sealed record Route(double[][] Approach, double[][] ThroughHouse, double UpperMetres, ExitRoute? SecondExit);
    private sealed record ExitRoute(double[] Doorway, double[][] AfterUpper);

    internal static void Check(string publication)
    {
        var options = new JsonSerializerOptions(JsonSerializerDefaults.Web);
        var routesPath = Path.Combine(AppContext.BaseDirectory, "residential-routes.json");
        var routes = JsonSerializer.Deserialize<Dictionary<string, Route>>(File.ReadAllText(routesPath), options)!;
        var root = Path.GetFullPath(publication);
        var webRoot = Path.Combine(root, "wwwroot");
        using var catalog = JsonDocument.Parse(File.ReadAllBytes(Path.Combine(webRoot, "assets", "cities.json")));
        var cities = catalog.RootElement.EnumerateObject()
            .Where(city => !city.Value.TryGetProperty("residentialHouse", out var house) || house.GetBoolean())
            .Select(city => city.Name).ToHashSet(StringComparer.Ordinal);
        if (!cities.SetEquals(routes.Keys))
        {
            throw new InvalidDataException("The residential check must cover each city with a furnished house.");
        }
        var failures = new List<string>();
        foreach (var (city, route) in routes)
        {
            var physics = new ServerPhysics(Path.Combine(root, "PrismYard.Server.dll"), webRoot, city);
            try
            {
                using var map = JsonDocument.Parse(File.ReadAllBytes(Path.Combine(webRoot, "assets", "maps", city + ".json")));
                if (map.RootElement.TryGetProperty("districtRoutes", out var districtRoutes) &&
                    districtRoutes.TryGetProperty("residential-house", out var houseWalk))
                {
                    var walker = physics.Spawn();
                    foreach (var waypoint in houseWalk.EnumerateArray())
                    {
                        RouteCheck.WalkAndStop(walker, Stop.Read(waypoint), physics);
                    }
                    Console.WriteLine($"PASS {city}: map-authored residential walk and stair landing");
                }
                CheckReturn(route.ThroughHouse.Reverse().Skip(1).Append(route.Approach[^1]), "main entrance");
                if (route.SecondExit is { } exit)
                {
                    var walk = route.ThroughHouse.Concat(exit.AfterUpper).ToArray();
                    var index = Array.FindIndex(walk, point => point.SequenceEqual(exit.Doorway));
                    if (index <= 0 || index >= walk.Length - 1)
                    {
                        throw new InvalidDataException("The second doorway must lie between the room and the street.");
                    }
                    var door = map.RootElement.GetProperty("doors").EnumerateArray().FirstOrDefault(d =>
                        d.GetProperty("x").GetDouble() == exit.Doorway[0] && d.GetProperty("z").GetDouble() == exit.Doorway[1]);
                    if (door.ValueKind == JsonValueKind.Undefined)
                    {
                        throw new InvalidDataException("The second doorway is missing from the city map.");
                    }
                    // Some maps describe the normal, others the axis of the door's width.
                    var normalAlongX = door.TryGetProperty("normal", out var normal)
                        ? normal[0].GetDouble() != 0 : door.GetProperty("axis").GetString() == "z";
                    var axis = normalAlongX ? 0 : 1;
                    if ((walk[index - 1][axis] - exit.Doorway[axis]) * (walk[index + 1][axis] - exit.Doorway[axis]) >= 0)
                    {
                        throw new InvalidDataException("The second exit route must cross the doorway plane.");
                    }
                    CheckReturn(exit.AfterUpper, "second door to street");
                }
            }
            catch (InvalidDataException error)
            {
                failures.Add($"{city}: {error.Message}");
            }

            void CheckReturn(IEnumerable<double[]> returnPath, string via)
            {
                var player = physics.Spawn();
                foreach (var position in route.Approach.Concat(route.ThroughHouse))
                {
                    Walk(position);
                }
                if (Math.Abs(player.Feet.Y - route.UpperMetres) > .025)
                {
                    throw new InvalidDataException($"Upper floor expected at {route.UpperMetres} m, reached {player.Feet}.");
                }
                foreach (var position in returnPath)
                {
                    Walk(position);
                }
                Console.WriteLine($"PASS {city}: spawn, rooms, {route.UpperMetres} m upper floor, return via {via} at {player.Feet}");

                void Walk(double[] point)
                {
                    var stop = new Stop(city, point[0], physics.GroundHeight(point[0], point[1]), point[1]);
                    RouteCheck.WalkAndStop(player, stop, physics);
                }
            }
        }
        if (failures.Count > 0)
        {
            throw new InvalidDataException(string.Join(Environment.NewLine, failures));
        }
    }
}

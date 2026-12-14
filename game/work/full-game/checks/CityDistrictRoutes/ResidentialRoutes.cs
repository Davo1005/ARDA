using System.Text.Json;

internal static class ResidentialRoutes
{
    private sealed record Route(double[][] Approach, double[][] ThroughHouse, double UpperMetres);

    internal static void Check(string publication)
    {
        var options = new JsonSerializerOptions(JsonSerializerDefaults.Web);
        var routesPath = Path.Combine(AppContext.BaseDirectory, "residential-routes.json");
        var routes = JsonSerializer.Deserialize<Dictionary<string, Route>>(File.ReadAllText(routesPath), options)!;
        var root = Path.GetFullPath(publication);
        var webRoot = Path.Combine(root, "wwwroot");
        using var catalog = JsonDocument.Parse(File.ReadAllBytes(Path.Combine(webRoot, "assets", "cities.json")));
        var cities = catalog.RootElement.EnumerateObject().Select(city => city.Name).ToHashSet(StringComparer.Ordinal);
        if (!cities.SetEquals(routes.Keys))
        {
            throw new InvalidDataException("The residential check must cover each city in the lobby catalog.");
        }
        var failures = new List<string>();
        foreach (var (city, route) in routes)
        {
            var physics = new ServerPhysics(Path.Combine(root, "PrismYard.Server.dll"), webRoot, city);
            var player = physics.Spawn();
            try
            {
                foreach (var position in route.Approach.Concat(route.ThroughHouse))
                {
                    Walk(position);
                }
                if (Math.Abs(player.Feet.Y - route.UpperMetres) > .025)
                {
                    throw new InvalidDataException($"Upper floor expected at {route.UpperMetres} m, reached {player.Feet}.");
                }
                foreach (var position in route.ThroughHouse.Reverse().Skip(1).Append(route.Approach[^1]))
                {
                    Walk(position);
                }
                Console.WriteLine($"PASS {city}: spawn, rooms, {route.UpperMetres} m upper floor, return to street");
            }
            catch (InvalidDataException error)
            {
                failures.Add($"{city}: {error.Message}");
            }

            void Walk(double[] point)
            {
                var stop = new Stop(city, point[0], physics.GroundHeight(point[0], point[1]), point[1]);
                RouteCheck.WalkAndStop(player, stop, physics);
            }
        }
        if (failures.Count > 0)
        {
            throw new InvalidDataException(string.Join(Environment.NewLine, failures));
        }
    }
}

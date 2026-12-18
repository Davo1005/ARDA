using Point = FrontlineRoutes.Point;

internal static class FolioAccess
{
    private static readonly Dictionary<string, (string Name, Point Target)[]> Entrances = new()
    {
        ["cinder-library"] = [
            ("reading hall entry", new(-6, -10)), ("reading hall courtyard exit", new(8, 4)),
            ("bindery south entrance", new(16, 15)), ("bindery west entrance", new(11, 20)),
            ("endpaper court", new(1.7, 23.35)), ("endpaper court north exit", new(1, 29.2))],
        ["harbor"] = [
            ("net shed south door", new(10, -3.6)), ("net shed north door", new(10, 3.6)),
            ("north gangway foot", new(2.42, -7.86)), ("pilot landing tide staff", new(3.05, -13.58)),
            ("pilot landing east return", new(9.21, -13.55))]
    };

    internal static void Check(string publication, string report)
    {
        var server = Path.GetFullPath(Path.Combine(publication, "PrismYard.Server.dll"));
        var webRoot = Path.GetFullPath(Path.Combine(publication, "wwwroot"));
        var trips = new List<object>();
        var openings = new Dictionary<string, List<object>>();
        foreach (var (key, entrances) in Entrances)
        {
            var world = new ServerPhysics(server, webRoot, key);
            trips.AddRange(DispatchAccess.WalkEntrances(world, key, entrances));
            openings[key] = DirectPairs(world, key);
        }
        var depot = new ServerPhysics(server, webRoot, "depot");
        var railTrips = FrontlineRoutes.CheckSwitchyardRails(depot);
        openings["depot"] = DirectPairs(depot, "depot");
        DispatchAccess.WriteReport(report, new
        {
            candidateGeometrySha256 = DispatchAccess.GeometryHash(webRoot), serverSha256 = DispatchAccess.FileHash(server),
            method = "60 Hz return trips from every seat to both reading hall entrances, the bindery, paper court, net shed and pilot landing. Full outer rail traversals from every Switchyard seat and two straight centre rail round trips.",
            outAndBackTrips = trips.Count, switchyardRailTrips = railTrips.Count, trips, railTrips, openings
        });
        Console.WriteLine($"PASS {trips.Count} Folio entrance round trips and {railTrips.Count} Switchyard rail round trips.");
    }

    private static List<object> DirectPairs(ServerPhysics world, string key)
    {
        var pairs = new List<object>();
        for (var cyanSeat = 0; cyanSeat < 8; cyanSeat++)
        for (var amberSeat = 0; amberSeat < 8; amberSeat++)
        {
            var cyan = world.Spawn("cyan", cyanSeat);
            var amber = world.Spawn("amber", amberSeat);
            var a = cyan.Feet;
            var b = amber.Feet;
            cyan.Input(0, Math.Atan2(b.X - a.X, b.Z - a.Z));
            amber.Input(0, Math.Atan2(a.X - b.X, a.Z - b.Z));
            var cyanSeesAmber = cyan.PulseReaches(amber);
            var amberSeesCyan = amber.PulseReaches(cyan);
            if (!cyanSeesAmber && !amberSeesCyan) continue;
            string? signedRoute = null;
            if (a.X == 0 && b.X == 0 && key == "depot" && Math.Max(Math.Abs(a.Z), Math.Abs(b.Z)) <= 13)
                signedRoute = "straight centre rail";
            if (a.X == 0 && b.X == 0 && key == "harbor" && a.Z == -8 && b.Z == 8)
                signedRoute = "north gangway to breakwater mark";
            pairs.Add(new { cyanSeat = cyanSeat + 1, amberSeat = amberSeat + 1,
                cyanFeet = a, amberFeet = b, cyanSeesAmber, amberSeesCyan, signedRoute });
        }
        return pairs;
    }
}

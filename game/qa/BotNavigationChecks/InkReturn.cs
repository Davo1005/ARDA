using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class InkReturn
{
    private static BotPoint Point(JsonElement p) => new(p.GetProperty("x").GetDouble(), p.GetProperty("z").GetDouble());
    private static double Round(double value) => Math.Round(value, 4);

    internal static async Task Write(string publication, string output)
    {
        static string Hash(string file) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(file)));
        var publishedHash = Hash(Path.Combine(publication, "PrismYard.Server.dll"));
        if (Hash(typeof(Player).Assembly.Location) != publishedHash) throw new InvalidDataException("Use the published server DLL.");
        var web = Path.Combine(publication, "wwwroot");
        var mapFile = Path.Combine(web, "assets", "maps", "melbourne.json");
        using var document = JsonDocument.Parse(File.ReadAllBytes(mapFile));
        var world = new WorldCatalog(web).Get("melbourne");
        var mesh = await BotNavigationMesh.Load(world);
        var trips = new List<object>();
        foreach (var team in new[] { "cyan", "amber" })
            foreach (var crouch in new[] { false, true })
                trips.Add(Trip(world, mesh, document.RootElement, team, crouch));
        var report = new { world = world.Key, revision = world.MapRevision, serverSha256 = publishedHash, mapSha256 = Hash(mapFile), tickRate = 60, trips };
        var file = Path.GetFullPath(output);
        Directory.CreateDirectory(Path.GetDirectoryName(file)!);
        File.WriteAllText(file, JsonSerializer.Serialize(report, new JsonSerializerOptions(JsonSerializerDefaults.Web) { WriteIndented = true }) + "\n");
        Console.WriteLine("Ink Junction: four team/stance circuits through signed stops, both deck approaches, ground bypass, tower, street fixtures and archived walks passed.");
    }

    private static object Trip(WorldDefinition world, BotNavigationMesh mesh, JsonElement map, string team, bool crouch)
    {
        var body = new Player("Ink Junction visitor", team);
        body.Respawn(world);
        var spawn = BotPoint.At(body);
        var walker = new PublishedRouteWalker(world, mesh, body, crouch);
        var sector = world.Frontline ?? throw new InvalidDataException("Missing Ink Junction outposts.");
        ArenaBlock Fixture(string id)
        {
            var point = Point(map.GetProperty("blocks").EnumerateArray().Single(b => b.GetProperty("id").GetString() == id));
            return world.Blocks.Single(b => b.X == point.X && b.Z == point.Z);
        }
        var crew = new BotPoint(-5.872,-17.737);
        var stops = new (string Name, BotPoint Point, ArenaBlock Body)[] {
            ("Relay outpost", new(1.55,10.756), sector.Cover[1]),
            ("Van outpost", new(-3.704,-19.933), sector.Cover[0]),
            ("Last edition", crew, sector.Cover[0]),
            ("Print embargo", new(3.108,9.808), sector.Cover[1]),
            ("Printer’s wall", new(1.173,-3.477), sector.Cover[4]),
            ("South tram", new(-16.2,-18.5), Fixture("south-tram")),
            ("Tram flag", new(-21.35,-13.8), Fixture("book-exchange-tram-flag")) };
        if (team == "amber") Array.Reverse(stops);
        var visits = stops.Select(s => walker.Inspect(s.Name, s.Point, s.Body)).ToArray();

        var crossings = new List<object>();
        var heights = new[] { (-6.25,0d), (-3,0), (-1.625,.625), (2,1.25), (5.625,.625), (7,0), (10.25,0) };
        foreach (var reverse in new[] { false, true })
        {
            foreach (var laneX in new[] { 4d, 6.5 })
            {
                var points = reverse ? heights.Reverse().ToArray() : heights;
                walker.Walk(new(laneX,points[0].Item1), approach:true);
                var start = walker.Ticks;
                var trace = new List<object>();
                foreach (var (z, deckHeight) in points)
                {
                    walker.Walk(new(laneX,z));
                    var expected = laneX == 4 ? deckHeight : 0;
                    if (Math.Abs(expected-body.Y) > .002) throw new InvalidDataException($"Unexpected height at {laneX}, {z}: {body.Y}.");
                    trace.Add(new { z, height = Round(body.Y) });
                }
                crossings.Add(new { laneX, reverse, trace, ticks = walker.Ticks-start });
            }
        }
        object SignedView(string name, BotPoint stop, double yaw, bool approach = true)
        {
            walker.Walk(stop, approach);
            var pose = BotPoint.At(body);
            var height = body.Y;
            var start = walker.Ticks;
            var forward = new BotPoint(pose.X + Math.Sin(yaw), pose.Z + Math.Cos(yaw));
            walker.Walk(forward);
            var travelled = pose.Distance(BotPoint.At(body));
            var error = Math.Abs(Math.Atan2(Math.Sin(body.Yaw-yaw), Math.Cos(body.Yaw-yaw)));
            if (Math.Abs(travelled-1) > .003 || error > .003 || Math.Abs(body.Y-height) > .001)
                throw new InvalidDataException($"Lost one-metre signed view at {name}.");
            walker.Walk(pose);
            body.SetMovementInput(0,0,yaw,crouch,false);
            return new { name, pose, height, yaw = body.Yaw, forwardMetres = Round(travelled),
                returnErrorMetres = Round(BotPoint.At(body).Distance(pose)), ticks = walker.Ticks-start };
        }
        var district = SignedView("Broken relay", new(4,10.25), Math.Atan2(3.8-4,-32-10.25));
        var log = new BotPoint(3.108,9.808);
        walker.Walk(log, approach:true);
        var towerPose = new BotPoint(3,17.65);
        var startDetour = walker.Ticks;
        var tower = walker.Inspect("Signal tower",towerPose,Fixture("signal-house"));
        walker.Walk(towerPose);
        var towerView = SignedView("On air",towerPose,0);
        walker.Walk(log, approach:true);
        var detour = new { from = "Print embargo", log, tower, towerView, returnErrorMetres = Round(BotPoint.At(body).Distance(log)),
            ticks = walker.Ticks-startDetour };
        walker.Walk(crew, approach:true);
        var deliveryStart = walker.Ticks;
        var deliveryView = SignedView("Delivery lane", new(-2.75,-23.75), -.25, approach:false);
        walker.Walk(crew);
        var delivery = new { from = "Last edition", crew, view = deliveryView,
            returnErrorMetres = Round(BotPoint.At(body).Distance(crew)), ticks = walker.Ticks-deliveryStart };
        var routes = new List<object>();
        foreach (var route in map.GetProperty("exteriorRoutes").EnumerateArray().Prepend(map.GetProperty("route")))
        {
            var points = route.EnumerateArray().Select(Point).ToArray();
            foreach (var reverse in new[] { false, true })
            {
                var path = reverse ? points.Reverse().ToArray() : points;
                walker.Walk(path[0], approach:true);
                var start = walker.Ticks;
                foreach (var p in path.Skip(1)) walker.Walk(p);
                routes.Add(new { waypoints = path.Length, reverse, ticks = walker.Ticks-start });
            }
        }
        walker.Walk(spawn, approach:true);
        return new { team, crouch, spawn, visits, crossings, district, detour, delivery, routes,
            walker.Replans, totalTicks = walker.Ticks, totalMetres = Round(walker.Metres), spawnReturnErrorMetres = Round(BotPoint.At(body).Distance(spawn)) };
    }
}

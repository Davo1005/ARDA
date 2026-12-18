using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class FerryReturn
{
    private const double Tolerance = .008;
    private const int Rate = 60;

    internal static async Task Write(string publication, string routeFixture, string output)
    {
        static string Hash(string file) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(file)));
        var web = Path.Combine(Path.GetFullPath(publication), "wwwroot");
        var serverHash = Hash(Path.Combine(publication, "PrismYard.Server.dll"));
        if (Hash(typeof(Player).Assembly.Location) != serverHash)
            throw new InvalidDataException("Use the server assembly from the selected publication.");
        using var fixture = JsonDocument.Parse(File.ReadAllBytes(routeFixture));
        var dock = fixture.RootElement.GetProperty("stockholm-ferry").GetProperty("walk").EnumerateArray()
            .Select(p => new BotPoint(p[0].GetDouble(), p[1].GetDouble())).Prepend(new(-10, -21.8)).ToArray();
        var world = new WorldCatalog(web).Get("stockholm");
        var mesh = await BotNavigationMesh.Load(world);
        var trips = new List<object>();
        foreach (var team in new[] { "cyan", "amber" })
        foreach (var crouch in new[] { false, true })
            trips.Add(Trip(world, mesh, team, crouch, dock));
        var report = new { world = world.Key, revision = world.MapRevision, serverSha256 = serverHash,
            layoutSha256 = Hash(Path.Combine(web, "assets", "frontlines.json")), routeFixtureSha256 = Hash(routeFixture),
            tickRate = Rate, method = "Grounded movement from the first team seat. Approach using the navigation mesh. Walk each ramp and both ground returns, inspect both signed views of the receiver and nursery, then walk the dock fixture in both directions and return to spawn. Tick counts include slowing at scripted waypoints.", trips };
        var file = Path.GetFullPath(output);
        Directory.CreateDirectory(Path.GetDirectoryName(file)!);
        File.WriteAllText(file, JsonSerializer.Serialize(report, new JsonSerializerOptions(JsonSerializerDefaults.Web) { WriteIndented = true }) + "\n");
        Console.WriteLine($"Rime Ferry: {trips.Count} standing/crouched team circuits, eight raised crossings, eight ground returns and eight directed dock walks passed.");
    }

    private static object Trip(WorldDefinition world, BotNavigationMesh mesh, string team, bool crouch, BotPoint[] dock)
    {
        var visitor = new Player("Ferry visitor", team);
        visitor.Respawn(world);
        var spawn = BotPoint.At(visitor);
        var ticks = 0;
        var maxError = 0d;

        void Walk(BotPoint target, bool flat = false)
        {
            for (var step = 0; step < 2400; step++)
            {
                var current = BotPoint.At(visitor);
                var distance = current.Distance(target);
                if (distance <= Tolerance)
                {
                    maxError = Math.Max(maxError, distance);
                    return;
                }
                visitor.SetMovementInput(Math.Min(1, distance * 2), 0,
                    Math.Atan2(target.X - current.X, target.Z - current.Z), crouch, false);
                visitor.Move(1d / Rate, world);
                ticks++;
                if (!visitor.Grounded || visitor.Crouching != crouch || !world.CanOccupy(visitor.X, visitor.Z) ||
                    Math.Abs(visitor.Y - world.GroundHeight(visitor.X, visitor.Z)) > .01 || (flat && Math.Abs(visitor.Y) > .001))
                    throw new InvalidDataException($"{team} left the intended surface on the way to {target}.");
            }
            throw new InvalidDataException($"{team} ({(crouch ? "crouched" : "standing")}) stopped at {BotPoint.At(visitor)} before {target}.");
        }

        void Approach(BotPoint target)
        {
            var path = mesh.Plan(BotPoint.At(visitor), target, new HashSet<int>());
            if (path.Count == 0) throw new InvalidDataException($"No approach to {target}.");
            foreach (var cell in path) Walk(mesh.Point(cell));
            Walk(target);
        }

        object Inspect(string name, BotPoint pose, ArenaBlock body)
        {
            Approach(pose);
            var dx = body.X - visitor.X;
            var dz = body.Z - visitor.Z;
            var length = double.Hypot(dx, dz);
            dx /= length;
            dz /= length;
            var expected = Arena.PulseBlockEntry(visitor.X, visitor.Z, dx, dz, length, body);
            var contact = world.TracePulse(visitor.X, visitor.TorsoY, visitor.Z, dx, dz, 0, length);
            if (expected == null || contact == null || Math.Abs(contact.Value.Distance - expected.Value) > .001)
                throw new InvalidDataException($"The {name} is hidden at its signed stop.");
            var from = BotPoint.At(visitor);
            Walk(new(from.X + dx, from.Z + dz), flat: true);
            var step = from.Distance(BotPoint.At(visitor));
            if (Math.Abs(step - 1) > Tolerance) throw new InvalidDataException($"The {name} approach is blocked.");
            return new { name, x = pose.X, z = pose.Z, firstHitMetres = Math.Round(contact.Value.Distance, 3), forwardMetres = Math.Round(step, 3) };
        }

        var sector = world.Frontline ?? throw new InvalidDataException("Rime Ferry is missing its two-ramp landing.");
        var deck = sector.WalkSurfaces.Single(s => s.StartY == s.EndY);
        // The north edge meets the canal. The signed quay and farther ground line share the southern corridor.
        var west = new BotPoint(-5.25, -20.9);
        var east = new BotPoint(3.75, -20.9);
        var entry = team == "cyan" ? west : east;
        var exit = team == "cyan" ? east : west;
        Approach(entry);
        var crossings = new List<object>();
        foreach (var bypassZ in new[] { -22.25, -23.5 })
        {
            var start = ticks;
            Walk(new(deck.X, deck.Z));
            var peak = visitor.Y;
            if (Math.Abs(peak - 1.1) > .001) throw new InvalidDataException("The raised stop has lost its signed height.");
            Walk(exit);
            var over = ticks - start;
            Walk(new(exit.X, bypassZ), flat: true);
            Walk(new(entry.X, bypassZ), flat: true);
            Walk(entry, flat: true);
            crossings.Add(new { bypassZ, deckHeight = peak, crossingTicks = over, bypassTicks = ticks - start - over });
        }
        var outposts = new[]
        {
            Inspect("Brick lane receiver", new(5.661, -4.914), sector.Cover[1]),
            Inspect("Sluice lock machine stop", new(13.507, -9.55), sector.Cover[1]),
            Inspect("Dock nursery crew stop", new(-22.337, -10.661), sector.Cover[0]),
            Inspect("Dock nursery outpost", new(-24.433, -12.296), sector.Cover[0])
        };
        Approach(dock[0]);
        var dockStart = ticks;
        foreach (var point in dock.Skip(1)) Walk(point, flat: true);
        var outwardTicks = ticks - dockStart;
        foreach (var point in dock.Reverse().Skip(1)) Walk(point, flat: true);
        var returnTicks = ticks - dockStart - outwardTicks;
        Approach(spawn);
        return new { team, crouch, spawn, crossings, outposts, signedDockWaypoints = dock.Length,
            outwardTicks, returnTicks, totalTicks = ticks, largestArrivalErrorMetres = Math.Round(maxError, 4),
            spawnReturnErrorMetres = Math.Round(BotPoint.At(visitor).Distance(spawn), 4) };
    }
}

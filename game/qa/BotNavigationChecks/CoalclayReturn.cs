using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class CoalclayReturn
{
    private static double Round(double value) => Math.Round(value, 4);
    private static BotPoint Point(JsonElement point) => new(point.GetProperty("x").GetDouble(), point.GetProperty("z").GetDouble());

    internal static async Task Write(string publication, string output)
    {
        static string Hash(string path) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
        var root = Path.GetFullPath(publication);
        var server = Hash(Path.Combine(root, "PrismYard.Server.dll"));
        if (Hash(typeof(Player).Assembly.Location) != server) throw new InvalidDataException("Use the published server DLL.");
        var web = Path.Combine(root, "wwwroot");
        var mapFile = Path.Combine(web, "assets", "maps", "gyumri.json");
        using var json = JsonDocument.Parse(File.ReadAllBytes(mapFile));
        var map = json.RootElement;
        var world = new WorldCatalog(web).Get("gyumri");
        var mesh = await BotNavigationMesh.Load(world);
        var trips = new List<object>();
        var spawns = new List<object>();
        foreach (var team in new[] { "cyan", "amber" })
        {
            for (var slot = 0; slot < 8; slot++)
            {
                var seat = new Player("Seat check", team, slot: slot);
                seat.Respawn(world);
                var pose = BotPoint.At(seat);
                if (pose.Distance(Point(map.GetProperty("spawns").GetProperty(team)[slot])) > .001 ||
                    !world.CanOccupy(seat.X, seat.Z) || !seat.Grounded)
                    throw new InvalidDataException($"{team} seat {slot + 1} is blocked or moved.");
                spawns.Add(new { team, seat = slot + 1, pose });
            }
            foreach (var crouch in new[] { false, true }) trips.Add(Trip(world, mesh, map, team, crouch));
        }
        var report = new { world = world.Key, revision = world.MapRevision, serverSha256 = server, mapSha256 = Hash(mapFile),
            tickRate = 60, spawns, trips };
        var file = Path.GetFullPath(output);
        Directory.CreateDirectory(Path.GetDirectoryName(file)!);
        File.WriteAllText(file, JsonSerializer.Serialize(report, new JsonSerializerOptions(JsonSerializerDefaults.Web) { WriteIndented = true }) + "\n");
        Console.WriteLine("Coalclay: 16 clear spawns, four team/stance circuits, crossings, signed outpost approaches, doors and archived routes passed.");
    }

    internal static object Trip(WorldDefinition world, BotNavigationMesh mesh, JsonElement map, string team, bool crouch,
        bool originalCellTargets = false)
    {
        var body = new Player("Coalclay visitor", team);
        body.Respawn(world);
        var spawn = BotPoint.At(body);
        var reverse = team == "amber";
        var sector = world.Frontline ?? throw new InvalidDataException("Missing Coalclay outposts.");
        var walker = new PublishedRouteWalker(world, mesh, body, crouch, originalCellTargets);
        var outposts = new[] {
            walker.Inspect("Mended jar crew stop", new(-24.982,-22.459), sector.Cover[0]),
            walker.Inspect("Van outpost", new(-25.33,-19.032), sector.Cover[0]),
            walker.Inspect("Street charger cover", new(16.091,8.353), sector.Cover[1]),
            walker.Inspect("Charge bank", new(10.875,7.953), sector.Cover[1]),
            walker.Inspect("Power diversion machine log", new(12.726,7.922), sector.Cover[1]) };

        var west = new BotPoint(12.7,-23);
        var east = new BotPoint(23.3,-23);
        walker.Walk(reverse ? east : west, approach: true);
        var entry = BotPoint.At(body);
        var startCrossing = walker.Ticks;
        walker.Walk(new(18,-23));
        if (Math.Abs(body.Y - 1.4) > .001) throw new InvalidDataException("Deck centre moved.");
        walker.Walk(new(16.78,-23));
        var viewpoint = BotPoint.At(body);
        var height = body.Y;
        const double heading = 1.577;
        body.SetMovementInput(0,0,heading,crouch,false);
        if (Math.Abs(height-1.4) > .001 || body.Yaw != heading) throw new InvalidDataException("Cold kilns deck view moved.");
        // Centres of the three east-facing view targets in the published winter
        // kilns artwork. Project from the real player eye, including crouch.
        var kilnShutters = new List<object>();
        var eye = height + 1.33 - body.StanceLowering;
        foreach (var kiln in new[] { -12d, -4d, 7d })
        {
            var targetX = world.HalfSize + 17 - .32 * .88;
            var targetZ = -21 + kiln * .88;
            var targetY = (.21 + 2.73 / 2) * .88;
            var dx = targetX - body.X;
            var dz = targetZ - body.Z;
            var depth = dx * Math.Sin(heading) + dz * Math.Cos(heading);
            var screenX = 400 + 562.5 * (dx * Math.Cos(heading) - dz * Math.Sin(heading)) / depth;
            var screenY = 225 - 562.5 * (targetY - eye) / depth;
            var zoomX = 400 + 2 * (screenX - 400);
            var zoomY = 225 + 2 * (screenY - 225);
            if (depth <= 0 || zoomX is < 0 or >= 800 || zoomY is < 0 or >= 450)
                throw new InvalidDataException("A kiln shutter falls outside the 2Ã— Cold kilns view.");
            kilnShutters.Add(new { targetX, targetY, targetZ, screenX = Round(screenX), screenY = Round(screenY),
                zoomX = Round(zoomX), zoomY = Round(zoomY) });
        }
        walker.Walk(new(viewpoint.X+Math.Sin(heading), viewpoint.Z+Math.Cos(heading)));
        var forward = viewpoint.Distance(BotPoint.At(body));
        if (Math.Abs(forward-1)>.003 || Math.Abs(body.Y-height)>.001) throw new InvalidDataException("Cold kilns step left the deck.");
        walker.Walk(viewpoint);
        walker.Walk(reverse ? west : east);
        if (Math.Abs(body.Y)>.001) throw new InvalidDataException("Did not exit the opposite ramp.");
        var crossing = new { entry, viewpoint, height, yaw = heading, eye, kilnShutters,
            forwardMetres = Round(forward), exit = BotPoint.At(body), ticks = walker.Ticks-startCrossing };

        var doors = new List<object>();
        foreach (var door in map.GetProperty("doors").EnumerateArray())
        {
            var p = Point(door);
            var zNormal = door.GetProperty("axis").GetString() == "x";
            var offset = reverse ? -.65 : .65;
            var inX = zNormal ? 0 : offset;
            var inZ = zNormal ? offset : 0;
            walker.Walk(new(p.X-inX,p.Z-inZ), approach: true);
            var start = BotPoint.At(body);
            walker.Walk(p);
            walker.Walk(new(p.X+inX,p.Z+inZ));
            doors.Add(new { id = door.GetProperty("id").GetString(), centre = p, metres = Round(start.Distance(BotPoint.At(body))) });
        }
        var rooms = new List<object>();
        foreach (var room in world.Rooms)
        {
            // The wheelwright marker is close to the yard's front wall.
            // Enter via the authored arch before turning toward the workbench.
            if (room.Id == "wheelwrights-yard")
            {
                var gate = Point(map.GetProperty("doors").EnumerateArray()
                    .Single(d => d.GetProperty("id").GetString() == "wheelwright-arch-gate"));
                walker.Walk(new(gate.X,gate.Z-.8), approach: true);
                walker.Walk(gate);
                walker.Walk(new(gate.X,room.Z));
            }
            walker.Walk(new(room.X,room.Z), approach: room.Id != "wheelwrights-yard");
            rooms.Add(new { room.Id, pose = BotPoint.At(body) });
        }
        var routes = new List<object>();
        foreach (var route in map.GetProperty("exteriorRoutes").EnumerateArray().Prepend(map.GetProperty("route")))
        {
            var points = route.EnumerateArray().Select(Point).ToArray();
            if (reverse) Array.Reverse(points);
            walker.Walk(points[0], approach: true);
            var start = walker.Ticks;
            foreach (var p in points.Skip(1)) walker.Walk(p);
            routes.Add(new { waypoints = points.Length, reverse, ticks = walker.Ticks-start });
        }
        walker.Walk(spawn, approach: true);
        return new { team, crouch, spawn, outposts, crossing, doors, rooms, routes, replans = walker.Replans, totalTicks = walker.Ticks,
            totalMetres = Round(walker.Metres), spawnReturnErrorMetres = Round(BotPoint.At(body).Distance(spawn)) };
    }
}

internal sealed class PublishedRouteWalker(WorldDefinition world, BotNavigationMesh mesh, Player body, bool crouch,
    bool originalCellTargets = false)
{
    internal int Ticks { get; private set; }
    internal double Metres { get; private set; }
    internal List<object> Replans { get; } = [];

    internal void Walk(BotPoint goal, bool approach = false)
    {
        // The scripted walker stops at every cell, unlike BotRoute's continuous
        // steering. Replan once around a stalled intermediate cell. The signed
        // endpoints, archived routes, doorways and deck never take a detour.
        if (approach && BotPoint.At(body).Distance(goal) > .002)
        {
            int avoid = -1;
            for (int attempt = 0; attempt < 2; attempt++)
            {
                var cells = mesh.Plan(BotPoint.At(body), goal, new HashSet<int>(), avoid);
                if (cells.Count == 0) throw new InvalidDataException($"No {body.Team} route to {goal}.");
                int blocked = -1;
                foreach (var cell in cells)
                {
                    var waypoint = mesh.Point(cell);
                    if (!originalCellTargets) waypoint = CoalclayTurn.ClearanceTarget(world, mesh, BotPoint.At(body), waypoint);
                    if (StepTo(waypoint)) continue;
                    blocked = cell;
                    break;
                }
                if (blocked == -1) break;
                if (attempt == 1) throw new InvalidDataException($"Failed to replan toward {goal}.");
                avoid = blocked;
                Replans.Add(new { at = BotPoint.At(body), waypoint = mesh.Point(blocked), goal });
            }
        }
        if (!StepTo(goal)) throw new InvalidDataException($"Blocked at {BotPoint.At(body)} before {goal}.");
    }

    bool StepTo(BotPoint stop)
    {
        var idle = 0;
        for (var i = 0; i < 1500; i++)
        {
            var from = BotPoint.At(body);
            var left = from.Distance(stop);
            if (left <= .002) return true;
            body.SetMovementInput(Math.Min(1, left), 0, Math.Atan2(stop.X-from.X, stop.Z-from.Z), crouch, false);
            body.Move(1d / 60, world);
            Ticks++;
            var step = from.Distance(BotPoint.At(body));
            Metres += step;
            if (!body.Grounded || body.Crouching != crouch || !world.CanOccupy(body.X, body.Z) ||
                Math.Abs(body.Y-world.GroundHeight(body.X, body.Z)) > .001)
                throw new InvalidDataException($"Invalid movement at {BotPoint.At(body)}.");
            idle = step < 1e-7 ? idle + 1 : 0;
            if (idle >= 30) return false;
        }
        return false;
    }
    internal object Inspect(string name, BotPoint stop, ArenaBlock target)
    {
        var start = Ticks;
        Walk(stop, approach: true);
        var pose = BotPoint.At(body);
        var length = pose.Distance(new(target.X,target.Z));
        var dx = (target.X-body.X)/length;
        var dz = (target.Z-body.Z)/length;
        var face = Arena.PulseBlockEntry(body.X, body.Z, dx, dz, length, target);
        var hit = world.TracePulse(body.X, body.TorsoY, body.Z, dx, dz, 0, length);
        if (face == null || hit == null || Math.Abs(hit.Value.Distance-face.Value) > .001)
            throw new InvalidDataException($"Lost direct sight to {name}.");
        Walk(new(pose.X+dx,pose.Z+dz));
        var forward = pose.Distance(BotPoint.At(body));
        if (Math.Abs(forward-1) > .003) throw new InvalidDataException($"{name} approach is blocked.");
        return new { name, stop, pose, firstHitMetres = Math.Round(hit.Value.Distance, 4), forwardMetres = Math.Round(forward, 4), ticks = Ticks-start };
    }
}

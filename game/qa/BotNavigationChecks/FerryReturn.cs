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
            tickRate = Rate, method = "Grounded movement from the first team seat. Walk each ramp and both ground returns, inspect the receiver and nursery, walk the dock in both directions and return to spawn. Then approach Winter ferry, walk directly to Both banks, advance and backpedal one metre at its signed yaw, and return via Winter ferry to spawn. Sight uses eye-to-fitting segments against server solids and ramp heights. The separate pulse trace includes the canal movement barrier. Tick counts include slowing at waypoints.", trips };
        var file = Path.GetFullPath(output);
        Directory.CreateDirectory(Path.GetDirectoryName(file)!);
        File.WriteAllText(file, JsonSerializer.Serialize(report, new JsonSerializerOptions(JsonSerializerDefaults.Web) { WriteIndented = true }) + "\n");
        Console.WriteLine($"Rime Ferry: {trips.Count} standing/crouched team circuits, eight raised crossings, eight ground returns, eight directed dock walks and four market-bend returns passed.");
    }

    private static object Trip(WorldDefinition world, BotNavigationMesh mesh, string team, bool crouch, BotPoint[] dock)
    {
        var visitor = new Player("Ferry visitor", team);
        visitor.Respawn(world);
        var spawn = BotPoint.At(visitor);
        var ticks = 0;
        var maxError = 0d;

        void Walk(BotPoint target, bool flat = false, double? fixedYaw = null, bool backward = false, bool precise = false)
        {
            for (var step = 0; step < 2400; step++)
            {
                var current = BotPoint.At(visitor);
                var distance = current.Distance(target);
                var measuredStep = precise || fixedYaw.HasValue;
                if (distance <= (measuredStep ? .0005 : Tolerance))
                {
                    maxError = Math.Max(maxError, distance);
                    return;
                }
                var yaw = fixedYaw ?? Math.Atan2(target.X - current.X, target.Z - current.Z);
                var speed = measuredStep ? Math.Min(.35, distance * .6) : Math.Min(1, distance * 2);
                visitor.SetMovementInput(backward ? -speed : speed, 0, yaw, crouch, false);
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
        const double bendYaw = 1.77092;
        var crew = new BotPoint(-22.337, -10.661);
        var bend = new BotPoint(-22.5, -9);
        var startDetour = ticks;
        Approach(crew);
        var crewStart = BotPoint.At(visitor);
        var crewTick = ticks;
        var contactsBefore = visitor.WallContactSequence;
        Walk(bend, flat: true, precise: true);
        visitor.SetMovementInput(0, 0, bendYaw, crouch, false);
        for (var i = 0; i < 12; i++)
        {
            visitor.Move(1d / Rate, world);
            ticks++;
        }
        var atBend = BotPoint.At(visitor);
        var bendTick = ticks;
        object[] Views() =>
        [
            Sight(world, visitor, "Nursery tray", sector.Cover[0], -.21 * sector.Cover[0].D, .65),
            Sight(world, visitor, "Ferry receiver bars", sector.Cover[1], 0, .735)
        ];
        var bendSight = Views();
        var (sin, cos) = Math.SinCos(bendYaw);
        Walk(new(atBend.X + sin, atBend.Z + cos), flat: true, fixedYaw: bendYaw);
        var advanced = BotPoint.At(visitor);
        var advanceTick = ticks;
        var stepSight = Views();
        Walk(atBend, flat: true, fixedYaw: bendYaw, backward: true);
        var returned = BotPoint.At(visitor);
        var backTick = ticks;
        var advance = atBend.Distance(advanced);
        var retreat = advanced.Distance(returned);
        if (Math.Abs(advance - 1) > .0011 || Math.Abs(retreat - 1) > .0011 ||
            atBend.Distance(bend) > .001 || returned.Distance(bend) > .0011 || visitor.Yaw != bendYaw)
            throw new InvalidDataException($"{team} failed the signed step: outbound {advance:F5}, back {retreat:F5}, bend error {returned.Distance(bend):F5}, yaw {visitor.Yaw:F5}, start {atBend}.");
        Walk(crew, flat: true, precise: true);
        var crewReturn = BotPoint.At(visitor);
        var crewReturnTick = ticks;
        var wallContacts = visitor.WallContactSequence - contactsBefore;
        if (wallContacts != 0) throw new InvalidDataException($"{team} contacted a wall between Winter ferry and Both banks.");
        Approach(spawn);
        var bothBanks = new { crew, bend, yaw = bendYaw, crewStart, atBend, advanced, returned, crewReturn,
            forwardMetres = Math.Round(advance, 4), backwardMetres = Math.Round(retreat, 4), wallContacts,
            crewApproachTicks = crewTick - startDetour, directWalkTicks = bendTick - crewTick,
            forwardTicks = advanceTick - bendTick, backwardTicks = backTick - advanceTick,
            crewReturnTicks = crewReturnTick - backTick, spawnReturnTicks = ticks - crewReturnTick,
            bendSight, stepSight };
        return new { team, crouch, spawn, crossings, outposts, signedDockWaypoints = dock.Length, bothBanks,
            outwardTicks, returnTicks, totalTicks = ticks, largestArrivalErrorMetres = Math.Round(maxError, 4),
            spawnReturnErrorMetres = Math.Round(BotPoint.At(visitor).Distance(spawn), 4) };
    }

    private static object Sight(WorldDefinition world, Player viewer, string name, ArenaBlock body,
        double targetZOffset, double heightFraction)
    {
        var x = viewer.X;
        var z = viewer.Z;
        var eyeY = viewer.Y + 1.33 - viewer.StanceLowering;
        var targetZ = body.Z + targetZOffset;
        var targetY = body.H * heightFraction;
        var distance = double.Hypot(body.X - x, targetZ - z);
        var dx = (body.X - x) / distance;
        var dz = (targetZ - z) / distance;
        var slope = (targetY - eyeY) / distance;
        var toFace = Arena.PulseBlockEntry(x, z, dx, dz, distance, body)
            ?? throw new InvalidDataException($"Sight missed the {name} footprint.");
        foreach (var block in world.Blocks)
        {
            if (block == body) continue;
            double entry = 0, exit = toFace;
            if (Arena.ClipToAxis(x, dx, block.X - block.W / 2, block.X + block.W / 2, ref entry, ref exit) &&
                Arena.ClipToAxis(z, dz, block.Z - block.D / 2, block.Z + block.D / 2, ref entry, ref exit) &&
                Arena.ClipToAxis(eyeY, slope, 0, block.H, ref entry, ref exit))
                throw new InvalidDataException($"{name} hidden by solid at ({block.X},{block.Z}) from ({x},{z}).");
        }
        foreach (var surface in world.WalkSurfaces)
        {
            double entry = 0, exit = toFace;
            if (!Arena.ClipToAxis(x, dx, surface.X - surface.Width / 2, surface.X + surface.Width / 2, ref entry, ref exit) ||
                !Arena.ClipToAxis(z, dz, surface.Z - surface.Depth / 2, surface.Z + surface.Depth / 2, ref entry, ref exit))
                continue;
            double Clearance(double t) => eyeY + t * slope - surface.HeightAt(x + t * dx, z + t * dz);
            if (Math.Min(Clearance(entry), Clearance(exit)) <= 0)
                throw new InvalidDataException($"{name} hidden by a walking surface from ({x},{z}).");
        }
        var headingOffset = Math.IEEERemainder(Math.Atan2(dx, dz) - viewer.Yaw, 2 * Math.PI);
        if (Math.Abs(headingOffset) >= Math.Atan(400d / 562.5))
            throw new InvalidDataException($"{name} leaves the normal 800 by 450 view at the signed heading.");
        var pulse = world.TracePulse(x, eyeY, z, dx, dz, slope, distance);
        var firstPulseBlock = pulse is { } impact ? world.Blocks.FirstOrDefault(block =>
            Arena.PulseBlockEntry(x, z, dx, dz, distance, block) is { } entry &&
            Math.Abs(entry - impact.Distance) < .001) : null;
        return new { name, eyeY, targetX = body.X, targetZ, targetY, firstVisibleSolidMetres = Math.Round(toFace, 4),
            horizontalOffsetRad = Math.Round(headingOffset, 4), insideDoubleZoom = Math.Abs(headingOffset) < Math.Atan(400d / 1125),
            firstPulseContactMetres = pulse is { } hit ? Math.Round(hit.Distance, 4) : (double?)null, firstPulseBlock };
    }
}

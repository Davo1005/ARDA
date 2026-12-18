using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class OpalReturn
{
    private const int Rate = 60;
    private const double Step = 1d / Rate;
    private const double Arrival = .001;
    private readonly record struct Edge(int Tick, double X, bool Visible);

    internal static async Task Write(string publication, string output)
    {
        string Hash(string path) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
        var root = Path.GetFullPath(publication);
        var server = Hash(Path.Combine(root, "PrismYard.Server.dll"));
        if (server != Hash(typeof(Player).Assembly.Location))
            throw new InvalidDataException("Run this check with the server DLL from the selected publication.");
        var web = Path.Combine(root, "wwwroot");
        var world = new WorldCatalog(web).Get("opal-viaduct");
        var mesh = await BotNavigationMesh.Load(world);
        var lanes = new List<object>();
        var crossings = new List<object>();
        var vanApproaches = new List<object>();
        foreach (var team in new[] { "cyan", "amber" })
        foreach (var crouch in new[] { false, true })
        {
            if (!crouch) vanApproaches.Add(SurveyVan(world, team));
            foreach (var lane in new[] { 0d, 10d })
                lanes.Add(GroundReturn(world, mesh, team, crouch, lane));
            foreach (var observerCrouches in new[] { false, true })
                crossings.Add(CrossCabinet(world, mesh, team, crouch, observerCrouches));
        }
        var report = new
        {
            world = world.Key, revision = world.MapRevision, serverSha256 = server,
            layoutSha256 = Hash(Path.Combine(web, "assets", "frontlines.json")), tickRate = Rate,
            method = "Real seat-one spawns and grounded inputs. At each sample, aim both ways and compare bot torso visibility with an authoritative pulse. Each one-second hold switches stance for its middle 20 ticks. Coordinates are in metres. Approach times include easing into each stop.",
            lanes, crossings, vanApproaches
        };
        var file = Path.GetFullPath(output);
        Directory.CreateDirectory(Path.GetDirectoryName(file)!);
        File.WriteAllText(file, JsonSerializer.Serialize(report, new JsonSerializerOptions(JsonSerializerDefaults.Web) { WriteIndented = true }) + "\n");
        Console.WriteLine($"Opal Viaduct: {lanes.Count} signed returns and {crossings.Count} cabinet crossings passed.");
    }

    private static (Player Mover, Player Observer) Spawn(WorldDefinition world, string team)
    {
        var mover = new Player("Walker", team);
        var observer = new Player("Lookout", team == "cyan" ? "amber" : "cyan");
        mover.Respawn(world);
        observer.Respawn(world);
        return (mover, observer);
    }

    // Ease into each mark so natural braking finishes inside the one-millimetre tolerance.
    private static int Walk(WorldDefinition world, Player body, double x, double z, bool crouch, Action? sample = null)
    {
        for (var tick = 0; tick < 2400; tick++)
        {
            var dx = x - body.X;
            var dz = z - body.Z;
            var distance = Math.Sqrt(dx * dx + dz * dz);
            if (distance <= Arrival) return tick;
            var yaw = Math.Atan2(dx, dz);
            body.SetMovementInput(Math.Min(1, distance * 2), 0, yaw, crouch, false);
            body.Move(Step, world);
            CheckFloor(world, body);
            sample?.Invoke();
        }
        throw new InvalidDataException($"{body.Team} could not reach ({x}, {z}).");
    }

    private static void CheckFloor(WorldDefinition world, Player body)
    {
        if (!body.Grounded || Math.Abs(body.Y) > Arrival || !world.CanOccupy(body.X, body.Z))
            throw new InvalidDataException($"{body.Team} left the ground at ({body.X}, {body.Z}).");
    }

    private static bool CanSee(WorldDefinition world, BotNavigationMesh mesh, Player from, Player to)
    {
        from.SetMovementInput(0, 0, Math.Atan2(to.X - from.X, to.Z - from.Z), from.Crouching, false);
        var sight = mesh.Visible(BotPoint.At(from), BotPoint.At(to), from.TorsoY, to.TorsoY);
        if (world.PulseReaches(from, to) != sight)
            throw new InvalidDataException($"Bot sight and aimed pulse disagree at ({from.X}, {from.Z}) to ({to.X}, {to.Z}).");
        return sight;
    }

    private static bool Mutual(WorldDefinition world, BotNavigationMesh mesh, Player mover, Player observer)
    {
        var outward = CanSee(world, mesh, mover, observer);
        if (CanSee(world, mesh, observer, mover) != outward)
            throw new InvalidDataException("The reciprocal sight checks disagree.");
        return outward;
    }

    private static void Rest(WorldDefinition world, Player body, bool crouch)
    {
        body.SetMovementInput(0, 0, body.Yaw, crouch, false);
        body.Move(Step, world);
        CheckFloor(world, body);
    }

    private static void Hold(WorldDefinition world, Player body, bool crouch, Action sample)
    {
        var start = BotPoint.At(body);
        for (var tick = 0; tick < Rate; tick++)
        {
            var stance = tick is >= 20 and < 40 ? !crouch : crouch;
            Rest(world, body, stance);
            if (BotPoint.At(body).Distance(start) > Arrival || body.Crouching != stance)
                throw new InvalidDataException("The stopped player drifted or changed stance.");
            sample();
        }
    }

    private static object GroundReturn(WorldDefinition world, BotNavigationMesh mesh, string team, bool crouch, double lane)
    {
        var (mover, lookout) = Spawn(world, team);
        var start = mover.Z;
        var finish = lookout.Z;
        Walk(world, lookout, lane, finish, crouch);
        var visible = 0;
        void SeeAcrossLane()
        {
            Rest(world, lookout, crouch);
            if (!Mutual(world, mesh, mover, lookout))
                throw new InvalidDataException($"The clear passage at x={lane} is screened.");
            visible++;
        }
        int Leg(double end)
        {
            var ticks = Walk(world, mover, lane, mover.Z, crouch);
            ticks += Walk(world, mover, lane, -6, crouch, SeeAcrossLane);
            Hold(world, mover, crouch, SeeAcrossLane);
            ticks += Walk(world, mover, lane, end, crouch, SeeAcrossLane);
            return ticks + Walk(world, mover, 0, end, crouch) + Rate;
        }
        var outwardTicks = Leg(finish);
        var returnTicks = Leg(start);
        // Porter reference times include braking and the one-second hold on each leg.
        var expected = (lane, crouch) switch { (0, false) => 540, (0, true) => 964, (_, false) => 820, _ => 1468 };
        if (outwardTicks != expected || returnTicks != expected)
            throw new InvalidDataException($"Ground arrival changed on {team}, x={lane}: {outwardTicks}/{returnTicks}, expected {expected}.");
        return new { team, laneX = lane, crouch, outwardTicks, returnTicks, reciprocalVisibleSamples = visible };
    }

    private static object SurveyVan(WorldDefinition world, string team)
    {
        var (visitor, _) = Spawn(world, team);
        // The northern approach uses the east pier return before joining the signed van viewpoint.
        if (team == "amber")
        {
            Walk(world, visitor, 10, 20, false);
            Walk(world, visitor, 10, -20, false);
        }
        const double x = -8.861, z = -17.25, yaw = -.261799;
        Walk(world, visitor, x, -20, false);
        Walk(world, visitor, x, z, false);
        var (dx, dz) = Math.SinCos(yaw);
        var van = world.Frontline!.Cover[0];
        var expected = Arena.PulseBlockEntry(visitor.X, visitor.Z, dx, dz, 8, van);
        var hit = world.TracePulse(visitor.X, visitor.TorsoY, visitor.Z, dx, dz, 0, 8);
        if (expected is null || hit is null || Math.Abs(hit.Value.Distance - expected.Value) > Arrival)
            throw new InvalidDataException("The signed survey van viewpoint no longer faces its nearest solid.");
        var start = BotPoint.At(visitor);
        Walk(world, visitor, x + dx, z + dz, false);
        var forwardMetres = BotPoint.At(visitor).Distance(start);
        if (Math.Abs(forwardMetres - 1) > .003) throw new InvalidDataException("The van approach is obstructed.");
        return new { team, x, z, firstHitMetres = Math.Round(hit.Value.Distance, 3), forwardMetres = Math.Round(forwardMetres, 3) };
    }

    private static object CrossCabinet(WorldDefinition world, BotNavigationMesh mesh, string team, bool moverCrouches, bool observerCrouches)
    {
        var (mover, observer) = Spawn(world, team);
        const double centreX = .9, cabinetZ = -6, halfCross = 2.5;
        var side = team == "cyan" ? -1 : 1;
        var moverZ = cabinetZ + 3 * side;
        var observerZ = cabinetZ - 3 * side;
        Walk(world, mover, 0, moverZ, moverCrouches);
        Walk(world, mover, centreX - halfCross, moverZ, moverCrouches);
        Walk(world, observer, 0, observerZ, observerCrouches);
        Walk(world, observer, centreX, observerZ, observerCrouches);
        var legs = new List<object>();
        foreach (var direction in new[] { 1, -1 })
        {
            bool? last = null;
            var edges = new List<Edge>();
            var samples = 0;
            var hiddenSamples = 0;
            void Sample()
            {
                Rest(world, observer, observerCrouches);
                var seen = Mutual(world, mesh, mover, observer);
                if (seen != last)
                    edges.Add(new Edge(samples, Math.Round(mover.X, 3), seen));
                if (!seen) hiddenSamples++;
                last = seen;
                samples++;
            }
            Sample();
            if (last != true) throw new InvalidDataException("Cabinet crossing must begin in the clear.");
            Walk(world, mover, centreX, moverZ, moverCrouches, Sample);
            Hold(world, mover, moverCrouches, () =>
            {
                Sample();
                if (last != false) throw new InvalidDataException("The cabinet exposed a stopped player.");
            });
            Walk(world, mover, centreX + direction * halfCross, moverZ, moverCrouches, Sample);
            if (last != true || edges.Count != 3) throw new InvalidDataException("Expected one continuous cabinet shadow between two clear views.");
            var (lossTick, returnTick) = moverCrouches ? (42, 177) : (26, 137);
            if (edges[1].Tick != lossTick || edges[2].Tick != returnTick)
                throw new InvalidDataException($"Cabinet shadow changed from {team}: ticks {edges[1].Tick} to {edges[2].Tick}, expected {lossTick} to {returnTick}.");
            legs.Add(new { direction, samples, hiddenSamples, edges });
        }
        return new { movingTeam = team, moverCrouches, observerCrouches, moverZ, observerZ, legs };
    }
}

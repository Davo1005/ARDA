using System.Runtime.CompilerServices;
using System.Text.Json;
using PrismYard.Server;

internal static partial class OpeningRaces
{
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "forward")]
    private static extern ref double Forward(Player player);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "strafe")]
    private static extern ref double Strafe(Player player);

    // Keep the actual room's recipient separate from its unoccupied sight probe.
    // The same paired inputs are replayed in a duel and with every seat occupied.
    private static List<object> GateShots(WorldDefinition world, BotNavigationMesh mesh)
    {
        var deck = world.Frontline!.WalkSurfaces.Single(s => s.StartY == s.EndY && s.StartY > 0);
        var shots = new List<object>();
        foreach (bool mark in new[] { true, false })
        foreach (var (c, a, ticks) in new[] {
            (8, 8, Enumerable.Range(0, 46).Concat(new[] { 88, 89, 100, 101 }).ToArray()),
            (8, 3, Enumerable.Range(100, 16).ToArray()),
            (6, 7, new[] { 388, 389, 390 })
        })
        {
            var cyan = new Racer(world, deck, "cyan", c - 1, mark);
            var amber = new Racer(world, deck, "amber", a - 1, !mark);
            var tape = new List<(Motion, Motion)>();
            for (var tick = 0; tick <= ticks[^1]; tick++)
            {
                if (tick > 0)
                {
                    cyan.Move(world, mesh, deck, tick);
                    amber.Move(world, mesh, deck, tick);
                    tape.Add((Motion.Capture(cyan.Body), Motion.Capture(amber.Body)));
                }
                if (!ticks.Contains(tick)) continue;
                var poses = new Dictionary<string, object>();
                var duel = SampleRoom(world, cyan.Body, amber.Body, tape, "duel");
                var occupied = SampleRoom(world, cyan.Body, amber.Body, tape, "occupied", walkingPoses: poses);
                var omitted = a == 3 ? "c3" : "a1";
                var control = SampleRoom(world, cyan.Body, amber.Body, tape, "occupied", omitted);
                shots.Add(new { c, a, cyanMark = mark ? "A" : "B", tick, poses, duel, occupied, omitted, control });
            }
        }
        return shots;
    }

    internal static async Task GateWalk(string publication, string guide, string report)
    {
        var server = Hash(Path.Combine(publication, "PrismYard.Server.dll"));
        if (server != Hash(typeof(Player).Assembly.Location))
            throw new InvalidDataException("Different server for the station checks.");
        var world = new WorldCatalog(Path.Combine(publication, "wwwroot")).Get("opal-viaduct");
        var mesh = await BotNavigationMesh.Load(world);
        var shots = GateShots(world, mesh);
        using var tour = JsonDocument.Parse(File.ReadAllBytes(guide));
        var stops = tour.RootElement.EnumerateArray().ToArray();
        var trips = new List<object>();
        foreach (var team in new[] { "cyan", "amber" })
        foreach (var crouch in new[] { false, true })
        for (int slot = 0; slot < 8; ++slot)
        {
            var actor = new Player("Station guide", team, slot: slot);
            actor.Respawn(world);
            var walker = new PublishedRouteWalker(world, mesh, actor, crouch);
            var start = BotPoint.At(actor);
            var steps = new List<object>();
            foreach (var view in stops)
            {
                var name = view.GetProperty("name").GetString();
                var pose = new BotPoint(view.GetProperty("x").GetDouble(), view.GetProperty("z").GetDouble());
                var yaw = view.GetProperty("yaw").GetDouble();
                var (dx, dz) = Math.SinCos(yaw);
                walker.Walk(pose, approach: true);
                var at = BotPoint.At(actor);
                var torso = world.TracePulse(at.X, actor.TorsoY, at.Z, dx, dz, 0, 20)?.Distance;
                var eye = world.TracePulse(at.X, actor.Y + 1.33 - actor.StanceLowering, at.Z, dx, dz, 0, 20)?.Distance;
                var floor = actor.Y;
                if (at.Distance(pose) > .002)
                    throw new InvalidDataException($"Invalid station pose at {name}");
                walker.Walk(new(at.X + .2 * dx, at.Z + .2 * dz));
                var step = at.Distance(BotPoint.At(actor));
                if (Math.Abs(.2 - step) > .003 || Math.Abs(actor.Y-floor) > .002 ||
                    Math.Abs(Math.IEEERemainder(actor.Yaw - yaw, Math.Tau)) > .003)
                    throw new InvalidDataException($"Wrong station step at {name}");
                steps.Add(new { name, at, floor, yaw, step, torso, eye });
            }
            walker.Walk(start, approach: true);
            var error = BotPoint.At(actor).Distance(start);
            if (error > .002) throw new InvalidDataException("Station return exceeded 2 mm");
            trips.Add(new { team, seat = slot + 1, crouch, start, steps, error, walker.Ticks, walker.Replans });
        }
        File.WriteAllText(report, JsonSerializer.Serialize(new {
            world.MapRevision, serverSha256 = server, guideSha256 = Hash(guide), trips, shots
        }, Format));
        Console.WriteLine($"Opal Viaduct: {trips.Count * stops.Length} guide visits, {trips.Count} returns, {shots.Count * 6} accepted room shots.");
    }
}

using System.Text.Json;
using PrismYard.Server;

internal static partial class OpeningRaces
{
    internal static async Task ShoulderContacts(string pub, string prefix, string release, bool doors)
    {
        var serverSha256 = Hash(typeof(Player).Assembly.Location);
        if (serverSha256 != Hash(Path.Combine(pub, "PrismYard.Server.dll")))
            throw new InvalidDataException("Wrong assembly for the quay");
        var world = new WorldCatalog(Path.Combine(pub, "wwwroot")).Get("cape-town");
        var mesh = await BotNavigationMesh.Load(world);
        var deck = world.Frontline!.WalkSurfaces.Single(s => s.StartY > 0 && s.StartY == s.EndY);
        var moving = new List<object>();
        var held = new List<object>();
        var pairs = doors ? new[] { (8, 7), (7, 8), (5, 5) } : new[] { (2, 8), (1, 7), (2, 7), (5, 7) };
        foreach (bool first in new[] { true, false })
        foreach (var (c, a) in pairs)
        {
            var left = new Course(world, deck, "cyan", c, first);
            var right = new Course(world, deck, "amber", a, !first);
            var live = new Exposure();
            var parked = new Exposure();
            var both = new List<object>();
            var stopped = new List<object>();
            void Sample(int tick, Player cyan, Player amber, List<object> tape, Exposure windows)
            {
                tape.Add(new { tick, seconds = tick / (double)Rate, cyan = Pose(cyan, $"c{c}"),
                    amber = Pose(amber, $"a{a}"), cyanToAmber = Direction(world, mesh, cyan, amber),
                    amberToCyan = Direction(world, mesh, amber, cyan) });
                windows.Sample(world, mesh, cyan, amber, tick);
            }
            for (int tick = 0; ; tick++)
            {
                if (tick > Rate * 90) throw new InvalidDataException("Quay timeout");
                if (tick > 0)
                {
                    left.Advance(mesh, tick);
                    right.Advance(mesh, tick);
                }
                Sample(tick, left.Body, right.Body, both, live);
                Sample(tick, left.AtEntry, right.AtEntry, stopped, parked);
                if (left.Live.Entered.HasValue && right.Live.Entered.HasValue) break;
            }
            object Pair(List<object> samples, Exposure exposure) => new {
                cyanMark = first ? "A" : "B", amberMark = first ? "B" : "A", samples,
                first = exposure.First, cyanWindows = exposure.Cyan, amberWindows = exposure.Amber
            };
            moving.Add(Pair(both, live));
            held.Add(Pair(stopped, parked));
        }
        var stem = doors ? "doors" : "shoulder";
        foreach (var (name, assignments) in new[] { (stem, moving), (stem + "-held", held) })
            File.WriteAllText($"{prefix}-spindle-{name}.json", JsonSerializer.Serialize(new {
                release, world = world.Key, world.MapRevision, serverSha256, tickRate = Rate, assignments }, Format));
    }

    internal static async Task BreaklineWalk(string pub, string guide, string output)
    {
        var serverSha256 = Hash(typeof(Player).Assembly.Location);
        if (serverSha256 != Hash(Path.Combine(pub, "PrismYard.Server.dll")))
            throw new InvalidDataException("Wrong assembly for the quay walk");
        var world = new WorldCatalog(Path.Combine(pub, "wwwroot")).Get("cape-town");
        var mesh = await BotNavigationMesh.Load(world);
        using var route = JsonDocument.Parse(File.ReadAllBytes(guide));
        var stops = route.RootElement.EnumerateArray().ToArray();
        var paths = new List<object>();
        foreach (var team in new[] { "cyan", "amber" })
        foreach (bool crouch in new[] { false, true })
        for (int slot = 0; slot < 8; slot++)
        {
            var actor = new Player("Harbour guide", team, slot: slot);
            actor.Respawn(world);
            var start = BotPoint.At(actor);
            var walker = new PublishedRouteWalker(world, mesh, actor, crouch);
            var sequence = new List<object>();
            for (int i = 0; i < stops.Length; i++)
            {
                var v = stops[i];
                var at = new BotPoint(v.GetProperty("x").GetDouble(), v.GetProperty("z").GetDouble());
                var yaw = v.GetProperty("yaw").GetDouble();
                var label = v.GetProperty("name").GetString();
                var dx = Math.Sin(yaw);
                var dz = Math.Cos(yaw);
                var receiver = i is >= 1 and <= 4;
                var distance = receiver ? 1 : .2;
                walker.Walk(at, approach: true);
                var reached = BotPoint.At(actor);
                var eye = actor.Y + 1.33 - actor.StanceLowering;
                var hit = world.TracePulse(actor.X, eye, actor.Z, dx, dz, 0, 16);
                double? torsoHit = null;
                if (receiver)
                {
                    var face = Arena.PulseBlockEntry(actor.X, actor.Z, dx, dz, 10, world.Blocks[84]);
                    var torso = world.TracePulse(actor.X, actor.TorsoY, actor.Z, dx, dz, 0, 10);
                    torsoHit = torso?.Distance;
                    if (face is null || torso is null || Math.Abs(face.Value - torso.Value.Distance) > .001)
                        throw new InvalidDataException($"No receiver at {label}.");
                }
                else if (stops.Length == 30 && i is >= 10 and < 14)
                {
                    if (Math.Abs(actor.Y) > .001)
                        throw new InvalidDataException($"Doorway view above street level at {label}.");
                    torsoHit = world.TracePulse(actor.X, actor.TorsoY, actor.Z, dx, dz, 0, 16)?.Distance;
                    if (Math.Abs(at.Z - 3) < .001)
                    {
                        if (torsoHit is not null || hit is not null)
                            throw new InvalidDataException($"Expected an open doorway at {label}.");
                    }
                    else if (torsoHit is null || hit is null ||
                             Math.Abs(torsoHit.Value - (actor.X - 7.25)) > .001 ||
                             Math.Abs(torsoHit.Value - hit.Value.Distance) > .001)
                        throw new InvalidDataException($"Missing doorway side at {label}.");
                }
                walker.Walk(new(reached.X + distance*dx, reached.Z + distance*dz));
                var step = reached.Distance(BotPoint.At(actor));
                if (Math.Abs(step - distance) > .003 || Math.Abs(Math.IEEERemainder(actor.Yaw - yaw, Math.Tau)) > .003)
                    throw new InvalidDataException($"Step failed at {label}.");
                sequence.Add(new { label, at, yaw, reached, step, eye, torsoHit, firstHit = hit?.Distance });
            }
            walker.Walk(start, approach: true);
            paths.Add(new { team, slot = slot + 1, crouch, start, sequence, walker.Ticks, walker.Replans,
                returnError = BotPoint.At(actor).Distance(start) });
        }
        File.WriteAllText(output, JsonSerializer.Serialize(new {
            world.MapRevision, serverSha256, guideSha256 = Hash(guide), paths }, Format));
        Console.WriteLine($"Spindle Quay: {stops.Length * paths.Count} standing and crouched approaches.");
    }
}

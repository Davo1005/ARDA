using PrismYard.Server;
using System.Text.Json;

internal static partial class OpeningRaces
{
    internal static async Task CoilWalk(string publication, string output)
    {
        var root = Path.GetFullPath(publication);
        var serverSha256 = Hash(Path.Combine(root, "PrismYard.Server.dll"));
        if (serverSha256 != Hash(typeof(Player).Assembly.Location))
            throw new InvalidDataException("Use the selected publication for the courier circuit.");

        var world = new WorldCatalog(Path.Combine(root, "wwwroot")).Get("tokyo");
        var mesh = await BotNavigationMesh.Load(world);
        var cover = world.Frontline!.Cover;
        var tests = new (string Label, BotPoint At, int Target, double? Yaw)[] {
            ("Courier van", new(-3.51, -17.829), 0, null),
            ("Sealed letter", new(-3.51, -17.829), 0, Math.Atan2(-1.146, 2.152)),
            ("Van badge", new(-3.51, -17.829), 0, Math.Atan2(.448, 2.2088)),
            ("Courier lockers", new(6.557, -20.093), 2, null),
            ("Sealed pair", new(3.93, -19.25), 2, 0),
            ("Wing", new(.125, -18.5), 6, Math.PI),
            ("Optic", new(.125, -24.5), 6, 0),
            ("Kite stall", new(-5.5, 8.5), 3, 0),
            ("Paper umbrella", new(-1.375, -7.4), 4, 0),
            ("Paper umbrella near", new(-1.375, -5.85), 4, 0)
        };
        var paths = new List<object>();
        foreach (var team in new[] { "cyan", "amber" })
        foreach (var crouch in new[] { false, true })
        for (int slot = 0; slot < 8; slot++)
        {
            var player = new Player("Letter runner", team, slot: slot);
            player.Respawn(world);
            var start = BotPoint.At(player);
            var walker = new PublishedRouteWalker(world, mesh, player, crouch);
            var sequence = new List<object>();
            foreach (var (label, at, index, angle) in tests)
            {
                var target = cover[index];
                var yaw = angle ?? Math.Atan2(target.X - at.X, target.Z - at.Z);
                var dx = Math.Sin(yaw);
                var dz = Math.Cos(yaw);
                walker.Walk(at, approach: true);
                var reached = BotPoint.At(player);
                var face = Arena.PulseBlockEntry(player.X, player.Z, dx, dz, 10, target);
                var hit = world.TracePulse(player.X, player.TorsoY, player.Z, dx, dz, 0, 10);
                if (face == null || hit == null || Math.Abs(hit.Value.Distance - face.Value) > .001)
                    throw new InvalidDataException($"Sight blocked at {label} from {reached}.");
                walker.Walk(new(reached.X + dx, reached.Z + dz));
                var step = reached.Distance(BotPoint.At(player));
                if (Math.Abs(step - 1) > .003 || Math.Abs(Math.IEEERemainder(player.Yaw - yaw, 2*Math.PI)) > .003)
                    throw new InvalidDataException($"Cannot step forward at {label}.");
                walker.Walk(at);
                sequence.Add(new { label, at, index, yaw, reached, step, firstHit = hit.Value.Distance });
            }
            walker.Walk(start, approach: true);
            paths.Add(new { team, seat = slot + 1, crouch, start, sequence, walker.Replans, walker.Ticks,
                            returnError = BotPoint.At(player).Distance(start) });
        }
        File.WriteAllText(output, JsonSerializer.Serialize(new { world.MapRevision, serverSha256, paths }, Format));
        Console.WriteLine("Coil Market: ten sights and forward steps in sequence from every seat and stance.");
    }
}

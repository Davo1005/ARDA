using System.Text.Json;
using PrismYard.Server;

internal static partial class OpeningRaces
{
    internal static async Task StationWalk(string pub, string output, string views)
    {
        var serverSha256 = Hash(Path.Combine(pub, "PrismYard.Server.dll"));
        if (serverSha256 != Hash(typeof(Player).Assembly.Location))
            throw new InvalidDataException("Wrong assembly for station circuit");
        var world = new WorldCatalog(Path.Combine(pub, "wwwroot")).Get("yerevan");
        var mesh = await BotNavigationMesh.Load(world);
        var cover = world.Frontline!.Cover;
        using var guide = JsonDocument.Parse(File.ReadAllBytes(views));
        var stops = guide.RootElement.GetProperty("views").EnumerateArray()
            .Concat(guide.RootElement.GetProperty("guides").EnumerateArray()).ToArray();
        // Ordered by story step. Last stop looks up to the sign over the board.
        int[] targets = [6, 0, 0, 0, 1, 1, 5, 3, 6, 6, 6, 6, 6, 6, 3,
            6, 3, 3, 8, 4, 2, 5, 7, 6, 8, 3, 8, 4, 2, 5, 7];
        if (stops.Length != targets.Length) throw new InvalidDataException("Different station story");
        var extended = guide.RootElement.TryGetProperty("epilogue", out var extra);
        if (extended)
        {
            stops = [..stops, ..extra.EnumerateArray()];
            // The carriage belongs to the base station. Record absolute block numbers
            // in the extended report, retaining the earlier relative indices otherwise.
            targets = [..targets.Select(index => 84 + index), 93,93,86,86,88,9,9,92,93,92];
            if (stops.Length != targets.Length) throw new InvalidDataException("Different station epilogue");
        }
        var paths = new List<object>();
        foreach (string team in new[] { "cyan", "amber" })
        foreach (bool crouch in new[] { false, true })
        for (int slot = 0; slot < 8; slot++)
        {
            var body = new Player("Porter", team, slot: slot);
            body.Respawn(world);
            var start = BotPoint.At(body);
            var walker = new PublishedRouteWalker(world, mesh, body, crouch);
            var sequence = new List<object>();
            for (int i = 0; i < stops.Length; i++)
            {
                var pose = stops[i];
                var at = new BotPoint(pose.GetProperty("x").GetDouble(), pose.GetProperty("z").GetDouble());
                var yaw = pose.GetProperty("yaw").GetDouble();
                var dx = Math.Sin(yaw);
                var dz = Math.Cos(yaw);
                var label = pose.GetProperty("name").GetString();
                walker.Walk(at, approach: true);
                var reached = BotPoint.At(body);
                var target = extended ? world.Blocks[targets[i]] : cover[targets[i]];
                var face = Arena.PulseBlockEntry(body.X, body.Z, dx, dz, 12, target);
                var hit = world.TracePulse(body.X, body.TorsoY, body.Z, dx, dz, 0, 12);
                if (face is null || hit is null || Math.Abs(hit.Value.Distance - face.Value) > .001)
                    throw new InvalidDataException($"Lost sight to {label} at {reached}.");
                walker.Walk(new(reached.X + dx, reached.Z + dz));
                var step = reached.Distance(BotPoint.At(body));
                if (Math.Abs(step - 1) > .003 || Math.Abs(Math.IEEERemainder(body.Yaw - yaw, Math.Tau)) > .003)
                    throw new InvalidDataException($"Forward step blocked at {label}");
                sequence.Add(new { label, at, yaw, index = targets[i], firstHit = hit.Value.Distance, reached, step });
            }
            walker.Walk(start, approach: true);
            paths.Add(new { team, seat = slot + 1, crouch, start, sequence, walker.Ticks, walker.Replans,
                returnError = BotPoint.At(body).Distance(start) });
        }
        File.WriteAllText(output, JsonSerializer.Serialize(new {
            world.MapRevision, serverSha256, viewsSha256 = Hash(views), paths }, Format));
        Console.WriteLine($"Rosevault: {stops.Length * 32} forward steps and 32 returns passed.");
    }
}

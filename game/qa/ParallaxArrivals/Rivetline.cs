using System.Text.Json;
using PrismYard.Server;

internal static partial class OpeningRaces
{
    // The signed Kitewire corners contain every native stop that had no
    // triangle on the torso line. Replay both marks up to six frames after
    // the last such stop on either mark. Keep the room shots separate.
    internal static async Task OpalEdges(string publication, string reference, string output)
    {
        var server = Hash(Path.Combine(publication, "PrismYard.Server.dll"));
        if (server != Hash(typeof(Player).Assembly.Location)) throw new InvalidDataException("Wrong Opal DLL");
        var world = new WorldCatalog(Path.Combine(publication, "wwwroot")).Get("opal-viaduct");
        var mesh = await BotNavigationMesh.Load(world);
        var deck = world.Frontline!.WalkSurfaces.Single(s => s.StartY == s.EndY && s.StartY > 0);
        using var edges = JsonDocument.Parse(File.ReadAllBytes(reference));
        var control = edges.RootElement.GetProperty("moving").EnumerateArray()
            .Select(row => (pair: row[0].GetString()!, tick: row[1].GetInt32(), id: row[2][0][0].GetInt32()))
            .ToArray();
        var assignments = new List<object>();
        var shots = new List<object>();
        foreach (var group in control.GroupBy(r => r.pair[..5]).OrderBy(g => g.Key))
        foreach (bool first in new[] { true, false })
        {
            string name = group.Key + (first ? " AB" : " BA");
            int c = name[1] - '0', a = name[4] - '0';
            var cyan = new Racer(world, deck, "cyan", c-1, first);
            var amber = new Racer(world, deck, "amber", a-1, !first);
            var tape = new List<(Motion, Motion)>();
            var samples = new List<object>();
            var ticks = group.Where(r => r.pair == name).ToDictionary(r => r.tick, r => r.id);
            var through = group.Max(r => r.tick) + 6;
            for (int tick = 0; tick <= through; tick++)
            {
                if (tick > 0)
                {
                    cyan.Move(world, mesh, deck, tick);
                    amber.Move(world, mesh, deck, tick);
                    tape.Add((Motion.Capture(cyan.Body), Motion.Capture(amber.Body)));
                }
                var left = cyan.Body;
                var right = amber.Body;
                samples.Add(new { tick, seconds = tick / (double)Rate,
                    cyan = Pose(left, $"c{c}"), amber = Pose(right, $"a{a}"),
                    cyanToAmber = Direction(world, mesh, left, right),
                    amberToCyan = Direction(world, mesh, right, left) });
                if (!ticks.Keys.Any(t => Math.Abs(tick-t) <= 1)) continue;
                var duel = SampleRoom(world, left, right, tape, "duel");
                var occupied = SampleRoom(world, left, right, tape, "occupied");
                shots.Add(new { name, tick, blocker = ticks.GetValueOrDefault(tick), duel, occupied });
            }
            assignments.Add(new { cyanMark = first ? "A" : "B", amberMark = first ? "B" : "A", samples });
        }
        File.WriteAllText(output, JsonSerializer.Serialize(new {
            world.MapRevision, serverSha256 = server, referenceSha256 = Hash(reference), tickRate = Rate,
            assignments, shots
        }, Format));
        Console.WriteLine($"Opal Viaduct: {assignments.Count} traces and {4 * shots.Count} edge shots.");
    }
}

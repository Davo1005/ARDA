using System.Text.Json;
using PrismYard.Server;

internal static partial class OpeningRaces
{
    private const double SlowStep = .02;
    private const double StoppedStep = 1e-6;

    internal static async Task CoalclayApproaches(string folder, string races, string output)
    {
        var web = Path.Combine(folder, "wwwroot");
        var world = new WorldCatalog(web).Get("gyumri");
        var deck = world.Frontline!.WalkSurfaces.Single(s => s.StartY > 0 && s.StartY == s.EndY);
        using var input = JsonDocument.Parse(File.ReadAllBytes(races));
        var root = input.RootElement;
        var candidate = root.GetProperty("candidate");
        var sector = candidate.GetProperty("sectors").EnumerateArray().Single();
        var server = Hash(Path.Combine(folder, "PrismYard.Server.dll"));
        if (root.GetProperty("suite").GetString() != "coalclay" || root.GetProperty("protocol").GetString() != Protocol ||
            server != Hash(typeof(Player).Assembly.Location) || server != candidate.GetProperty("serverSha256").GetString() ||
            Hash(Path.Combine(web, "assets", "frontlines.json")) != candidate.GetProperty("geometrySha256").GetString() ||
            world.MapRevision != sector.GetProperty("mapRevision").GetString())
            throw new InvalidDataException("Expected the Coalclay races from this publication.");

        var mesh = await BotNavigationMesh.Load(world);
        var trips = new List<object>();
        foreach (var team in new[] { "cyan", "amber" })
        {
            var side = sector.GetProperty("sides").EnumerateArray().Single(s => s.GetProperty("team").GetString() == team);
            var seats = side.GetProperty("seats").EnumerateArray().ToDictionary(s => s.GetProperty("slot").GetInt32());
            for (var slot = 1; slot <= 8; slot++)
                foreach (var mark in new[] { "A", "B" })
                    trips.Add(TraceApproach(new Racer(world, deck, team, slot - 1, mark == "A"),
                        world, mesh, deck, seats[slot], mark));
        }
        var report = new
        {
            world.MapRevision, serverSha256 = server, raceSha256 = Hash(races), rate = Rate,
            method = "Replay each standing route alone up to first deck entry. Compare ticks and horizontal metres " +
                "with the swapped races. Count changes in the steering heading after the first input, excluding " +
                "opponent sight probes. Slow spans cover steps under 2 cm, including stopped steps under 1 micrometre. " +
                "Wall contacts count changes of the server contact sequence.",
            trips
        };
        var format = new JsonSerializerOptions(JsonSerializerDefaults.Web) { WriteIndented = true, NewLine = "\n" };
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
        File.WriteAllText(output, JsonSerializer.Serialize(report, format) + "\n");
    }

    private static object TraceApproach(Racer racer, WorldDefinition world, BotNavigationMesh mesh, WalkSurface deck,
        JsonElement expected, string mark)
    {
        var body = racer.Body;
        var slot = body.Slot + 1;
        var ticks = expected.GetProperty($"mark{mark}DeckTicks").GetInt32();
        var metres = expected.GetProperty($"mark{mark}DeckMetres").GetDouble();
        if (ticks <= 0 || ticks > 90 * Rate) throw new InvalidDataException("Invalid deck entry tick.");
        var turns = 0;
        var rotation = 0d;
        var slow = 0;
        var stopped = 0;
        var contacts = 0;
        var spans = new List<object>();
        var first = 0;
        var start = BotPoint.At(body);
        for (var tick = 1; tick <= ticks; tick++)
        {
            var from = BotPoint.At(body);
            var previous = body.Yaw;
            var sequence = body.WallContactSequence;
            racer.Move(world, mesh, deck, tick);
            if (body.WallContactSequence != sequence) contacts++;
            if (tick > 1)
            {
                var angle = Math.Abs(Math.IEEERemainder(body.Yaw - previous, Math.Tau)) * 180 / Math.PI;
                if (angle >= 15) turns++;
                rotation += angle;
            }
            var step = from.Distance(BotPoint.At(body));
            if (step < SlowStep)
            {
                if (first == 0)
                {
                    first = tick;
                    start = from;
                }
                slow++;
                if (step < StoppedStep) stopped++;
            }
            if (first != 0 && (step >= SlowStep || tick == ticks))
            {
                var last = step < SlowStep ? tick : tick - 1;
                spans.Add(new { first, last, x = Math.Round(start.X, 3), z = Math.Round(start.Z, 3) });
                first = 0;
            }
        }
        if (racer.Entered != ticks || Math.Round(racer.MetresToDeck, 3) != metres)
            throw new InvalidDataException($"Replay differs from {body.Team} {slot} to {mark}.");
        return new { body.Team, slot, mark, ticks, metres, turnsAtLeast15Degrees = turns,
            totalDegrees = Math.Round(rotation, 1), slowTicks = slow, stoppedTicks = stopped,
            wallContacts = contacts, slowSpans = spans };
    }
}

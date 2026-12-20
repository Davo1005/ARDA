using System.Runtime.CompilerServices;
using System.Text.Json;
using PrismYard.Server;

// Run after ParallaxArrivals --world salt. Feed the same 60 Hz BotRoute inputs to
// actual room players, then test damage separately from the geometric sight probe.
if (args is not [var publication, var ledgers, var phase] || phase is not ("before" or "after"))
    throw new ArgumentException("Expected PUBLICATION LEDGER_DIRECTORY before|after.");
await OpeningRaces.Reopening(Path.GetFullPath(publication), Path.GetFullPath(ledgers), phase);

internal static partial class OpeningRaces
{
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "forward")]
    private static extern ref double Forward(Player player);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "strafe")]
    private static extern ref double Strafe(Player player);

    private static void CheckPose(JsonElement signed, Player live)
    {
        if (signed.GetProperty("x").GetDouble() != live.X || signed.GetProperty("y").GetDouble() != live.Y ||
            signed.GetProperty("z").GetDouble() != live.Z || signed.GetProperty("yaw").GetDouble() != live.Yaw ||
            signed.GetProperty("torsoY").GetDouble() != live.TorsoY || !live.Grounded || live.Crouching)
            throw new InvalidDataException("Different footing, bearing or stance from the Salt ledger.");
    }

    private record Input(double Forward, double Strafe, double Yaw)
    {
        internal void Advance(Player p, WorldDefinition world)
        {
            p.SetInput(Forward, Strafe, Yaw);
            p.Move(1d / Rate, world);
        }
    }

    private record Hits(string? CyanRecipient, string? AmberRecipient);

    private static Hits Shoot(WorldDefinition world, Player cyan, Player amber,
                              List<(Input? C, Input? A)> tape, bool occupied)
    {
        var room = new StationaryDamageRoom(world, _ => "fitter");
        string c = $"c{cyan.Slot + 1}", a = $"a{amber.Slot + 1}";
        if (!occupied)
            foreach (var team in new[] { "c", "a" })
                for (int seat = 1; seat <= 8; seat++)
                    if (team + seat != c && team + seat != a)
                        room.OmitBeforeFirstShot(team + seat);
        foreach (var (left, right) in tape)
        {
            left?.Advance(room[c], world);
            right?.Advance(room[a], world);
        }
        static bool Same(Player p, Player q) => (p.X, p.Y, p.Z, p.Yaw) == (q.X, q.Y, q.Z, q.Yaw);
        if (!Same(room[c], cyan) || !Same(room[a], amber))
            throw new InvalidDataException("Different room position after replay.");
        return new(room.FireAt(room[c], Math.Atan2(amber.X - cyan.X, amber.Z - cyan.Z), false),
                   room.FireAt(room[a], Math.Atan2(cyan.X - amber.X, cyan.Z - amber.Z), false));
    }

    internal static async Task Reopening(string publication, string ledgers, string phase)
    {
        var serverSha256 = RoomDamageReplay.ServerHash(publication);
        var world = new WorldCatalog(Path.Combine(publication, "wwwroot")).Get("salt-archive");
        var mesh = await BotNavigationMesh.Load(world);
        var deck = world.Frontline!.WalkSurfaces.Single(s => s.StartY == s.EndY && s.StartY > 0);
        var rows = new List<object>();
        var format = new JsonSerializerOptions(JsonSerializerDefaults.Web);
        foreach (var policy in new[] { "contact", "parked", "release" })
        {
            var ledgerName = policy == "release" ? "parked" : policy;
            using var ledger = JsonDocument.Parse(File.ReadAllBytes(Path.Combine(ledgers, $"{phase}-salt-{ledgerName}.json")));
            var source = ledger.RootElement;
            if (source.GetProperty("mapRevision").GetString() != world.MapRevision ||
                source.GetProperty("world").GetString() != world.Key || source.GetProperty("tickRate").GetInt32() != Rate)
                throw new InvalidDataException("Unmatched Salt Archive ledger.");
            foreach (var pair in source.GetProperty("assignments").EnumerateArray())
            {
                var frames = pair.GetProperty("samples");
                var cyan = frames[0].GetProperty("cyan").GetProperty("seat").GetInt32();
                var amber = frames[0].GetProperty("amber").GetProperty("seat").GetInt32();
                var onA = pair.GetProperty("cyanMark").GetString() == "A";
                int[] ticks = (cyan, amber, onA) switch
                {
                    (5, 2, false) => [11, 12, 238, 239, 240, .. Enumerable.Range(262, 59)],
                    (5, 2, true) => [310, 311, 313, 314],
                    (5, 3, true) => [235, 236, 263, 264, 375, 376, 488, 489, 501, 502],
                    (5, 3, false) => [412, 413, 517, 518, 554, 555],
                    (4, 2, false) => [253, 257],
                    _ => []
                };
                if (ticks.Length == 0 || policy == "release" && (cyan != 5 || amber != 2 || onA)) continue;
                var c = new Racer(world, deck, "cyan", cyan - 1, onA);
                var a = new Racer(world, deck, "amber", amber - 1, !onA);
                var tape = new List<(Input?, Input?)>();
                Input? Step(Racer racer, int tick)
                {
                    var p = racer.Body;
                    // A frozen pose skips physics. A released movement key still applies braking.
                    if (policy == "parked" && racer.Entered.HasValue) return null;
                    if (policy == "release" && racer == a && tick > 239)
                    {
                        var idle = new Input(0, 0, p.Yaw);
                        idle.Advance(p, world);
                        return idle;
                    }
                    racer.Move(world, mesh, deck, tick);
                    return new Input(Forward(p), Strafe(p), p.Yaw);
                }
                for (int tick = 1; tick <= ticks[^1]; tick++)
                {
                    tape.Add((Step(c, tick), Step(a, tick)));
                    var frame = frames[tick];
                    CheckPose(frame.GetProperty("cyan"), c.Body);
                    if (policy != "release" || tick <= 239) CheckPose(frame.GetProperty("amber"), a.Body);
                    else if (!a.Body.Grounded || a.Body.Y != deck.StartY) throw new InvalidDataException("A2 left the deck under braking.");
                    if (!ticks.Contains(tick)) continue;
                    if (cyan == 5 && amber == 2 && !onA && tick >= 239 && a.Entered != 239)
                        throw new InvalidDataException("A2 did not arrive at tick 239.");
                    var duel = Shoot(world, c.Body, a.Body, tape, false);
                    var occupied = Shoot(world, c.Body, a.Body, tape, true);
                    bool forward = duel.CyanRecipient == $"a{amber}";
                    bool reverse = duel.AmberRecipient == $"c{cyan}";
                    if (policy != "release" &&
                        (forward != frame.GetProperty("cyanToAmber").GetProperty("pulseReaches").GetBoolean() ||
                         reverse != frame.GetProperty("amberToCyan").GetProperty("pulseReaches").GetBoolean()))
                        throw new InvalidDataException($"Duel differs from the unoccupied pulse at {policy} C{cyan}/A{amber} tick {tick}.");
                    double? eastMarginMm = null;
                    if (cyan == 5 && amber == 2 && !onA && tick >= 262)
                    {
                        int expectedTick = policy switch { "contact" => 268, "release" => 313, _ => 314 };
                        // Signed x clearance on the south face of shelf 18, measured to the east end.
                        var shelf = world.Blocks[18];
                        double t = (shelf.Z - shelf.D / 2 - c.Body.Z) / (a.Body.Z - c.Body.Z);
                        double x = c.Body.X + t * (a.Body.X - c.Body.X);
                        eastMarginMm = Math.Round(1000 * (x - (shelf.X + shelf.W / 2)), 4);
                        if (t <= 0 || t >= 1 || forward != reverse || forward != (tick >= expectedTick) ||
                            forward != (eastMarginMm > 0) || (occupied.CyanRecipient == "a2") != forward ||
                            (occupied.AmberRecipient == "c5") != reverse)
                            throw new InvalidDataException("East shelf reopening changed.");
                    }
                    rows.Add(new { cyan, amber, marks = onA ? "AB" : "BA", policy, tick,
                        amberX = a.Body.X, amberY = a.Body.Y, amberZ = a.Body.Z, eastMarginMm, duel, occupied });
                }
            }
        }
        if (rows.Count != 236) throw new InvalidDataException($"Incomplete replay: {rows.Count} snapshots.");
        var samples = JsonSerializer.SerializeToElement(rows, format);
        if (phase == "after")
        {
            using var reference = JsonDocument.Parse(File.ReadAllBytes(Path.Combine(ledgers, "before-reopening.json")));
            if (!JsonElement.DeepEquals(reference.RootElement.GetProperty("samples"), samples))
                throw new InvalidDataException("Room damage changed from baseline.");
        }
        var receipt = new {
            world.Key, world.MapRevision, serverSha256, tickRate = Rate,
            method = "East margin measures signed x clearance of the torso line on the south face of shelf 18. Fresh room per sample and roster. Both seats follow the signed BotRoute from spawn. Parked freezes the first deck pose. Release applies zero input from tick 240 and integrates real braking at 60 Hz. Other occupied seats stay at spawn. Fire in both directions at the rival torso and read actual health or armour loss. Reset between independent accepted shots.",
            acceptedShots = rows.Count * 4, samples
        };
        File.WriteAllText(Path.Combine(ledgers, $"{phase}-reopening.json"), JsonSerializer.Serialize(receipt, format));
        Console.WriteLine($"{phase}: {rows.Count} snapshots, {rows.Count * 4} accepted shots, C5/A2 BA open from tick 268 moving, 313 braking or 314 held.");
    }
}

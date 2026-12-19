using System.Diagnostics;
using System.Runtime.CompilerServices;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

var pub = Path.GetFullPath(args[0]);
var world = new WorldCatalog(Path.Combine(pub, "wwwroot")).Get("yerevan");
var server = SHA256.HashData(File.ReadAllBytes(typeof(GameRoom).Assembly.Location));
if (!server.SequenceEqual(SHA256.HashData(File.ReadAllBytes(Path.Combine(pub, "PrismYard.Server.dll")))))
    throw new InvalidDataException("Wrong server assembly.");

var frames = new List<object>();
foreach (int sign in new[] { -1, 1 })
foreach (string posture in new[] { "SS", "SC", "CS", "CC" })
{
    var timeline = new StationRoom(world, posture);
    for (int tick = -12; tick <= 30; tick++)
    {
        timeline.Move(tick, sign);
        var packet = timeline.Snapshot();
        var shots = new Dictionary<string, object>();
        if (tick >= 0)
        {
            foreach (string fixture in new[] { "occupied", "held-c1", "omit-c1", "omit-a3", "duel" })
            {
                var probe = new StationRoom(world, posture);
                for (int t = -12; t <= tick; t++) probe.Move(t, fixture == "held-c1" ? 0 : sign);
                if (probe.MoverPosition("c3") != timeline.MoverPosition("c3") ||
                    fixture != "held-c1" && probe.MoverPosition("c1") != timeline.MoverPosition("c1"))
                    throw new InvalidDataException("Pulse and room snapshot diverged.");
                shots[fixture] = probe.Pulse(fixture);
            }
        }
        frames.Add(new { tick, timeMs = 4500 + tick * 1000d / 60, side = sign < 0 ? "left" : "right",
            posture, packet, timeline.C3Speed, timeline.C3Travel, shots });
    }
}
File.WriteAllText(args[1], JsonSerializer.Serialize(new { revision = world.MapRevision,
    serverSha256 = Convert.ToHexStringLower(server), frames }, new JsonSerializerOptions(JsonSerializerDefaults.Web)));

internal sealed class StationRoom
{
    private readonly WorldDefinition world;
    private readonly GameRoom room;
    private readonly Dictionary<string, Player> seats = new();
    public double C3Speed { get; private set; }
    public double C3Travel { get; private set; }

    public StationRoom(WorldDefinition world, string posture)
    {
        this.world = world;
        room = new GameRoom("rosevault-snapshot", world, 8);
        Clock(room).Reset();
        for (int i = 0; i < 16; i++)
        {
            string name = (i % 2 == 0 ? "c" : "a") + (i / 2 + 1);
            var player = room.TryJoin(name, "wayfinder")!;
            if (name != $"{player.Team[0]}{player.Slot + 1}") throw new InvalidDataException("Seat mismatch.");
            seats.Add(name, player);
        }
        var shooter = seats["c5"];
        var aim = seats["a7"];
        shooter.SetMovementInput(0, 0, Math.Atan2(aim.X - shooter.X, aim.Z - shooter.Z), posture[0] == 'C', false);
        aim.SetMovementInput(0, 0, aim.Yaw, posture[1] == 'C', false);
        while (shooter.Outbox.TryRead(out _)) { }
    }

    public (double X, double Z) MoverPosition(string seat) => (seats[seat].X, seats[seat].Z);

    public void Move(int tick, int sign)
    {
        var c1 = seats["c1"];
        var c3 = seats["c3"];
        if (tick == -12) return;
        if (tick > 0)
        {
            c1.SetMovementInput(0, tick <= 18 ? sign : 0, c1.Yaw, false, false);
            c1.Move(1d / 60, world);
        }
        var previous = MoverPosition("c3");
        c3.SetMovementInput(1, -.4, c3.Yaw, false, false);
        c3.Move(1d / 60, world);
        var distance = double.Hypot(c3.X - previous.X, c3.Z - previous.Z);
        C3Speed = distance * 60;
        C3Travel += distance;
        if (distance <= 0 || !c3.Grounded || !c1.Grounded || c3.WallContactSequence != 0 ||
            c1.WallContactSequence != 0 || double.Hypot(c1.X - c3.X, c1.Z - c3.Z) < .9)
            throw new InvalidDataException($"Unclear approach at tick {tick}.");
    }

    public JsonElement Snapshot()
    {
        var source = seats["c5"];
        room.Tick();
        if (!source.Outbox.TryRead(out var message) || source.Outbox.TryRead(out _))
            throw new InvalidDataException("Expected one complete state message.");
        using var document = JsonDocument.Parse(message);
        var state = document.RootElement;
        if (state.GetProperty("type").GetString() != "state" || state.GetProperty("players").GetArrayLength() != 16 ||
            state.GetProperty("phase").GetString() != "playing")
            throw new InvalidDataException("Incomplete room state.");
        return state.Clone();
    }

    public object Pulse(string fixture)
    {
        var roster = Players(room);
        if (fixture == "duel") roster.RemoveAll(p => p.Name != "c5" && p.Name != "a7");
        else if (fixture.StartsWith("omit-")) roster.Remove(seats[fixture[5..]]);
        var source = seats["c5"];
        var before = roster.ToDictionary(p => p, p => p.Loadout.Hp + p.Loadout.Armor);
        var sequenceBefore = source.Loadout.PulseSequence;
        room.Apply(source, new ClientCommand("pulse", null, null, null));
        var hit = roster.SingleOrDefault(p => before[p] != p.Loadout.Hp + p.Loadout.Armor);
        var damage = hit == null ? 0 : before[hit] - hit.Loadout.Hp - hit.Loadout.Armor;
        var expected = fixture is "duel" or "omit-a3" ? null : "a3";
        if (source.Loadout.PulseSequence != sequenceBefore + 1 || hit?.Name != expected || damage != (expected == null ? 0 : 50))
            throw new InvalidDataException($"Unexpected native pulse for {fixture}.");
        return new { accepted = true, sequenceBefore, sequenceAfter = source.Loadout.PulseSequence,
            recipient = hit?.Name, damage, yaw = source.Yaw };
    }

    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "clock")]
    private static extern ref Stopwatch Clock(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "players")]
    private static extern ref List<Player> Players(GameRoom room);
}

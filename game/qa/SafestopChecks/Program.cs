using System.Diagnostics;
using System.Runtime.CompilerServices;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

var assembly = Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(typeof(GameRoom).Assembly.Location)));
Check(assembly == Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(
    Path.Combine(args[0], "PrismYard.Server.dll")))), "Check the loaded assembly");
var worlds = new WorldCatalog(Path.Combine(args[0], "wwwroot")).Worlds;
var tested = new List<string>();
foreach (var world in worlds)
{
    var room = new GameRoom("STOP", world, 1, mode: "casual");
    var timer = RoomTime.Clock(room);
    timer.Reset();
    var left = room.TryJoin("First")!;
    var right = room.TryJoin("Second")!;
    var players = new[] { left, right };

    JsonElement Tick(long ms)
    {
        RoomTime.Elapsed(timer) = ms * Stopwatch.Frequency / 1000;
        room.Tick();
        byte[]? reference = null;
        foreach (var p in players)
        {
            byte[]? last = null;
            while (p.Outbox.TryRead(out var bytes))
            {
                using var doc = JsonDocument.Parse(bytes);
                if (doc.RootElement.GetProperty("type").GetString() == "state") last = bytes;
            }
            Check(last != null && !p.OutboxWasFull, "Missing state");
            reference ??= last;
            Check(last.AsSpan().SequenceEqual(reference), "Peer state differed");
        }
        var state = JsonSerializer.Deserialize<JsonElement>(reference);
        Check(state.GetProperty("inputTimeMs").GetInt64() == ms, "Incorrect room time");
        return state;
    }

    void Run(Player p, long? ms) =>
        room.Apply(p, new("input", 1, 0, p.Yaw, Sprint: true) { SeenTimeMs = ms });

    Tick(1000);
    Run(left, 1000);
    room.Apply(right, new("input", 0, 0, right.Yaw, Crouch: true) { SeenTimeMs = 1000 });
    Tick(1650);
    Check(left.Sprinting && right.Crouching, "Released at the inclusive boundary");
    Tick(1651);
    Check(!left.Sprinting && !right.Crouching, "Missed expiry");
    foreach (var p in players)
    {
        foreach (long old in new long[] { long.MinValue, -1, 1000, 1652, long.MaxValue })
        {
            Run(p, old);
            room.Apply(p, new("pulse", null, null, null) { SeenTimeMs = old });
            room.Apply(p, new("jump", null, null, null) { SeenTimeMs = old });
            Check(!p.Sprinting && p.Grounded && p.Loadout.PulseSequence == 0, "Invalid action executed");
        }
        Run(p, 1001);
        Check(p.Sprinting, "Late but valid input ignored");
    }
    Tick(1652);
    Check(players.All(p => !p.Sprinting), "Used arrival time instead of sample time");
    Run(left, null);
    Run(right, 1652);
    for (var i = 1; i <= 12; i++)
    {
        var ms = 1652 + i * 160;
        Tick(ms);
        Check(left.Sprinting && right.Sprinting, "Renewal or older input compatibility failed");
        Run(right, ms);
    }
    Tick(4300);
    Check(left.Sprinting && !right.Sprinting, "Independent expiry failed");
    left.SetInput(0, 0, left.Yaw);
    var finished = Tick(90000);
    Check(finished.GetProperty("phase").GetString() == "finished", "Expected timeout");
    RoomTime.Elapsed(timer) = 90020L * Stopwatch.Frequency / 1000;
    room.Apply(left, new("restart", null, null, null));
    Tick(90025);
    foreach (var p in players)
    {
        Run(p, 90000);
        room.Apply(p, new("pulse", null, null, null) { SeenTimeMs = 90000 });
        Check(!p.Sprinting && p.Loadout.PulseSequence == 0, "Previous round action replayed");
        Run(p, 90025);
        Check(p.Sprinting, "New round action rejected");
    }
    tested.Add(world.Key);
}
Check(tested.Distinct().Count() == 24, "Incomplete map coverage");
File.WriteAllText(args[1], JsonSerializer.Serialize(new { assembly, worlds = tested, teams = 2,
    lastAcceptedMs = 650, firstExpiredMs = 651, renewals = 12, previousRoundIgnored = true,
    legacyHeld = true }, new JsonSerializerOptions { WriteIndented = true }) + "\n");
Console.WriteLine("Verified input age, renewal, expiry, round change and compatibility in 24 worlds.");

static void Check(bool passed, string message)
{
    if (!passed) throw new InvalidDataException(message);
}

internal static class RoomTime
{
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "clock")]
    internal static extern ref Stopwatch Clock(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "_elapsed")]
    internal static extern ref long Elapsed(Stopwatch clock);
}

using System.Diagnostics;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Runtime.Loader;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

// Bind the checker and the server under test in the same load context, including
// when the two publications have different binaries but the same assembly name.
internal static class RoomDamageReplay
{
    internal static T Read<T>(string publication, Type owner, string method)
    {
        var context = new AssemblyLoadContext(owner.Name, isCollectible: true);
        try
        {
            context.LoadFromAssemblyPath(Path.GetFullPath(Path.Combine(publication, "PrismYard.Server.dll")));
            var runner = context.LoadFromAssemblyPath(owner.Assembly.Location);
            var capture = runner.GetType(owner.FullName!, true)!.GetMethod(method, BindingFlags.Static | BindingFlags.NonPublic)!;
            return JsonSerializer.Deserialize<T>((string)capture.Invoke(null, [publication])!)!;
        }
        finally { context.Unload(); }
    }

    internal static string ServerHash(string publication)
    {
        static string Hash(string file) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(file)));
        var actual = Hash(typeof(GameRoom).Assembly.Location);
        if (actual != Hash(Path.Combine(publication, "PrismYard.Server.dll")))
            throw new InvalidDataException("The room loaded a different server from the requested publication.");
        return actual;
    }
}

internal sealed class StationaryDamageRoom
{
    private static readonly ClientCommand Fire = new("pulse", null, null, null);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "clock")] private static extern ref Stopwatch Clock(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "lastMove")] private static extern ref TimeSpan LastMove(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "_elapsed")] private static extern ref long Elapsed(Stopwatch clock);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "players")] private static extern ref List<Player> Participants(GameRoom room);

    private readonly GameRoom room;
    private readonly Dictionary<string,Player> seats = [];
    private (Player Body, double X, double Z)[]? starts;
    private int samples;

    internal StationaryDamageRoom(WorldDefinition world, Func<string,string> modelForSeat)
    {
        room = new GameRoom("opening-sample", world, 8);
        Clock(room).Reset();
        for (int i = 0; i < 16; i++)
        {
            string seat = $"{(i % 2 == 0 ? 'c' : 'a')}{i / 2 + 1}";
            string model = modelForSeat(seat);
            var p = room.TryJoin($"Seat {i + 1}", model)!;
            var spawn = world.Spawn(p.Team, p.Slot);
            if (Label(p) != seat || p.Model != model || spawn.X != p.X || spawn.Z != p.Z)
                throw new InvalidDataException("Unexpected room seat, model or starting position.");
            seats.Add(seat, p);
        }
    }

    internal Player this[string seat] => seats[seat];

    // This counterfactual leaves the original 15 actors in their original seats.
    // A normal Leave starts another series and would prevent the sample shot.
    internal void OmitBeforeFirstShot(string seat)
    {
        if (starts != null || !seats.Remove(seat, out var p) || !Participants(room).Remove(p))
            throw new InvalidOperationException("Can only omit an occupied seat before the first sample.");
    }

    internal string? FireAt(Player shooter, double yaw, bool crouching)
    {
        starts ??= seats.Values.Select(p => (p, p.X, p.Z)).ToArray();
        shooter.SetMovementInput(0, 0, yaw, crouching, false);
        var clock = Clock(room);
        Elapsed(clock) = ++samples * Stopwatch.Frequency / 2;
        LastMove(room) = clock.Elapsed; // Advance magazine cadence with no physics movement between independent samples.
        shooter.Loadout.RestoreOnSpawn();
        int sequence = shooter.Loadout.PulseSequence;
        room.Apply(shooter, Fire);
        if (shooter.Loadout.PulseSequence != sequence + 1) throw new InvalidDataException($"Rejected shot from {Label(shooter)}.");

        string? victim = null;
        foreach (var (p, x, z) in starts)
        {
            if (p.X != x || p.Z != z) throw new InvalidDataException("Actor moved during a stationary shot.");
            if (p.Loadout.Hp < Loadout.FullHealth || p.Loadout.Armor < Loadout.FullArmor)
            {
                if (victim != null || p.Team == shooter.Team) throw new InvalidDataException("Unexpected M4A4 damage.");
                victim = Label(p);
                p.Loadout.RestoreOnSpawn();
            }
            while (p.Outbox.TryRead(out _)) { }
        }
        return victim;
    }

    private static string Label(Player p) => $"{p.Team[0]}{p.Slot + 1}";
}

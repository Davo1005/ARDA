using System.Diagnostics;
using System.Runtime.CompilerServices;
using System.Text.Json;
using PrismYard.Server;

// Advance server time deterministically. Freeze motion between independent samples
// unless a stance explicitly needs a physics step, preserving real command ordering.
internal sealed class Duel
{
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "clock")]
    private static extern ref Stopwatch Clock(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "_elapsed")]
    private static extern ref long Elapsed(Stopwatch clock);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "lastMove")]
    private static extern ref TimeSpan LastMove(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "players")]
    private static extern ref List<Player> Players(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Method, Name = "SnapshotPlayer")]
    private static extern object Snapshot(GameRoom room, Player player, TimeSpan elapsed);

    private readonly GameRoom room;
    internal Player Source { get; }
    internal Player Target { get; }
    internal int Ms { get; private set; }
    internal Loadout Gear => Source.Loadout;
    internal WeaponMagazine Mag => Gear.ActiveMagazine ?? throw new InvalidOperationException();
    internal int Loss => Loadout.FullHealth + Loadout.FullArmor - Target.Loadout.Hp - Target.Loadout.Armor;
    internal JsonElement State => JsonSerializer.SerializeToElement(Snapshot(room, Source, TimeSpan.FromMilliseconds(Ms)));

    internal Duel(WorldDefinition world, int slot, bool bot = false, string mode = GameRoom.ClassicMode)
    {
        room = new GameRoom("simulation", world, 1, mode: mode);
        Clock(room).Reset();
        var first = room.TryJoin("One")!;
        if (bot)
        {
            BotNavigationMesh.Load(world).GetAwaiter().GetResult();
            room.Apply(first, new("console", null, null, null, Command: "bot add 1"));
            Source = Players(room).Single(p => p != first);
            Target = first;
            Gear.Equip(slot);
        }
        else
        {
            Source = first;
            Target = room.TryJoin("Two")!;
            Equip(slot);
        }
        Drain();
    }

    private void Drain()
    {
        foreach (var player in Players(room))
        {
            if (player.OutboxWasFull) throw new InvalidDataException("Fixture client was not consuming snapshots.");
            while (player.Outbox.TryRead(out _)) { }
        }
    }

    private void Step(int advance, int travel = 0)
    {
        Ms += advance;
        var clock = Clock(room);
        Elapsed(clock) = Ms * Stopwatch.Frequency / 1000;
        if (Math.Abs(clock.Elapsed.TotalMilliseconds - Ms) > 0.0001)
            throw new InvalidDataException("This stopwatch cannot resolve the millisecond fixture.");
        LastMove(room) = clock.Elapsed - TimeSpan.FromMilliseconds(travel);
    }

    internal void Tick(int advance, int travel = 0)
    {
        Step(advance, travel);
        room.Tick();
        Drain();
    }

    internal void Equip(int slot) => Send(new("equip", null, null, null, slot));
    internal void Reload() => Send(new("reload", null, null, null));
    internal void Fire(int advance = 0, int travel = 0)
    {
        Step(advance, travel);
        Send(new("pulse", null, null, null));
    }

    internal void Send(ClientCommand command, FairPlayGuard? guard = null)
    {
        room.Apply(Source, command, guard);
        Drain();
    }
}

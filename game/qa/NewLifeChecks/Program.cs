using System.Diagnostics;
using System.Runtime.CompilerServices;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

var loaded = typeof(GameRoom).Assembly.Location;
var digest = Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(loaded)));
Require(File.ReadAllBytes(Path.Combine(args[0], "PrismYard.Server.dll")).AsSpan()
    .SequenceEqual(File.ReadAllBytes(loaded)), "Wrong assembly");
var worlds = new WorldCatalog(Path.Combine(args[0], "wwwroot")).Worlds;
var results = new List<object>();
string[] actions = ["input", "jump", "pulse", "reload", "ping", "equip"];
const long boundary = 1000;
foreach (var world in worlds)
foreach (var restart in new[] { false, true })
foreach (var side in new[] { 0, 1 })
{
    var room = new GameRoom("LIFE", world, 1, mode: "casual");
    var clock = RoomTime.Clock(room);
    clock.Reset();
    var players = new[] { room.TryJoin("First")!, room.TryJoin("Second")! };
    var actor = players[side];
    var peer = players[1 - side];
    var loadout = actor.Loadout;
    var spawn = world.Spawn(actor.Team, actor.Slot);
    var old = actor.SpawnSequence;
    var other = peer.SpawnSequence;

    // Observe the last state delivered to both seats, including private pings.
    string Observe(long ms, int markers = 0)
    {
        RoomTime.Elapsed(clock) = ms * Stopwatch.Frequency / 1000;
        room.Tick();
        string? round = null;
        foreach (var receiver in players)
        {
            JsonElement state = default;
            while (receiver.Outbox.TryRead(out var bytes))
            {
                var doc = JsonSerializer.Deserialize<JsonElement>(bytes);
                if (doc.GetProperty("type").GetString() == "state") state = doc;
            }
            Require(!receiver.OutboxWasFull && state.GetProperty("inputTimeMs").GetInt64() == ms &&
                state.GetProperty("phase").GetString() == "playing", "Snapshot");
            var key = state.GetProperty("roundId").GetString()!;
            round ??= key;
            Require(round == key, "Round mismatch");
            Require(state.GetProperty("teamPings").GetArrayLength() == (receiver == actor ? markers : 0), "Ping");
            var view = state.GetProperty("players").EnumerateArray().Single(p => p.GetProperty("team").GetString() == actor.Team);
            var magazine = view.GetProperty("longAmmo");
            Require(view.GetProperty("spawnSequence").GetInt32() == actor.SpawnSequence &&
                view.GetProperty("activeSlot").GetInt32() == loadout.ActiveSlot &&
                view.GetProperty("pulseSequence").GetInt32() == loadout.PulseSequence &&
                magazine.GetProperty("loaded").GetInt32() == loadout.ActiveMagazine!.Loaded &&
                magazine.GetProperty("reloading").GetBoolean() == loadout.ActiveMagazine.Reloading, "Seat mismatch");
        }
        return round!;
    }

    void Send(string kind, int? seen, long ms)
    {
        var command = kind switch
        {
            "input" => new ClientCommand(kind, 0, 1, spawn.Yaw + .1, Sprint: true),
            "equip" => new ClientCommand(kind, null, null, null, Slot: 27),
            _ => new ClientCommand(kind, null, null, null)
        };
        room.Apply(actor, command with { SeenSpawn = seen, SeenTimeMs = ms });
    }

    void AtSpawn()
    {
        Require(actor.Grounded && !actor.IsMoving && !actor.Crouching && !actor.Sprinting &&
            actor.WalkVelocity == (0d, 0d) && actor.X == spawn.X && actor.Z == spawn.Z &&
            actor.Yaw == spawn.Yaw && loadout.Feedback == 0, "Old movement crossed spawn");
        Require(loadout.ActiveSlot == 19 && loadout.EquipSequence == 0 && loadout.PulseSequence == 1 &&
            loadout.ActiveMagazine is { Loaded: 12, Reserve: 24, Reloading: false }, "Stale shot or equip");
    }

    // Start the transition in motion, with a live trigger impulse and a spent round.
    var priorRound = Observe(720);
    foreach (var kind in actions.Take(3)) Send(kind, old, 720);
    Observe(820);
    Observe(920);
    Observe(boundary);
    Require(actor.Sprinting && loadout.Feedback > 0 && loadout.PulseSequence == 1 &&
        loadout.ActiveMagazine!.Loaded == 11, "Missing precondition");
    if (restart)
        room.Apply(players[0], new("console", null, null, null, Command: "new round"));
    else
        actor.RespawnAt(world, boundary);
    var nextRound = Observe(boundary);
    Require((nextRound != priorRound) == restart && actor.SpawnSequence == old + 1 &&
        peer.SpawnSequence == other + (restart ? 1 : 0), "Unexpected life or round");
    AtSpawn();

    // Older builds omit the spawn number. A sample only one millisecond early
    // must be rejected even though it is inside the normal input age window.
    foreach (var kind in actions.Take(3))
    {
        Send(kind, null, boundary - 1);
        AtSpawn();
    }
    // Equal timestamps cannot discriminate two lives. Exercise the spawn guard.
    foreach (var kind in actions.Where(kind => kind != "reload"))
    {
        Send(kind, old, boundary);
        AtSpawn();
    }
    Observe(boundary + 80);
    AtSpawn();

    // Reuse the exact timestamp with the correct life. Reload must be tested
    // with a partially spent magazine or the full magazine would hide a bug.
    var current = actor.SpawnSequence;
    foreach (var kind in actions.Take(3)) Send(kind, current, boundary);
    Require(actor.Sprinting && !actor.Grounded && loadout.PulseSequence == 2 &&
        loadout.ActiveMagazine!.Loaded == 11, "New actions did not land");
    Send("reload", old, boundary);
    Require(!loadout.ActiveMagazine!.Reloading, "Old reload");
    Send("reload", current, boundary);
    Require(loadout.ActiveMagazine.Reloading, "New reload");
    Send("ping", current, boundary);
    Observe(boundary + 100, 1);
    Require(actor.IsMoving && actor.Y > world.GroundHeight(spawn.X, spawn.Z), "No new movement");
    Send("equip", current, boundary);
    Observe(boundary + 120, 1);
    Require(loadout.ActiveSlot == 27 && loadout.EquipSequence == 1 &&
        loadout.ActiveMagazine is { Loaded: 5, Reserve: 10, Reloading: false }, "New equip");
    results.Add(new { world = world.Key, team = actor.Team, restart, old, current,
        peerDelta = peer.SpawnSequence - other, shots = loadout.PulseSequence, slot = loadout.ActiveSlot });
}
Require(results.Count == 96, "Missing cases");
// Re-selecting the previous firearm can reproduce both the slot and the
// equip sequence from the last life. The spawn number must disambiguate it.
// A defeat preserves the cooldown, while a new round clears it.
var firearms = new List<object>();
foreach (var slot in Enumerable.Range(18, 17))
{
    var profile = FirearmProfile.For(slot);
    var held = 0;
    var cleared = 0;
    foreach (var world in worlds)
    foreach (var restart in new[] { false, true })
    foreach (var side in new[] { 0, 1 })
    {
        var room = new GameRoom("SAME", world, 1, mode: "casual");
        var clock = RoomTime.Clock(room);
        clock.Reset();
        var players = new[] { room.TryJoin("First")!, room.TryJoin("Second")! };
        var p = players[side];
        var kit = p.Loadout;
        var old = p.SpawnSequence;
        void Step(long ms)
        {
            RoomTime.Elapsed(clock) = ms * Stopwatch.Frequency / 1000;
            room.Tick();
        }
        Step(boundary - 1);
        var equip = new ClientCommand("equip", null, null, null, Slot: slot);
        room.Apply(p, equip with { SeenSpawn = old });
        var version = kit.EquipSequence;
        void Act(string kind, int life, long sample) =>
            room.Apply(p, new ClientCommand(kind, null, null, null) {
                SeenTimeMs = sample, SeenSpawn = life, SeenSlot = slot, SeenEquip = version
            });
        Act("pulse", old, boundary - 1);
        Require(kit.ActiveSlot == slot && kit.PulseSequence == 1 &&
            kit.ActiveMagazine!.Loaded == profile.Capacity - 1, "First shot");
        Step(boundary);
        if (restart)
            room.Apply(players[0], new("console", null, null, null, Command: "new round"));
        else
            p.RespawnAt(world, boundary);
        var life = p.SpawnSequence;
        room.Apply(p, equip with { SeenSpawn = life });
        Require(life == old + 1 && kit.ActiveSlot == slot && kit.EquipSequence == version &&
            kit.ActiveMagazine!.Loaded == profile.Capacity, "Same version setup");

        var ready = restart ? boundary : boundary - 1 + profile.CadenceMs;
        if (!restart)
        {
            Step(ready - 1);
            Act("pulse", life, ready - 1);
            Require(kit.PulseSequence == 1 && kit.ActiveMagazine!.Loaded == profile.Capacity, "Cadence lost");
        }
        Step(ready);
        // Use identical slot, equip stamp and current timestamp on both attempts.
        Act("pulse", old, ready);
        Require(kit.PulseSequence == 1 && kit.ActiveMagazine!.Loaded == profile.Capacity, "Replayed shot");
        Act("pulse", life, ready);
        Require(kit.PulseSequence == 2 && kit.ActiveMagazine!.Loaded == profile.Capacity - 1, "Fresh shot");
        Act("reload", old, ready);
        Require(!kit.ActiveMagazine!.Reloading, "Replayed reload");
        Act("reload", life, ready);
        Require(kit.ActiveMagazine.Reloading && players.All(player => !player.OutboxWasFull), "Fresh reload");
        if (restart) cleared++;
        else held++;
    }
    firearms.Add(new { slot, capacity = profile.Capacity, cadenceMs = profile.CadenceMs, held, cleared });
}
File.WriteAllText(args[1], JsonSerializer.Serialize(new { serverSha256 = digest, boundary, actions, results, firearms }) + "\n");
Console.WriteLine($"Verified {results.Count} team and transition cases and {firearms.Count} firearm profiles on both teams.");

if (args.Length == 3) ReloadTransitions.Check(worlds, digest, args[2]);

static void Require(bool ok, string reason)
{
    if (!ok) throw new InvalidDataException(reason);
}

internal static class RoomTime
{
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "clock")]
    internal static extern ref Stopwatch Clock(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Field, Name = "_elapsed")]
    internal static extern ref long Elapsed(Stopwatch clock);
}

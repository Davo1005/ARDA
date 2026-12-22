using System.Diagnostics;
using System.Text.Json;
using PrismYard.Server;

internal static class ReloadTransitions
{
    public static void Check(IReadOnlyList<WorldDefinition> worlds, string digest, string destination)
    {
        var rows = new List<object>();
        foreach (var slot in Enumerable.Range(18, 17))
        {
            var profile = FirearmProfile.For(slot);
            foreach (var restart in new[] { false, true })
            foreach (var offset in new[] { -1, 0, 1 })
            {
                int pending = 0, completed = 0;
                foreach (var world in worlds)
                foreach (var side in new[] { 0, 1 })
                {
                    if (Trial(world, side, restart, slot, profile, offset)) completed++;
                    else pending++;
                }
                rows.Add(new { slot, ms = profile.ReloadMs, restart, offset, pending, completed });
            }
        }
        var report = new { serverSha256 = digest, worlds = worlds.Select(w => w.Key), rows };
        File.WriteAllText(destination, JsonSerializer.Serialize(report) + "\n");
        Console.WriteLine($"Verified {rows.Count * worlds.Count * 2} reload transitions with both seats.");
    }

    // The clock is stopped. At the exact due time the room advances the
    // magazine before processing a command. No wall-clock sleeps are needed.
    private static bool Trial(WorldDefinition world, int side, bool restart, int slot, FirearmProfile profile, int offset)
    {
        var room = new GameRoom("AMMO", world, 1, mode: "casual");
        var clock = RoomTime.Clock(room);
        clock.Reset();
        var seats = new[] { room.TryJoin("First")!, room.TryJoin("Second")! };
        var p = seats[side];
        var old = p.SpawnSequence;
        var other = seats[1 - side].SpawnSequence;
        var full = profile.Capacity;
        const int start = 1000;
        var due = start + profile.ReloadMs;
        var cut = due + offset;
        int time = 0;

        void Require(bool valid, string label)
        {
            if (!valid)
                throw new InvalidDataException($"{world.Key} {p.Team} {slot} {restart} {offset} {time} {label}");
        }
        void Step(int ms)
        {
            Require(ms >= time, "clock");
            time = ms;
            RoomTime.Elapsed(clock) = ms * Stopwatch.Frequency / 1000;
            room.Tick();
        }
        void Send(string action) => room.Apply(p, new ClientCommand(action, null, null, null,
            Slot: action == "equip" ? slot : null) { SeenSpawn = p.SpawnSequence, SeenTimeMs = time });

        // Compare the real serialized states. Reading the magazine object alone
        // cannot detect stale counters or an incorrect remaining time on a peer.
        void Observe(int loaded, int reserve, int remaining, int starts, int completions)
        {
            room.Tick();
            byte[]? reference = null;
            foreach (var seat in seats)
            {
                byte[]? last = null;
                while (seat.Outbox.TryRead(out var payload)) last = payload;
                Require(last != null && !seat.OutboxWasFull, "missing state");
                reference ??= last;
                Require(last.AsSpan().SequenceEqual(reference), "different seats");
            }
            using var doc = JsonDocument.Parse(reference!);
            var state = doc.RootElement;
            Require(state.GetProperty("inputTimeMs").GetInt64() == time &&
                state.GetProperty("phase").GetString() == "playing", "state time");
            var actor = state.GetProperty("players").EnumerateArray()
                .Single(row => row.GetProperty("team").GetString() == p.Team);
            Require(actor.GetProperty("activeSlot").GetInt32() == slot &&
                actor.GetProperty("spawnSequence").GetInt32() == p.SpawnSequence, "wrong life");
            var ammo = actor.GetProperty("longAmmo");
            Require(ammo.GetProperty("loaded").GetInt32() == loaded &&
                ammo.GetProperty("reserve").GetInt32() == reserve, "transfer");
            Require(ammo.GetProperty("reloading").GetBoolean() == (remaining > 0) &&
                ammo.GetProperty("reloadRemainingMs").GetInt32() == remaining &&
                ammo.GetProperty("reloadStartedSequence").GetInt32() == starts &&
                ammo.GetProperty("reloadCompletedSequence").GetInt32() == completions, "reload state");
        }

        Step(start);
        Send("equip");
        Send("pulse");
        Send("reload");
        Observe(full - 1, full * 2, profile.ReloadMs, 1, 0);
        var previous = p.Loadout.ActiveMagazine!;
        Step(due - 1);
        Observe(full - 1, full * 2, 1, 1, 0);
        Step(cut);
        var completed = previous.ReloadCompletedSequence == 1;
        Require(completed == (offset >= 0), "old deadline");
        if (completed) Observe(full, full * 2 - 1, 0, 1, 1);

        if (restart)
            room.Apply(seats[0], new("console", null, null, null, Command: "new round"));
        else
            p.RespawnAt(world, cut);
        Require(p.SpawnSequence == old + 1 && seats[1 - side].SpawnSequence == other + (restart ? 1 : 0),
            "transition");
        Send("equip");
        Require(!ReferenceEquals(previous, p.Loadout.ActiveMagazine), "magazine retained");
        Observe(full, full * 2, 0, 0, 0);
        Send("pulse");
        Send("reload");
        Observe(full - 1, full * 2, profile.ReloadMs, 1, 0);
        // Repeating the command and walking past the old deadline must
        // neither restart the fresh timer nor complete the new reload.
        Step(cut + 1);
        Send("reload");
        Observe(full - 1, full * 2, profile.ReloadMs - 1, 1, 0);
        Step(cut + profile.ReloadMs - 1);
        Observe(full - 1, full * 2, 1, 1, 0);
        Step(cut + profile.ReloadMs);
        Observe(full, full * 2 - 1, 0, 1, 1);
        Step(cut + profile.ReloadMs + 400);
        Observe(full, full * 2 - 1, 0, 1, 1);
        return completed;
    }
}

using System.Collections;
using System.Diagnostics;
using System.Reflection;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

var assembly = Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(typeof(GameRoom).Assembly.Location)));
var worlds = new WorldCatalog(Path.Combine(args[0], "wwwroot")).Worlds;
var samples = new List<object>();
foreach (var world in worlds)
{
    await BotNavigationMesh.Load(world);
    foreach (var mode in new[] { "classic", "gun-game" })
        samples.Add(Collect(world, mode));
}
File.WriteAllBytes(args[1], JsonSerializer.SerializeToUtf8Bytes(new { assembly, samples },
    new JsonSerializerOptions(JsonSerializerDefaults.Web)));

static object Collect(WorldDefinition world, string mode)
{
    const BindingFlags instance = BindingFlags.NonPublic | BindingFlags.Instance;
    var room = new GameRoom("waypane", world, 2, mode: mode);
    var timer = (Stopwatch)typeof(GameRoom).GetField("clock", instance)!.GetValue(room)!;
    timer.Reset();
    var elapsed = typeof(Stopwatch).GetField("_elapsed", instance)!;
    var host = room.TryJoin("Observer") ?? throw new InvalidDataException("Could not seat the observer.");
    room.Apply(host, new ClientCommand("console", null, null, null, Command: "bot add 3"));
    var roster = (List<Player>)typeof(GameRoom).GetField("players", instance)!.GetValue(room)!;
    var players = roster.ToDictionary(p => p.Id);
    var seats = roster.ToDictionary(p => p.Id, p => $"{p.Team[0]}{p.Slot+1}");
    var controllers = (IDictionary)typeof(GameRoom).GetField("botMinds", instance)!.GetValue(room)!;
    if (players.Count != 4) throw new InvalidDataException("Expected four seats.");
    while (host.Outbox.TryRead(out _)) { }

    using var stream = new MemoryStream();
    using var writer = new BinaryWriter(stream);
    int[] steps = [35, 50, 45, 37];
    int tick = 0, frames = 0, fields = 0, aiming = 0, marked = 0, projected = 0;
    var keys = new HashSet<string>();
    for (int ms = 0; ms <= 12000; ms += steps[tick++ % steps.Length])
    {
        elapsed.SetValue(timer, (long)Math.Round(ms * (double)Stopwatch.Frequency / 1000));
        room.Tick();
        byte[]? last = null;
        while (host.Outbox.TryRead(out var raw)) last = raw;
        if (last == null) continue;
        using var snapshot = JsonDocument.Parse(last);
        var state = snapshot.RootElement;
        if (state.GetProperty("type").GetString() != "state") continue;
        if (state.GetProperty("phase").GetString() == "finished") break;
        if (state.GetProperty("phase").GetString() != "playing") continue;

        var rows = state.GetProperty("players");
        if (rows.GetArrayLength() != 4) throw new InvalidDataException("Partial player list.");
        frames++;
        writer.Write(ms);
        foreach (var row in rows.EnumerateArray())
        {
            var player = players[row.GetProperty("id").GetString()!];
            var mind = controllers[player];
            bool current = mind != null &&
                (int)mind.GetType().GetProperty("Spawn", instance)!.GetValue(mind)! == player.SpawnSequence;
            bool target = current && mind!.GetType().GetProperty("Opponent", instance)!.GetValue(mind) != null;
            if (target) aiming++;
            if (row.TryGetProperty("snapYaw", out var flag))
            {
                fields++;
                bool expected = world.Key == "harbor" && player != host && target;
                if (flag.GetBoolean() != expected)
                    throw new InvalidDataException($"Unexpected snapYaw at {world.Key}, {mode}, {ms} ms.");
                if (expected) marked++;
            }
            if (row.GetProperty("spawnSequence").GetInt32() != player.SpawnSequence ||
                row.GetProperty("x").GetDouble() != player.X || row.GetProperty("z").GetDouble() != player.Z ||
                ((target || world.Key != "harbor" || player == host) && row.GetProperty("yaw").GetDouble() != player.Yaw))
                throw new InvalidDataException($"Stale snapshot at {world.Key}, {mode}, {ms} ms.");

            // Random connection IDs map to the same seat in each publication.
            foreach (var item in row.EnumerateObject())
            {
                if (item.Name == "snapYaw") continue;
                keys.Add(item.Name);
                writer.Write(item.Name);
                var value = item.Value.GetRawText();
                if (item.Name == "id" || item.Value.ValueKind == JsonValueKind.Object)
                    foreach (var (id, seat) in seats)
                        value = value.Replace(id, seat, StringComparison.Ordinal);
                writer.Write(value);
            }
            projected++;
        }
    }
    return new { world.Key, world.MapRevision, mode, frames, projected, aiming, fields, marked,
        names = keys.Order().ToArray(), tape = Convert.ToHexStringLower(SHA256.HashData(stream.ToArray())) };
}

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
File.WriteAllBytes(args[1], JsonSerializer.SerializeToUtf8Bytes(new { assembly, samples, probe = RespawnProbe(worlds.Single(w => w.Key == "harbor")) },
    new JsonSerializerOptions(JsonSerializerDefaults.Web)));

static object Collect(WorldDefinition world, string mode)
{
    const BindingFlags instance = BindingFlags.NonPublic | BindingFlags.Instance;
    var room = new GameRoom("towline", world, 2, mode: mode);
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
    int eligible = 0, instant = 0, stale = 0;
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
            bool aimFlag = world.Key == "harbor" && player != host && target;
            if (row.GetProperty("snapYaw").GetBoolean() != aimFlag)
                throw new InvalidDataException($"Unexpected snapYaw at {world.Key}, {mode}, {ms} ms.");
            if (aimFlag) instant++;
            if (mind != null && !current) stale++;
            var heading = current ? mind!.GetType().GetProperty("WalkHeading", instance)!.GetValue(mind) : null;
            bool walking = world.Key == "harbor" && player != host && current && !target &&
                player.IsMoving && heading is double;
            if (walking) eligible++;
            if (row.TryGetProperty("walkYaw", out var flag))
            {
                fields++;
                if (flag.GetBoolean() != walking)
                    throw new InvalidDataException($"Unexpected walkYaw at {world.Key}, {mode}, {ms} ms.");
                if (walking) marked++;
            }
            if (row.GetProperty("yaw").GetDouble() != (walking ? (double)heading! : player.Yaw))
                throw new InvalidDataException($"Wrong public angle at {world.Key}, {mode}, {ms} ms.");
            if (row.GetProperty("spawnSequence").GetInt32() != player.SpawnSequence ||
                row.GetProperty("x").GetDouble() != player.X || row.GetProperty("z").GetDouble() != player.Z || row.GetProperty("y").GetDouble() != player.Y)
                throw new InvalidDataException($"Stale snapshot at {world.Key}, {mode}, {ms} ms.");

            // Random connection IDs map to the same seat in each publication.
            foreach (var item in row.EnumerateObject())
            {
                if (item.Name == "walkYaw") continue;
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
    return new { world.Key, world.MapRevision, mode, frames, projected, aiming, instant, stale, eligible, fields, marked,
        names = keys.Order().ToArray(), tape = Convert.ToHexStringLower(SHA256.HashData(stream.ToArray())) };
}
// Separate room to isolate the first moving frame of a new life, before
// another game tick can replace the controller from the previous spawn.
static object RespawnProbe(WorldDefinition world)
{
    const BindingFlags instance = BindingFlags.NonPublic | BindingFlags.Instance;
    var room = new GameRoom("towline-guard", world, 2, mode: "classic");
    var timer = (Stopwatch)typeof(GameRoom).GetField("clock", instance)!.GetValue(room)!;
    timer.Reset();
    var host = room.TryJoin("Observer") ?? throw new InvalidDataException("Failed to join probe room.");
    room.Apply(host, new ClientCommand("console", null, null, null, Command: "bot add 3"));
    room.Tick();
    var controllers = (IDictionary)typeof(GameRoom).GetField("botMinds", instance)!.GetValue(room)!;
    var bot = controllers.Keys.Cast<Player>().First(p => controllers[p]!.GetType()
        .GetProperty("Opponent", instance)!.GetValue(controllers[p]) == null);
    var old = controllers[bot]!;
    if (old.GetType().GetProperty("WalkHeading", instance)!.GetValue(old) is not double oldHeading)
        throw new InvalidDataException("No previous walk heading in respawn probe.");
    bot.Respawn(world);
    if ((int)old.GetType().GetProperty("Spawn", instance)!.GetValue(old)! == bot.SpawnSequence)
        throw new InvalidDataException("Expected controller from a different life.");
    var snapshot = typeof(GameRoom).GetMethod("SnapshotPlayers", instance)!;
    foreach (var player in new[] { host, bot })
    {
        player.SetInput(1, 0, 1.234);
        player.Move(1d / 60, world);
        if (!player.IsMoving || player.Yaw == oldHeading) throw new InvalidDataException("Insufficient probe movement.");
    }
    var publicPlayers = JsonSerializer.SerializeToElement(snapshot.Invoke(room, [timer.Elapsed]));
    int flags = 0;
    foreach (var player in new[] { host, bot })
    {
        var row = publicPlayers.EnumerateArray().Single(r => r.GetProperty("id").GetString() == player.Id);
        if (row.GetProperty("snapYaw").GetBoolean() || row.GetProperty("yaw").GetDouble() != player.Yaw ||
            row.GetProperty("spawnSequence").GetInt32() != player.SpawnSequence)
            throw new InvalidDataException("Stale aim or life in isolated moving probe.");
        if (row.TryGetProperty("walkYaw", out var flag))
        {
            if (flag.GetBoolean()) throw new InvalidDataException("Incorrect walk flag for human or stale bot.");
            flags++;
        }
    }
    return new { flags, movingHost = true, movingStaleBot = true };
}

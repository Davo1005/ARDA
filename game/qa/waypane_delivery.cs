using System.Collections;
using System.Diagnostics;
using System.Reflection;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

var world = new WorldCatalog(Path.Combine(args[0], "wwwroot")).Get("harbor");
await BotNavigationMesh.Load(world);
var tables = new List<object>();
foreach (var mode in new[] { "classic", "gun-game" })
{
    tables.Add(Play(mode, [50]));
    tables.Add(Play(mode, [35, 50, 37, 52]));
}
var assembly = Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(typeof(GameRoom).Assembly.Location)));
File.WriteAllBytes(args[1], JsonSerializer.SerializeToUtf8Bytes(new { assembly, world.MapRevision, tables },
    new JsonSerializerOptions(JsonSerializerDefaults.Web)));

object Play(string mode, int[] steps)
{
    const BindingFlags fields = BindingFlags.NonPublic | BindingFlags.Instance;
    var room = new GameRoom("breakwater-qa", world, 2, mode: mode);
    var timer = (Stopwatch)typeof(GameRoom).GetField("clock", fields)!.GetValue(room)!;
    timer.Reset();
    var elapsed = typeof(Stopwatch).GetField("_elapsed", fields)!;
    var host = room.TryJoin("Stationary host")!;
    room.Apply(host, new ClientCommand("console", null, null, null, Command: "bot add 3"));
    var minds = (IDictionary)typeof(GameRoom).GetField("botMinds", fields)!.GetValue(room)!;
    var players = ((List<Player>)typeof(GameRoom).GetField("players", fields)!.GetValue(room)!).ToDictionary(p => p.Id);
    if (players.Count != 4 || host.Team != "cyan" || host.Slot != 0)
        throw new InvalidDataException("Unexpected seats");
    while (host.Outbox.TryRead(out _)) { }
    var frames = new List<object>();
    int tick = 0;
    for (int ms = 0; ms <= 90000; ms += steps[tick++ % steps.Length])
    {
        elapsed.SetValue(timer, (long)Math.Round(ms * (double)Stopwatch.Frequency / 1000));
        room.Tick();
        var messages = new List<byte[]>();
        while (host.Outbox.TryRead(out var payload)) messages.Add(payload);
        foreach (var raw in messages.TakeLast(1))
        {
            using var parsed = JsonDocument.Parse(raw);
            var state = parsed.RootElement;
            if (state.GetProperty("type").GetString() != "state") continue;
            if (state.GetProperty("phase").GetString() == "finished") return new { mode, steps, frames };
            if (state.GetProperty("phase").GetString() != "playing") continue;
            var samples = new List<object>();
            foreach (var player in state.GetProperty("players").EnumerateArray())
            {
                // Keep all motion inputs from the recipient's wire state. Seat IDs
                // stand in for ephemeral IDs. Controller labels stay out of the client.
                var body = players[player.GetProperty("id").GetString()!];
                var peer = player.Deserialize<Dictionary<string, object>>()!;
                peer.Remove("name");
                var mind = minds[body];
                bool current = mind != null && (int)mind.GetType().GetProperty("Spawn", fields)!.GetValue(mind)! == body.SpawnSequence;
                bool aiming = current && mind!.GetType().GetProperty("Opponent", fields)!.GetValue(mind) != null;
                if (player.GetProperty("spawnSequence").GetInt32() != body.SpawnSequence ||
                    player.GetProperty("x").GetDouble() != body.X || player.GetProperty("z").GetDouble() != body.Z ||
                    (aiming && player.GetProperty("yaw").GetDouble() != body.Yaw))
                    throw new InvalidDataException($"State came from a different tick in {mode} at {ms} ms");
                samples.Add(new { peer, aiming, current, body.IsMoving, body.Yaw });
            }
            frames.Add(new { ms, samples, roundId = state.GetProperty("roundId").GetString(),
                deviceImpacts = state.GetProperty("deviceImpacts").Clone() });
        }
    }
    return new { mode, steps, frames };
}

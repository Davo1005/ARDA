using System.IO.Compression;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

// Two deliveries in the 24-world replay also use turns with little forward clearance.
if (args is not [var package, var folder, var phase] || phase is not ("before" or "after"))
    throw new ArgumentException("Expected a game directory, an output directory and before or after.");
string Hash(string path) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
var server = Hash(typeof(Player).Assembly.Location);
if (server != Hash(Path.Combine(package, "PrismYard.Server.dll")))
    throw new InvalidOperationException("Load the replay assembly from the specified game.");
var catalog = new WorldCatalog(Path.Combine(package, "wwwroot"));
var options = new JsonSerializerOptions(JsonSerializerDefaults.Web);
Directory.CreateDirectory(folder);
await Replay("yerevan", "cyan", 1, "station");
await Replay("marrakesh", "amber", 5, "spawn");

async Task Replay(string key, string team, int slot, string routeId)
{
    var world = catalog.Get(key);
    var mesh = await BotNavigationMesh.Load(world);
    var goal = Destination();
    var bot = new Player("Visitor", team, slot: slot);
    bot.Respawn(world);
    var route = new BotRoute();
    var plans = new List<object>();
    var frames = new List<object>();
    var busy = new HashSet<int>();
    for (int tick = 0; tick < 7200; tick++)
    {
        var now = TimeSpan.FromSeconds(tick / 60d);
        if (route.NeedsPlan(now, goal))
        {
            route.Plan(mesh, BotPoint.At(bot), goal, busy, now);
            plans.Add(new { tick, cells = route.Cells.ToArray() });
        }
        var prior = bot.WallContactSequence;
        route.Steer(bot, mesh, now, null);
        bot.Move(1d / 60, world);
        if (!bot.Grounded || !world.CanOccupy(bot.X, bot.Z))
            throw new InvalidOperationException($"Invalid step in {routeId} at {tick}.");
        int[] walls = prior == bot.WallContactSequence ? [] : world.Blocks
            .Select((block, index) => (block, index))
            .Where(pair => bot.Y < pair.block.H &&
                Math.Abs(bot.X - pair.block.X) <= pair.block.W / 2 + Arena.PlayerRadius + 1e-9 &&
                Math.Abs(bot.Z - pair.block.Z) <= pair.block.D / 2 + Arena.PlayerRadius + 1e-9)
            .Select(pair => pair.index).ToArray();
        frames.Add(new { tick, bot.X, bot.Y, bot.Z, bot.Yaw, bot.IsMoving,
            contacts = bot.WallContactSequence, walls, route.Cursor });
        if (route.Arrived) break;
    }
    if (!route.Arrived || plans.Count != 1 || BotPoint.At(bot).Distance(goal) > .8)
        throw new InvalidOperationException($"Arrival failed on {routeId}.");
    string seat = $"{team[0]}{slot + 1}";
    var traces = new Dictionary<string, object>
    {
        [seat] = new { team, slot, bot.Model, bot.Loadout.ActiveSlot, frames, plans }
    };
    var file = Path.Combine(folder, $"{routeId}-{phase}.json.gz");
    using var stream = File.Create(file);
    using var compressed = new GZipStream(stream, CompressionLevel.SmallestSize);
    JsonSerializer.Serialize(compressed, new { server, world.MapRevision, goal, traces }, options);
    Console.WriteLine($"{routeId} {seat} {frames.Count} ticks, {bot.WallContactSequence} contacts");

    BotPoint Destination()
    {
        if (routeId == "station")
        {
            var room = world.Rooms.Single(room => room.Id == "station-waiting-room");
            return new(room.X, room.Z);
        }
        var opponent = world.Spawn(team == "cyan" ? "amber" : "cyan", slot);
        return new(opponent.X, opponent.Z);
    }
}

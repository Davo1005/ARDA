using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

static string Hash(string file) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(file)));

var publication = args[0];
var server = Hash(Path.Combine(publication, "PrismYard.Server.dll"));
if (server != Hash(typeof(Player).Assembly.Location))
    throw new InvalidDataException("Wrong walk assembly");
var world = new WorldCatalog(Path.Combine(publication, "wwwroot")).Get("lisbon");
var mesh = await BotNavigationMesh.Load(world);
using var tour = JsonDocument.Parse(File.ReadAllBytes(args[1]));
var views = tour.RootElement.EnumerateArray().ToArray();
var trips = new List<object>();
foreach (var team in new[] { "cyan", "amber" })
foreach (var crouch in new[] { false, true })
for (int slot = 0; slot < 8; ++slot)
{
    var actor = new Player("Lift guide", team, slot: slot);
    actor.Respawn(world);
    var walker = new PublishedRouteWalker(world, mesh, actor, crouch);
    var start = BotPoint.At(actor);
    var steps = new List<object>();
    foreach (var view in views)
    {
        var name = view.GetProperty("name").GetString();
        var pose = new BotPoint(view.GetProperty("x").GetDouble(), view.GetProperty("z").GetDouble());
        var yaw = view.GetProperty("yaw").GetDouble();
        var (dx, dz) = Math.SinCos(yaw);
        walker.Walk(pose, approach: true);
        var at = BotPoint.At(actor);
        var torso = world.TracePulse(at.X, actor.TorsoY, at.Z, dx, dz, 0, 16)?.Distance;
        var eye = world.TracePulse(at.X, actor.Y + 1.33 - actor.StanceLowering, at.Z, dx, dz, 0, 16)?.Distance;
        if (Math.Abs(actor.Y) > .002 || at.Distance(pose) > .002)
            throw new InvalidDataException($"Invalid pose at {name}");
        walker.Walk(new(at.X + .2 * dx, at.Z + .2 * dz));
        var step = at.Distance(BotPoint.At(actor));
        if (Math.Abs(.2 - step) > .003 || Math.Abs(actor.Y) > .002 ||
            Math.Abs(Math.IEEERemainder(actor.Yaw - yaw, Math.Tau)) > .003)
            throw new InvalidDataException($"Wrong step at {name}");
        steps.Add(new { name, at, yaw, step, torso, eye });
    }
    walker.Walk(start, approach: true);
    var error = BotPoint.At(actor).Distance(start);
    if (error > .002) throw new InvalidDataException("Lift berth exceeded 2 mm");
    trips.Add(new { team, seat = slot + 1, crouch, start, steps, error, walker.Ticks, walker.Replans });
}
File.WriteAllText(args[2], JsonSerializer.Serialize(new {
    world.MapRevision, serverSha256 = server, guideSha256 = Hash(args[1]), trips
}, new JsonSerializerOptions(JsonSerializerDefaults.Web)));
Console.WriteLine($"Cerulean Lift: {trips.Count * views.Length} guide visits and {trips.Count} returns.");

// The ordinary arrival tapes stop at each racer's first deck visit. Replay
// the same two mark controls up to the slowest finish to get both torso
// endpoints while the other player is still approaching the deck.
using var windows = JsonDocument.Parse(File.ReadAllBytes(args[3]));
var races = windows.RootElement;
if (races.GetProperty("mapRevision").GetString() != world.MapRevision ||
    races.GetProperty("serverSha256").GetString() != server)
    throw new InvalidDataException("Lift publication does not match the race file.");
var through = races.GetProperty("contacts").EnumerateArray().Max(r => r.GetProperty("throughTick").GetInt32());
OpeningRaces.RecordTorsos(world, mesh, through, args[4]);

internal static partial class OpeningRaces
{
    internal static void RecordTorsos(WorldDefinition world, BotNavigationMesh mesh, int through, string output)
    {
        var deck = world.Frontline!.WalkSurfaces.Single(s => s.StartY == s.EndY && s.StartY > 0);
        var paths = new Dictionary<string, List<double[]>>();
        foreach (var team in new[] { "cyan", "amber" })
        for (int slot = 0; slot < 8; slot++)
        foreach (var mark in "AB")
        {
            var trial = new Racer(world, deck, team, slot, mark == 'A');
            var samples = new List<double[]>();
            paths[$"{team[0]}{slot + 1}-{mark}"] = samples;
            for (int tick = 0; tick <= through; tick++)
            {
                if (tick > 0) trial.Move(world, mesh, deck, tick);
                var actor = trial.Body;
                samples.Add([actor.X, actor.TorsoY, actor.Z]);
            }
        }
        File.WriteAllText(output, JsonSerializer.Serialize(paths));
    }
}

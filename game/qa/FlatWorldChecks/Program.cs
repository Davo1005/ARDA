using System.Security.Cryptography;
using System.Text.Json;

if (args is ["--stances", var publishedDirectory])
{
    var root = Path.GetFullPath(publishedDirectory);
    var flatArena = new ServerPhysics(Path.Combine(root, "PrismYard.Server.dll"), Path.Combine(root, "wwwroot"), "kiln-arcade");
    CheckStances(flatArena);
    return 0;
}

if (args.Length is < 2 or > 3)
{
    Console.Error.WriteLine("Usage: FlatWorldChecks <published directory> <output.json> [baseline.json]");
    return 2;
}

const string world = "kiln-arcade";
var publish = Path.GetFullPath(args[0]);
var server = Path.Combine(publish, "PrismYard.Server.dll");
var webRoot = Path.Combine(publish, "wwwroot");
var map = Path.Combine(webRoot, "assets", "maps", world + ".json");
var physics = new ServerPhysics(server, webRoot, world);
var player = physics.Spawn();
var samples = new List<MotionSample>();
var initial = player.Feet;
Record("spawn");
player.Input(1, 0);
Advance("walk", 16);
player.Input(0, 0);
Advance("brake", 18);
var stopped = player.Feet;
Advance("stationary", 8);
Require(stopped == player.Feet && double.Hypot(initial.X - stopped.X, initial.Z - stopped.Z) > 0.1,
    "A walk followed by released input must reach a stable position.");
var initialLandings = player.Landings;
Require(player.Grounded && stopped.Y == 0 && player.Jump(), "The player must jump from the flat floor.");
Advance("jump-and-land", 42);
Require(samples.Any(s => !s.Grounded && s.Y > 0), "The jump must have airborne samples.");
Require(player.Grounded && player.Feet == stopped && player.Landings == initialLandings + 1,
    "The jump must produce one landing on the same flat position.");
const double positionToleranceMetres = 1e-12;
bool? baselineMatches = null;
bool? exactSampleMatch = null;
double? maxCoordinateDifference = null;
if (args.Length == 3)
{
    using var baseline = JsonDocument.Parse(File.ReadAllBytes(args[2]));
    var expected = baseline.RootElement.GetProperty("samples").Deserialize<MotionSample[]>()!;
    exactSampleMatch = expected.SequenceEqual(samples);
    var paired = expected.Zip(samples).ToList();
    maxCoordinateDifference = paired.Max(pair => Math.Max(Math.Abs(pair.First.X - pair.Second.X),
        Math.Max(Math.Abs(pair.First.Y - pair.Second.Y), Math.Abs(pair.First.Z - pair.Second.Z))));
    baselineMatches = expected.Length == samples.Count && maxCoordinateDifference <= positionToleranceMetres &&
        paired.All(pair => pair.First.Action == pair.Second.Action && pair.First.Grounded == pair.Second.Grounded &&
            pair.First.Landings == pair.Second.Landings) &&
        baseline.RootElement.GetProperty("mapSha256").GetString() == FileHash(map);
}
var report = new
{
    world, serverSha256 = FileHash(server), mapSha256 = FileHash(map), tickSeconds = 1.0 / 60,
    execution = "Isolated published server Player.Move, SetInput and TryJump; no live player connection.",
    baselineSha256 = args.Length == 3 ? FileHash(args[2]) : null, baselineMatches,
    positionToleranceMetres, exactSampleMatch, maxCoordinateDifference,
    peakY = samples.Max(s => s.Y), initialLandings, finalLandings = player.Landings, samples
};
using (var file = new FileStream(args[1], FileMode.CreateNew))
{
    JsonSerializer.Serialize(file, report, new JsonSerializerOptions { WriteIndented = true });
}
Console.WriteLine($"Recorded {samples.Count} samples for {world}. Peak {report.peakY:F6}, landings {player.Landings - initialLandings}.");
return baselineMatches == false ? 1 : 0;

void Record(string action)
{
    var feet = player.Feet;
    samples.Add(new(action, feet.X, feet.Y, feet.Z, player.Grounded, player.Landings));
}

void Advance(string action, int ticks)
{
    for (var i = 0; i < ticks; i++)
    {
        player.Tick();
        Record(action);
    }
}

static void CheckStances(ServerPhysics arena)
{
    foreach (var (name, crouch, sprint, slot, expected) in new[] {
        ("walk", false, false, 19, 6d), ("sprint", false, true, 19, 8.4),
        ("crouch", true, false, 19, 3d), ("both modifiers", true, true, 19, 3d),
        ("knife walk", false, false, 35, 7.08), ("knife sprint", false, true, 35, 9.912),
        ("knife crouch", true, false, 35, 3.54) })
    {
        var walker = arena.Spawn();
        walker.Equip(slot);
        walker.SetStanceInput(1, 0, crouch, sprint);
        for (var i = 0; i < 24; i++) walker.Tick();
        var start = walker.Feet;
        for (var i = 0; i < 12; i++) walker.Tick();
        var speed = double.Hypot(walker.Feet.X - start.X, walker.Feet.Z - start.Z) / .2;
        Require(Math.Abs(speed - expected) < 1e-8 && walker.Stance == (crouch, sprint && !crouch),
            $"Expected {name} at {expected} m/s, measured {speed} with flags {walker.Stance}.");
        walker.SetStanceInput(0, 0, false, true);
        Require(walker.Stance == (false, false), "A stationary player cannot sprint.");
        walker.Input(0, 0);
        Require(walker.Stance == (false, false), "Legacy input must reset both stance modifiers.");
        Console.WriteLine($"{name}: {speed:F3} m/s");
    }
}

static string FileHash(string path) =>
    Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));

static void Require(bool success, string message)
{
    if (!success) throw new InvalidDataException(message);
}

internal sealed record MotionSample(string Action, double X, double Y, double Z, bool Grounded, int Landings);

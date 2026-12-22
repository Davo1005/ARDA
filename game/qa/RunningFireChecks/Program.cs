using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

if (args.Length != 2)
    throw new ArgumentException("Supply an extracted player folder and a new output file.");
string Digest(string name) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(name)));
var server = Digest(Path.Combine(args[0], "PrismYard.Server.dll"));
if (server != Digest(typeof(Player).Assembly.Location))
    throw new InvalidOperationException("Loaded a different game.");
var catalog = new WorldCatalog(Path.Combine(args[0], "wwwroot"));
var steps = new Dictionary<string, double[]>();
foreach (var hz in new[] { 10, 20, 30, 45, 60, 90, 120, 144, 240 })
    steps.Add(hz.ToString(), [1d / hz]);
steps["mixed"] = [.013, .043, .007, .084, .035, .018];
var trials = new List<object>();
foreach (var world in catalog.Worlds)
foreach (var team in new[] { "cyan", "amber" })
foreach (var slot in Enumerable.Range(0, 8))
{
    var runs = new List<int[]>();
    foreach (var ticks in steps.Values)
    foreach (var weapon in new[] { 19, 35 })
    {
        var player = new Player("Runner", team, slot: slot);
        player.Respawn(world);
        player.Loadout.Equip(weapon);
        player.SetMovementInput(1, 0, player.Yaw, false, true);
        var origin = (player.X, player.Z);
        var elapsed = 0d;
        var first = -1;
        for (int i = 0; elapsed < 1 - 1e-12; i++)
        {
            var dt = Math.Min(ticks[i % ticks.Length], 1 - elapsed);
            player.Move(dt, world);
            elapsed += dt;
            if (first == -1 && player.WallContactSequence > 0)
                first = (int)Math.Round(elapsed * 1000);
        }
        runs.Add([first, player.WallContactSequence, (int)Math.Round(1000 * double.Hypot(
            player.X - origin.X, player.Z - origin.Z))]);
    }
    trials.Add(new { world = world.Key, team, slot, runs });
}
var report = new { server, schedules = steps.Keys, weapons = new[] {19,35}, trials };
using var file = File.Open(args[1], FileMode.CreateNew);
JsonSerializer.Serialize(file,report);
Console.WriteLine($"Checked {trials.Count} starts on {steps.Count} schedules with two weapons.");

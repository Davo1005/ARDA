using PrismYard.Server;
using System.Text.Json;

internal static partial class OpeningRaces
{
    internal static async Task SpindleWater(string publication, string output)
    {
        var root = Path.GetFullPath(publication);
        var serverSha256 = Hash(Path.Combine(root, "PrismYard.Server.dll"));
        if (serverSha256 != Hash(typeof(Player).Assembly.Location))
            throw new InvalidDataException("Rebuild against this publication.");

        var world = new WorldCatalog(Path.Combine(root, "wwwroot")).Get("cape-town");
        var mesh = await BotNavigationMesh.Load(world);
        var stops = new (string Name, BotPoint Goal)[] {
            ("Water point", new(-3.204, -12.067)),
            ("Twin sails", new(-4.839, -19.952)),
            ("Harbour receiver", new(8.917, 2.471)),
            ("Dock carrier", new(16.784, -1.392))
        };
        var results = new List<object>();
        foreach (var team in new[] { "cyan", "amber" })
        for (int slot = 0; slot < 8; slot++)
        {
            var bot = new Player("Water carrier", team, slot: slot);
            bot.Respawn(world);
            var spawn = BotPoint.At(bot);
            var legs = new List<object>();
            // Keep the exact arrival pose for each new plan. No respawn or adjusted waypoints.
            foreach (var (name, goal) in stops.Concat(stops.Reverse().Skip(1)).Append(("Start", spawn)))
            {
                var route = new BotRoute();
                var origin = BotPoint.At(bot);
                var plans = 0;
                for (int tick = 0; ; tick++)
                {
                    if (tick >= 120 * Rate)
                        throw new InvalidDataException($"Stalled at {BotPoint.At(bot)} before {name}.");
                    var now = TimeSpan.FromSeconds(tick / (double)Rate);
                    if (tick % 24 == 0 && route.NeedsPlan(now, goal))
                    {
                        route.Plan(mesh, BotPoint.At(bot), goal, new HashSet<int>(), now);
                        plans++;
                        if (route.Cells.Count == 0)
                            throw new InvalidDataException($"Empty route from {BotPoint.At(bot)} to {name}.");
                    }
                    route.Steer(bot, mesh, now, null);
                    bot.Move(1d / Rate, world);
                    if (!bot.Grounded || !world.CanOccupy(bot.X, bot.Z))
                        throw new InvalidDataException("Carrier left the floor.");
                    if (!route.Arrived) continue;
                    var end = BotPoint.At(bot);
                    var error = end.Distance(goal);
                    if (error > .81) throw new InvalidDataException($"Missed {name} by {error} metres.");
                    legs.Add(new { name, origin, goal, end, error, plans, ticks = tick + 1 });
                    break;
                }
            }
            results.Add(new { team, slot = slot + 1, spawn, legs });
        }
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
        File.WriteAllText(output, JsonSerializer.Serialize(new { world.MapRevision, serverSha256, tickRate = Rate, results }, Format));
        Console.WriteLine("Spindle Quay: 16 water circuits, eight consecutive bot plans per start.");
    }
}

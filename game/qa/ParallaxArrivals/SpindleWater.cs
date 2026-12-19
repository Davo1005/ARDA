using PrismYard.Server;
using System.Text.Json;

internal static partial class OpeningRaces
{
    internal static async Task DeliveryCircuits(string publication, string output, string? courierRelease = null)
    {
        var root = Path.GetFullPath(publication);
        var serverSha256 = Hash(Path.Combine(root, "PrismYard.Server.dll"));
        if (serverSha256 != Hash(typeof(Player).Assembly.Location))
            throw new InvalidDataException("Rebuild against this publication.");

        var web = Path.Combine(root, "wwwroot");
        var coil = courierRelease != null;
        var world = new WorldCatalog(web).Get(coil ? "tokyo" : "cape-town");
        var mesh = await BotNavigationMesh.Load(world);
        if (courierRelease != null)
        {
            MarketSeats(world, mesh, web, output, courierRelease, serverSha256);
            output += "-couriers.json";
        }
        (string Name, BotPoint Goal)[] stops = coil ? [
            ("Sealed letter", new(-3.51, -17.829)),
            ("Courier lockers", new(6.557, -20.093)),
            ("Dispatch gate", new(0, -16)),
            ("Parcel hold", new(5.226, 10.33)),
            ("Sorting gantry", new(7.796, 19.933))
        ] : [
            ("Water point", new(-3.204, -12.067)),
            ("Twin sails", new(-4.839, -19.952)),
            ("Harbour receiver", new(8.917, 2.471)),
            ("Dock carrier", new(16.784, -1.392))
        ];
        var results = new List<object>();
        foreach (var team in new[] { "cyan", "amber" })
        for (int slot = 0; slot < 8; slot++)
        {
            var bot = new Player(coil ? "Market courier" : "Water carrier", team, slot: slot);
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
        Console.WriteLine(coil ? "Coil Market: 16 courier circuits, ten legs per start."
                               : "Spindle Quay: 16 water circuits, eight consecutive bot plans per start.");
    }
}

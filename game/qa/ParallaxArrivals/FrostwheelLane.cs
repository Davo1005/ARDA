using PrismYard.Server;
using System.Text.Json;

internal static partial class OpeningRaces
{
    private sealed record LaneLeg(BotPoint Goal, BotPoint Start, BotPoint End, BotPoint? LastCell,
        int Plans, int EmptyPlans, int AnchorRetries, int LastTick, bool Arrived,
        double MinX, double MaxX, double MaxY);

    internal static async Task FrostwheelLane(string publication, string output, string expectation)
    {
        if (expectation is not ("known" or "fixed"))
            throw new ArgumentException("Expect the published failure (known) or a corrected exit (fixed).");
        var root = Path.GetFullPath(publication);
        var serverSha256 = Hash(Path.Combine(root, "PrismYard.Server.dll"));
        if (serverSha256 != Hash(typeof(Player).Assembly.Location))
            throw new InvalidDataException("Rebuild against this publication.");
        var world = new WorldCatalog(Path.Combine(root, "wwwroot")).Get("montreal");
        var mesh = await BotNavigationMesh.Load(world);
        var stop = new BotPoint(17.47, -14.05);
        var north = new BotPoint(17.475, -8);
        var south = new BotPoint(17.475, -18);
        const int limit = 7200;
        const double arrivedRadius = .075;

        LaneLeg Travel(Player bot, BotPoint goal, BotPoint? previousCell = null)
        {
            var start = BotPoint.At(bot);
            var route = new BotRoute();
            double minX = bot.X, maxX = bot.X, maxY = bot.Y;
            int plans = 0, empty = 0, retries = 0;
            for (int tick = 0; ; tick++)
            {
                var now = TimeSpan.FromSeconds(tick / (double)Rate);
                if (tick % 24 == 0 && route.NeedsPlan(now, goal))
                {
                    var position = BotPoint.At(bot);
                    route.Plan(mesh, position, goal, new HashSet<int>(), now);
                    plans++;
                    if (route.Cells.Count == 0)
                    {
                        empty++;
                        // Diagnostic only. Plan from the cell just reached while keeping the body
                        // at its actual feet. Steer already treats this distance as arrival.
                        if (previousCell is BotPoint cell && position.Distance(cell) < arrivedRadius
                            && world.CanOccupy(cell.X, cell.Z)
                            && Math.Abs(world.GroundHeight(cell.X, cell.Z) - bot.Y) < 1e-8)
                        {
                            route.Plan(mesh, cell, goal, new HashSet<int>(), now);
                            retries++;
                        }
                    }
                }
                route.Steer(bot, mesh, now, null);
                bot.Move(1d / Rate, world);
                minX = Math.Min(minX, bot.X);
                maxX = Math.Max(maxX, bot.X);
                maxY = Math.Max(maxY, bot.Y);
                if (!world.CanOccupy(bot.X, bot.Z) || !bot.Grounded)
                    throw new InvalidDataException("Lane bot left the walkable floor.");
                if (route.Arrived || tick == limit)
                {
                    var end = BotPoint.At(bot);
                    if (route.Arrived && end.Distance(goal) > .81)
                        throw new InvalidDataException("Lane bot missed its destination.");
                    return new(goal, start, end, route.Cells.Count == 0 ? null : mesh.Point(route.Cells[^1]),
                               plans, empty, retries, tick, route.Arrived, minX, maxX, maxY);
                }
            }
        }

        var trials = new List<object>();
        int blocked = 0, rescued = 0, controls = 0;
        foreach (var team in new[] { "cyan", "amber" })
        for (int slot = 0; slot < 8; slot++)
        {
            var bot = new Player("East lane", team, slot: slot);
            bot.Respawn(world);
            var approach = Travel(bot, stop);
            if (!approach.Arrived || approach.LastCell is not BotPoint cell)
                throw new InvalidDataException("Lane approach failed.");
            var offset = approach.End.Distance(cell);
            var canWalkToLastCell = mesh.CanWalk(approach.End, cell);
            var exit = Travel(bot, north);
            if (!exit.Arrived) blocked++;

            var control = new Player("East lane", team, slot: slot);
            control.Respawn(world);
            if (Travel(control, stop) != approach) throw new InvalidDataException("Approaches differed.");
            var retry = Travel(control, north, cell);
            if (retry.Arrived && !exit.Arrived) rescued++;
            if (retry.Arrived) controls++;
            if (expectation == "known" && (exit.Arrived != (team == "amber" && slot == 7)
                || exit.Arrived != canWalkToLastCell || offset >= arrivedRadius
                || exit.EmptyPlans != (exit.Arrived ? 0 : limit / 24 + 1)
                || retry.AnchorRetries != (exit.Arrived ? 0 : 1)))
                throw new InvalidDataException("Known exit or anchor failure signature changed.");
            if (expectation == "fixed" && (exit.EmptyPlans > 0 || retry.AnchorRetries > 0))
                throw new InvalidDataException("The corrected route should leave without an empty plan.");
            var southbound = Travel(control, south);
            var northbound = Travel(control, north);
            trials.Add(new { team, slot = slot + 1, approach, offset, canWalkToLastCell, exit, retry,
                             southbound, northbound });
            if (!southbound.Arrived || !northbound.Arrived)
                throw new InvalidDataException("Through route failed.");
        }
        var report = new
        {
            sector = "Frostwheel", world.MapRevision, serverSha256, tickRate = Rate, stop, north, south,
            expectation, limit, arrivedRadius, blocked, rescued, controls,
            method = "From each spawn, stop beside the eastern deck edge and request a new route north. " +
                "The first exit uses the published bot planner. The second is a diagnostic. After an empty " +
                "plan it may retry from the previous cell without moving the player. The last two legs " +
                "request goals south and north using the published planner. Tick 0 is the first step.",
            trials
        };
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
        File.WriteAllText(output, JsonSerializer.Serialize(report,
            new JsonSerializerOptions(JsonSerializerDefaults.Web) { WriteIndented = true, NewLine = "\n" }) + "\n");
        Console.WriteLine($"Frostwheel: {blocked} blocked exits, {rescued} diagnostic recoveries, {controls} completed controls.");
        if (blocked != (expectation == "known" ? 15 : 0) || rescued != blocked || controls != 16)
            throw new InvalidDataException("Unexpected lane result. Inspect the report before claiming a pass.");
    }
}

using System.Text.Json;
using PrismYard.Server;

// Exercise the current return cell only. Compare all control updates directly
// with the published BotRoute to catch differences in the instrumented copy.
internal static class Matrix
{
    internal sealed record Visit(int Steps, int[] Hits, int[] Plans, int Response);

    internal static void Run(WorldDefinition world, BotNavigationMesh mesh, string file)
    {
        var rows = new List<object>();
        foreach (var hz in new[] { 20, 60 })
        foreach (var gaze in new[] { "free", "east", "west", "northEast" })
        foreach (var ms in Enumerable.Range(22, 25).Select(n => 50 * n).Prepend(0))
        foreach (var gap in ms == 0 ? new[] { 0 } : Enumerable.Range(1, 28).Select(n => 50 * n))
        {
            var yaw = gaze switch
            {
                "free" => (double?)null,
                "east" => Math.PI / 2,
                "west" => -Math.PI / 2,
                _ => Math.PI / 4
            };
            var flip = ms * hz / 1000;
            var back = (ms + gap) * hz / 1000;
            var busy = new HashSet<int>();
            var shelf = new BotPoint(30.5, -2.85);
            Visit RunOne(string mode)
            {
                var check = mode == "observe";
                var reference = new BotRoute();
                var route = new TrialRoute();
                var actor = new Player("Relay", "amber", slot: 0);
                var mirror = new Player("Relay", "amber", slot: 0);
                actor.Respawn(world);
                mirror.Respawn(world);
                var from = BotPoint.At(actor);
                TrialRoute.Enabled = false;
                Probe.Rule = "original";
                Forecast.Mode = mode;
                Forecast.Result = null;
                var response = 0;
                var returning = false;
                var hits = new List<int>();
                var plans = new List<int>();
                for (var i = 0; i < 75 * hz; i++)
                {
                    var now = TimeSpan.FromSeconds((double)i / hz);
                    var reverse = i >= flip && i < back;
                    var target = reverse ? from : shelf;
                    var plan = route.NeedsPlan(now, target);
                    Forecast.Step = 0;
                    Forecast.Responded = false;
                    if (check && plan != reference.NeedsPlan(now, target))
                        throw new InvalidDataException("Different retry deadline");
                    if (plan)
                    {
                        if (!reverse && returning) Forecast.Step = i + 1;
                        returning = reverse;
                        plans.Add(i);
                        route.Plan(mesh, BotPoint.At(actor), target, busy, now);
                        if (check)
                        {
                            reference.Plan(mesh, BotPoint.At(mirror), target, busy, now);
                            if (!reference.Cells.SequenceEqual(route.Cells))
                                throw new InvalidDataException("Different entry or cell order");
                        }
                    }
                    var previous = actor.WallContactSequence;
                    route.Steer(actor, mesh, now, yaw);
                    if (Forecast.Step > 0 && Forecast.Responded) response = i + 1;
                    actor.Move(1d / hz, world);
                    if (!actor.Grounded || !world.CanOccupy(actor.X, actor.Z))
                        throw new InvalidDataException("Illegal footprint");
                    if (previous != actor.WallContactSequence) hits.Add(i + 1);
                    if (check)
                    {
                        reference.Steer(mirror, mesh, now, yaw);
                        mirror.Move(1d / hz, world);
                        if (actor.X != mirror.X || actor.Z != mirror.Z || actor.Yaw != mirror.Yaw
                            || actor.WalkVelocity != mirror.WalkVelocity || route.Cursor != reference.Cursor
                            || actor.WallContactSequence != mirror.WallContactSequence)
                            throw new InvalidDataException($"Instrumented route mismatch at {i}");
                    }
                    if (i >= back && route.Arrived && BotPoint.At(actor).Distance(shelf) < .5)
                        return new Visit(i + 1, hits.ToArray(), plans.ToArray(), response);
                }
                throw new InvalidDataException("No arrival");
            }
            var original = RunOne("observe");
            var brake = RunOne("brake");
            var side = RunOne("side");
            rows.Add(new { hz, gaze, ms, gap, original, brake, side });
        }
        File.WriteAllText(file, JsonSerializer.Serialize(rows, new JsonSerializerOptions(JsonSerializerDefaults.Web)));
        Console.WriteLine($"Compared {rows.Count} current-entry schedules with the published route.");
    }
}

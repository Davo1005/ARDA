using PrismYard.Server;
using System.Text.Json;

// Private second-turn replay on the released entry. Hold the return request
// and its restoration at 2,250 and 2,800 ms. One step lasts 50/3 ms at 60 Hz.
internal static class SaltClock
{
    private sealed record Visit(int Thirds, int Steps, int[] Hits, int[] Plans, int Response,
        double RestoredYaw, double[] RestoredFeet, int[] FirstCells);

    internal static void Run(WorldDefinition world, BotNavigationMesh mesh, string file)
    {
        var busy = new HashSet<int>();
        var shelf = new BotPoint(30.5, -2.85);
        var cases = new List<object>();
        foreach (var gaze in new[] { "free", "east", "west", "northEast" })
        foreach (int step in new[] { 0, 168, 169, 170, 171, 172 })
        for (int ms = step == 0 ? 0 : 1; ms <= (step == 0 ? 0 : step == 168 ? 33 : 100); ms++)
        {
            double? facing = gaze switch
            {
                "east" => Math.PI / 2, "west" => -Math.PI / 2, "northEast" => Math.PI / 4, _ => null
            };
            Visit VisitWith(string mode)
            {
                Forecast.Mode = mode;
                Forecast.Result = null;
                TrialRoute.Enabled = false;
                Probe.Rule = "original";
                var route = new TrialRoute();
                var reference = new BotRoute();
                var actor = new Player("Relay", "amber", slot: 0);
                var mirror = new Player("Relay", "amber", slot: 0);
                actor.Respawn(world);
                mirror.Respawn(world);
                var home = BotPoint.At(actor);
                var hits = new List<int>();
                var plans = new List<int>();
                var entries = new List<int>();
                int elapsed = 0, response = 0;
                var restoredYaw = 0d;
                double[] feet = [];
                for (int i = 1; i <= 4500; ++i)
                {
                    int dt = i == step ? 3 * ms : step == 168 && i == 167 ? 100 - 3 * ms : 50;
                    var now = TimeSpan.FromSeconds(elapsed / 3000d);
                    var goal = elapsed >= 6750 && elapsed < 8400 ? home : shelf;
                    Forecast.Step = 0;
                    Forecast.Responded = false;
                    var plan = route.NeedsPlan(now, goal);
                    if (i <= 169 || mode == "observe")
                    {
                        if (plan != reference.NeedsPlan(now, goal))
                            throw new InvalidDataException("Retry deadline differs");
                        if (plan) reference.Plan(mesh, BotPoint.At(mirror), goal, busy, now);
                        reference.Steer(mirror, mesh, now, facing);
                        mirror.Move(dt / 3000d, world);
                    }
                    if (plan)
                    {
                        if (i == 169) Forecast.Step = i;
                        route.Plan(mesh, BotPoint.At(actor), goal, busy, now);
                        if ((i <= 169 || mode == "observe") && !route.Cells.SequenceEqual(reference.Cells))
                            throw new InvalidDataException("Planner changed the entry");
                        plans.Add(i - 1);
                        entries.Add(route.Cells.FirstOrDefault(-1));
                    }
                    if (i == 169 && (elapsed != 8400 || !plan))
                        throw new InvalidDataException("Missed restored order");
                    int count = actor.WallContactSequence;
                    route.Steer(actor, mesh, now, facing);
                    if (Forecast.Responded) response = i;
                    actor.Move(dt / 3000d, world);
                    elapsed += dt;
                    if (!actor.Grounded || !world.CanOccupy(actor.X, actor.Z))
                        throw new InvalidDataException("Invalid footprint");
                    if (count != actor.WallContactSequence) hits.Add(i);
                    if (i <= 169 || mode == "observe")
                    {
                        if (actor.Yaw != mirror.Yaw) throw new InvalidDataException("Aim changed");
                        if (response == 0 && (actor.X != mirror.X || actor.Z != mirror.Z ||
                            actor.WalkVelocity != mirror.WalkVelocity || actor.WallContactSequence != mirror.WallContactSequence))
                            throw new InvalidDataException("Published movement differs");
                    }
                    if (i == 169)
                    {
                        restoredYaw = actor.Yaw;
                        feet = [actor.X, actor.Z];
                    }
                    if (i >= 169 && route.Arrived && BotPoint.At(actor).Distance(shelf) < .5)
                        return new Visit(elapsed, i, hits.ToArray(), plans.ToArray(), response,
                                         restoredYaw, feet, entries.ToArray());
                }
                throw new InvalidDataException("No shelf arrival");
            }
            cases.Add(new { gaze, step, ms, original = VisitWith("observe"),
                            brake = VisitWith("brake"), side = VisitWith("side") });
        }
        File.WriteAllText(file, JsonSerializer.Serialize(cases, new JsonSerializerOptions(JsonSerializerDefaults.Web)));
        Console.WriteLine($"Checked {cases.Count} uneven-clock and reference visits.");
    }
}

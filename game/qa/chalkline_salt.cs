using PrismYard.Server;
using System.Text.Json;

// Scripted routing study only. Both actors use their real inputs and Move.
// The pilot is the same single-update Forecast as the Fairlead clock replay.
internal static class Traffic
{
    private sealed record Order(string Group, string Team, int Slot, BotPoint Goal, bool Inbound,
        int FlipMs, int GapMs, int[] BurstMs, bool FaceWest = false,
        int AllySlot = -1, int StartMs = -1, BotPoint? AllyGoal = null);

    private static IEnumerable<Order> Cases()
    {
        var shelf = new BotPoint(30.5, -2.85);
        // Each burst starts on the restored request. Only its first eligible
        // plan can receive the lateral input.
        int[][] clocks = [[], [1,100,1,100], [100,1,100,1], [3,71,36,99,5,43,2,54], [54,2,43,5,99,36,71,3]];
        foreach (var west in new[] { false, true })
        foreach (var a in new[] { 1, 3, 5, 16, 17, 33, 36, 50, 54, 60, 70, 71, 90, 94, 99, 100 })
        foreach (var b in new[] { 1, 3, 5, 16, 17, 33, 36, 50, 54, 60, 70, 71, 90, 94, 99, 100 })
            yield return new("pairs", "amber", 0, shelf, false, 2250, 550, [a,b], west);

        BotPoint[] aisles = [shelf, new(30.5, 2.85), new(23, -5), new(23, 5),
                            new(18, -5), new(18, 5), new(-6, -5), new(-6, 5)];
        foreach (var team in new[] { "amber", "cyan" })
        foreach (var slot in new[] { 0, 1, 3, 5 })
        foreach (var point in aisles)
        foreach (var inbound in new[] { false, true })
        foreach (var (flip,gap) in new[] { (1300,50), (1900,600), (2250,550) })
        foreach (var burst in clocks)
        {
            if (slot == 0 && point.X == 18 && (team == "cyan" ? point.Z < 0 : point.Z > 0)) continue;
            yield return new("aisles", team, slot, point, inbound, flip, gap, burst);
        }

        foreach (var (ally,target) in new[] { (1,new BotPoint(16,5)), (1,new BotPoint(22,-6)),
                    (2,new BotPoint(27,5)), (3,new BotPoint(19,5)), (5,new BotPoint(20,-6)) })
        for (var delay = 0; delay <= 2800; delay += 100)
        foreach (var burst in clocks)
            yield return new("traffic", "amber", 0, shelf, false, 2250, 550, burst, false, ally, delay, target);
    }

    private static void Check(Player p, WorldDefinition world)
    {
        if (!double.IsFinite(p.X + p.Z) || !p.Grounded || !world.CanOccupy(p.X, p.Z))
            throw new InvalidDataException("Invalid footprint");
    }

    internal static void Run(WorldDefinition world, BotNavigationMesh mesh, string file)
    {
        Capture(world, mesh, file, false);
        Capture(world, mesh, Path.ChangeExtension(file, ".disjoint.json"), true);
    }

    private static void Capture(WorldDefinition world, BotNavigationMesh mesh, string file, bool requireDisjoint)
    {
        var rows = new List<object>();
        var frames = new Dictionary<string,List<object>>();
        foreach (var order in Cases())
        {
            if (requireDisjoint && order.AllySlot < 0) continue;
            var samples = new List<double>[] { [], [] };
            int[] stops = new int[2];
            object Visit(bool pilot, int until = 0)
            {
                var actor = new Player("Relay", order.Team, slot: order.Slot);
                var mirror = new Player("Control", order.Team, slot: order.Slot);
                actor.Respawn(world);
                mirror.Respawn(world);
                var home = BotPoint.At(actor);
                var route = new TrialRoute();
                var published = new BotRoute();
                var busy = new HashSet<int>();
                var reserved = new HashSet<int>();
                var allyRoute = new BotRoute();
                Player? ally = null;
                if (order.AllySlot >= 0)
                {
                    ally = new Player("Ally", order.Team, slot: order.AllySlot);
                    ally.Respawn(world);
                }
                var tape = new List<object>();
                if (until > 0)
                {
                    tape.Add(new object[] {0,0,actor.X,actor.Z,ally!.X,ally.Z,false,false,false,false,false,false});
                    frames.Add(pilot ? "side" : "original", tape);
                }
                var routes = new List<object>();
                int prelude = 0;
                if (order.Inbound)
                {
                    // Approach the far end on foot. Keep the actual resulting velocity.
                    var walk = new BotRoute();
                    var twin = new BotRoute();
                    while (!walk.Arrived)
                    {
                        if (++prelude > 3000) throw new InvalidDataException($"Approach failed {order}");
                        var now = TimeSpan.FromSeconds((prelude - 1) / 60d);
                        if (walk.NeedsPlan(now, order.Goal))
                            walk.Plan(mesh, BotPoint.At(actor), order.Goal, busy, now);
                        if (twin.NeedsPlan(now, order.Goal))
                            twin.Plan(mesh, BotPoint.At(mirror), order.Goal, busy, now);
                        twin.Steer(mirror, mesh, now, null);
                        walk.Steer(actor, mesh, now, null);
                        actor.Move(1/60d, world);
                        mirror.Move(1/60d, world);
                        Check(actor, world);
                    }
                }

                var from = BotPoint.At(actor);
                var goal = order.Inbound ? home : order.Goal;
                var hits = new List<int>();
                var plans = new List<int>();
                var allyHits = new List<int>();
                var allyPlans = new List<int>();
                var moment = 0;
                int elapsed = 0, response = 0, restore = 0, reversePlans = 0, first = 0;
                int remaining = 0, shared = 0, closest = 0, close = 0, moving = 0;
                double? nearest = null;
                object? atTurn = null;
                TrialRoute.Enabled = false;
                Probe.Rule = "original";
                Forecast.Mode = pilot ? "side" : "observe";
                Forecast.Result = null;
                double? facing = order.FaceWest ? -Math.PI/2 : null;
                int start = (order.FlipMs + order.GapMs) * 3;
                int initialHits = actor.WallContactSequence;
                for (int i = 1; i <= 3000; ++i)
                {
                    var now = TimeSpan.FromSeconds((elapsed + prelude * 50) / 3000d);
                    bool reverse = elapsed >= order.FlipMs * 3 && elapsed < start;
                    var target = reverse ? from : goal;
                    var dt = elapsed >= start && moment < order.BurstMs.Length ? order.BurstMs[moment++] * 3 : 50;
                    Forecast.Step = 0;
                    Forecast.Responded = false;
                    bool plan = route.NeedsPlan(now, target);
                    if (!pilot && plan != published.NeedsPlan(now, target))
                        throw new InvalidDataException("Retry changed");
                    if (plan)
                    {
                        busy.Clear();
                        busy.UnionWith(allyRoute.Cells.Skip(allyRoute.Cursor));
                        route.Plan(mesh, BotPoint.At(actor), target, busy, now);
                        if (!pilot)
                        {
                            published.Plan(mesh, BotPoint.At(mirror), target, busy, now);
                            if (!route.Cells.SequenceEqual(published.Cells))
                                throw new InvalidDataException("Plan changed");
                        }
                        plans.Add(i);
                        if (ally != null && elapsed >= start)
                            routes.Add(new { step = i, cells = route.Cells.ToArray(), allyCells = allyRoute.Cells.Skip(allyRoute.Cursor).ToArray(),
                                shared = route.Cells.Where(busy.Contains).ToArray() });
                        if (reverse) ++reversePlans;
                        if (elapsed >= start && reversePlans > 0 && restore == 0)
                        {
                            Forecast.Step = restore = i;
                            remaining = busy.Count;
                            shared = route.Cells.Count(busy.Contains);
                            // An empty reservation list can also mean an ally
                            // has yet to plan during this same update.
                            if (requireDisjoint && (remaining == 0 || shared != 0))
                                Forecast.Mode = "observe";
                            first = route.Cells.FirstOrDefault(-1);
                            if (ally != null) atTurn = new { feet = BotPoint.At(ally),
                                speed = double.Hypot(Probe.SpeedX(ally), Probe.SpeedZ(ally)),
                                distance = BotPoint.At(actor).Distance(BotPoint.At(ally)) };
                        }
                    }
                    if (!pilot) published.Steer(mirror, mesh, now, facing);
                    route.Steer(actor, mesh, now, facing);
                    if (Forecast.Responded) response = i;
                    bool allyPlan = false, allyHit = false;
                    if (ally != null)
                    {
                        var feet = BotPoint.At(ally);
                        if (elapsed >= order.StartMs * 3 && allyRoute.NeedsPlan(now, order.AllyGoal!.Value))
                        {
                            reserved.Clear();
                            reserved.UnionWith(route.Cells.Skip(route.Cursor));
                            allyRoute.Plan(mesh, feet, order.AllyGoal.Value, reserved, now);
                            allyPlans.Add(i);
                            allyPlan = true;
                        }
                        allyRoute.Steer(ally, mesh, now, null);
                        int prev = ally.WallContactSequence;
                        ally.Move(dt / 3000d, world);
                        Check(ally, world);
                        allyHit = prev != ally.WallContactSequence;
                        if (allyHit) allyHits.Add(i);
                        if (feet.Distance(BotPoint.At(ally)) > 1e-8) moving++;
                    }
                    int count = actor.WallContactSequence;
                    actor.Move(dt / 3000d, world);
                    Check(actor, world);
                    if (!pilot)
                    {
                        mirror.Move(dt / 3000d, world);
                        if (BotPoint.At(actor) != BotPoint.At(mirror) || actor.Yaw != mirror.Yaw ||
                            actor.WalkVelocity != mirror.WalkVelocity || actor.WallContactSequence != mirror.WallContactSequence ||
                            route.Arrived != published.Arrived || route.Cursor != published.Cursor)
                            throw new InvalidDataException("Control trajectory differs");
                    }
                    if (count != actor.WallContactSequence) hits.Add(i);
                    if (ally != null && elapsed >= start)
                    {
                        var separation = BotPoint.At(actor).Distance(BotPoint.At(ally));
                        if (until == 0) samples[pilot ? 1 : 0].Add(separation);
                        if (separation < 2 * Arena.PlayerRadius) close++;
                        if (!nearest.HasValue || separation < nearest) { nearest = separation; closest = i; }
                    }
                    elapsed += dt;
                    var end = BotPoint.At(actor);
                    bool arrived = elapsed > start && route.Arrived && end.Distance(goal) < .5;
                    if (until > 0)
                    {
                        tape.Add(new object[] { i, elapsed/3d, actor.X,actor.Z,ally!.X,ally.Z,plan,allyPlan,
                            arrived,allyRoute.Arrived,count!=actor.WallContactSequence,allyHit });
                        if (i == until) return tape;
                        continue;
                    }
                    stops[pilot ? 1 : 0] = i;
                    if (arrived || i == 3000)
                        return new { arrived, steps=i, thirds=elapsed, prelude, initialHits, from, goal,
                            end, hits, plans, reversePlans, restore, first, response, forecast = Forecast.Result,
                            traffic = ally == null ? null : new { routes, allyHits, allyPlans, moving, remaining, shared,
                                atTurn, nearest, closest, close, allyFinished = allyRoute.Arrived } };
                }
                throw new InvalidOperationException();
            }
            var original = Visit(false);
            var side = Visit(true);
            if (!requireDisjoint && order.AllySlot == 5 && order.StartMs == 1800 && order.BurstMs.Length == 0)
            {
                Visit(false, stops.Max());
                Visit(true, stops.Max());
            }
            // Use the earlier arrival as a common endpoint to compare proximity.
            // Python reduces the native samples without padding or interpolation.
            rows.Add(new {order, original, side, samples = order.AllySlot < 0 ? null : samples});
        }
        File.WriteAllText(Path.ChangeExtension(file, ".timeline.json"),JsonSerializer.Serialize(frames));
        File.WriteAllText(file,JsonSerializer.Serialize(new { world.MapRevision, diameter=2*Arena.PlayerRadius, rows },
            new JsonSerializerOptions(JsonSerializerDefaults.Web)));
        Console.WriteLine($"Ran {rows.Count} paired schedules.");
    }
}

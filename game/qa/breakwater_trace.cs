// This block runs in the Keelturn visitor harness. Use the same reference
// contact ticks for both builds so changing one step is a controlled trial.
if (args.Length == 4 && args[2] == "vary")
{
    int[] clockMs = [3, 71, 36, 100, 5, 43, 2, 56];
    int[] variations = [16, 36, 50, 70, 71, 80, 90, 99, 100];
    using var tape = JsonDocument.Parse(File.ReadAllText(args[3]));
    var runs = new List<object>();
    foreach (var row in tape.RootElement.GetProperty("trials").EnumerateArray())
    {
        var previous = row.GetProperty("contacts");
        if (previous.GetArrayLength() == 0)
        {
            continue;
        }

        int phase = row.GetProperty("phase").GetInt32();
        bool facing = row.GetProperty("facing").GetBoolean();
        string id = row.GetProperty("id").GetString()!;
        int t26 = previous[0].GetProperty("tick").GetInt32();
        int t22 = previous[1].GetProperty("tick").GetInt32();
        var sets = new Dictionary<string, object>();

        // The 100 ms step just after the first contact is a control.
        var cases = new[] { (71, -1), (100, -1), (71, t26 - 1), (100, t26 + 1), (71, t22 - 2), (100, t22) };
        foreach (var (original, at) in cases)
        {
            if (at >= 0 && clockMs[(phase + at) % clockMs.Length] != original)
            {
                throw new InvalidDataException($"Cannot replace {original} ms on {id} at step {at} in phase {phase}.");
            }

            var results = new List<object>();
            foreach (var replacement in variations)
            {
                results.Add(ReplayInterval(id, phase, facing, original, at, replacement));
            }
            string window = at < 0 ? "whole" : at < t22 - 2 ? "first" : "second";
            sets[window + original] = new { at, original, results };
        }

        runs.Add(new { id, phase, facing, t26, t22, sets });
    }
    File.WriteAllText(output, JsonSerializer.Serialize(new { server, world.MapRevision, clockMs, variations, runs }, opts));
    return;

    object ReplayInterval(string id, int phase, bool facing, int original, int at, int replacement)
    {
        string team = id[0] == 'a' ? "amber" : "cyan";
        int slot = int.Parse(id.AsSpan(1)) - 1;
        var actor = new Player("Visitor", team, slot: slot);
        actor.Respawn(world);
        var route = new BotRoute();
        int ms = 0, tick = 0, maxDead = 0, idleMs = 0;
        var contacts = new List<object>();
        var plans = new List<string>();
        for (; ms < 120000; tick++)
        {
            int dt = clockMs[(phase + tick) % clockMs.Length];
            if (dt == original && (at < 0 || at == tick))
            {
                dt = replacement;
            }
            var now = TimeSpan.FromMilliseconds(ms);
            if (route.NeedsPlan(now, goal))
            {
                route.Plan(mesh, BotPoint.At(actor), goal, busy, now);
                plans.Add(Convert.ToHexStringLower(SHA256.HashData(JsonSerializer.SerializeToUtf8Bytes(route.Cells))));
                if (plans.Count > 5)
                {
                    throw new InvalidDataException($"Repeated replanning in the interval replay for {id} at step {tick}.");
                }
            }

            int walls = actor.WallContactSequence;
            route.Steer(actor, mesh, now, facing ? 1.27 : null);
            actor.Move(dt / 1000d, world);
            if (!actor.Grounded || !world.CanOccupy(actor.X, actor.Z))
            {
                throw new InvalidDataException($"Invalid footing in the interval replay for {id} at step {tick}.");
            }
            if (actor.WallContactSequence != walls)
            {
                var blocks = world.Blocks.Select((wall, index) => (wall, index))
                    .Where(item => actor.Y < item.wall.H &&
                        Math.Abs(item.wall.X - actor.X) <= item.wall.W / 2 + Arena.PlayerRadius + 1e-9 &&
                        Math.Abs(item.wall.Z - actor.Z) <= item.wall.D / 2 + Arena.PlayerRadius + 1e-9)
                    .Select(item => item.index).ToArray();
                contacts.Add(new { tick, ms, dt, actor.X, actor.Z, route.Cursor, blocks });
            }
            ms += dt;
            if (route.Arrived)
            {
                break;
            }
            idleMs = actor.IsMoving ? 0 : idleMs + dt;
            maxDead = Math.Max(maxDead, idleMs);
        }

        return new { replacement, tick, ms, route.Arrived, maxDead, miss = BotPoint.At(actor).Distance(goal), plans, contacts };
    }
}

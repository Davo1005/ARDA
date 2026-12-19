using PrismYard.Server;

internal static partial class OpeningRaces
{
    private static object PressPatrols(WorldDefinition world, BotNavigationMesh mesh)
    {
        (string Name, BotPoint Point)[] stops = [
            ("Last edition",new(-5.872,-17.737)),("Delivery lane",new(-2.75,-23.75)),
            ("Printer’s wall",new(1.173,-3.477)),("Print embargo",new(3.108,9.808)),
            ("On air",new(3,17.65))];
        var reports = new List<object>();
        foreach (string team in new[] { "cyan", "amber" })
        {
            var p = Spawn(world, team, 0);
            var home = BotPoint.At(p);
            var outward = team == "cyan" ? stops : stops.Reverse().ToArray();
            // Both approaches to every intermediate stop, and back to the signed spawn.
            var visits = outward.Concat(outward.Reverse().Skip(1)).Append(("Original spawn", home));
            var legs = new List<object>();
            foreach (var (name, goal) in visits)
            {
                var route = new BotRoute();
                var origin = BotPoint.At(p);
                int startContacts = p.WallContactSequence, plans = 0;
                bool arrived = false;
                for (int tick = 0; tick < 5400; tick++)
                {
                    var now = TimeSpan.FromSeconds(tick / (double)Rate);
                    if (route.NeedsPlan(now, goal))
                    {
                        plans++;
                        route.Plan(mesh, BotPoint.At(p), goal, EmptyLane, now);
                    }
                    route.Steer(p, mesh, now, null);
                    p.Move(1d / Rate, world);
                    if (!p.Grounded || !world.CanOccupy(p.X, p.Z))
                        throw new InvalidDataException("Invalid bot footing");
                    if (!route.Arrived)
                        continue;
                    double error = BotPoint.At(p).Distance(goal);
                    if (error > .45)
                        throw new InvalidDataException($"Patrol missed {name}: {error}");
                    legs.Add(new
                    {
                        name,
                        origin,
                        goal,
                        ticks = tick + 1,
                        errorMetres = error,
                        replans = plans - 1,
                        contacts = p.WallContactSequence - startContacts
                    });
                    arrived = true;
                    break;
                }
                if (!arrived)
                    throw new InvalidDataException($"Bot patrol timed out at {name}");
            }
            reports.Add(new
            {
                team,
                legs
            });
        }
        return reports;
    }
}

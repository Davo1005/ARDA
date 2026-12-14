using System.Text.Json;

internal sealed record Stop(string Name, double X, double Y, double Z)
{
    internal static Stop Read(JsonElement item) => new(item[0].GetString()!, item[1].GetDouble(), item[2].GetDouble(), item[3].GetDouble());
}

internal static class RouteCheck
{
    internal static object Run(ServerPhysics physics, JsonElement layout, string jumpStop)
    {
        var routes = layout.GetProperty("routes").EnumerateObject().ToDictionary(r => r.Name,
            r => r.Value.EnumerateArray().Select(Stop.Read).ToArray());
        var primary = routes.First().Value;
        var visits = new List<object>();
        if (routes.Count < 2 || primary.Count(stop => stop.Name == jumpStop) != 1)
        {
            throw new InvalidDataException("Expected two authored routes and one raised jump stop on the first.");
        }
        foreach (var (name, route) in routes)
        {
            if (route.Distinct().Count() < 2 || (visits.Count > 0 && route.All(primary.Contains)))
            {
                throw new InvalidDataException($"Route {name} needs a distinct traversal.");
            }
            var player = physics.Spawn();
            var prefixLength = Array.IndexOf(primary, route[0]);
            var stops = new List<object>();
            var approach = primary.Take(Math.Max(prefixLength, 0)).ToArray();
            double routeMetres = 0;
            foreach (var target in approach.Concat(route))
            {
                var travelled = WalkAndStop(player, target, physics);
                if (stops.Count > approach.Length)
                {
                    routeMetres += travelled;
                }
                var jump = target.Name == jumpStop ? CheckJump(player, target) : null;
                stops.Add(new { target, feet = player.Feet, player.Grounded, travelled, jump });
            }
            visits.Add(new { name, routeMetres, stops });
        }
        var doors = layout.GetProperty("doors").EnumerateArray().ToArray();
        if (doors.Length < 2 || doors.Select(d => (d.GetProperty("x").GetDouble(), d.GetProperty("z").GetDouble())).Distinct().Count() < 2)
        {
            throw new InvalidDataException("Expected two different doorway coordinates.");
        }
        var openings = doors.Select(d => MeasureDoor(d, primary, physics)).ToArray();
        return new { visits, openings };
    }

    internal static double WalkAndStop(SimulatedPlayer player, Stop target, ServerPhysics physics)
    {
        var from = player.Feet;
        var distance = double.Hypot(target.X - from.X, target.Z - from.Z);
        var travelled = 0d;
        void Tick()
        {
            var before = player.Feet;
            player.Tick();
            var after = player.Feet;
            travelled += double.Hypot(double.Hypot(after.X - before.X, after.Z - before.Z), after.Y - before.Y);
        }
        var ticks = (int)Math.Ceiling(60 * (distance + 6));
        for (var i = 0; i < ticks; i++)
        {
            var p = player.Feet;
            var dx = target.X - p.X;
            var dz = target.Z - p.Z;
            var left = double.Hypot(dx, dz);
            if (left < .012)
            {
                player.Input(0, 0);
                for (var stopTick = 0; stopTick < 30; stopTick++)
                {
                    Tick();
                }
                var stopped = player.Feet;
                Tick();
                if (player.Feet == stopped && player.Grounded
                    && double.Hypot(stopped.X - target.X, stopped.Z - target.Z) < .035
                    && Math.Abs(stopped.Y - target.Y) < .025)
                {
                    return travelled;
                }
                throw new InvalidDataException($"Stopping at {target} produced {player.Feet}.");
            }
            player.Input(Math.Min(1, left), Math.Atan2(dx, dz));
            Tick();
            var feet = player.Feet;
            if (!player.Grounded || Math.Abs(feet.Y - physics.GroundHeight(feet.X, feet.Z)) > .000001)
            {
                throw new InvalidDataException($"Walking to {target.Name} lost the ground at {feet}.");
            }
        }
        throw new InvalidDataException($"Walking from {from} to {target} stopped progressing at {player.Feet}.");
    }

    private static object CheckJump(SimulatedPlayer player, Stop target)
    {
        var start = player.Feet;
        var initialLandings = player.Landings;
        if (start.Y <= 0 || !player.Jump() || player.Grounded)
        {
            throw new InvalidDataException($"Jump at raised stop {target.Name} failed to take off from {start}.");
        }
        var peak = start.Y;
        for (var tick = 1; tick <= 120; tick++)
        {
            player.Tick();
            peak = Math.Max(peak, player.Feet.Y);
            if (player.Grounded)
            {
                if (player.Feet != start || peak <= start.Y || player.Landings != initialLandings + 1)
                {
                    throw new InvalidDataException($"Jump at {target.Name} landed at {player.Feet} after peak {peak}, expected {start}.");
                }
                return new { takeoff = start, peakY = peak, landed = player.Feet, seconds = tick / 60d, landingSequence = player.Landings };
            }
        }
        throw new InvalidDataException($"Jump at {target.Name} did not land within two simulated seconds.");
    }

    private static object MeasureDoor(JsonElement door, Stop[] primary, ServerPhysics physics)
    {
        var x = door.GetProperty("x").GetDouble();
        var z = door.GetProperty("z").GetDouble();
        var width = door.GetProperty("width").GetDouble();
        var normal = door.GetProperty("normal");
        int nx = normal[0].GetInt32(), nz = normal[1].GetInt32();
        var index = Array.FindIndex(primary, p => p.X == x && p.Z == z);
        if (Math.Abs(nx) + Math.Abs(nz) != 1 || index <= 0 || index >= primary.Length - 1)
        {
            throw new InvalidDataException($"Expected an axis-aligned door and a route through ({x}, {z}).");
        }
        double Side(Stop p) => (p.X - x) * nx + (p.Z - z) * nz;
        if (Side(primary[index-1]) * Side(primary[index+1]) >= 0)
        {
            throw new InvalidDataException($"Route touches the door at ({x}, {z}) without crossing.");
        }
        var usableWidth = width - 2 * physics.Radius;
        if (usableWidth <= .02)
        {
            throw new InvalidDataException($"Door at ({x}, {z}) is too narrow for the player's radius.");
        }
        foreach (var sign in new[] { -1, 1 })
        {
            var inside = sign * (usableWidth / 2 - .01);
            var outside = sign * (usableWidth / 2 + .01);
            if (!physics.CanOccupy(x + nz * inside, z + nx * inside) || physics.CanOccupy(x + nz * outside, z + nx * outside))
            {
                throw new InvalidDataException($"Door at ({x}, {z}) has unexpected collision at jamb {sign}.");
            }
        }
        return new { id = door.GetProperty("id").GetString(), x, z, width, usableWidth, declaredHeight = door.GetProperty("height").GetDouble() };
    }
}

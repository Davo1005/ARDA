using System.Text.Json;

internal static class FrontlineRoutes
{
    private sealed record Cover(double X, double Z, double W, double D, double H);
    private sealed record Surface(double X, double Z, double Width, double Depth, string Axis, double StartY, double EndY);
    private sealed record Sector(Cover[] Cover, Surface[] WalkSurfaces);
    internal readonly record struct Point(double X, double Z);

    internal static void Check(string publication, string? receipt = null)
    {
        var root = Path.GetFullPath(publication);
        var webRoot = Path.Combine(root, "wwwroot");
        var options = new JsonSerializerOptions(JsonSerializerDefaults.Web);
        var sectors = JsonSerializer.Deserialize<Dictionary<string, Sector>>(
            File.ReadAllText(Path.Combine(webRoot, "assets", "frontlines.json")), options)!;
        var maps = Directory.EnumerateFiles(Path.Combine(webRoot, "assets", "maps"), "*.json")
            .Select(path => Path.GetFileNameWithoutExtension(path)).Append("depot").ToHashSet();
        if (!maps.SetEquals(sectors.Keys))
            throw new InvalidDataException("Each published map requires a frontline layout.");
        var failures = new List<string>();
        var railTrips = new List<object>();
        var records = new List<object>();
        foreach (var (key, sector) in sectors)
        {
            try
            {
                var world = new ServerPhysics(Path.Combine(root, "PrismYard.Server.dll"), webRoot, key);
                var teams = CheckWorld(world, sector);
                if (key == "depot")
                    railTrips = CheckSwitchyardRails(world);
                records.Add(new
                {
                    world = key,
                    teams,
                    deckHeightM = sector.WalkSurfaces[1].StartY,
                    coverCount = sector.Cover.Length
                });
                Console.WriteLine($"PASS {key}: 16 spawns, {sector.Cover.Length} cover positions, both ramps and ground bypass from both teams");
            }
            catch (InvalidDataException failure)
            {
                failures.Add($"{key}: {failure.Message}");
                Console.Error.WriteLine(failures[^1]);
            }
        }
        if (failures.Count > 0)
            throw new InvalidDataException(string.Join(Environment.NewLine, failures));
        if (receipt is not null)
        {
            var geometry = File.ReadAllBytes(Path.Combine(webRoot, "assets", "frontlines.json"));
            var report = new
            {
                layoutSha256 = Convert.ToHexStringLower(System.Security.Cryptography.SHA256.HashData(geometry)),
                method = "Authoritative Player.Move, 60 Hz. Each team walks to its cover, reaches the platform from spawn, crosses both ramps, stops on the deck and returns on a separate ground path. Clearance is measured to the nearest added cover footprint over all eight spawn slots per team.",
                switchyardRails = railTrips,
                worlds = records
            };
            var formatted = new JsonSerializerOptions(options) { WriteIndented = true };
            File.WriteAllText(receipt, JsonSerializer.Serialize(report, formatted) + "\n");
        }
    }

    // A pass through the nearest ramp cannot detect a wall cutting off the
    // opposite end of a rail. Walk the length of both outside tracks and back.
    internal static List<object> CheckSwitchyardRails(ServerPhysics world)
    {
        var trips = new List<object>();
        foreach (var team in new[] { "cyan", "amber" })
        {
            var direction = team == "cyan" ? 1 : -1;
            for (var slot = 0; slot < 8; slot++)
            {
                foreach (var side in new[] { -1, 1 })
                {
                    var player = world.Spawn(team, slot);
                    var start = new Point(player.Feet.X, player.Feet.Z);
                    var entrance = new Point(side * 13, -12 * direction);
                    var farEnd = new Point(side * 13, 12 * direction);
                    var turns = FindPath(world, start, entrance, levelOnly: true, requireReverse: true);
                    foreach (var p in turns.Append(farEnd))
                        RouteCheck.WalkAndStop(player, new Stop("outer rail", p.X, 0, p.Z), world);
                    var reached = player.Feet;
                    foreach (var p in turns.AsEnumerable().Reverse())
                        RouteCheck.WalkAndStop(player, new Stop("return rail", p.X, 0, p.Z), world);
                    trips.Add(new { team, slot = slot + 1, flank = side < 0 ? "west" : "east", reached, returned = player.Feet });
                }
            }

            // Join the same straight traction line from the rear boarding mark.
            var centre = world.Spawn(team, 7);
            var origin = centre.Feet;
            var entry = new Stop("centre entry", 0, 0, origin.Z);
            if (origin.X != 0) RouteCheck.WalkAndStop(centre, entry, world);
            RouteCheck.WalkAndStop(centre, new Stop("centre rail", 0, 0, 13 * direction), world);
            var opposite = centre.Feet;
            if (origin.X != 0) RouteCheck.WalkAndStop(centre, entry, world);
            RouteCheck.WalkAndStop(centre, new Stop("centre return", origin.X, 0, origin.Z), world);
            trips.Add(new { team, slot = 8, flank = "centre", reached = opposite, returned = centre.Feet });
        }
        Console.WriteLine("PASS both outside rails from every start and two straight centre round trips");
        return trips;
    }

    private static List<object> CheckWorld(ServerPhysics world, Sector sector)
    {
        if (sector.Cover.Length < 2 || sector.WalkSurfaces.Length != 3)
            throw new InvalidDataException("The sector requires cover for both teams and two ramps joined by a deck.");
        var deck = sector.WalkSurfaces[1];
        var axisX = deck.Axis == "x";
        var rises = sector.WalkSurfaces[0];
        var falls = sector.WalkSurfaces[2];

        var toe = (axisX ? falls.X - rises.X + rises.Width / 2 + falls.Width / 2
            : falls.Z - rises.Z + rises.Depth / 2 + falls.Depth / 2) / 2;
        Point OnDeck(double along, double across = 0) => axisX
            ? new(deck.X + along, deck.Z + across) : new(deck.X + across, deck.Z + along);
        if (deck.StartY < .6 || deck.StartY != deck.EndY ||
            Math.Abs(world.GroundHeight(deck.X, deck.Z) - deck.StartY) > .00001)
            throw new InvalidDataException("The authoritative floor does not match the raised deck.");
        foreach (var c in sector.Cover)
            if (world.CanOccupy(c.X, c.Z))
                throw new InvalidDataException($"Missing collision at cover {c}.");

        var records = new List<object>();
        foreach (var team in new[] { "cyan", "amber" })
        {
            var player = world.Spawn(team);
            var spawn = new Point(player.Feet.X, player.Feet.Z);
            var sign = team == "cyan" ? 1 : -1;
            var entrance = OnDeck(-sign * (toe + 1));
            var exit = OnDeck(sign * (toe + 1));
            var starts = world.World.GetType().GetMethod("Spawn")!;
            var clearance = double.MaxValue;
            for (var slot = 0; slot < 8; slot++)
            {
                var (x, z, _) = ((double, double, double))starts.Invoke(world.World, [team, slot])!;
                clearance = Math.Min(clearance, sector.Cover.Min(c => double.Hypot(
                    Math.Max(0, Math.Abs(x - c.X) - c.W / 2), Math.Max(0, Math.Abs(z - c.Z) - c.D / 2))));
                if (!world.CanOccupy(x, z) || clearance < 1.4)
                    throw new InvalidDataException($"{team} slot {slot} lacks spawn clearance.");
            }

            var cover = sector.Cover[team == "cyan" ? 0 : 1];
            var sides = new[] { new Point(cover.X - cover.W/2 - .9, cover.Z), new(cover.X + cover.W/2 + .9, cover.Z),
                new(cover.X, cover.Z - cover.D/2 - .9), new(cover.X, cover.Z + cover.D/2 + .9) };
            var accessibleSide = sides.Where(p => world.CanOccupy(p.X, p.Z))
                .OrderBy(p => double.Hypot(spawn.X - p.X, spawn.Z - p.Z)).First();
            var coverApproach = FindPath(world, spawn, accessibleSide, levelOnly: world.GroundHeight(spawn.X, spawn.Z) == 0 && world.GroundHeight(accessibleSide.X, accessibleSide.Z) == 0);
            foreach (var p in coverApproach.Append(accessibleSide))
                Walk(p, world.GroundHeight(p.X, p.Z));

            var approach = FindPath(world, new(player.Feet.X, player.Feet.Z), entrance, levelOnly: player.Feet.Y == 0);
            foreach (var p in approach.Append(entrance))
                Walk(p, world.GroundHeight(p.X, p.Z));
            Walk(OnDeck(-sign * (axisX ? Math.Abs(rises.X - deck.X) : Math.Abs(rises.Z - deck.Z))), deck.StartY / 2);
            Walk(OnDeck(0), deck.StartY);
            Walk(OnDeck(sign * (axisX ? Math.Abs(falls.X - deck.X) : Math.Abs(falls.Z - deck.Z))), deck.StartY / 2);
            Walk(exit, 0);

            // Walk a ground-level return beside the raised passage, allowing existing walls to choose the open side.
            var bypass = FindPath(world, new(player.Feet.X, player.Feet.Z), entrance, levelOnly: true);
            foreach (var p in bypass.Append(entrance))
                Walk(p, 0);

            records.Add(new
            {
                team,
                spawnSlots = 8,
                minimumNewCoverClearanceM = Math.Round(clearance, 3),
                coverApproach = accessibleSide,
                rampEntry = entrance,
                rampExit = exit,
                deckY = deck.StartY,
                returnY = Math.Round(player.Feet.Y, 3)
            });
            void Walk(Point p, double floor) =>
                RouteCheck.WalkAndStop(player, new Stop("sector route", p.X, floor, p.Z), world);
        }
        return records;
    }

    // A half-metre lattice uses the published server wall and ledge sweeps. A zero-floor path
    // supplies an independent route around the raised structure and connects it to the team spawn.
    internal static List<Point> FindPath(ServerPhysics world, Point from, Point to, bool levelOnly, bool requireReverse = false)
    {
        const double step = .5;
        const double margin = .045;
        bool Clear(Point p) =>
            (!levelOnly || world.GroundHeight(p.X, p.Z) == 0) &&
            world.CanOccupy(p.X, p.Z) &&
            world.CanOccupy(p.X - margin, p.Z - margin) && world.CanOccupy(p.X + margin, p.Z - margin) &&
            world.CanOccupy(p.X - margin, p.Z + margin) && world.CanOccupy(p.X + margin, p.Z + margin);

        // A legal stop can round into a wall (the pottery lane ends at z=2.39).
        // Search only the enclosing cell's corners. Callers still walk to the
        // exact endpoint with server physics, including the final off-grid leg.
        Point Grid(Point p)
        {
            var nearest = new Point(Math.Round(p.X / step) * step, Math.Round(p.Z / step) * step);
            if (Clear(nearest)) return nearest;
            var corners = from x in new[] {Math.Floor(p.X / step), Math.Ceiling(p.X / step)}
                          from z in new[] {Math.Floor(p.Z / step), Math.Ceiling(p.Z / step)}
                          let corner = new Point(x * step, z * step)
                          where Clear(corner)
                          orderby double.Hypot(corner.X - p.X, corner.Z - p.Z)
                          select corner;
            foreach (var corner in corners)
            {
                if (world.CanWalkEdge(p.X, p.Z, corner.X, true) && world.CanWalkEdge(corner.X, p.Z, corner.Z, false)
                    && world.CanWalkEdge(corner.X, corner.Z, p.X, true) && world.CanWalkEdge(p.X, corner.Z, p.Z, false))
                    return corner;
            }
            throw new InvalidDataException($"No clear grid corner at {p}.");
        }
        var start = Grid(from);
        var end = Grid(to);
        var visited = new Dictionary<Point, Point> { [start] = start };
        var queue = new PriorityQueue<Point, double>();
        var distances = new Dictionary<Point, double> { [start] = 0 };
        queue.Enqueue(start, 0);
        while (queue.TryDequeue(out var current, out _))
        {
            if (current == end)
            {
                var path = new List<Point> { end };
                while (path[^1] != start)
                    path.Add(visited[path[^1]]);
                path.Reverse();
                for (var i = path.Count - 2; i > 0; i--)
                {
                    if (path[i - 1].X == path[i + 1].X || path[i - 1].Z == path[i + 1].Z)
                        path.RemoveAt(i);
                }
                return path;
            }
            foreach (var next in new[] { new Point(current.X+step,current.Z), new(current.X-step,current.Z),
                new(current.X,current.Z+step), new(current.X,current.Z-step) })
            {
                var cost = distances[current] + step;
                if (distances.TryGetValue(next, out var previousCost) && previousCost <= cost)
                    continue;
                var alongX = next.X != current.X;
                var height = world.GroundHeight(next.X, next.Z);
                if (!Clear(next) || Math.Abs(height - world.GroundHeight(current.X, current.Z)) > .55 ||
                    !world.CanWalkEdge(current.X, current.Z, alongX ? next.X : next.Z, alongX) ||
                    (requireReverse && !world.CanWalkEdge(next.X, next.Z, alongX ? current.X : current.Z, alongX)))
                    continue;
                visited[next] = current;
                distances[next] = cost;
                var remaining = Math.Abs(next.X - end.X) + Math.Abs(next.Z - end.Z);
                queue.Enqueue(next, cost + remaining);
            }
        }
        throw new InvalidDataException($"No connected ground route from {from} to {to}.");
    }
}

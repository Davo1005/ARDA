using System.Reflection;
using System.Security.Cryptography;
using System.Text.Json;
using Point = FrontlineRoutes.Point;

internal static class DispatchAccess
{
    private static readonly string[] Teams = ["cyan", "amber"];
    private static readonly Dictionary<string, (string Name, Point Target)[]> Entrances = new()
    {
        ["observatory"] = [("north dome door", new(7.56, 4.67)), ("south dome door", new(7.56, -4.67))],
        ["tokyo"] = [("covered market entry", new(0, 3)), ("passage junction", new(32, 3))],
        ["opal-viaduct"] = [("central bridge passage", new(0, 0)), ("east pier return", new(10, 0))]
    };

    internal static void Check(string prior, string current, string report)
    {
        var server = Path.GetFullPath(Path.Combine(current, "PrismYard.Server.dll"));
        var priorRoot = Path.GetFullPath(Path.Combine(prior, "wwwroot"));
        var currentRoot = Path.GetFullPath(Path.Combine(current, "wwwroot"));
        var oldDome = new ServerPhysics(server, priorRoot, "observatory");
        var dome = new ServerPhysics(server, currentRoot, "observatory");
        var rays = CheckDome(oldDome, dome);
        var trips = new List<object>();
        foreach (var (key, entrances) in Entrances)
        {
            var world = key == "observatory" ? dome : new ServerPhysics(server, currentRoot, key);
            foreach (var team in Teams)
            for (var slot = 0; slot < 8; slot++)
            foreach (var (name, target) in entrances)
            {
                var player = world.Spawn(team, slot);
                var spawn = player.Feet;
                var start = new Point(spawn.X, spawn.Z);
                var path = FrontlineRoutes.FindPath(world, start, target, levelOnly: false, requireReverse: true);
                void Walk(Point p) => RouteCheck.WalkAndStop(player, new Stop(name, p.X, world.GroundHeight(p.X, p.Z), p.Z), world);
                foreach (var p in path.Append(target)) Walk(p);
                var reached = player.Feet;
                foreach (var p in path.AsEnumerable().Reverse().Append(start)) Walk(p);
                trips.Add(new { key, name, team, seat = slot + 1, spawn, target, reached, returned = player.Feet });
            }
        }

        static string Hash(string root) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(
            Path.Combine(root, "assets", "frontlines.json"))));
        var result = new
        {
            priorGeometrySha256 = Hash(priorRoot), candidateGeometrySha256 = Hash(currentRoot),
            method = "Candidate server physics at 60 Hz for all access trips. Prior and candidate layouts traced with the candidate server.",
            outAndBackTrips = trips.Count, preservedDomeRays = rays.Count, trips, rays
        };
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(report))!);
        File.WriteAllText(report, JsonSerializer.Serialize(result, new JsonSerializerOptions(JsonSerializerDefaults.Web) { WriteIndented = true }) + "\n");
        Console.WriteLine($"PASS {trips.Count} out-and-back trips and {rays.Count} preserved dome sightlines.");
    }

    private static List<object> CheckDome(ServerPhysics prior, ServerPhysics current)
    {
        var trace = prior.World.GetType().GetMethod("TracePulse", BindingFlags.Instance | BindingFlags.NonPublic)!;
        var rows = new List<object>();
        foreach (var team in Teams)
        {
            var south = team == "cyan";
            var door = south ? "south" : "north";
            var count = 0;
            for (var slot = 0; slot < 8; slot++)
            {
                var original = prior.Spawn(team, slot).Feet;
                var candidate = current.Spawn(team, slot).Feet;
                foreach (var offset in new[] { -.43, 0, .43 })
                {
                    var panel = new Point(7.56 + offset, south ? -3.48 : 3.48);
                    if (!Clear(prior, original, panel)) continue;
                    if (!Clear(current, candidate, panel))
                        throw new InvalidDataException($"{team} seat {slot + 1} lost its view to the {door} dome panel at {panel}.");
                    rows.Add(new { team, seat = slot + 1, door, panel, priorFeet = original, currentFeet = candidate });
                    count++;
                }
            }
            if (count < (south ? 19 : 16))
                throw new InvalidDataException($"The reference has only {count} clear views of the {door} dome door.");
        }
        return rows;

        bool Clear(ServerPhysics world, Position from, Point panel)
        {
            var dx = panel.X - from.X;
            var dz = panel.Z - from.Z;
            var distance = double.Hypot(dx, dz);
            // The painted door is 2 cm behind the dome collider. Stop just outside its face on this same ray.
            var faceZ = Math.CopySign(3.5, panel.Z);
            var length = distance * (faceZ - from.Z) / dz - .000001;
            return trace.Invoke(world.World, [from.X, from.Y + 1.25, from.Z, dx / distance, dz / distance, 0d, length]) is null;
        }
    }
}

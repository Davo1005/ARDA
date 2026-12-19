using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

if (args.Length != 2) throw new ArgumentException("Use PUBLICATION OUTPUT_JSON.");
var publication = Path.GetFullPath(args[0]);
string Hash(string path) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
var serverHash = Hash(typeof(Player).Assembly.Location);
if (serverHash != Hash(Path.Combine(publication, "PrismYard.Server.dll")))
    throw new InvalidDataException("The runner must use the chosen publication.");
var world = new WorldCatalog(Path.Combine(publication, "wwwroot")).Get("gyumri");
var mesh = await BotNavigationMesh.Load(world);
var routes = new List<object>();
var photos = new List<object>();
foreach (var sc in new[] { false, true })
foreach (var tc in new[] { false, true })
{
    var posture = (sc ? "C" : "S") + (tc ? "C" : "S");
    foreach (var z in new[] { -23.75, -22.25, -20.45 })
    foreach (var ascending in new[] { true, false })
    {
        var shoulder = z > -21;
        var lane = shoulder ? "skirt" : z < -23 ? "south" : "north";
        var direction = ascending ? "west" : "east";
        var outside = shoulder ? 24.4 : 24;
        var inside = shoulder ? 17.3 : 17.75;
        var startX = ascending ? outside : inside;
        var endX = ascending ? inside : outside;
        var shooter = Place(ascending ? "cyan" : "amber", new(startX, z));
        // The shoulder observer sees the opposite boot line through the deck.
        // On the ramp, look past the crest or toward a player beyond the toe.
        var opposingFeet = shoulder ? new BotPoint(19.6, -25.0)
            : ascending ? new BotPoint(12.5, -23.15) : new BotPoint(25.12, z < -23 ? -21.42 : -24.8);
        var rival = Place(ascending ? "amber" : "cyan", opposingFeet);
        rival.SetMovementInput(0, 0, Math.Atan2((inside + outside) / 2 - rival.X, z - rival.Z), tc, false);
        rival.Move(1d / 60, world);
        var sequence = shooter.WallContactSequence;
        var frames = new List<object>();
        var mark = -1;
        for (var tick = 0; ; tick++)
        {
            var distance = Math.Abs(shooter.X - startX);
            var finish = distance >= Math.Abs(endX - startX) - .045;
            var yaw = Math.Atan2(rival.X - shooter.X, rival.Z - shooter.Z);
            var sign = ascending ? -1 : 1;
            shooter.SetMovementInput(sign * Math.Sin(yaw), sign * Math.Cos(yaw), yaw, sc, false);
            var band = (int)(distance / .2);
            if (band != mark || finish)
            {
                frames.Add(new { tick, distance, camera = Pose(shooter, "observer"), actor = Pose(rival, "rival"),
                    pulseReaches = world.PulseReaches(shooter, rival) });
                mark = band;
            }
            if (finish) break;
            if (tick > 500) throw new InvalidDataException($"Stalled on {lane}/{direction}.");
            shooter.Move(1d / 60, world);
            if (!shooter.Grounded || !world.CanOccupy(shooter.X, shooter.Z) ||
                Math.Abs(shooter.Y - world.GroundHeight(shooter.X, shooter.Z)) > .001 ||
                Math.Abs(shooter.Z - z) > .002 || shooter.WallContactSequence != sequence)
                throw new InvalidDataException($"Unexpected footing on {lane}/{direction} at tick {tick}.");
        }
        routes.Add(new { lane, direction, posture, z, startX, endX, wallContacts = shooter.WallContactSequence - sequence, frames });
    }
    var camera = Place("cyan", new(16.78, -23));
    var target = Place("amber", new(24, -23));
    target.SetMovementInput(0, 0, -Math.PI / 2, tc, false);
    camera.SetMovementInput(0, 0, 1.577, sc, false);
    camera.Move(1d / 60, world); target.Move(1d / 60, world);
    if (Math.Abs(camera.Y - 1.4) > .001) throw new InvalidDataException("Cold kilns must start on the deck.");
    photos.Add(new { posture, tick = 0, camera = Pose(camera, "observer"), actor = Pose(target, "rival"),
        pulseReaches = world.PulseReaches(camera, target) });
}
var output = new { world = world.Key, revision = world.MapRevision, serverSha256 = serverHash,
    rateHz = 60, spacingM = .2, routes, coldKilns = photos };
Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(args[1]))!);
File.WriteAllText(args[1], JsonSerializer.Serialize(output, new JsonSerializerOptions(JsonSerializerDefaults.Web)) + "\n");
Console.WriteLine($"{world.MapRevision[..8]} {routes.Count} native moving tracks; four fixed Cold kilns stance pairs.");

Player Place(string team, BotPoint goal)
{
    var player = new Player("East ramp fixture", team, "wayfinder");
    player.Respawn(world);
    var south = goal.Z <= -24.8;
    var entry = south ? new BotPoint(24.6, -22.9) : goal;
    var path = mesh.Plan(BotPoint.At(player), entry, new HashSet<int>()).Select(mesh.Point).Append(entry);
    if (south) path = path.Append(new BotPoint(entry.X, goal.Z)).Append(goal);
    foreach (var waypoint in path)
    {
        var from = BotPoint.At(player);
        if (from.Distance(waypoint) > 1e-8) player.MoveByDevice(Math.Atan2(waypoint.X - from.X, waypoint.Z - from.Z), from.Distance(waypoint), world);
        if (BotPoint.At(player).Distance(waypoint) > .005) throw new InvalidDataException($"Blocked staging {goal} at {waypoint}.");
    }
    return player;
}

static object Pose(Player p, string id) => new { id, p.Team, modelId = p.Model, p.X, p.Y, p.Z, p.Yaw, p.Crouching,
    p.Grounded, activeSlot = p.Loadout.ActiveSlot, p.SpawnSequence, p.WallContactSequence, walkPhase = 0, walkAmount = 0 };

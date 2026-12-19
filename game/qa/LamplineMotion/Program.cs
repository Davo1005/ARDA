using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

if (args.Length != 2) throw new ArgumentException("Use PUBLICATION OUTPUT_JSON.");
string publication = Path.GetFullPath(args[0]);
string Digest(string path) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
string server = Digest(typeof(Player).Assembly.Location);
if (server != Digest(Path.Combine(publication, "PrismYard.Server.dll")))
    throw new InvalidDataException("The selected publication must supply the server binary.");
var world = new WorldCatalog(Path.Combine(publication, "wwwroot")).Get("kestrel-cableway");
var nav = await BotNavigationMesh.Load(world);
var sites = new[] {
    new Site("gondola", -7, -17, true, 3.25),
    new Site("car", 20, 10, true, 3.60),
    new Site("cases", 11.5, -19, false, 3.80)
};
var routes = new List<object>();
foreach (var site in sites)
foreach (int side in new[] { -1, 1 })
foreach (bool crouched in new[] { false, true })
foreach (bool rivalCrouched in new[] { false, true })
{
    var face = site.AlongZ ? (side < 0 ? "west" : "east") : (side < 0 ? "south" : "north");
    var posture = (crouched ? "C" : "S") + (rivalCrouched ? "C" : "S");
    BotPoint Offset(double normal, double along) => site.AlongZ
        ? new(site.X + normal, site.Z + along) : new(site.X + along, site.Z + normal);
    var camera = Place(side < 0 ? "cyan" : "amber", Offset(side * 3, 0));
    double span = site.Length / 2 + 2.1;
    double direction = side < 0 ? 1 : -1;
    double rearOffset = site.Id == "cases" ? 1.0 : 1.2;
    var start = Offset(-side * rearOffset, -direction * span);
    var finish = Offset(-side * rearOffset, direction * span);
    var rival = Place(side < 0 ? "amber" : "cyan", start);
    double yaw = Math.Atan2(finish.X - start.X, finish.Z - start.Z);
    rival.SetMovementInput(1, 0, yaw, rivalCrouched, false);
    int last = -1, contacts = rival.WallContactSequence;
    var samples = new List<object>();
    for (int tick = 0; tick < 350; tick++)
    {
        double distance = BotPoint.At(rival).Distance(start);
        int band = (int)Math.Floor(distance / .25);
        bool done = distance >= 2 * span - .045;
        bool measure = band > last || done;
        if (measure || tick % 3 == 0)
        {
            camera.SetMovementInput(0, 0, Math.Atan2(rival.X - camera.X, rival.Z - camera.Z), crouched, false);
            var here = BotPoint.At(rival);
            if (!world.CanOccupy(here.X, here.Z) || !rival.Grounded || rival.WallContactSequence != contacts)
                throw new InvalidDataException($"Lost lane clearance at {site.Id}/{face}, {here}.");
            samples.Add(new { tick, distance, measure, camera = Pose(camera, "observer"), actor = Pose(rival, "rival"),
                pulse = world.PulseReaches(camera, rival) });
            last = band;
        }
        if (done) break;
        if (tick == 349) throw new InvalidDataException($"Could not complete {site.Id}/{face}: {BotPoint.At(rival)}.");
        rival.Move(1d / 60, world);
    }
    routes.Add(new { site = site.Id, face, posture, samples });
}
var result = new { world = world.Key, revision = world.MapRevision, serverSha256 = server, sites, routes };
File.WriteAllText(args[1], JsonSerializer.Serialize(result, new JsonSerializerOptions(JsonSerializerDefaults.Web)) + "\n");
Console.WriteLine($"{world.MapRevision[..8]}: {routes.Count} two-sided equipment walks.");

Player Place(string team, BotPoint feet)
{
    var p = new Player("Kestrel edge control", team, "wayfinder");
    p.Respawn(world);
    foreach (var point in nav.Plan(BotPoint.At(p), feet, new HashSet<int>()).Select(nav.Point).Append(feet))
    {
        var here = BotPoint.At(p);
        if (here.Distance(point) > 1e-8)
            p.MoveByDevice(Math.Atan2(point.X - here.X, point.Z - here.Z), here.Distance(point), world);
        if (BotPoint.At(p).Distance(point) > .012)
            throw new InvalidDataException($"Blocked staging for {feet} at {point}, actual {BotPoint.At(p)}.");
    }
    return p;
}
object Pose(Player p, string id) => new { id, p.Team, modelId = p.Model, p.X, p.Y, p.Z, p.Yaw,
    p.Crouching, p.Grounded, activeSlot = p.Loadout.ActiveSlot, p.SpawnSequence,
    p.WallContactSequence, pulseSequence = 0, isMoving = id == "rival" };
internal record Site(string Id, double X, double Z, bool AlongZ, double Length);

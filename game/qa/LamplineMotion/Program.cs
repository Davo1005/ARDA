using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

if (args.Length is not (2 or 3)) throw new ArgumentException("Use PUBLICATION OUTPUT_JSON [WORLD].");
string publication = Path.GetFullPath(args[0]);
string Digest(string path) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
string server = Digest(typeof(Player).Assembly.Location);
if (server != Digest(Path.Combine(publication, "PrismYard.Server.dll")))
    throw new InvalidDataException("The selected publication must supply the server binary.");
var scenario = args.Length == 3 ? args[2] : "kestrel-cableway";
var world = new WorldCatalog(Path.Combine(publication, "wwwroot")).Get(scenario switch
{
    "melbourne-register" => "melbourne",
    "saffron-conveyor" => "saffron-tideworks",
    "salt-brinefold" => "salt-archive",
    "opal-waypost" => "opal-viaduct",
    _ => scenario
});
var nav = await BotNavigationMesh.Load(world);
Site Cover(string id, int slot, double rearOffset = 1.2, double runout = 2.1, double viewDistance = 3,
    double aimOffset = 0, double step = .25)
{
    var block = world.Frontline!.Cover[slot];
    return new(id, block.X, block.Z, block.D > block.W, Math.Max(block.W, block.D), rearOffset,
        runout, viewDistance, aimOffset, Step: step);
}
Site[] sites = world.Key switch
{
    // Cross post 109 from both axes. The short walk stays east of the ramp,
    // while the opposing long walk passes west of the raised platform.
    "tokyo" => [
        Cover("delivery", 0, rearOffset: 1.3, runout: 2.15),
        Cover("lens", 1, rearOffset: 1.3, runout: 2.15),
        Cover("locker", 2, runout: 1.25),
        Cover("north", 3, runout: 1.25),
        new("post", -.925, -3.5, false, 2.1, 1.2, 0, 3.1, 0, Step: .1),
        new("end", -1.375, -3.5, true, 4.2, 3.9, 0, 4.25, 0, Step: .1),
        Cover("counter", 5, runout: 1.35),
        Cover("south", 6, runout: 1.15)],
    // Cross the sail receiver in both axes, including each end of the screen.
    // Stagger the walks around the corners to stay outside the market.
    "cape-town" => [
        Cover("shelter", 0, rearOffset: 1.2, runout: 1.35, viewDistance: 3.75),
        Cover("receiver", 1, rearOffset: 1.25, runout: 2.15, viewDistance: 2.55, step: .15),
        new("channel", 11.5, -.5, false, 6.6, 2.65, 0, 2.98, 0),
        new("street-south", 7, 1, true, 3, 1.3, 0, 1.95, 0),
        new("street-north", 7, 5, true, 3, 1.3, 0, 1.95, 0),
        new("quay-west", -2, -8, false, 3, 1.3, 0, 1.8, 0),
        new("quay-east", 2, -8, false, 3, 1.3, 0, 1.8, 0),
        new("south-east", 7.25, -8.25, false, 2, 2, 0, 2, 0, 1.6, .1),
        new("north-east", 7.25, 8.25, false, 2, 2, 0, 2, 0, -1.6, .1),
        new("deck", 17.5, -4.75, false, 5, 2.3, 0, 2.8, 0),
        new("sunflower", 18, 2.5, false, 1.4, .9, 0, .9, 0, -1.26, .1),
        new("ramp", 11, 4, true, 3, 1.49, 0, 2.05, 0, Step: .1)],
    // Look across the ends of the market and the two ramp seams.
    // The deck observers face one another from the foot of each incline.
    "montreal" => [
        new("street-south", 0, -3.8, true, 3, 1.3, 0, 2.25, 0),
        new("street-north", 0, -.2, true, 3, 1.3, 0, 2.25, 0),
        new("court-south", 14, 1.2, true, 3, 1.3, 0, 2.25, 0),
        new("court-north", 14, 4.8, true, 3, 1.3, 0, 2.25, 0),
        new("south-west", -.24, -7.24, false, 2, 2.2, 0, 2.2, 0, -1.6, .1),
        new("south-east", 14.24, -7.24, false, 2, 2.2, 0, 2.2, 0, 1.6, .1),
        new("north-east", 14.24, 7.24, false, 2, 2.2, 0, 2.2, 0, -1.6, .1),
        Cover("medics", 0, rearOffset: 1.15, runout: 1.72, viewDistance: 2.65),
        Cover("press", 1, runout: 1.175, viewDistance: 3.6, aimOffset: .85),
        new("bakery", 18, -9, false, 1.4, .8, 0, .8, 0, 1.35, .1),
        new("deck", 14.55, -13.5, false, 3.1, 4.25, 0, 4.25, 0, Step: .1)],
    // The passage beside the pressure cabinet is narrow. Keep the eastern
    // observer and both rear walks between the cabinet and the door frame.
    "cloudbell-conservatory" => [
        new("west-south", -12, -5.5, true, 3, 1.25, 0, 2.5, 0),
        new("west-north", -12, -.5, true, 3, 1.25, 0, 2.5, 0),
        new("east-south", 12, .5, true, 3, 1.15, 0, 1.15, 0),
        new("east-north", 12, 5.5, true, 3, 1.15, 0, 2.5, 0),
        // Stagger the two oblique walks around each north corner.
        new("north-west", -12.2, 9.2, false, 2, 2.2, 0, 2.2, 0, 1.6, .1),
        new("north-east", 12.2, 9.2, false, 2, 2.2, 0, 2.2, 0, -1.6, .1),
        Cover("meters", 2, rearOffset: 1.1, runout: 1.375, viewDistance: 2.65),
        new("meter-end", 15.875, 4.875, false, 2.7, 2.05, 0, 2.45, 0),
        new("cabinet", 9.875, 1.675, true, 2.4, 1.1, 0, 1.2, 0)],
    // Look along the post as well as across it. Three door walks straddle
    // one jamb each, on the approach from the rain cases to Seed Exchange.
    "rain-gardens" => [
        new("post-south", -17.375, 9.003, true, 2.4, 1.2, 0, 2.25, 0, Step: .1),
        new("post-north", -17.375, 13.497, true, 2.4, 1.2, 0, 2.25, 0, Step: .1),
        new("end", -17.375, 11.25, false, 3.5, 3.35, 0, 4.25, 0),
        new("bypass", -13.9, 10.9775, false, 3.25, 1.2, 0, 1.94, 0),
        new("case-west", -7.4, 11, false, 3.25, 1.2, 0, 1.95, 0),
        new("case-east", 2.9, 11.5, false, 3.25, 1.2, 0, 2.45, 0),
        new("scanner", 10.2, 12, false, 3.25, 1.4, 0, 2.65, 0),
        new("west-door", -14, -1, true, 3.5, 1.3, 0, 2.35, 0),
        new("north-door", 6, 8, false, 3.5, 1.3, 0, 2.35, 0),
        new("partition", 0, 1, true, 3.5, 1.3, 0, 2.35, 0),
        new("cabinet", 25.75, 17.8, false, 3.25, 1.25, 0, 2.7, 0),
        // Offset the northern observer to see the bend past the post.
        // Both eastern cameras watch the rival walk on the x = -20 discs.
        new("stones-south", -17.375, 7.75, true, 7.9, 2.625, 0, 1.375, 0),
        new("stones-north", -17.375, 13.35, true, 7, 2.625, 0, 1.375, 0, 1.4)],
    // Face post 30 from all four directions. Both door crossings pass the
    // inner end of the screen and keep their rear lane clear of the lintel.
    "opal-viaduct" when scenario == "opal-waypost" => [
        Cover("post", 7, runout: 1, step: .1),
        new("cross", .9, -6, false, 2.5, 1.3, 0, 2.5, 0, Step: .1),
        new("north", -.125, 27.75, false, 3, 1.4, 0, 2.5, 0),
        Cover("south", 6, runout: 1.1),
        new("north-door", -1.3515, 15.875, false, 3, 2.7, 0, 3, 0),
        new("south-door", -1.7265, -15.25, false, 3, 2.7, 0, 3, 0),
        Cover("east", 4, runout: .8, aimOffset: 1.2),
        new("south-pier", 2, -14, false, 3, 2.1, 0, 2.1, 0),
        new("north-pier", 2, 14, false, 3, 2.1, 0, 2.1, 0)],
    // The two drawers overlap in depth. Cross behind both, then take a shorter
    // two-sided walk at the north edge of the mural, clear of the indoor partition.
    "salt-archive" when scenario == "salt-brinefold" => [
        Cover("drawer-west", 6, rearOffset: 2.5, runout: 0, aimOffset: -1.781, step: .1),
        Cover("drawer-east", 6, rearOffset: 2.5, runout: 0, aimOffset: 1.781, step: .1),
        Cover("rail-west", 2, rearOffset: 2.5, runout: 0, aimOffset: -1.9, step: .1),
        Cover("rail-east", 2, rearOffset: 2.5, runout: 0, aimOffset: 1.9, step: .1),
        Cover("north-east", 3, rearOffset: 1.5, runout: 0, aimOffset: 1.917),
        new("deck", 37, 1, true, 4.5, 2.1, 4.75, 4, 0),
        new("mural", 12, 3.4, true, 3.5, 1.2, 0, 2.5, 0)],
    // Walk both rows, their offset corners, and the narrow reader aisle onto the mosaic.
    "cinder-library" => [Cover("books", 3, rearOffset: 1, runout: 1.1, step: .1),
        Cover("index", 4, rearOffset: 1, runout: 1.175, step: .1),
        new("slot", 6.1125, -20.03, false, 4, 2.7, 0, 3, 0, Step: .1),
        Cover("reader", 2, rearOffset: 1.4, viewDistance: 1.4, runout: 4.1)],
    // Stagger the observers and the opposite walks around the two right-angle corners.
    "reedline-conservatory" => [
        new("downpipe", -9.925, 15.3065, true, 2, 1.1, 0, 1.6, 0, 1.55, .1),
        new("herbarium", -31.9, 13, true, 1.5, 1.15, 0, 1.6, 0, 1.4, .1),
        new("gate", -26.72, 12.9, false, 4, 1.25, 0, 2.75, 0)],
    // The clear strips between the platform and the two nearby cabinets
    // are just wide enough for a player at each end of the cross-section.
    "saffron-tideworks" when scenario == "saffron-conveyor" => [
        new("conveyor", 16.625, -14.75, true, 3.5, 2.535, 1.25, 2.535, 0),
        new("incline", 16.625, -14.75, true, 3.5, 2.535, 1.25, 2.535, -2.5),
        new("landing", 16.625, -14.75, true, 3.5, 2.535, 1.25, 2.535, 2.5)],
    // Keep the southern crossing clear of the drain protruding from the locker.
    "saffron-tideworks" => [Cover("locker", 2, runout: 1.1),
        Cover("drain", 2, rearOffset: 1.19, runout: 1.1, viewDistance: 2.1, aimOffset: 1.541),
        Cover("return", 2, rearOffset: 1.25, runout: 1.1, viewDistance: 2.5, aimOffset: 2.32)],
    // The centre and two oblique views look across screen 55, moving on the opposite side.
    "melbourne" when scenario == "melbourne-register" => [Cover("register", 5, runout: 1.8),
        Cover("end", 5, rearOffset: 1.05, runout: 1.8, viewDistance: 2.6, aimOffset: 1.85),
        Cover("corner", 5, rearOffset: 1, runout: 1.8, viewDistance: 2, aimOffset: 1.13)],
    "kestrel-cableway" => [Cover("gondola", 0), Cover("car", 1), Cover("cases", 3, rearOffset: 1.0)],
    "kiln-arcade" => [new("firing", 0, -12, false, 3, 1.2, 1.5, 3.1, 0),
        new("partition", 0, 0, false, 3, 1.2, 1.5, 3.1, 0), new("cooling", 0, 12, false, 3, 1.2, 1.5, 3.1, 0)],
    // The south wall constrains the nursery lane. Cross the open quay
    // in front of the waiting boat, which lies beyond the playable area.
    "stockholm" => [Cover("trays", 0, runout: 1.9, viewDistance: 2.69, aimOffset: .85),
        Cover("sluice", 1), new Site("quay", -.75, -22.1, false, 3.5, 1.2, 1.75, 1.4, 0)],
    // The outer walk passes the bell crank and the inner one stops short
    // of the cabinet. The scanner's west lane follows the existing ramp.
    "depot" => [Cover("tram", 0, rearOffset: 1.7, runout: 1.57, viewDistance: 1.9),
        Cover("lock", 1, rearOffset: 1.0, runout: 1.22, viewDistance: 2.0, aimOffset: -.42),
        Cover("lens", 7, rearOffset: 1.7, runout: 1.72, viewDistance: 1.9, aimOffset: -.25)],
    // The dome and service house leave a narrow observer lane beside the mirrors.
    "observatory" => [Cover("dish", 0, viewDistance: 2.2), Cover("array", 1, runout: 1.6, viewDistance: 2.65),
        Cover("crates", 4, rearOffset: 1.08, runout: 3.15, viewDistance: 1.3)],
    // The eastern rail limits the actor runout at the wall and embargo; the short
    // street cabinet behind the van constrains the rear lane at Last edition.
    "melbourne" => [Cover("edition", 0, rearOffset: 1.08), Cover("embargo", 1, runout: 1.5),
        Cover("wall", 4, runout: 1.03)],
    // Keep the station observer inside the west rail. At the relay, the narrow
    // western strip runs between its casing and the neighbouring platform screen.
    "yerevan" => [Cover("clock", 0, viewDistance: 2.1), Cover("echo", 1),
        Cover("relay", 6, rearOffset: .83, runout: .94)],
    // Keep the van and scanner walks inside the original viaduct walls.
    // The survey panels share the south arch: both controls use its open entrance.
    "opal-viaduct" => [Cover("van", 0, runout: 1.35), Cover("scanner", 1, runout: 1.7, viewDistance: 1.95),
        Cover("panels", 2, rearOffset: 2.5, runout: .95, aimOffset: 3)],
    // The neighbouring case occupies the south-west end of the drawers. Walk the open east end.
    "salt-archive" => [Cover("crew", 0), Cover("receiver", 1), Cover("drawers", 6, runout: .92, aimOffset: 1.2)],
    // Keep the opposing cameras inside the quay lane between the crew and locker.
    "harbor" => [Cover("tug", 0, runout: 1.25, viewDistance: 1.75),
        Cover("bank", 1, runout: 1.2), Cover("locker", 3, runout: 1.15, viewDistance: 1.65, aimOffset: 1.45)],
    // The small southern screen stands just east of the heron outpost.
    "marrakesh" => [Cover("heron", 0, runout: 1.0, aimOffset: -.45), Cover("census", 1), Cover("cloth", 2)],
    // The short screen immediately west of the carrier limits its rear walk.
    "rio-de-janeiro" => [Cover("radio", 0, runout: 1.15), Cover("carrier", 1, runout: 1.05, aimOffset: .5),
        Cover("speaker", 6, runout: 1.4)],
    "seoul" => [Cover("growers", 0, runout: 1.3, viewDistance: 2.0),
        Cover("sorting", 1, runout: 1.15), Cover("vents", 2, runout: .95, viewDistance: 1.65, aimOffset: -2.4)],
    // The market wall and east stair rail limit camera clearance on the reverse faces.
    "lisbon" => [Cover("aid-chest", 0, runout: 1.3, viewDistance: 2),
        Cover("brake", 1, runout: 1.45, viewDistance: 1.95)],
    _ => throw new ArgumentException($"No equipment paths are defined for {world.Key}.")
};
bool[] returnPasses = world.Key != "kestrel-cableway" ? [false, true] : [false];
var routes = new List<object>();
foreach (var site in sites)
foreach (int side in new[] { -1, 1 })
foreach (bool crouched in new[] { false, true })
foreach (bool rivalCrouched in new[] { false, true })
foreach (bool returning in returnPasses)
{
    var face = site.AlongZ ? (side < 0 ? "west" : "east") : (side < 0 ? "south" : "north");
    var posture = (crouched ? "C" : "S") + (rivalCrouched ? "C" : "S");
    BotPoint Offset(double normal, double along) => site.AlongZ
        ? new(site.X + normal, site.Z + along) : new(site.X + along, site.Z + normal);
    var camera = Place(side < 0 ? "cyan" : "amber",
        Offset(side * site.ViewDistance, site.AimOffset + side * site.Stagger));
    double span = site.Length / 2 + site.Runout;
    double direction = (side < 0 ? 1 : -1) * (returning ? -1 : 1);
    double rearOffset = site.RearOffset;
    var start = Offset(-side * rearOffset, site.AimOffset - side * site.Stagger - direction * span);
    var finish = Offset(-side * rearOffset, site.AimOffset - side * site.Stagger + direction * span);
    var rival = Place(side < 0 ? "amber" : "cyan", start);
    double yaw = Math.Atan2(finish.X - start.X, finish.Z - start.Z);
    rival.SetMovementInput(1, 0, yaw, rivalCrouched, false);
    int last = -1, contacts = rival.WallContactSequence;
    var samples = new List<object>();
    for (int tick = 0; tick < 350; tick++)
    {
        double distance = BotPoint.At(rival).Distance(start);
        int band = (int)Math.Floor(distance / site.Step);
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
    if (returning)
        routes.Add(new { site = site.Id, face, posture, returning, samples });
    else
        routes.Add(new { site = site.Id, face, posture, samples });
}
var result = new { world = world.Key, revision = world.MapRevision, serverSha256 = server,
    sites = sites.Select(s => new { s.Id, s.X, s.Z, s.AlongZ, s.Length }), routes };
File.WriteAllText(args[1], JsonSerializer.Serialize(result, new JsonSerializerOptions(JsonSerializerDefaults.Web)) + "\n");
Console.WriteLine($"{world.MapRevision[..8]}: {routes.Count} two-sided equipment walks.");

Player Place(string team, BotPoint feet)
{
    var p = new Player("Equipment edge control", team, "wayfinder");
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
internal record Site(string Id, double X, double Z, bool AlongZ, double Length, double RearOffset, double Runout,
    double ViewDistance, double AimOffset, double Stagger = 0, double Step = .25);

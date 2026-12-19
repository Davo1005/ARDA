using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

if (args.Length != 2) throw new ArgumentException("Use PUBLICATION OUTPUT_JSON.");
var publication = Path.GetFullPath(args[0]);
var web = Path.Combine(publication, "wwwroot");
string Digest(string path) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
var server = Digest(typeof(Player).Assembly.Location);
if (server != Digest(Path.Combine(publication, "PrismYard.Server.dll")))
    throw new InvalidDataException("Run with the requested publication's server binary.");
var world = new WorldCatalog(web).Get("gyumri");
var nav = await BotNavigationMesh.Load(world);
var lanes = new Lane[] {
    new("van-west", "Mended jar / van west side", new(-24.6,-24.95), new(-24.6,-19.65), new(-20.5,-20.82)),
    new("van-east", "Van east return", new(-20.6,-24.95), new(-20.6,-19.65), new(-24.15,-20.82)),
    new("street-door", "Pottery street door", new(4.75,-6.65), new(11.45,-6.65), new(8.2,-1.85)),
    new("court-door", "Pottery court door", new(8.55,7.25), new(15.1,7.25), new(12.05,3.15)),
    new("bank-south", "Street charger / bank south side", new(11.9,9.15), new(17.8,9.15), new(14.82,14.35)),
    new("bank-north", "Power diversion / bank north side", new(11.9,14.55), new(17.8,14.55), new(14.82,10.6))
};
var routes = new List<object>();
foreach (var lane in lanes)
foreach (var reverse in new[] { false, true })
foreach (var crouching in new[] { false, true })
foreach (var targetCrouching in new[] { false, true })
{
    var dir = reverse ? "back" : "out";
    var posture = (crouching ? "C" : "S") + (targetCrouching ? "C" : "S");
    var shooter = Place(reverse ? "amber" : "cyan", reverse ? lane.To : lane.From);
    var target = Place(reverse ? "cyan" : "amber", lane.Target);
    var from = BotPoint.At(shooter);
    var end = reverse ? lane.From : lane.To;
    var length = from.Distance(end);
    var heading = Math.Atan2(end.X - from.X, end.Z - from.Z);
    var contacts = shooter.WallContactSequence;
    var targetYaw = Math.Atan2((lane.From.X + lane.To.X) / 2 - target.X, (lane.From.Z + lane.To.Z) / 2 - target.Z);
    target.SetMovementInput(0, 0, targetYaw, targetCrouching, false);
    target.Move(1d/60, world);
    var frames = new List<object>();
    var lastMark = -1;
    var maxSideError = 0d;
    for (var tick=0; tick<600; tick++)
    {
        var here=BotPoint.At(shooter);
        var distance=from.Distance(here);
        var yaw=Math.Atan2(target.X-shooter.X,target.Z-shooter.Z);
        shooter.SetMovementInput(Math.Cos(heading-yaw),Math.Sin(heading-yaw),yaw,crouching,false);
        var remain=here.Distance(end);
        var last=distance>=length-.045;
        var mark=(int)Math.Floor(distance/.20);
        maxSideError=Math.Max(maxSideError,Math.Abs((here.X-from.X)*Math.Cos(heading)-(here.Z-from.Z)*Math.Sin(heading)));
        if(last || mark>lastMark)
        {
            frames.Add(new {tick,distance, camera=Pose(shooter,"observer"), actor=Pose(target,"rival"),
                pulseReaches=world.PulseReaches(shooter,target),grounded=shooter.Grounded});
            lastMark=mark;
        }
        if(last) break;
        if(tick==599)throw new InvalidDataException($"Cannot finish {lane.Id}/{dir}/{posture} from {here}: {remain:F3} m remains.");
        shooter.Move(1d/60,world);
        if(!world.CanOccupy(shooter.X,shooter.Z)||!shooter.Grounded)throw new InvalidDataException($"Lost footing in {lane.Id}.");
    }
    if(maxSideError>.005 || shooter.WallContactSequence!=contacts)throw new InvalidDataException($"Route contact in {lane.Id} ({maxSideError}).");
    routes.Add(new {lane=lane.Id,dir,posture,length,maxSideError,wallContacts=shooter.WallContactSequence-contacts,frames});
}
var receipt=new {world=world.Key,revision=world.MapRevision,serverSha256=server,rateHz=60,stepMetres=.2,
    method="Foot positions use the published 60 Hz movement integrator. The first frame and each newly reached 0.20 m band are measured; the last stride may overshoot its marker. The stationary rival faces the centre of the lane. Directions swap observer and target teams. PulseReaches checks the native aimed torso line.",lanes,routes};
Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(args[1]))!);
File.WriteAllText(args[1],JsonSerializer.Serialize(receipt,new JsonSerializerOptions(JsonSerializerDefaults.Web))+"\n");
Console.WriteLine($"{world.MapRevision[..8]}: {routes.Count} native paths");

Player Place(string team,BotPoint point)
{
    var body=new Player("Coalclay fixture",team,"wayfinder");
    body.Respawn(world);
    var cells=nav.Plan(BotPoint.At(body),point,new HashSet<int>());
    foreach(var waypoint in cells.Select(nav.Point).Append(point))
    {
        var here=BotPoint.At(body);
        var metres=here.Distance(waypoint);
        if(metres>1e-7) body.MoveByDevice(Math.Atan2(waypoint.X-here.X,waypoint.Z-here.Z),metres,world);
        if(BotPoint.At(body).Distance(waypoint)>.01) throw new InvalidDataException($"Blocked staging for {point} near {waypoint} on {team}.");
    }
    return body;
}
static object Pose(Player p,string id) => new {id,p.Team,modelId=p.Model,p.X,p.Y,p.Z,p.Yaw,p.Crouching,p.Grounded,
    activeSlot=p.Loadout.ActiveSlot,p.SpawnSequence,p.WallContactSequence,pulseSequence=0,walkPhase=0,walkAmount=0};
internal record Lane(string Id,string Label,BotPoint From,BotPoint To,BotPoint Target);

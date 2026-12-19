using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

var wheelAndQuay = args is [_, _, "--wheel"];
if (args.Length != 2 && !wheelAndQuay)
{
    throw new ArgumentException("Use PUBLICATION OUTPUT_JSON [--wheel] for the wheel and quay checks.");
}
var publication = Path.GetFullPath(args[0]);
var web = Path.Combine(publication, "wwwroot");
string Digest(string path) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
var server = Digest(typeof(Player).Assembly.Location);
if (server != Digest(Path.Combine(publication, "PrismYard.Server.dll")))
    throw new InvalidDataException("Run with the requested publication's server binary.");
var world = new WorldCatalog(web).Get("tideglass-works");
var nav = await BotNavigationMesh.Load(world);
// Three gauge-walk surfaces precede the main triplet from the frontline overlay.
var surfaces = world.WalkSurfaces;
var mainBridge = surfaces.TakeLast(3).ToArray();
if (surfaces.Count != 6 || mainBridge.Length != 3 || mainBridge[1].StartY != 1.4 || mainBridge[1].EndY != 1.4)
    throw new InvalidDataException("Expected the original gauge crossing and the raised main bridge.");
// Keep the original four walks reproducible on their own. Test both gate leaves
// behind players on the quay, since the sluice itself is outside the arena.
Lane[] lanes = wheelAndQuay ?
[
    new("wheel-west", "Sluice wheel / west", new(19.45, -11.8), new(19.45, -5.95), new(25.1, -8.3)),
    new("wheel-east", "Sluice wheel / east", new(26.2, -11.8), new(26.2, -5.95), new(20.7, -8.3)),
    new("quay-closed", "Closed gate / quay", new(-8.32, -36), new(-2.32, -36), new(-5.32, -44.5)),
    new("quay-raised", "Half-raised gate / quay", new(-1.68, -36), new(4.32, -36), new(1.32, -44.5))
] :
[
    new("pump-south","Half gate / south",new(-4.95,-16.1),new(2.25,-16.1),new(-.35,-11.65)),
    new("pump-north","Half gate / north",new(-4.95,-11.15),new(2.25,-11.15),new(-.35,-15.0)),
    new("arm-west","Gate fault / west",new(19.45,-6.55),new(19.45,.1),new(25.1,-2.42)),
    new("arm-east","Gate fault / east",new(26.2,-6.55),new(26.2,.1),new(20.7,-2.42))
];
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
        var mark=(int)Math.Floor(distance/.25);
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
var receipt=new {world=world.Key,revision=world.MapRevision,serverSha256=server,rateHz=60,stepMetres=.25,surfaces,mainBridge,
    method="Foot positions use the published 60 Hz movement integrator. The first frame and each newly reached 0.25 m band are measured; the last stride may overshoot its marker. The stationary rival faces the centre of the lane. Directions swap observer and target teams. PulseReaches checks the native aimed torso line.",lanes,routes};
Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(args[1]))!);
File.WriteAllText(args[1],JsonSerializer.Serialize(receipt,new JsonSerializerOptions(JsonSerializerDefaults.Web))+"\n");
Console.WriteLine($"{world.MapRevision[..8]}: {routes.Count} native paths");

Player Place(string team,BotPoint point)
{
    var body=new Player("Tideglass cover fixture",team,"wayfinder");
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

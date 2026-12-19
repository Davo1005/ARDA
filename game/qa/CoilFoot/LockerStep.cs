using System.Diagnostics;
using System.Runtime.CompilerServices;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

var publication = Path.GetFullPath(args[0]);
var cases = JsonSerializer.Deserialize<Case[]>(File.ReadAllBytes(args[1]), new JsonSerializerOptions(JsonSerializerDefaults.Web))!;
var world = new WorldCatalog(Path.Combine(publication, "wwwroot")).Get("tokyo");
var serverSha256 = Hash(typeof(GameRoom).Assembly.Location);
if (serverSha256 != Hash(Path.Combine(publication, "PrismYard.Server.dll"))) throw new InvalidDataException("Incorrect server assembly.");
int lastTick = args.Length > 4 ? int.Parse(args[4]) : 15;
if (lastTick < 15 || lastTick > 81) throw new ArgumentOutOfRangeException(nameof(lastTick));
bool eastPair = args.Length > 5 && args[5] == "east-pair";
var frames = new List<object>();
var controls = new List<object>();
foreach (var pose in cases)
{
    if (eastPair && pose.Pose is not ("a8>c8/SS/16" or "a8>c8/CS/16")) continue;
    bool isMotion = pose.Group is "locker" or "smoothed410";
    var posture = pose.Pose.Split('/')[1];
    bool sc = posture[0] == 'C', tc = posture[1] == 'C';
    foreach (int direction in eastPair ? new[] { 1 } : isMotion ? new[] { -1, 1 } : new[] { 0 })
    for (int tick = 0; tick <= (eastPair ? (sc ? 81 : 45) : isMotion ? lastTick : 0); tick++)
    {
        var models = new Dictionary<string, Dictionary<string, Shot>>();
        Actor[] actors = [];
        foreach (string model in new[] { "wayfinder", "fitter", "signal" })
        {
            var shots = new Dictionary<string, Shot>();
            foreach (var fixture in pose.Sh == "a1" ? new[] { "occupied", "duel" } : new[] { "occupied", "duel", "omitA1" })
            {
                var sample = Probe(pose, sc, tc, direction, tick, model, fixture, model == "wayfinder" && fixture == "occupied");
                if (sample.Actors.Length != 0) actors = sample.Actors;
                shots.Add(fixture, sample.Shot);
            }
            models.Add(model, shots);
        }
        var shotsForMasks = models["wayfinder"];
        object row = new { pose.Pose, pose.Group, pose.Sh, pose.Aim, posture, sc, tc, tick,
            side = direction == 0 ? "static" : direction < 0 ? "west" : "east", timeMs = 4500 + tick * 1000d/60,
            pose.AimIndex, pose.Sweep, offsetMm = pose.Metres * 1000, camera = actors.Single(p => p.Id == pose.Sh),
            actors, hit = shotsForMasks["occupied"].Recipient, shots = shotsForMasks, nativeByModel = models };
        (isMotion ? frames : controls).Add(row);
    }
}
var output = new { release = args[3], world = "tokyo", revision = world.MapRevision, serverSha256, frames, controls };
File.WriteAllText(args[2], JsonSerializer.Serialize(output, new JsonSerializerOptions(JsonSerializerDefaults.Web)));
Console.WriteLine($"{world.MapRevision} / {frames.Count} moving frames / {controls.Count} stationary controls");

Observation Probe(Case pose, bool sc, bool tc, int direction, int tick, string model, string fixture, bool capture)
{
    var room = new GameRoom("locker-step", world, 8);
    Access.Clock(room).Reset();
    for (int i = 0; i < 16; i++)
    {
        var seat = (i % 2 == 0 ? "c" : "a") + (i/2+1);
        var joined = room.TryJoin(seat, model)!;
        if (seat != $"{joined.Team[0]}{joined.Slot + 1}" || joined.Model != model) throw new InvalidDataException("Bad seat");
    }
    var roster = Access.Players(room);
    var source = roster.Single(p => p.Name == pose.Sh);
    var target = roster.Single(p => p.Name == pose.Aim);
    if (fixture == "duel") roster.RemoveAll(p => p != source && p != target);
    if (fixture == "omitA1") roster.RemoveAll(p => p.Name == "a1");
    var start = source.X; var fixedZ = source.Z;
    target.SetMovementInput(0, 0, target.Yaw, tc, false);
    double Aim()
    {
        double dx = target.X - source.X, dz = target.Z - source.Z;
        double range = double.Hypot(dx,dz);
        return Math.Atan2(dx,dz) + (pose.Sweep == "chord" ? Math.Asin(pose.Metres/range) : Math.Atan2(pose.Metres,range));
    }
    double speed = 0;
    for (int t = 1; t <= tick; t++)
    {
        var yaw = Aim(); var prior = source.X;
        source.SetMovementInput(direction * Math.Sin(yaw), direction * Math.Cos(yaw), yaw, sc, false);
        source.Move(1d/60, world);
        speed = Math.Abs(source.X-prior)*60;
        if (Math.Abs(source.Z-fixedZ)>1e-9 || !source.Grounded || !world.CanOccupy(source.X,source.Z) || source.WallContactSequence != 0)
            throw new InvalidDataException($"Blocked departure {pose.Pose}, direction {direction}, tick {t}");
    }
    var finalYaw = Aim();
    int lastInput = tick == 0 ? 0 : direction;
    source.SetMovementInput(lastInput*Math.Sin(finalYaw), lastInput*Math.Cos(finalYaw), finalYaw, sc, false);
    var (dxFinal,dzFinal) = Math.SinCos(finalYaw);
    bool enters = Arena.TryTargetDistance(source,target,dxFinal,dzFinal,out double entry,out double center);
    var slope = center > 1e-8 ? (target.TorsoY-source.TorsoY)/center : 0;
    var solid = enters ? world.TracePulse(source.X,source.TorsoY,source.Z,dxFinal,dzFinal,slope,entry) : null;
    var from = source.X;
    Actor[] actors = capture ? roster.Select(p => new Actor(p.Name,p.Team,p.Slot+1,p.Model,p.X,p.Y,p.Z,p.Yaw,
        p.Crouching,p.Sprinting,p.Grounded,p.IsMoving,p.TorsoY,p.Loadout.ActiveSlot,p.SpawnSequence,p.Loadout.PulseSequence,
        p.WallContactSequence,p==source?speed:0,p==source?Math.Abs(source.X-start):0)).ToArray() : [];
    var before = roster.ToDictionary(p=>p,p=>p.Loadout.Hp+p.Loadout.Armor);
    int seq = source.Loadout.PulseSequence;
    room.Apply(source,new ClientCommand("pulse",null,null,null));
    if(source.Loadout.PulseSequence!=seq+1 || source.X!=from || Math.Abs(source.Z-fixedZ)>1e-9)
        throw new InvalidDataException("Shot rejected or shooter moved during measurement");
    var hit = roster.SingleOrDefault(p=>p.Loadout.Hp+p.Loadout.Armor!=before[p]);
    int damage = hit==null?0:before[hit]-hit.Loadout.Hp-hit.Loadout.Armor;
    bool direct = enters && !solid.HasValue;
    if (hit==target && !direct) throw new InvalidDataException("Damaging shot crossed a first solid");
    return new(actors,new(true,hit?.Name,damage,finalYaw,enters,enters?entry:null,solid?.Distance,direct));
}

static string Hash(string path) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
internal record Case(string Pose,string Group,string Sh,string Aim,string Sweep,double Metres,int AimIndex);
internal record Actor(string Id,string Team,int Seat,string ModelId,double X,double Y,double Z,double Yaw,bool Crouching,
    bool Sprinting,bool Grounded,bool IsMoving,double TorsoY,int ActiveSlot,int SpawnSequence,int PulseSequence,
    int WallContactSequence,double WalkSpeedMps,double HorizontalTravelM);
internal record Shot(bool Accepted,string? Recipient,int Damage,double Yaw,bool WithinCylinder,double? TargetEntryM,double? FirstSolidM,bool Direct);
internal record Observation(Actor[] Actors, Shot Shot);
internal static class Access
{
    [UnsafeAccessor(UnsafeAccessorKind.Field,Name="players")] internal static extern ref List<Player> Players(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Field,Name="clock")] internal static extern ref Stopwatch Clock(GameRoom room);
}

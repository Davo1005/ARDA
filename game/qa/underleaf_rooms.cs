using System.Text.Json;
using PrismYard.Server;

if (args is not [var publication, var output])
    throw new ArgumentException("Pass the publication directory and working directory.");
var serverSha256 = RoomDamageReplay.ServerHash(publication);
var world = new WorldCatalog(Path.Combine(publication,"wwwroot")).Get("rain-gardens");
var names = Enumerable.Range(1,8).SelectMany(i=>new[]{$"c{i}",$"a{i}"}).ToArray();
var seed = new StationaryDamageRoom(world,_=>"wayfinder");
var centre = Math.Atan2(seed["c6"].X-seed["a7"].X,seed["c6"].Z-seed["a7"].Z);
var crossX = Math.Cos(centre);
var crossZ = -Math.Sin(centre);
var post = world.Blocks[17];
var west = post.X-post.W/2;
var north = post.Z+post.D/2;
var tracks = new Dictionary<string,object>();
var home = new Dictionary<string,object>();
int accepted = 0;

foreach (var model in new[]{"wayfinder","fitter"})
{
    var stationary = new StationaryDamageRoom(world,_=>model);
    home[model]=names.ToDictionary(k=>k,k=>Pose(stationary[k],k));
    foreach (var shooter in new[]{"a7","c6"})
    foreach (var stance in new[]{"SS","SC","CS","CC"})
    foreach (var mode in new[]{"both","solo","opposed"})
    foreach (var step in new[]{"forward","back"})
    {
        var target = shooter=="a7" ? "c6":"a7";
        int sign = step=="forward"?1:-1;
        int targetSign = mode=="solo"?0:mode=="both"?sign:-sign;
        var frames = new List<object>();
        for(int tick=-6;tick<=22;tick++)
        {
            var room = new StationaryDamageRoom(world,_=>model);
            var source = room[shooter];
            var rival = room[target];
            Walk(source,stance[0]=='C',sign,tick);
            Walk(rival,stance[1]=='C',targetSign,tick);
            var observer = Pose(source,shooter);
            var actor = Pose(rival,target);
            var shots = new Dictionary<string,object>();
            if(tick>=0)
            {
                double x = rival.X-source.X, z = rival.Z-source.Z;
                var bearing = Math.Atan2(x,z);
                var range = double.Hypot(x,z);
                foreach(var kind in new[]{"101","mirror"})
                {
                    var offset = kind=="101"?.4:-.4;
                    var yaw = bearing+Math.Asin(offset/range);
                    string? victim = room.FireAt(source,yaw,stance[0]=='C');
                    accepted++;
                    var (dx,dz) = Math.SinCos(yaw);
                    var along = (west-source.X)/dx;
                    var gap = 1000*(source.Z+along*dz-north);
                    if(!Arena.TryTargetDistance(source,rival,dx,dz,out var distance,out var projected) ||
                       along<=0 || along>=distance) throw new InvalidDataException("Corner outside finite line.");
                    var hit = world.TracePulse(source.X,source.TorsoY,source.Z,dx,dz,
                                               (rival.TorsoY-source.TorsoY)/projected,distance);
                    bool pulse = victim==target;
                    if(victim!=null && !pulse || pulse!=(hit==null) || pulse!=world.PulseReaches(source,rival))
                        throw new InvalidDataException($"Unexpected victim {victim} in {model}/{shooter}/{stance}/{mode}/{step}/{tick}.");
                    shots[kind] = new { yaw,pulse,victim,gapMm=Math.Round(gap,6),distance,
                        contactDistance=hit?.Distance,offset };
                }
            }
            frames.Add(new {tick,source=observer,target=actor,shots});
        }
        tracks[$"{shooter}>{target}/{model}/{stance}/{mode}/{step}"]=frames;
    }
}

void Walk(Player p,bool low,int sign,int tick)
{
    // Apply a 700 mm pre-positioning offset, then real movement inputs over six
    // acceleration steps followed by 23 positions 50 mm apart. No teleports.
    var spawn = BotPoint.At(p);
    var angle = p.Yaw;
    if(sign!=0) p.MoveByDevice(centre-sign*Math.PI/2,.7,world);
    var effort=sign*(low?1:.5);
    p.SetMovementInput(effort*(crossX*Math.Sin(angle)+crossZ*Math.Cos(angle)),
                       effort*(crossX*Math.Cos(angle)-crossZ*Math.Sin(angle)),angle,low,false);
    for(int t=-6;t<tick;t++) p.Move(1d/60,world);
    var shift=sign*(tick>=0?(tick-11)*.05:-.7+Math.Pow(tick+6,2)/240);
    if(!p.Grounded || p.Crouching!=low || p.WallContactSequence!=0 || !world.CanOccupy(p.X,p.Z) ||
       Math.Abs(p.X-spawn.X-crossX*shift)>1e-8 || Math.Abs(p.Z-spawn.Z-crossZ*shift)>1e-8)
        throw new InvalidDataException($"Invalid {p.Team} strafe at {tick}.");
}

static object Pose(Player p,string id)=>new {
    id,p.Team,p.X,p.Y,p.Z,p.Yaw,modelId=p.Model,p.Crouching,p.IsMoving,p.TorsoY,p.Grounded,p.Sprinting,
    p.SpawnSequence,p.WallContactSequence,p.Loadout.ActiveSlot,p.ActiveSkinId,p.Loadout.DeviceKey,
    p.Loadout.PulseSequence
};

if(accepted!=4416 || tracks.Count!=96) throw new InvalidDataException("Missing samples.");
Directory.CreateDirectory(output);
var packet=new {world.MapRevision,serverSha256,world.Key,west,north,crossX,crossZ,tickRate=60,accepted,home,tracks};
File.WriteAllText(Path.Combine(output,"native.json"),JsonSerializer.Serialize(packet,new JsonSerializerOptions(JsonSerializerDefaults.Web)));
Console.WriteLine($"{world.MapRevision}: {tracks.Count} walks, {accepted} additional pulses.");

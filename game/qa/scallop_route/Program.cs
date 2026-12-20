// Verify the generated shifted views against a real isolated native room.
// Walk to the recorded feet, move sideways and aim at the original target.
using PrismYard.Server;
using System.Text.Json;
using System.Security.Cryptography;

if(args.Length!=2) throw new ArgumentException("Pass publication and Scallop evidence folder.");
var package = Path.GetFullPath(args[0]);
var serverSha256 = RoomDamageReplay.ServerHash(package);
var world = new WorldCatalog(Path.Combine(package,"wwwroot")).Get("opal-viaduct");
var mesh = await BotNavigationMesh.Load(world);
var bytes = File.ReadAllBytes(Path.Combine(args[1],"poses.json"));
using var feed = JsonDocument.Parse(bytes);
using var geometry = JsonDocument.Parse(File.ReadAllBytes(Path.Combine(args[1],"geometry.json")));
var poses = feed.RootElement.GetProperty("poses");
var labels = feed.RootElement.GetProperty("labels");
var rows = new Dictionary<string,object>();
int hits=0;
foreach(var item in poses.EnumerateObject())
{
    var key=item.Name;
    var label=labels.GetProperty(key);
    var camera=item.Value.GetProperty("camera");
    var original=poses.GetProperty(label.GetProperty("original").GetString()!+"@0").GetProperty("camera");
    var offset=label.GetProperty("offsetMm").GetInt32();
    var goal=label.GetProperty("goal");
    var sourceModel=camera.GetProperty("modelId").GetString()!;
    var targetModel=item.Value.GetProperty("actors")[0].GetProperty("modelId").GetString()!;
    var isCyan=camera.GetProperty("team").GetString()=="cyan";
    var from=isCyan?"c1":"a1";
    var to=isCyan?"a1":"c1";
    var room=new StationaryDamageRoom(world,id=>id==from?sourceModel:targetModel);
    foreach(int n in Enumerable.Range(2,7))foreach(string team in new[]{"a","c"})
        room.OmitBeforeFirstShot(team+n);
    var p=room[from];var q=room[to];
    var low=original.GetProperty("crouching").GetBoolean();
    Place(p,new BotPoint(original.GetProperty("x").GetDouble(),original.GetProperty("z").GetDouble()),low);
    Place(q,new BotPoint(goal[0].GetDouble(),goal[2].GetDouble()),false);
    if(Math.Abs(goal[1].GetDouble()-q.TorsoY)>1e-7) throw new InvalidDataException("Target height.");
    if(offset!=0)
        p.MoveByDevice(original.GetProperty("yaw").GetDouble()+Math.CopySign(Math.PI/2,offset),Math.Abs(offset)*.001,world);
    var here=BotPoint.At(p);
    var desired=new BotPoint(camera.GetProperty("x").GetDouble(),camera.GetProperty("z").GetDouble());
    if(here.Distance(desired)>1e-7 || !world.CanOccupy(p.X,p.Z))throw new InvalidDataException($"Blocked at {key}");
    var yaw=camera.GetProperty("yaw").GetDouble();
    var hit=room.FireAt(p,yaw,low)==to;
    var record=geometry.RootElement.GetProperty(key);
    if(hit!=record.GetProperty("pulse").GetBoolean() || hit!=world.PulseReaches(p,q))
        throw new InvalidDataException($"Mismatched damage at {key}");
    if(!hit)
    {
        var range=here.Distance(BotPoint.At(q));
        var stop=world.TracePulse(p.X,p.TorsoY,p.Z,Math.Sin(yaw),Math.Cos(yaw),(q.TorsoY-p.TorsoY)/range,range-Arena.PlayerRadius);
        var slope=(q.TorsoY-p.TorsoY)/range;
        if(stop==null || Math.Abs(stop.Value.Distance*Math.Sqrt(1+slope*slope)-record.GetProperty("stop").GetProperty("range").GetDouble())>1e-6)
            throw new InvalidDataException($"Mismatched first stop at {key}");
    }
    if(hit)hits++;
    rows[key]=new {hit,recipient=hit?item.Value.GetProperty("target").GetString():null};
}
if(rows.Count!=91 || hits!=11)throw new InvalidDataException("Shifted native trial changed.");
var output=new {
    serverSha256,world.MapRevision,posesSha256=Convert.ToHexStringLower(SHA256.HashData(bytes)),
    method="Two-player native room replay at recorded model, stance and ground positions. Walk to each start. Apply the signed offset using MoveByDevice. Verify an accepted hit or miss and compare every first stop with box clipping. No bystanders or network interpolation.",
    hits,blocked=rows.Count-hits,rows
};
File.WriteAllText(Path.Combine(args[1],"room.json"),JsonSerializer.Serialize(output,new JsonSerializerOptions(JsonSerializerDefaults.Web))+"\n");
Console.WriteLine($"{world.MapRevision} {hits} hits in {rows.Count} isolated rooms");
void Place(Player player,BotPoint at,bool low)
{
    var walk=new PublishedRouteWalker(world,mesh,player,low);
    walk.Walk(at,approach:true);
    var d=BotPoint.At(player).Distance(at);
    if(d>1e-9)player.MoveByDevice(Math.Atan2(at.X-player.X,at.Z-player.Z),d,world);
    if(BotPoint.At(player).Distance(at)>1e-7 || !player.Grounded)
        throw new InvalidDataException($"Unable to stand at {at}");
}

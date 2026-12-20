using System.Text.Json;
using PrismYard.Server;
using System.Runtime.CompilerServices;

var publication = args[0];
var world = new WorldCatalog(Path.Combine(publication, "wwwroot")).Get("montreal");
var sites = JsonSerializer.Deserialize<Dictionary<string,double[][]>>(File.ReadAllBytes(args[1]))!;
var offsets = Enumerable.Range(-8,17).Select(i=>i*.054)
    .Concat(Enumerable.Range(-45,91).Where(i=>i!=0).Select(i=>i*.01))
    .Concat([-.44999,.44999]).ToArray();
var opening = new Dictionary<string,int>();
var local = new Dictionary<string,string>();
var stances = new[] { false, true };
foreach (var model in new[]{"wayfinder","fitter","signal"})
foreach (var team in new[]{"c","a"})
foreach (var crouch in stances)
foreach (var low in stances)
{
    var opposite = team=="c" ? "a" : "c";
    for (int a=1; a<=8; a++)
    for (int b=1; b<=8; b++)
    {
        string path = Fire(team+a,opposite+b,model,crouch,low,null);
        if (path.Any(ch=>ch!='.')) throw new InvalidDataException("New damage from a spawn.");
        opening[model] = opening.GetValueOrDefault(model)+path.Length;
    }
    if (model!="wayfinder") continue;
    foreach (var (name, pair) in sites)
    {
        var stance = (crouch?"C":"S")+(low?"C":"S");
        local[$"{name}/{opposite}/{stance}"] = Fire(team+"1",opposite+"1",model,crouch,low,pair);
    }
}
if (opening.Values.Sum()!=167424) throw new InvalidDataException("Incomplete opening fixture.");
var report = new {world.MapRevision,serverSha256=RoomDamageReplay.ServerHash(publication),opening,offsets,local};
File.WriteAllText(args[2],JsonSerializer.Serialize(report,new JsonSerializerOptions(JsonSerializerDefaults.Web)));
Console.WriteLine($"Frostwheel 167424 occupied opening shots and {local.Count*offsets.Length} local shots.");

string Fire(string source,string victim,string model,bool crouch,bool low,double[][]? pair)
{
    var room = new StationaryDamageRoom(world,_=>model);
    var p=room[source];
    var t=room[victim];
    if(pair!=null)
    {
        Move(room["c1"],pair[0]);
        Move(room["a1"],pair[1]);
    }
    t.SetMovementInput(0,0,t.Yaw,low,false);
    var dx=t.X-p.X;
    var dz=t.Z-p.Z;
    var range=double.Hypot(dx,dz);
    var yaw=Math.Atan2(dx,dz);
    var recipients=new char[offsets.Length];
    for(int i=0;i<offsets.Length;i++)
    {
        var angle=i<17?Math.Atan2(offsets[i],range):Math.Asin(offsets[i]/range);
        var target=room.FireAt(p,yaw+angle,crouch);
        recipients[i]=target==null?'.':target==victim?'*':target[1];
    }
    return new string(recipients);
}

void Move(Player actor,double[] point)
{
    var x=point[0];
    var z=point[1];
    if(!world.CanOccupy(x,z))throw new InvalidDataException($"Bad probe at {x}, {z}.");
    X(actor)=x;
    Z(actor)=z;
    Motion(actor).ResetOnSpawn(world,x,z);
}

[UnsafeAccessor(UnsafeAccessorKind.Field,Name="<X>k__BackingField")]
static extern ref double X(Player p);
[UnsafeAccessor(UnsafeAccessorKind.Field,Name="<Z>k__BackingField")]
static extern ref double Z(Player p);
[UnsafeAccessor(UnsafeAccessorKind.Field,Name="movement")]
static extern ref MovementPhysics Motion(Player p);

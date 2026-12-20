// Verify each flat courtyard view in the native 16-seat room as well as all occupied starts.
using System.Text.Json;
using PrismYard.Server;
using System.Runtime.CompilerServices;

var world = new WorldCatalog(Path.Combine(args[0],"wwwroot")).Get("yerevan");
var serverSha256 = RoomDamageReplay.ServerHash(args[0]);
var sites = JsonSerializer.Deserialize<Dictionary<string,double[][]>>(File.ReadAllBytes(args[1]))!;
var offsets = Enumerable.Range(-8,17).Select(i=>i*.054)
    .Concat(Enumerable.Range(-45,91).Where(i=>i!=0).Select(i=>i*.01))
    .Concat([-.44999,.44999]).ToArray();
var spawn = new Dictionary<string,string>();
var local = new Dictionary<string,string>();
foreach (string model in new[]{"wayfinder","fitter","signal"})
foreach (string side in new[]{"c","a"})
foreach (var stance in new[]{"SS","CS","SC","CC"})
{
    string opposite = side=="c" ? "a" : "c";
    for (int a=1; a<=8; a++)
    for (int b=1; b<=8; b++)
        spawn[$"{model}/{side}{a}/{opposite}{b}/{stance}"] = Fire(a,b,null);
    foreach (var (name, pair) in sites)
        local[$"{model}/{name}/{opposite}/{stance}"] = Fire(1,1,pair);

    string Fire(int shooter,int rival,double[][]? pair)
    {
        var room = new StationaryDamageRoom(world,_=>model);
        if(pair!=null)
        {
            Place(room["c1"],pair[0]);
            Place(room["a1"],pair[1]);
        }
        var p=room[side+shooter];
        var t=room[opposite+rival];
        var yaw=Math.Atan2(t.X-p.X,t.Z-p.Z);
        t.SetMovementInput(0,0,pair==null?t.Yaw:yaw+Math.PI,stance[1]=='C',false);
        var distance=double.Hypot(t.X-p.X,t.Z-p.Z);
        if(distance<=.9)throw new InvalidDataException("Overlapping probe");
        var recipients = new char[offsets.Length];
        for (int i=0;i<offsets.Length;i++)
        {
            var turn=i<17?Math.Atan2(offsets[i],distance):Math.Asin(offsets[i]/distance);
            var hit=room.FireAt(p,yaw+turn,stance[0]=='C');
            recipients[i]=hit==null?'.':hit==opposite+rival?'*':hit[1];
        }
        return new string(recipients);
    }
}
var report = new {world.MapRevision,serverSha256,spawn,offsets,local};
File.WriteAllText(args[2],JsonSerializer.Serialize(report,new JsonSerializerOptions(JsonSerializerDefaults.Web)));
Console.WriteLine($"Rosevault {spawn.Count*offsets.Length} spawn shots and {local.Count*offsets.Length} local shots.");

void Place(Player actor,double[] point)
{
    var (x,z)=(point[0],point[1]);
    if(!world.CanOccupy(x,z))throw new InvalidDataException($"Invalid actor at {x}, {z}");
    X(actor)=x;
    Z(actor)=z;
    Motion(actor).ResetOnSpawn(world,x,z);
    if(actor.Y != 0) throw new InvalidDataException("Nonzero ground");
}

[UnsafeAccessor(UnsafeAccessorKind.Field,Name="<X>k__BackingField")]
static extern ref double X(Player p);
[UnsafeAccessor(UnsafeAccessorKind.Field,Name="<Z>k__BackingField")]
static extern ref double Z(Player p);
[UnsafeAccessor(UnsafeAccessorKind.Field,Name="movement")]
static extern ref MovementPhysics Motion(Player p);

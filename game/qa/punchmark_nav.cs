using PrismYard.Server;
using System.Diagnostics;
using System.Text.Json;

var game=args[0];
var server=RoomDamageReplay.ServerHash(game);
var catalog=new WorldCatalog(Path.Combine(game,"wwwroot"));
var settings=new JsonSerializerOptions(JsonSerializerDefaults.Web);

if(args.Length!=1)throw new ArgumentException("Expected publication");
const int count=200;
var map=catalog.Get("gyumri");
var mesh=await BotNavigationMesh.Load(map);
var runs=new List<(string Name,Player Actor,BotPoint Here)>();
foreach(var (name,z) in new[]{("approach",-20.58),("clear",-20.74),("blocked",-20.83134)})
{
    var actor=new Player("Cost sample","cyan");
    actor.Respawn(map);
    new PublishedRouteWalker(map,mesh,actor,false).Walk(new(-20,z),approach:true);
    runs.Add((name,actor,BotPoint.At(actor)));
}
var empty=new HashSet<int>();
var route=new BotRoute();
var goal=new BotPoint(-24.982,-20.75);
object Measure()
{
    var result=new List<object>();
    foreach(var (name,actor,here) in runs)
    {
        long alloc=GC.GetAllocatedBytesForCurrentThread();
        long begin=Stopwatch.GetTimestamp();
        for(int i=0;i<count;i++)
        {
            route.Plan(mesh,here,goal,empty,TimeSpan.Zero);
            route.Steer(actor,mesh,TimeSpan.Zero,null);
        }
        var us=Stopwatch.GetElapsedTime(begin).TotalMicroseconds/count;
        var bytes=(GC.GetAllocatedBytesForCurrentThread()-alloc)/count;
        result.Add(new{name,route.Cursor,here,us,bytes});
    }
    return result;
}

for(int i=0;i<4;i++) Measure();
Console.WriteLine(JsonSerializer.Serialize(new{server,map.MapRevision,count},settings));
while(Console.ReadLine()=="next")Console.WriteLine(JsonSerializer.Serialize(Measure(),settings));

using System.Text.Json;
using PrismYard.Server;

if (args is not [var game, var file]) throw new ArgumentException("Expected game and output file.");
var serverSha256=RoomDamageReplay.ServerHash(game);
var world=new WorldCatalog(Path.Combine(game,"wwwroot")).Get("gyumri");
var nav=await BotNavigationMesh.Load(world);
var empty=new HashSet<int>();
var trials=new List<object>();
const int repeats=100;
foreach(var (name,z) in new[]{("approach",-20.58),("clear",-20.74),("blocked",-20.83134)})
{
    var actor=new Player("Cost sample","cyan");
    actor.Respawn(world);
    new PublishedRouteWalker(world,nav,actor,false).Walk(new(-20,z),approach:true);
    var start=BotPoint.At(actor);
    var goal=new BotPoint(-24.982,-20.75);
    var route=new BotRoute();
    void Plan()=>route.Plan(nav,start,goal,empty,TimeSpan.Zero);
    void Steer()=>route.Steer(actor,nav,TimeSpan.Zero,null);
    Plan();
    var target=nav.Point(route.Cells[^1]);
    var first=nav.Point(route.Cells[1]);
    var safe=first with {Z=first.Z+Math.CopySign(BotRoute.ArrivalRadius/2,target.Z-start.Z)};
    long Bytes(Action operation,Action? setup=null)
    {
        long used=0;
        for(int i=-20;i<repeats;i++)
        {
            setup?.Invoke();
            long n=GC.GetAllocatedBytesForCurrentThread();
            operation();
            if(i>=0)used+=GC.GetAllocatedBytesForCurrentThread()-n;
        }
        if(used%repeats!=0)throw new InvalidDataException("Inconsistent allocation count");
        return used/repeats;
    }
    var plan=Bytes(Plan);
    var steer=Bytes(Steer,Plan);
    var follow=Bytes(Steer);
    var direct=Bytes(()=>nav.CanWalk(start,target));
    var entry=Bytes(()=>nav.CanWalk(start,safe));
    var exit=Bytes(()=>nav.CanWalk(safe,target));
    var ground=Bytes(()=>world.GroundHeight(start.X,start.Z));
    var axisX=Bytes(()=>Arena.SweepPlayerAxis(start.X,start.X-.1,start.Z,true,world,0));
    var axisZ=Bytes(()=>Arena.SweepPlayerAxis(start.Z,start.Z-.001,start.X,false,world,0));
    var deckX=Bytes(()=>world.SweepGround(start.X,start.X-.1,start.Z,true,0,out _));
    var deckZ=Bytes(()=>world.SweepGround(start.Z,start.Z-.001,start.X,false,0,out _));
    // Test traversal alone with the same concrete collections and item order.
    // No gameplay queries are replaced.
    double each=0,indexed=0;
    var enumerators=Bytes(()=>{
        double total=0;
        foreach(var block in world.Blocks)total+=block.X;
        foreach(var surface in world.WalkSurfaces)total+=surface.Z;
        each=total;
    });
    var indexing=Bytes(()=>{
        double total=0;
        for(int i=0;i<world.Blocks.Count;i++)total+=world.Blocks[i].X;
        for(int i=0;i<world.WalkSurfaces.Count;i++)total+=world.WalkSurfaces[i].Z;
        indexed=total;
    });
    if(each!=indexed)throw new InvalidDataException("Traversal mismatch");
    var expected=name switch{"approach"=>0,"clear"=>direct,_=>direct+entry+exit};
    if(steer!=expected||follow!=0)throw new InvalidDataException("Allocation attribution changed");
    trials.Add(new{name,start,target,safe,route.Cursor,plan,steer,follow,total=plan+steer,
                   direct,entry,exit,ground,axisX,axisZ,deckX,deckZ,enumerators,indexing});
    Console.WriteLine($"{name} {plan}+{steer}, follow {follow} bytes");
}
File.WriteAllText(file,JsonSerializer.Serialize(new{serverSha256,world.MapRevision,repeats,trials},
    new JsonSerializerOptions(JsonSerializerDefaults.Web){WriteIndented=true})+"\n");

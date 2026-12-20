using System.Diagnostics;
using System.Reflection;
using System.Text.Json;
using PrismYard.Server;

if(args is not [var game,var dest])throw new ArgumentException("Expected publication and destination");
var hash=RoomDamageReplay.ServerHash(game);
var world=new WorldCatalog(Path.Combine(game,"wwwroot")).Get("gyumri");
var nav=await BotNavigationMesh.Load(world);
var b=world.Blocks[47];
if(b.X!=-22 || b.Z!=-23 || b.W!=1.2 || b.D!=3.5)throw new InvalidDataException("Unexpected van bounds");
Directory.CreateDirectory(dest);
void Save(string name,object rows)=>File.WriteAllText(Path.Combine(dest,name+".json"),
    JsonSerializer.Serialize(rows,new JsonSerializerOptions(JsonSerializerDefaults.Web))+"\n");

var rooms=new List<object>();
foreach(var n in new[]{1,2,3,5,8}) Room(n,false,0);
foreach(bool approachFromSouth in new[]{false,true})
foreach(var z in new[]{-20.75,-20.4})Room(2,true,z,approachFromSouth);
Save("rooms",rooms);

var shots=new List<object>();
foreach(var model in new[]{"wayfinder","signal","fitter"})
foreach(var low in new[]{false,true})
foreach(var dz in new[]{-.010,-.0001,.0001,.012,.10,.35,.75,1.0,1.75,3.4999,3.5001})
{
    var room=new StationaryDamageRoom(world,_=>model);
    var z=-24.75+dz;
    foreach(var (name,x) in new[]{("c1",-24.3),("a1",-19.8)})
    {
        var actor=room[name];
        var walker=new PublishedRouteWalker(world,nav,actor,low);
        walker.Walk(new(x,-20.64),approach:true);
        walker.Walk(new(x,z));
        var delta=BotPoint.At(actor).Distance(new(x,z));
        if(delta>0)actor.MoveByDevice(Math.Atan2(x-actor.X,z-actor.Z),delta,world);
        if(BotPoint.At(actor).Distance(new(x,z))>1e-7 || actor.Crouching!=low)
            throw new InvalidDataException("Bad seated position");
    }
    foreach(var (from,to) in new[]{("c1","a1"),("a1","c1")})
    {
        var p=room[from];var q=room[to];
        var yaw=Math.Atan2(q.X-p.X,q.Z-p.Z);
        var victim=room.FireAt(p,yaw,low);
        var clear=world.PulseReaches(p,q);
        var visible=nav.Visible(BotPoint.At(p),BotPoint.At(q),p.TorsoY,q.TorsoY);
        var line=world.TracePulse(p.X,p.TorsoY,p.Z,Math.Sin(yaw),Math.Cos(yaw),0,BotPoint.At(p).Distance(BotPoint.At(q))-Arena.PlayerRadius);
        if(clear!=(dz<0||dz>3.5)||visible!=clear||line.HasValue==clear||victim!=(clear?to:null))
            throw new InvalidDataException($"Shot disagrees at {model} {dz} {from}");
        shots.Add(new {model,low,dz,from,to,origin=BotPoint.At(p),target=BotPoint.At(q),height=p.TorsoY,yaw,clear,visible,victim,stop=line?.Distance});
    }
}
Save("van",shots);

// Native floor-to-floor segments. The endpoints stay in the free strips on each side.
// For a slope aimed at a front corner, delta measures the signed offset there.
var fan=new List<double[]>();
foreach(int endSign in new[]{-1,1})
foreach(int side in new[]{-1,1})
foreach(double run in new[]{0,.025,.1,.20,.35,.45})
foreach(double offset in new[]{-.010,-.001,-.0001,.0001,.001,.01,.02,.05,.1,.2,.35,.5,.75,1.0})
foreach(double a in new[]{.83,.86,.87,1.21,1.24,1.25})
foreach(double h in new[]{.83,.86,.87,1.21,1.24,1.25})
foreach(bool reverse in new[]{false,true})
{
    var x=-22+side*.6;
    var start=new BotPoint(x+side*1.4,-23+endSign*(1.75-offset-run*1.4));
    var end=new BotPoint(x-side*2.5,-23+endSign*(1.75-offset+run*2.5));
    var (p,q)=reverse?(end,start):(start,end);
    if(!world.CanOccupy(p.X,p.Z)||!world.CanOccupy(q.X,q.Z))continue;
    var d=p.Distance(q);
    var trace=world.TracePulse(p.X,a,p.Z,(q.X-p.X)/d,(q.Z-p.Z)/d,(h-a)/d,d-Arena.PlayerRadius);
    if(trace.HasValue!=(offset>0))throw new InvalidDataException($"Unexpected side {side} offset {offset} run {run}");
    fan.Add([p.X,a,p.Z,q.X,h,q.Z,trace?.Distance??-1,side,run,offset,endSign]);
}
Save("fan",fan);
Save("identity",new {world.MapRevision,serverSha256=hash,shots=shots.Count,segments=fan.Count});
Console.WriteLine($"{shots.Count} exact room shots, {fan.Count} finite segments");

void Room(int size,bool ping,double z,bool fromSouth=false)
{
    const BindingFlags f=BindingFlags.Instance|BindingFlags.NonPublic;
    var room=new GameRoom("clasp",world,size);
    var clock=(Stopwatch)typeof(GameRoom).GetField("clock",f)!.GetValue(room)!;
    var elapsed=typeof(Stopwatch).GetField("_elapsed",f)!;
    clock.Reset();
    var host=room.TryJoin("Observer")!;
    if(ping)room.TryJoin("Other observer");
    int wanted=size*2-(ping?2:1);
    room.Apply(host,new ClientCommand("console",null,null,null,Command:$"bot add {wanted}"));
    var players=(List<Player>)typeof(GameRoom).GetField("players",f)!.GetValue(room)!;
    var bots=players.Skip(ping?2:1).ToList();
    if(bots.Count!=wanted)throw new InvalidDataException("Bot count");
    var minimum=bots.ToDictionary(t=>t,t=>double.PositiveInfinity);
    var where=bots.ToDictionary(t=>t,t=>BotPoint.At(t));
    var first=bots.ToDictionary(t=>t,t=>BotPoint.At(t));
    var travel=bots.ToDictionary(t=>t,t=>0d);
    var previous=bots.ToDictionary(t=>t,t=>t.WallContactSequence);
    var bumps=new List<object>();
    var pings=new List<object>();
    var log=new List<object>();
    var visitor=ping?new PublishedRouteWalker(world,nav,host,false):null;
    int count=ping?620:1800;
    for(int tick=0;tick<count;tick++)
    {
        // Same 50 ms tick interval as RoomDirectory. Advance only the test stopwatch.
        elapsed.SetValue(clock,tick*Stopwatch.Frequency/20);
        if(ping&&tick%60==0)
        {
            double x=tick<300||tick>=480?-19.90:-24.982;
            visitor!.Walk(new(x,fromSouth&&tick<180?-22.4:z),approach:tick==0);
            host.SetInput(0,0,0);
            room.Apply(host,new ClientCommand("ping",null,null,null));
            pings.Add(new {tick,where=BotPoint.At(host)});
        }
        room.Tick();
        foreach(var p in players)while(p.Outbox.TryRead(out _)){}
        foreach(var p in bots)
        {
            var point=BotPoint.At(p);
            double margin=Math.Max(Math.Abs(p.X+22)-1.05,Math.Abs(p.Z+23)-2.20);
            if(margin<minimum[p]){minimum[p]=margin;where[p]=point;}
            travel[p]=Math.Max(travel[p],point.Distance(first[p]));
            if(p.WallContactSequence!=previous[p]&&margin<.001)
                bumps.Add(new {tick,p.Team,p.Slot,point});
            previous[p]=p.WallContactSequence;
            if(ping&&p.Team==host.Team&&tick%4==0)
                log.Add(new {tick,p.X,p.Z,p.WallContactSequence});
        }
    }
    var stats=bots.Select(p=>new {p.Team,p.Slot,minMargin=minimum[p],at=where[p],range=travel[p]}).ToList();
    if(stats.Any(t=>t.range<1))throw new InvalidDataException("Idle bot");
    Console.WriteLine($"Room {size} ping {z} closest {stats.Min(t=>t.minMargin):F5}, van contacts {bumps.Count}.");
    rooms.Add(new {size,ping,z,fromSouth,count,stats,bumps,pings,log});
}

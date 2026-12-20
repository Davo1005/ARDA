using System.Collections;
using System.Diagnostics;
using System.Reflection;
using System.Text.Json;
using PrismYard.Server;

if (args is not [var game,var dest]) throw new ArgumentException("Expected publication and output");
var serverSha256=RoomDamageReplay.ServerHash(game);
var world=new WorldCatalog(Path.Combine(game,"wwwroot")).Get("gyumri");
var nav=await BotNavigationMesh.Load(world);
var settings=new JsonSerializerOptions(JsonSerializerDefaults.Web);
if(Environment.GetEnvironmentVariable("IMPRINT_BENCH")=="1")
{
    var timing=new List<object>();
    var empty=new HashSet<int>();
    foreach(var (name,z) in new[]{("approach",-20.58),("clear",-20.74),("blocked",-20.83134)})
    {
        var agent=new Player("Cost sample","cyan");
        agent.Respawn(world);
        var walker=new PublishedRouteWalker(world,nav,agent,false);
        walker.Walk(new(-20,z),approach:true);
        var start=BotPoint.At(agent);
        var goal=new BotPoint(-24.982,-20.75);
        var route=new BotRoute();
        var samples=new List<object>();
        const int count=100;
        for(int batch=-2;batch<9;batch++)
        {
            var memory=GC.GetAllocatedBytesForCurrentThread();
            var begin=Stopwatch.GetTimestamp();
            for(int i=0;i<count;i++)
            {
                route.Plan(nav,start,goal,empty,TimeSpan.Zero);
                route.Steer(agent,nav,TimeSpan.Zero,null);
            }
            var us=Stopwatch.GetElapsedTime(begin).TotalMicroseconds/count;
            var bytes=(GC.GetAllocatedBytesForCurrentThread()-memory)/count;
            if(batch>=0)samples.Add(new {us,bytes});
        }
        timing.Add(new {name,start,count,route.Cursor,samples});
    }
    File.WriteAllText(Path.Combine(dest,"cost.json"),JsonSerializer.Serialize(
        new{serverSha256,timing},settings)+"\n");
    return;
}
var cases=new List<object>();
var offsets=new List<object>();
foreach (bool west in new[]{true,false})
foreach (double z in new[]{-20.75,-20.40})
foreach (string entry in new[]{"direct","south","north"})
    RealPings(west,entry,z);
// A ping less than a metre from the last one intentionally keeps the
// previous goal. Repeat the northward setup with a full change of goal.
foreach (bool west in new[]{true,false})
    RealPings(west,"farNorth",-20.75);
foreach (bool west in new[]{true,false})
foreach (int hz in new[]{20,60})
foreach (bool facing in new[]{true,false})
foreach (string team in new[]{"cyan","amber"})
foreach (double millimetres in new[]{-74d,-60,-31,-10,-1,-.001,.001,1,10,31,60,74})
    Departure(west,hz,facing,team,millimetres);
Directory.CreateDirectory(dest);
File.WriteAllText(Path.Combine(dest,"departure.json"),JsonSerializer.Serialize(
    new{serverSha256,world.MapRevision,cases,offsets},settings)+"\n");

void RealPings(bool west,string entry,double z)
{
    const BindingFlags privateField=BindingFlags.Instance|BindingFlags.NonPublic;
    var room=new GameRoom("van-departure",world,2);
    var timer=(Stopwatch)typeof(GameRoom).GetField("clock",privateField)!.GetValue(room)!;
    timer.Reset();
    var elapsed=typeof(Stopwatch).GetField("_elapsed",privateField)!;
    var host=room.TryJoin("Observer")!;
    room.TryJoin("Other observer");
    room.Apply(host,new ClientCommand("console",null,null,null,Command:"bot add 2"));
    var players=(List<Player>)typeof(GameRoom).GetField("players",privateField)!.GetValue(room)!;
    var minds=(IDictionary)typeof(GameRoom).GetField("botMinds",privateField)!.GetValue(room)!;
    var bot=players.Single(p=>p.Team=="cyan"&&p.Slot==1);
    var walk=new PublishedRouteWalker(world,nav,host,false);
    var log=new List<object>();
    var pings=new List<object>();
    var contacts=new List<int>();
    int first=-1,firstReturn=-1;
    double minimum=double.PositiveInfinity;
    var start=west?-19.9:-24.982;
    var finish=west?-24.982:-19.9;
    for (int tick=0;tick<620;tick++)
    {
        elapsed.SetValue(timer,tick*Stopwatch.Frequency/20);
        int count=bot.WallContactSequence;
        if(tick%60==0)
        {
            double approach=entry switch{"south"=>-22.4,"north"=>-20.0,"farNorth"=>-19.5,_=>z};
            var stop=new BotPoint(tick>=300&&tick<480?finish:start,tick<180?approach:z);
            // Only the host is staged. Bot spawn, goals, route and movement are native.
            walk.Walk(stop,approach:tick==0);
            host.SetInput(0,0,0);
            room.Apply(host,new ClientCommand("ping",null,null,null));
            pings.Add(new {tick,point=BotPoint.At(host)});
        }
        room.Tick();
        foreach(var p in players)while(p.Outbox.TryRead(out _)){}
        if(!world.CanOccupy(bot.X,bot.Z)||!bot.Grounded)throw new InvalidDataException("Lost footing");
        if(tick<299)continue;
        var margin=Math.Max(Math.Abs(bot.X+22)-1.05,Math.Abs(bot.Z+23)-2.2);
        minimum=Math.Min(minimum,margin);
        if(count!=bot.WallContactSequence&&margin<.001)contacts.Add(tick);
        if(tick>=300&&tick<480&&first<0&&(west?bot.X< -24.70:bot.X> -20.10))first=tick;
        if(tick>=480&&firstReturn<0&&(west?bot.X> -20.10:bot.X< -24.70))firstReturn=tick;
        if((tick>=299&&tick<=400)||(tick>=479&&tick<=555))
        {
            var mind=minds[bot]!;
            var route=(BotRoute)mind.GetType().GetProperty("Route",privateField)!.GetValue(mind)!;
            var cursor=route.Cursor;
            var points=route.Cells.Count;
            var cell=cursor<points?nav.Point(route.Cells[cursor]):(BotPoint?)null;
            log.Add(new {tick,bot.X,bot.Z,cursor,points,cell,route.Arrived});
        }
    }
    if(first<0||firstReturn<0)throw new InvalidDataException("Ping not reached");
    Console.WriteLine($"{west} {entry} {z}: {first}, {firstReturn}, {contacts.Count} touches.");
    cases.Add(new {west,entry,z,pings,log,first,firstReturn,contacts,minimum});
}

void Departure(bool west,int hz,bool facing,string team,double millimetres)
{
    var bot=new Player("Approach",team);
    bot.Respawn(world);
    var walk=new PublishedRouteWalker(world,nav,bot,false);
    double sx=west?-20:-24.8;
    var goal=new BotPoint(west?-24.982:-19.9,-20.75);
    var start=new BotPoint(sx,-20.8+millimetres/1000);
    walk.Walk(new(sx,-20.4),approach:true);
    walk.Walk(start);
    double remaining=BotPoint.At(bot).Distance(start);
    if(remaining>0)bot.MoveByDevice(Math.Atan2(start.X-bot.X,start.Z-bot.Z),remaining,world);
    bot.SetInput(0,0,0);
    for(int i=0;i<6;i++)bot.Move(1d/60,world);
    remaining=BotPoint.At(bot).Distance(start);
    if(remaining>0)bot.MoveByDevice(Math.Atan2(start.X-bot.X,start.Z-bot.Z),remaining,world);
    if(BotPoint.At(bot).Distance(start)>1e-7)throw new InvalidDataException("Start");
    int plans=0,contacts=bot.WallContactSequence,ticks=0;
    var route=new BotRoute();
    var here=BotPoint.At(bot);
    bool? canMerge=null;
    double least=double.PositiveInfinity;
    int firstCursor=-1;
    while(!route.Arrived)
    {
        var now=TimeSpan.FromSeconds((double)ticks/hz);
        if(ticks%(hz*2/5)==0&&route.NeedsPlan(now,goal))
        {
            route.Plan(nav,BotPoint.At(bot),goal,new HashSet<int>(),now);
            if(plans++==0)
            {
                var path=route.Cells.Select(nav.Point).ToList();
                if(path.Count<3||path.Any(p=>p.Z!=path[0].Z))throw new InvalidDataException("Unexpected path");
                canMerge=nav.CanWalk(here,path[^1]);
            }
        }
        route.Steer(bot,nav,now,facing ? .8 : null);
        if(ticks==0)firstCursor=route.Cursor;
        bot.Move(1d/hz,world);
        least=Math.Min(least,Math.Max(Math.Abs(bot.X+22)-1.05,Math.Abs(bot.Z+23)-2.2));
        if(!bot.Grounded||!world.CanOccupy(bot.X,bot.Z)||++ticks>hz*8)throw new InvalidDataException("Departure stalled");
    }
    var reached=BotPoint.At(bot);
    if(reached.Distance(goal)>.3)throw new InvalidDataException("Goal");
    offsets.Add(new {team,west,hz,facing,millimetres,here,canMerge,firstCursor,plans,ticks,least,
                     bumps=bot.WallContactSequence-contacts,reached});
}

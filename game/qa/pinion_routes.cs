using System.Text.Json;
using System.Security.Cryptography;
using PrismYard.Server;

if (args is not [var game, var dest]) throw new ArgumentException("Expected PUBLICATION DESTINATION");
string Hash(string p)=>Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(p)));
var serverSha256=Hash(Path.Combine(game,"PrismYard.Server.dll"));
if(serverSha256!=Hash(typeof(Player).Assembly.Location))throw new InvalidDataException("Publication mismatch");
var world=new WorldCatalog(Path.Combine(game,"wwwroot")).Get("yerevan");
var nav=await BotNavigationMesh.Load(world);
var settings=new JsonSerializerOptions(JsonSerializerDefaults.Web);
Directory.CreateDirectory(dest);
void Save(string stem,object value)=>File.WriteAllText(Path.Combine(dest,stem+".json"),JsonSerializer.Serialize(value,settings)+"\n");
BotPoint[] stops=[new(-2,12),new(-2,27),new(-16.7,27),new(-16.7,29.45),new(-16.7,30.65),
    new(-15.85,32.55),new(-20,32.55),new(-21.75,32.55),new(-21.75,34.15),new(-37.45,33.95),
    new(-37.45,35.85),new(-37.45,39),new(-35.35,54.7),new(-35.35,57.15),new(-37.1,57.15)];
var jug=new BotPoint(-38.293,33.62);
const double jugY=1.72;
var clock=new BotPoint(-39.43,35.41);
const double clockY=2.26;
var windows=new List<object>();
var walk=new List<object>();
var seats=new List<object>();
foreach(string team in new[]{"cyan","amber"})
foreach(bool crouch in new[]{false,true})
{
    var actor=new Player("Traveller",team);
    actor.Respawn(world);
    var spawn=BotPoint.At(actor);
    var entry=new PublishedRouteWalker(world,nav,actor,crouch);
    entry.Walk(stops[0],approach:true);
    var start=BotPoint.At(actor);
    var entered=entry.Ticks;
    foreach(string dir in new[]{"out","back"})
    {
        var frames=new List<object>();
        var arrivals=new List<object>();
        var tick=0;
        var lines=new List<object>();
        int step=dir=="out"?1:-1;
        int origin=step==1?0:stops.Length-1;
        int bumps=actor.WallContactSequence;
        void Sample(int leg)
        {
            var x=actor.X;var y=actor.Y;var z=actor.Z;
            var aim=Math.Atan2(jug.X-x,jug.Z-z);
            var length=BotPoint.At(actor).Distance(jug);
            var wall=world.TracePulse(x,actor.TorsoY,z,Math.Sin(aim),Math.Cos(aim),(jugY-actor.TorsoY)/length,length);
            double clockAim=Math.Atan2(clock.X-x,clock.Z-z);
            var range=BotPoint.At(actor).Distance(clock);
            var behind=world.TracePulse(x,actor.TorsoY,z,Math.Sin(clockAim),Math.Cos(clockAim),(clockY-actor.TorsoY)/range,range);
            lines.Add(new {tick,clockAim,metres=range,clear=!behind.HasValue,hitDistance=behind?.Distance});
            frames.Add(new {tick,x,y,z,actor.Yaw,aim,leg,actor.TorsoY,actor.IsMoving,
                clear=!wall.HasValue,hitDistance=wall?.Distance});
        }
        Sample(origin);
        for(int i=origin+step;i>=0&&i<stops.Length;i+=step)
        {
            var goal=stops[i];
            int begin=tick;
            var bump=actor.WallContactSequence;
            double minBench=double.MaxValue,minCase=double.MaxValue;
            while(BotPoint.At(actor).Distance(goal)>.002)
            {
                if(tick-begin>=1200)throw new InvalidDataException($"Stalled at {BotPoint.At(actor)} before {goal}");
                var left=BotPoint.At(actor).Distance(goal);
                actor.SetMovementInput(Math.Min(1,left),0,Math.Atan2(goal.X-actor.X,goal.Z-actor.Z),crouch,false);
                actor.Move(1d/60,world);
                if(!actor.Grounded||actor.Crouching!=crouch||!world.CanOccupy(actor.X,actor.Z)||Math.Abs(actor.Y)>.001)
                    throw new InvalidDataException($"Lost footing before {goal}");
                minBench=Math.Min(minBench,Margin(actor,82));
                minCase=Math.Min(minCase,Margin(actor,83));
                tick++;
                Sample(i);
            }
            arrivals.Add(new {leg=i,tick,delta=tick-begin,position=BotPoint.At(actor),bumps=actor.WallContactSequence-bump,
                minBench,minCase,error=BotPoint.At(actor).Distance(goal)});
        }
        Console.WriteLine($"{team} {crouch} {dir} {tick} ticks, {actor.WallContactSequence-bumps} bumps");
        windows.Add(new {team,crouch,direction=dir,lines});
        walk.Add(new {team,crouch,direction=dir,bumps=actor.WallContactSequence-bumps,frames,arrivals});
    }
    entry.Walk(spawn,approach:true);
    seats.Add(new {team,crouch,spawn,start,entered,exited=entry.Ticks-entered,entry.Replans,returned=BotPoint.At(actor)});
}
Save("clock",new {clock,clockY,tracks=windows});
Save("walk",new {world.MapRevision,serverSha256,hz=60,stops,jug,jugY,seats,tracks=walk});

double Margin(Player p,int i)
{
    var b=world.Blocks[i];
    var dx=Math.Max(0,Math.Abs(p.X-b.X)-b.W/2);
    var dz=Math.Max(0,Math.Abs(p.Z-b.Z)-b.D/2);
    return Math.Sqrt(dx*dx+dz*dz)-Arena.PlayerRadius;
}

var doors=new List<object>();
var casework=new List<object>();
var views=new List<object>();
var bots=new List<object>();
foreach(string team in new[]{"cyan","amber"})
{
    foreach(bool crouch in new[]{false,true}) Probe(team,crouch);
    Bots(team);
}
Save("probes",new {doors,casework,views,bots});

void Probe(string team,bool crouch)
{
    var p=new Player("Keeper",team);
    p.Respawn(world);
    var route=new PublishedRouteWalker(world,nav,p,crouch);
    BotPoint At()=>BotPoint.At(p);
    void Approach(BotPoint start)
    {
        route.Walk(start,approach:true);
        p.SetMovementInput(0,0,p.Yaw,crouch,false);
        for(int tick=0;tick<10;tick++)p.Move(1d/60,world);
        if(At().Distance(start)>.003 || !p.Grounded || p.Crouching!=crouch)
            throw new InvalidDataException($"Could not stage {start} at {At()}.");
    }
    int Push(double yaw)
    {
        int sequence=p.WallContactSequence;
        p.SetMovementInput(1,0,yaw,crouch,false);
        for(int tick=0;tick<60;tick++)
        {
            p.Move(1d/60,world);
            if(!p.Grounded || p.Crouching!=crouch || !world.CanOccupy(p.X,p.Z))
                throw new InvalidDataException($"Invalid contact at {At()}.");
        }
        return p.WallContactSequence-sequence;
    }
    foreach(bool market in new[]{true,false})
    {
        int low=market?76:80;
        var a=world.Blocks[low];var b=world.Blocks[low+1];
        var min=(market?a.X+a.W/2:a.Z+a.D/2)+Arena.PlayerRadius;
        var max=(market?b.X-b.W/2:b.Z-b.D/2)-Arena.PlayerRadius;
        var centre=(min+max)/2;
        var width=max-min;
        var plane=market?a.Z:a.X;
        BotPoint Cross(double at,double along)=>market?new(at,plane+along):new(plane+along,at);
        foreach(int direction in new[]{1,-1})
        foreach(double at in new[]{min-.01,min+.01,centre,max-.01,max+.01})
        {
            var start=Cross(at,-direction*1.1);
            var goal=Cross(at,direction*1.1);
            Approach(start);
            var origin=At();
            var sequence=p.WallContactSequence;
            bool open=at>min&&at<max;
            if(open)route.Walk(goal);
            else Push(market?(direction>0?0:Math.PI):direction*Math.PI/2);
            var reached=At();
            var bumps=p.WallContactSequence-sequence;
            var expected=open?goal:Cross(at,-direction*(Arena.PlayerRadius+.125));
            if(bumps!=(open?0:1)||reached.Distance(expected)>.004)
                throw new InvalidDataException($"Jamb {low} at {at}, expected {expected}, got {reached} with {bumps} bumps.");
            route.Walk(start);
            if(At().Distance(origin)>.004 || p.WallContactSequence-sequence!=bumps)
                throw new InvalidDataException($"No clean release at {origin}");
            doors.Add(new {team,crouch,door=market?"market":"side",origin,at,min,max,width,direction,open,reached,bumps,returned=At()});
        }
    }
    foreach(int block in new[]{82,83})
    {
        var unit=world.Blocks[block];
        var start=new BotPoint(unit.X,32.55);
        Approach(start);
        var origin=At();
        var shot=world.TracePulse(p.X,p.TorsoY,p.Z,0,1,0,2.3);
        var direct=Arena.PulseBlockEntry(p.X,p.Z,0,1,2.3,unit);
        bool stopped=direct.HasValue && shot.HasValue && Math.Abs(shot.Value.Distance-direct.Value)<.001;
        // Historic station blocks use footprint cover at either stance. The server
        // caps the contact at the bench top even when the torso is higher.
        if(!stopped||Math.Abs(shot!.Value.Y-Math.Min(p.TorsoY,unit.H))>.001)throw new InvalidDataException($"Changed cover at {block}, low {crouch}");
        var bumps=Push(0);
        var at=At();
        if(bumps!=1 || Math.Abs(at.Z-(unit.Z-unit.D/2-Arena.PlayerRadius))>.001)
            throw new InvalidDataException($"Missed cabinet face {block}: {at} ({bumps})");
        route.Walk(start);
        casework.Add(new {team,crouch,block,origin,at,bumps,stopped,torso=p.TorsoY,contactY=shot?.Y,firstHit=shot?.Distance,returned=At()});
    }
    foreach(var (name,point,yaw) in new[]{
        ("Rejected bird position",new BotPoint(-15.72,30),0d),
        ("Clockwork bird",new BotPoint(-15.72,30.20),0d),
        ("Return enamel",new BotPoint(-37.45,38.42),Math.Atan2(-1.98,-3.016)),
        ("Jug",new BotPoint(-35.30,33.97),-Math.PI/2)})
    {
        bool open=world.CanOccupy(point.X,point.Z);
        // Physics expands each axis of the horizontal footprint by player radius.
        var closest=world.Blocks.Select((b,i)=>new {block=i,metres=Math.Max(
            Math.Abs(point.X-b.X)-b.W/2,Math.Abs(point.Z-b.Z)-b.D/2)-Arena.PlayerRadius}).MinBy(v=>v.metres);
        if(open!=(closest!.metres>=0)||open==(point.Z==30))
            throw new InvalidDataException($"Unexpected clearance at {point}.");
        double? forward=null;
        if(open)
        {
            Approach(point);
            var n=p.WallContactSequence;
            var from=At();
            route.Walk(new(point.X+.25*Math.Sin(yaw),point.Z+.25*Math.Cos(yaw)));
            forward=from.Distance(At());
            route.Walk(point);
            if(p.WallContactSequence!=n||Math.Abs(forward.Value-.25)>.004)
                throw new InvalidDataException($"Obstructed step at {name}.");
        }
        views.Add(new {team,crouch,name,point,yaw,closest,open,forward});
    }
}

void Bots(string team)
{
    var p=new Player("Driver",team);
    p.Respawn(world);
    foreach(int leg in Enumerable.Range(0,stops.Length).Concat(Enumerable.Range(0,stops.Length-1).Reverse()))
    {
        var goal=stops[leg];
        var start=BotPoint.At(p);
        var control=new BotRoute();
        int plans=0,n=p.WallContactSequence,ticks=0;
        while(!control.Arrived)
        {
            var now=TimeSpan.FromSeconds(ticks/60d);
            if(ticks%24==0&&control.NeedsPlan(now,goal))
            {
                control.Plan(nav,BotPoint.At(p),goal,new HashSet<int>(),now);
                plans++;
            }
            control.Steer(p,nav,now,null);
            p.Move(1d/60,world);
            if(++ticks>7200||!p.Grounded||!world.CanOccupy(p.X,p.Z))
                throw new InvalidDataException($"Bot stopped at {BotPoint.At(p)} on leg {leg}.");
        }
        var reached=BotPoint.At(p);
        var error=reached.Distance(goal);
        if(error>.81)throw new InvalidDataException($"Bot missed leg {leg} by {error}");
        bots.Add(new {team,leg,goal,start,reached,error,ticks,plans,bumps=p.WallContactSequence-n});
    }
}

using System.Text.Json;
using System.Security.Cryptography;
using PrismYard.Server;

if (args is not [var game, var dest]) throw new ArgumentException("Expected PUBLICATION DESTINATION");
string Hash(string p)=>Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(p)));
var serverSha256=Hash(Path.Combine(game,"PrismYard.Server.dll"));
if(serverSha256!=Hash(typeof(Player).Assembly.Location))throw new InvalidDataException("Publication mismatch");
var world=new WorldCatalog(Path.Combine(game,"wwwroot")).Get("gyumri");
var nav=await BotNavigationMesh.Load(world);
var settings=new JsonSerializerOptions(JsonSerializerDefaults.Web);
Directory.CreateDirectory(dest);
void Save(string stem,object value)=>File.WriteAllText(Path.Combine(dest,stem+".json"),JsonSerializer.Serialize(value,settings)+"\n");
BotPoint[] stops=[new(23.3,-23),new(19.75,-23),new(16.78,-23),new(12.7,-23),new(12.7,-20.75),
    new(2.65,-20.75),new(-19.90,-20.75),new(-24.982,-20.75),new(-24.982,-22.459),
    new(-24.55,-18.39),new(-25.322,-19.025)];
// stampRack uses the long central quill of the original copper die.
// Sample its copper vane at 55% along the shaft and transform by the rack.
const double u=-.94+(-.025-.035*.55)*.78,v=-.387+.25*.008;
var feather=new BotPoint(-30.21+u*Math.Cos(.882)+v*Math.Sin(.882),-23.052+v*Math.Cos(.882)-u*Math.Sin(.882));
const double featherY=.865+(-.22+.72*.55)*.74;
var bowl=new BotPoint(10.955,-23.40);
const double bowlY=3.23;
var signs=new List<object>();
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
        var strip=new List<object>();
        var tick=0;
        int step=dir=="out"?1:-1;
        int origin=step==1?0:stops.Length-1;
        int bumps=actor.WallContactSequence;
        void Sample(int leg)
        {
            var x=actor.X;var y=actor.Y;var z=actor.Z;
            var aim=Math.Atan2(feather.X-x,feather.Z-z);
            var length=BotPoint.At(actor).Distance(feather);
            var eye=y+1.33-actor.StanceLowering;
            var wall=world.TracePulse(x,eye,z,Math.Sin(aim),Math.Cos(aim),(featherY-eye)/length,length);
            var bowlAim=Math.Atan2(bowl.X-x,bowl.Z-z);
            var metres=BotPoint.At(actor).Distance(bowl);
            var obstacle=world.TracePulse(x,eye,z,Math.Sin(bowlAim),Math.Cos(bowlAim),(bowlY-eye)/metres,metres);
            object Plate(int side,double dz)
            {
                var pin=new BotPoint(1.954*side,-18.54+dz);
                var facing=Math.Atan2(pin.X-x,pin.Z-z);
                var reach=BotPoint.At(actor).Distance(pin);
                var stop=world.TracePulse(x,eye,z,Math.Sin(facing),Math.Cos(facing),(1.81-eye)/reach,reach);
                return new {aim=facing,clear=!stop.HasValue,front=(x-pin.X)*side>0,hitDistance=stop?.Distance};
            }
            strip.Add(new {tick,east=Plate(1,0),eastLow=Plate(1,-1.04),eastHigh=Plate(1,1.04),
                west=Plate(-1,0),westLow=Plate(-1,-1.04),westHigh=Plate(-1,1.04)});
            frames.Add(new {tick,x,y,z,actor.Yaw,aim,leg,actor.TorsoY,eye,actor.IsMoving,
                clear=!wall.HasValue,hitDistance=wall?.Distance,bowlAim,bowlClear=!obstacle.HasValue});
        }
        Sample(origin);
        for(int i=origin+step;i>=0&&i<stops.Length;i+=step)
        {
            var goal=stops[i];
            int begin=tick;
            var bump=actor.WallContactSequence;
            double jarMargin=double.MaxValue,passageMargin=double.MaxValue;
            while(BotPoint.At(actor).Distance(goal)>.002)
            {
                if(tick-begin>=1200)throw new InvalidDataException($"Stalled at {BotPoint.At(actor)} before {goal}");
                var left=BotPoint.At(actor).Distance(goal);
                actor.SetMovementInput(Math.Min(1,left),0,Math.Atan2(goal.X-actor.X,goal.Z-actor.Z),crouch,false);
                actor.Move(1d/60,world);
                if(!actor.Grounded||actor.Crouching!=crouch||!world.CanOccupy(actor.X,actor.Z)||Math.Abs(actor.Y-world.GroundHeight(actor.X,actor.Z))>.001)
                    throw new InvalidDataException($"Lost footing before {goal}");
                jarMargin=Math.Min(jarMargin,Margin(actor,47));
                passageMargin=Math.Min(passageMargin,Math.Min(Margin(actor,20),Margin(actor,21)));
                tick++;
                Sample(i);
            }
            arrivals.Add(new {leg=i,tick,delta=tick-begin,position=BotPoint.At(actor),bumps=actor.WallContactSequence-bump,
                jarMargin,passageMargin,error=BotPoint.At(actor).Distance(goal)});
        }
        Console.WriteLine($"{team} {crouch} {dir} {tick} ticks, {actor.WallContactSequence-bumps} bumps");
        signs.Add(new {team,crouch,direction=dir,frames=strip});
        walk.Add(new {team,crouch,direction=dir,bumps=actor.WallContactSequence-bumps,frames,arrivals});
    }
    entry.Walk(spawn,approach:true);
    seats.Add(new {team,crouch,spawn,start,entered,exited=entry.Ticks-entered,entry.Replans,returned=BotPoint.At(actor)});
}
Save("thread",new {x=1.954,y=1.81,z=-18.54,dz=1.04,tracks=signs});
Save("walk",new {world.MapRevision,serverSha256,hz=60,stops,feather,featherY,bowl,bowlY,seats,tracks=walk});

double Margin(Player p,int i)
{
    var b=world.Blocks[i];
    var dx=Math.Max(0,Math.Abs(p.X-b.X)-b.W/2);
    var dz=Math.Max(0,Math.Abs(p.Z-b.Z)-b.D/2);
    return Math.Max(dx,dz)-Arena.PlayerRadius;
}

var graze=new List<object>();
foreach(string model in new[]{"wayfinder","fitter"})
foreach(bool low in new[]{false,true})
foreach(int side in new[]{-1,1})
foreach(var (near,far) in new[]{(1.948,1.948),(1.9502,1.956),(1.96,1.96)})
{
    var room=new StationaryDamageRoom(world,_=>model);
    foreach(var (id,goal) in new[]{("c1",new BotPoint(near*side,-20.75)),("a1",new BotPoint(far*side,-8.45))})
    {
        var actor=room[id];
        var walker=new PublishedRouteWalker(world,nav,actor,low);
        walker.Walk(goal,approach:true);
        var delta=BotPoint.At(actor).Distance(goal);
        // The walker stops within 2 mm. Close that last gap with a checked
        // native device step so the 0.2 mm clearance is reproducible.
        if(delta>0)actor.MoveByDevice(Math.Atan2(goal.X-actor.X,goal.Z-actor.Z),delta,world);
        if(BotPoint.At(actor).Distance(goal)>1e-7||actor.Crouching!=low)
            throw new InvalidDataException("Failed to reach the gate tangent");
    }
    foreach(var (from,to) in new[]{("c1","a1"),("a1","c1")})
    {
        var p=room[from];var q=room[to];
        var yaw=Math.Atan2(q.X-p.X,q.Z-p.Z);
        var victim=room.FireAt(p,yaw,low);
        var clear=world.PulseReaches(p,q);
        var visible=nav.Visible(BotPoint.At(p),BotPoint.At(q),p.TorsoY,q.TorsoY);
        if(clear!=(near>1.95)||visible!=clear||victim!=(clear?to:null))throw new InvalidDataException($"Unexpected near-grazing shot {from} at {near}");
        graze.Add(new {model,side,low,near,far,from,to,origin=BotPoint.At(p),target=BotPoint.At(q),height=p.TorsoY,yaw,clear,visible,victim});
    }
}
Save("grazing",graze);

var bots=new List<object>();
var limits=new List<object>();
var shots=new List<object>();
foreach(string team in new[]{"cyan","amber"})
{
    Bots(team,false);
    Bots(team,true);
    foreach(bool crouch in new[]{false,true}) Inspect(team,crouch);
}
foreach(bool low in new[]{false,true})
{
    foreach(var z in new[]{-24.76,-24.74,-23d,-21.26,-21.24}) Cover(47,-24.3,-19.8,z,low);
    foreach(var z in new[]{-19.88,-19.86,-19.58,-18.54,-17.50}) Cover(11,-3.1,3.1,z,low);
}
Save("probes",new {limits,shots,bots});
Console.WriteLine("Rack step, two-way bot goals and both cover boundaries passed.");
await CoalclayReturn.Write(game,Path.Combine(dest,"return.json"));

void Inspect(string team,bool low)
{
    const double heading=4.023461;
    var body=new Player("Rack visitor",team);
    body.Respawn(world);
    var walker=new PublishedRouteWalker(world,nav,body,low);
    walker.Walk(stops[8],approach:true);
    walker.Walk(stops[9]);
    walker.Walk(stops[10]);
    var at=BotPoint.At(body);
    var clearance=world.HalfSize-Arena.PlayerRadius+stops[10].X;
    var eye=body.Y+1.33-body.StanceLowering;
    var n=body.WallContactSequence;
    var dx=Math.Sin(heading);var dz=Math.Cos(heading);
    var rays=new List<object>();
    foreach(var depth in new[]{3.31,5.2})
    {
        var x=at.X+dx*depth;var z=at.Z+dz*depth;
        if(world.TracePulse(at.X,eye,at.Z,dx,dz,0,depth).HasValue)
            throw new InvalidDataException("The sightline to the drying rack is blocked.");
        rays.Add(new {depth,x,z});
    }
    walker.Walk(new(at.X+dx*.25,at.Z+dz*.25));
    var step=at.Distance(BotPoint.At(body));
    if(Math.Abs(step-.25)>.003||body.WallContactSequence!=n)
        throw new InvalidDataException("Short step must remain clear.");
    walker.Walk(at);
    // Hold the same heading until the original boundary constrains X.
    body.SetMovementInput(1,0,heading,low,false);
    for(int i=0;i<20;i++)body.Move(1d/60,world);
    var edge=BotPoint.At(body);
    if(Math.Abs(edge.X+world.HalfSize-Arena.PlayerRadius)>.0001 || body.WallContactSequence!=n+1)
        throw new InvalidDataException($"Wrong boundary at {edge}.");
    walker.Walk(at);
    if(BotPoint.At(body).Distance(at)>.002||body.WallContactSequence!=n+1)
        throw new InvalidDataException("Failed to back off boundary.");
    limits.Add(new {team,low,at,eye,heading,clearance,step,edge,bumps=body.WallContactSequence-n,returned=BotPoint.At(body),rays});
}

void Cover(int index,double west,double east,double z,bool low)
{
    var room=new StationaryDamageRoom(world,_=>"wayfinder");
    var cover=world.Blocks[index];
    var solid=Math.Abs(z-cover.Z)<=cover.D/2;
    foreach(var (name,x) in new[]{("c1",west),("a1",east)})
    {
        var actor=room[name];
        var walker=new PublishedRouteWalker(world,nav,actor,low);
        walker.Walk(new(x,-20.64),approach:true);
        walker.Walk(new(x,z));
    }
    foreach(var (from,to) in new[]{("c1","a1"),("a1","c1")})
    {
        var p=room[from];var q=room[to];
        var yaw=Math.Atan2(q.X-p.X,q.Z-p.Z);
        var visible=nav.Visible(BotPoint.At(p),BotPoint.At(q),p.TorsoY,q.TorsoY);
        var victim=room.FireAt(p,yaw,low);
        var clear=world.PulseReaches(p,q);
        var line=world.TracePulse(p.X,p.TorsoY,p.Z,Math.Sin(yaw),Math.Cos(yaw),0,BotPoint.At(p).Distance(BotPoint.At(q)));
        if(clear==solid||visible!=clear||victim!=(solid?null:to)||line.HasValue!=solid)
            throw new InvalidDataException($"Changed cover {index} at {z} for {from}.");
        shots.Add(new {index,z,from,to,low,origin=BotPoint.At(p),target=BotPoint.At(q),yaw,clear,visible,victim,stop=line?.Distance});
    }
}

void Bots(string team,bool outside)
{
    var p=new Player("Driver",team);
    p.Respawn(world);
    foreach(int leg in Enumerable.Range(0,stops.Length).Concat(Enumerable.Range(0,stops.Length-1).Reverse()))
    {
        var goal=stops[leg];
        // One grid row north is an investigative control, never a map edit.
        if(outside && leg is 6 or 7)goal=new(goal.X,-20.40);
        var start=BotPoint.At(p);
        var retry=new List<object>();var contacts=new List<object>();
        var control=new BotRoute();
        int plans=0,n=p.WallContactSequence,ticks=0;
        while(!control.Arrived)
        {
            var now=TimeSpan.FromSeconds(ticks/60d);
            if(ticks%24==0&&control.NeedsPlan(now,goal))
            {
                control.Plan(nav,BotPoint.At(p),goal,new HashSet<int>(),now);
                if(plans++>0)retry.Add(new {tick=ticks,at=BotPoint.At(p)});
            }
            control.Steer(p,nav,now,null);
            var previous=BotPoint.At(p);
            var oldBumps=p.WallContactSequence;
            p.Move(1d/60,world);
            if(p.WallContactSequence!=oldBumps)
                contacts.Add(new {tick=ticks+1,previous,at=BotPoint.At(p),
                    anchor=control.Arrived?(BotPoint?)null:nav.Point(control.Cells[control.Cursor])});
            if(++ticks>7200||!p.Grounded||!world.CanOccupy(p.X,p.Z))
                throw new InvalidDataException($"Bot stopped at {BotPoint.At(p)} on leg {leg}.");
        }
        var reached=BotPoint.At(p);
        var error=reached.Distance(goal);
        if(error>.81)throw new InvalidDataException($"Bot missed leg {leg} by {error}");
        bots.Add(new {team,outside,leg,goal,start,reached,error,ticks,plans,retry,contacts,bumps=p.WallContactSequence-n});
    }
}

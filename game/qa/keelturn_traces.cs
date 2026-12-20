using System.Diagnostics;
using System.Runtime.CompilerServices;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

var pub=Path.GetFullPath(args[0]);
var output=args[1];
string Hash(string path)=>Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
string server=Hash(Path.Combine(pub,"PrismYard.Server.dll"));
if(Hash(typeof(Player).Assembly.Location)!=server)throw new InvalidDataException("Wrong server");
var world=new WorldCatalog(Path.Combine(pub,"wwwroot")).Get("cape-town");
var mesh=await BotNavigationMesh.Load(world);
var opts=new JsonSerializerOptions(JsonSerializerDefaults.Web);
var room=world.Rooms.Single(r=>r.Id=="sailmakers-loft");
var goal=new BotPoint(room.X,room.Z);
var busy=new HashSet<int>();
var west=world.Rooms.Single(r=>r.Id=="harbour-sail-repair-loft");
var westGoal=new BotPoint(west.X,west.Z);
if(args.Length==3&&args[2]=="stress"){
    int[][] intervals=[
        [13,19,15,21,12,20,17,16],
        [37,52,44,57,62,49,58,41],
        [2,6,29,48,1,11,13,31],
        [3,71,36,100,5,43,2,56]];
    var trials=new List<object>();
    for(int schedule=0;schedule<intervals.Length;schedule++)
    for(int phase=0;phase<intervals[schedule].Length;phase++)
    foreach(bool east in new[]{true,false})
    foreach(bool facing in new[]{false,true})
    foreach(string team in new[]{"cyan","amber"})
    for(int slot=0;slot<8;slot++){
        var actor=new Player("Visitor",team,slot:slot);
        actor.Respawn(world);
        var route=new BotRoute();
        var dest=east?goal:westGoal;
        int ms=0,tick=0;
        var contacts=new List<object>();
        var plans=new List<string>();
        int maxDead=0,dead=0;
        for(;ms<120000;tick++){
            int dt=intervals[schedule][(tick+phase)%intervals[schedule].Length];
            var now=TimeSpan.FromMilliseconds(ms);
            if(route.NeedsPlan(now,dest)){
                route.Plan(mesh,BotPoint.At(actor),dest,busy,now);
                plans.Add(Convert.ToHexStringLower(SHA256.HashData(JsonSerializer.SerializeToUtf8Bytes(route.Cells))));
                if(plans.Count>5)break;
            }
            var from=BotPoint.At(actor);
            int walls=actor.WallContactSequence;
            route.Steer(actor,mesh,now,facing?1.27:null);
            actor.Move(dt/1000d,world);
            if(!actor.Grounded||!world.CanOccupy(actor.X,actor.Z))throw new InvalidDataException("stress footing");
            if(actor.WallContactSequence!=walls){
                var blocks=world.Blocks.Select((w,i)=>(w,i)).Where(k=>
                  actor.Y<k.w.H&&Math.Abs(k.w.X-actor.X)<=k.w.W/2+Arena.PlayerRadius+1e-9&&
                  Math.Abs(k.w.Z-actor.Z)<=k.w.D/2+Arena.PlayerRadius+1e-9).Select(k=>k.i).ToArray();
                contacts.Add(new {tick,ms,dt,from,actor.X,actor.Z,route.Cursor,blocks});
            }
            ms+=dt;
            if(route.Arrived)break;
            dead=actor.IsMoving?0:dead+dt;
            maxDead=Math.Max(maxDead,dead);
        }
        trials.Add(new{schedule,phase,east,facing,id=team[0].ToString()+(slot+1),tick,ms,route.Arrived,
            maxDead,miss=BotPoint.At(actor).Distance(dest),plans,contacts});
    }
    File.WriteAllText(output,JsonSerializer.Serialize(new{server,world.MapRevision,intervals,trials},opts));
    return;
}
if(args.Length==3&&args[2]=="bench"){
    var batches=new List<object>();
    for(int round=-4;round<13;round++)
    foreach(bool east in new[]{true,false}){
        long plan=0,steer=0,move=0,allocated=0,planBytes=0;
        int n=0,hits=0;
        foreach(string team in new[]{"cyan","amber"})
        for(int slot=0;slot<8;slot++){
            var actor=new Player("Visitor",team,slot:slot);
            actor.Respawn(world);
            var route=new BotRoute();
            var dest=east?goal:westGoal;
            var start=BotPoint.At(actor);
            var memory=GC.GetAllocatedBytesForCurrentThread();
            var then=Stopwatch.GetTimestamp();
            route.Plan(mesh,start,dest,busy,TimeSpan.Zero);
            plan+=Stopwatch.GetTimestamp()-then;
            planBytes+=GC.GetAllocatedBytesForCurrentThread()-memory;
            for(int tick=0;tick<7200;tick++){
                var now=TimeSpan.FromSeconds(tick/60d);
                memory=GC.GetAllocatedBytesForCurrentThread();
                then=Stopwatch.GetTimestamp();
                route.Steer(actor,mesh,now,null);
                steer+=Stopwatch.GetTimestamp()-then;
                allocated+=GC.GetAllocatedBytesForCurrentThread()-memory;
                n++;
                then=Stopwatch.GetTimestamp();
                actor.Move(1d/60,world);
                move+=Stopwatch.GetTimestamp()-then;
                if(route.Arrived)break;
            }
            if(!route.Arrived||BotPoint.At(actor).Distance(dest)>.8)throw new InvalidDataException("benchmark arrival");
            hits+=actor.WallContactSequence;
        }
        if(round>=0)batches.Add(new{round,east,plan,steer,move,allocated,planBytes,n,hits});
    }
    File.WriteAllText(output,JsonSerializer.Serialize(new{server,world.MapRevision,frequency=Stopwatch.Frequency,batches},opts));
    return;
}
var traces=new Dictionary<string,object>();
foreach(string team in new[]{"cyan","amber"})
for(int slot=0;slot<8;slot++){
    var actor=new Player("Visitor",team,slot:slot);
    actor.Respawn(world);
    var route=new BotRoute();
    var frames=new List<object>();
    var plans=new List<object>();
    var start=BotPoint.At(actor);
    for(int tick=0;tick<7200;tick++){
        var now=TimeSpan.FromSeconds(tick/60d);
        if(route.NeedsPlan(now,goal)){
            route.Plan(mesh,BotPoint.At(actor),goal,busy,now);
            plans.Add(new{tick,cells=route.Cells.ToArray(),points=route.Cells.Select(c=>mesh.Point(c)).ToArray()});
        }
        var motion=Inputs.Motion(actor);
        double vx0=Inputs.VX(motion),vz0=Inputs.VZ(motion);
        int prev=route.Cursor;
        route.Steer(actor,mesh,now,null);
        var target=route.Arrived?(BotPoint?)null:mesh.Point(route.Cells[route.Cursor]);
        actor.Move(1d/60,world);
        if(!actor.Grounded || !world.CanOccupy(actor.X,actor.Z))throw new InvalidDataException("off mesh");
        frames.Add(new{tick,actor.X,actor.Y,actor.Z,actor.Yaw,actor.IsMoving,contacts=actor.WallContactSequence,
            prev,route.Cursor,target,vx0,vz0,vx=Inputs.VX(motion),vz=Inputs.VZ(motion),forward=Inputs.Forward(actor),strafe=Inputs.Strafe(actor)});
        if(route.Arrived)break;
    }
    if(!route.Arrived||BotPoint.At(actor).Distance(goal)>.8)throw new InvalidDataException("missed arrival");
    traces[team[0].ToString()+(slot+1)]=new{start,team,slot,actor.Model,actor.Loadout.ActiveSlot,plans,frames};
}
File.WriteAllText(output,JsonSerializer.Serialize(new{server,world.MapRevision,goal,traces},opts));

static class Inputs{
    [UnsafeAccessor(UnsafeAccessorKind.Field,Name="movement")] public static extern ref MovementPhysics Motion(Player p);
    [UnsafeAccessor(UnsafeAccessorKind.Field,Name="velocityX")] public static extern ref double VX(MovementPhysics m);
    [UnsafeAccessor(UnsafeAccessorKind.Field,Name="velocityZ")] public static extern ref double VZ(MovementPhysics m);
    [UnsafeAccessor(UnsafeAccessorKind.Field,Name="forward")] public static extern ref double Forward(Player p);
    [UnsafeAccessor(UnsafeAccessorKind.Field,Name="strafe")] public static extern ref double Strafe(Player p);
}

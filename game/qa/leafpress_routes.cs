using System.Runtime.CompilerServices;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

// This QA executable links the published player and navigation mesh, plus a
// private copy of the previous steering trial. Only the test route can call
// Probe.Return. No player position, velocity or collision rule is rewritten.
var world=new WorldCatalog(Path.Combine(args[0],"wwwroot")).Get("salt-archive");
var mesh=await BotNavigationMesh.Load(world);
var west=mesh.Point(Probe.West);
var east=mesh.Point(Probe.West+1);
if(Math.Abs(west.X-20.8)>1e-8||Math.Abs(east.X-21.2)>1e-8||Math.Abs(west.Z-4.8)>1e-8)
    throw new InvalidDataException("Return cells have changed.");
var cases=new List<object>();
var traces=new List<object>();
foreach(int hz in new[]{20,60})
foreach(string gaze in new[]{"free","east","west","northEast"})
foreach(int ms in new[]{1250,1300,1350,1400,1450,1500,1600,1700,1900,2200})
foreach(int gap in new[]{50,200,350,400,450,600,800,1200}){
    int flip=ms*hz/1000,back=(ms+gap)*hz/1000;
    bool witness=gaze=="east" && ((ms==1300&&gap==50)||(ms==1250&&gap==600)
                               || (ms==1900 && (gap==50||gap==600)));
    object Replay(bool held,string rule,bool expire=false){
        TrialRoute.Enabled=held;
        TrialRoute.Corrections=0;
        var route=new TrialRoute();
        var actor=new Player("Relay","amber",slot:0);
        actor.Respawn(world);
        var from=BotPoint.At(actor);
        var shelf=new BotPoint(30.5,-2.85);
        var cells=new HashSet<int>();
        var hits=new List<int>();
        var plans=new List<int>();
        var adjusted=new List<int>();
        var cellsUsed=new List<int[]>();
        var frames=new List<object>();
        var records=new List<object>();
        object? departure=null;
        double? yaw=gaze switch {"west"=>-Math.PI/2,"east"=>Math.PI/2,"northEast"=>Math.PI/4,_=>null};
        using var path=new MemoryStream();
        using var writer=new BinaryWriter(path);
        int i=0;
        for(;i<75*hz;i++){
            var now=TimeSpan.FromSeconds((double)i/hz);
            bool reverse=i>=flip&&i<back;
            var target=reverse?from:shelf;
            if(i==flip){
                if(expire)Probe.NextPlan(route)=now;
                departure=Probe.Feet(actor);
            }
            if(route.NeedsPlan(now,target)){
                Probe.Rule=reverse?rule:"original";
                Probe.Record=null;
                route.Plan(mesh,BotPoint.At(actor),target,cells,now);
                plans.Add(i);
                cellsUsed.Add(route.Cells.ToArray());
                if(reverse){
                    if(Probe.Record==null)throw new InvalidDataException("Missing return attempt");
                    records.Add(new{at=i,position=Probe.Feet(actor),probe=Probe.Record});
                }
            }
            int count=TrialRoute.Corrections,contacts=actor.WallContactSequence;
            Probe.Waypoint=null;
            var previous=BotPoint.At(actor);
            route.Steer(actor,mesh,now,yaw);
            if(TrialRoute.Corrections!=count)adjusted.Add(i+1);
            actor.Move(1d/hz,world);
            if(!actor.Grounded||!world.CanOccupy(actor.X,actor.Z))
                throw new InvalidDataException("Invalid footprint");
            if(contacts!=actor.WallContactSequence)hits.Add(i+1);
            writer.Write(actor.X);writer.Write(actor.Z);writer.Write(actor.Yaw);
            writer.Write(route.Cursor);writer.Write(actor.WallContactSequence);
            if(witness && (i>=flip-3&&i<=back+hz*2 || contacts!=actor.WallContactSequence || i==plans[^1]))
                frames.Add(new{step=i+1,actor.X,actor.Z,actor.Yaw,route.Cursor,actor.WallContactSequence,
                    vx=Probe.SpeedX(actor),vz=Probe.SpeedZ(actor),previous,aim=Probe.Waypoint,
                    clear=Probe.Waypoint is {} aim?(bool?)mesh.CanWalk(previous,aim):null});
            if(i>=back&&route.Arrived&&BotPoint.At(actor).Distance(shelf)<.5)break;
        }
        var routeHash=Convert.ToHexStringLower(SHA256.HashData(path.ToArray()));
        if(witness)traces.Add(new{hz,ms,gap,held,rule,expire,cellsUsed,frames});
        return new{held,rule,expire,arrived=i<75*hz,ticks=i+1,plans,hits,adjusted,departure,
            records,feet=BotPoint.At(actor),routeHash,
            planHash=Convert.ToHexStringLower(SHA256.HashData(JsonSerializer.SerializeToUtf8Bytes(cellsUsed))),
            firstCells=cellsUsed.Select(c=>c.FirstOrDefault(-1))};
    }
    var runs=new List<object>();
    foreach(bool held in new[]{false,true})
    foreach(string rule in new[]{"original","adjacent","corridor"})
        runs.Add(Replay(held,rule));
    if(ms==1900)
        foreach(string rule in new[]{"original","adjacent","corridor"})
            runs.Add(Replay(false,rule,true));
    cases.Add(new{hz,gaze,ms,gap,runs});
}
// Sweep guards on both sides of the same shelf. Deliberately invalid
// footprints are excluded before checking a potential return segment.
var guards=new List<object>();
foreach(double x in new[]{21.175,21.2,21.6,22,22.83,22.95})
foreach(double z in new[]{4.75,4.799999,4.8,4.800001,4.85}){
    if(!world.CanOccupy(x,z))continue;
    var p=new BotPoint(x,z);
    var clear=mesh.CanWalk(p,west);
    var reserved=new HashSet<int>{Probe.West};
    var control=new HashSet<int>();
    bool Accept(HashSet<int> occupied,int avoid){
        var list=new List<int>{Probe.West+1,Probe.West,Probe.West-1};
        Probe.Rule="adjacent";
        Probe.Return(mesh,p,list,occupied,avoid);
        return list.Count==2;
    }
    var empty=Accept(control,-1);
    if(empty!=clear||Accept(reserved,-1)||Accept(control,Probe.West))
        throw new InvalidDataException("Unprotected western entry");
    guards.Add(new{x,z,clear,empty,busy=false,avoided=false});
}
var output=new{world.MapRevision,west,east,cases,traces,guards};
File.WriteAllText(args[1],JsonSerializer.Serialize(output,new JsonSerializerOptions(JsonSerializerDefaults.Web)));
Console.WriteLine($"Verified {cases.Count} paired schedules and {guards.Count} swept placements.");

internal static class Probe {
    public const int West=47720;
    public static BotPoint? Waypoint;
    public static double SpeedX(Player p)=>Vx(Movement(p));
    public static double SpeedZ(Player p)=>Vz(Movement(p));
    public static string Rule="original";
    public static object? Record;
    [UnsafeAccessor(UnsafeAccessorKind.Field,Name="retryAfter")]
    public static extern ref TimeSpan NextPlan(TrialRoute route);
    [UnsafeAccessor(UnsafeAccessorKind.Field,Name="movement")]
    private static extern ref MovementPhysics Movement(Player p);
    [UnsafeAccessor(UnsafeAccessorKind.Field,Name="velocityX")]
    private static extern ref double Vx(MovementPhysics p);
    [UnsafeAccessor(UnsafeAccessorKind.Field,Name="velocityZ")]
    private static extern ref double Vz(MovementPhysics p);
    [UnsafeAccessor(UnsafeAccessorKind.Field,Name="touchingWall")]
    private static extern ref bool Touch(MovementPhysics p);
    public static object Feet(Player p){
        var m=Movement(p);
        return new{p.X,p.Z,vx=Vx(m),vz=Vz(m),touch=Touch(m)};
    }
    public static void Return(BotNavigationMesh mesh,BotPoint point,List<int> plan,
                              IReadOnlySet<int> reserved,int avoid){
        int n=plan.IndexOf(West),original=plan.FirstOrDefault(-1);
        bool clear=mesh.CanWalk(point,mesh.Point(West));
        bool sameRun=n>0 && n<plan.Count-1;
        for(int i=0;i<=n && sameRun;i++)
            if(plan[i]!=West+n-i || reserved.Contains(plan[i]) || plan[i]==avoid)sameRun=false;
        bool applied=sameRun && clear && (Rule=="adjacent"&&n==1 || Rule=="corridor");
        if(applied)plan.RemoveRange(0,n);
        Record=new{original,n,clear,sameRun,applied,selected=plan.FirstOrDefault(-1)};
    }
}

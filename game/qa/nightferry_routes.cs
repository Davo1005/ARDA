using System.Runtime.CompilerServices;
using System.Text.Json;
using PrismYard.Server;

// The engine assembly remains unmodified. Only the synthetic crossovers
// below write player state. Every update uses Player.Move and normal inputs.
var pub = args[0];
var world = new WorldCatalog(Path.Combine(pub,"wwwroot")).Get("salt-archive");
var mesh = await BotNavigationMesh.Load(world);
var data = new List<object>();
var detail = new List<object>();
foreach(int hz in new[]{20,60})
foreach(string gaze in new[]{"free","east","west","northEast"})
foreach(int ms in new[]{1250,1300,1350,1400,1450,1500,1600,1700,1900,2200})
foreach(int gap in new[]{50,200,350,400,450,600,800,1200}){
    int flip=ms*hz/1000, back=(ms+gap)*hz/1000;
    bool witness=gaze=="east" && ((ms==1300&&gap==50)||(ms==1250&&gap==600));
    var roster=new List<Run>();
    Run Sim(bool held,int mask,Run? other,bool expire=false){
        TrialRoute.Enabled=held;
        TrialRoute.Sweeps=TrialRoute.Corrections=0;
        var route=new TrialRoute();
        var actor=new Player("Relay","amber",slot:0);
        actor.Respawn(world);
        var from=BotPoint.At(actor);
        var shelf=new BotPoint(30.5,-2.85);
        var cells=new HashSet<int>();
        var hits=new List<int>();
        var plans=new List<int>();
        var adjusted=new List<int>();
        var events=new List<object>();
        State departure=default,recovery=default;
        double? yaw=gaze switch{"west"=>-Math.PI/2,"east"=>Math.PI/2,"northEast"=>Math.PI/4,_=>null};
        for(int i=0;i<75*hz;i++){
            var now=TimeSpan.FromSeconds((double)i/hz);
            var target=i<flip||i>=back?shelf:from;
            if(i==flip){
                if(other!=null)Access.Apply(actor,other.Departure,mask);
                if(expire)Access.NextPlan(route)=now;
                departure=Access.Read(actor);
                if(!world.CanOccupy(actor.X,actor.Z)||!actor.Grounded||actor.Y!=0)
                    throw new InvalidDataException("Invalid departure");
            }
            if(i==back)recovery=Access.Read(actor);
            if(route.NeedsPlan(now,target)){
                route.Plan(mesh,BotPoint.At(actor),target,cells,now);
                plans.Add(i);
                if(witness)events.Add(new{at=i,action="plan",target,cells=route.Cells.ToArray()});
            }
            int count=TrialRoute.Corrections,contacts=actor.WallContactSequence;
            route.Steer(actor,mesh,now,yaw);
            if(TrialRoute.Corrections!=count)adjusted.Add(i+1);
            actor.Move(1d/hz,world);
            if(!actor.Grounded||!world.CanOccupy(actor.X,actor.Z))
                throw new InvalidDataException("Illegal footing");
            if(contacts!=actor.WallContactSequence)hits.Add(i+1);
            if(witness && (Math.Abs(i-flip)<=3 || Math.Abs(i-back)<=3 || contacts!=actor.WallContactSequence ||
                    route.Cursor==0&&i>flip && i==plans[^1] || i>=flip && i%hz==0))
                events.Add(new{at=i+1,action="step",state=Access.Read(actor),route.Cursor,actor.Yaw});
            if(i>=back && route.Arrived && BotPoint.At(actor).Distance(shelf)<.5){
                if(witness)detail.Add(new{hz,gaze,ms,gap,held,mask,events});
                return new(held,mask,departure,recovery,plans,hits,adjusted,i+1,BotPoint.At(actor));
            }
        }
        throw new InvalidDataException($"Timeout {hz} {gaze} {ms} {gap} {held} {mask}");
    }
    var a=Sim(false,0,null);
    var b=Sim(true,0,null);
    roster.Add(a);
    roster.Add(b);
    // 1 transfers both feet coordinates and their contact latch. 2 exchanges
    // velocity Z across the eastbound route. 4 exchanges velocity X along it.
    foreach(int mask in new[]{1,2,3,4,5,6,7,8}){
        roster.Add(Sim(false,mask,b));
        roster.Add(Sim(true,mask,a));
    }
    // At 1.9 s only the released history is in cooldown. Expire that
    // single deadline in a separate control and leave every other field.
    Run[]? expired=ms==1900?[Sim(false,0,null,true),Sim(false,7,b,true)]:null;
    data.Add(new{hz,gaze,ms,gap,roster,expired});
}
// Hold X at the tangent and vary only Z. This sweep asks the unmodified
// planner for its actual first cell. No actor is placed at an illegal point.
var probes=new List<object>();
var eastCell=mesh.Point(47721);
if(Math.Abs(eastCell.X-21.2)>.00001||Math.Abs(eastCell.Z-4.8)>.00001)
    throw new InvalidDataException("Unexpected grid");
foreach(double x in new[]{21.175,21.179118558327335,21.240858414538586})
foreach(double z in new[]{4.795659263769949,4.796218276648851,4.799999,4.8,4.800001,
                         4.826296178847825,4.861581294893806}){
    var p=new BotPoint(x,z);
    bool legal=world.CanOccupy(x,z);
    var path=legal?mesh.Plan(p,new BotPoint(18,5),new HashSet<int>()):[];
    if(legal && path.Count==0)throw new InvalidDataException("Missing anchor");
    probes.Add(new{p,legal,canReachEast=legal&&mesh.CanWalk(p,eastCell),
                   cell=legal?(int?)path[0]:null,first=legal?(BotPoint?)mesh.Point(path[0]):null});
}
var result=new{world.MapRevision,data,detail,probes};
File.WriteAllText(args[1],JsonSerializer.Serialize(result,new JsonSerializerOptions(JsonSerializerDefaults.Web)));
Console.WriteLine($"Verified {data.Count} pairs, {detail.Count} instrumented runs.");

internal sealed record Run(bool Held,int Mask,State Departure,State Recovery,List<int> Plans,List<int> Hits,
                           List<int> Adjusted,int Ticks,BotPoint Feet);
internal readonly record struct State(double X,double Z,double Vx,double Vz,bool Touch);
internal static class Access {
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
    [UnsafeAccessor(UnsafeAccessorKind.Method,Name="set_X")]
    private static extern void SetX(Player p,double value);
    [UnsafeAccessor(UnsafeAccessorKind.Method,Name="set_Z")]
    private static extern void SetZ(Player p,double value);
    public static State Read(Player p){
        var m=Movement(p);
        return new(p.X,p.Z,Vx(m),Vz(m),Touch(m));
    }
    public static void Apply(Player p,State s,int mask){
        var m=Movement(p);
        if((mask&1)!=0 || mask==8){
            SetX(p,s.X);
            SetZ(p,s.Z);
            // Mask 8 holds the original latch fixed as a separate control.
            if(mask!=8)Touch(m)=s.Touch;
        }
        if((mask&2)!=0)Vz(m)=s.Vz;
        if((mask&4)!=0)Vx(m)=s.Vx;
    }
}

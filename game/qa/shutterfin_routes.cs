// First input and pulse with real 8v8 seats. Stop only the clock so every
// comparison advances the same 50 ms increments as RoomDirectory.
using System.Diagnostics;
using System.Runtime.CompilerServices;
using System.Text.Json;
using PrismYard.Server;

var server=RoomDamageReplay.ServerHash(args[0]);
var world=new WorldCatalog(Path.Combine(args[0],"wwwroot")).Get("tokyo");
var opts=new JsonSerializerOptions(JsonSerializerDefaults.Web);
var pairs=JsonSerializer.Deserialize<Dictionary<string,int>>(File.ReadAllBytes(args[1]))!;
var offsets=Enumerable.Range(-8,17).Select(i=>i*.054)
   .Concat(Enumerable.Range(-45,91).Where(i=>i!=0).Select(i=>i*.01))
   .Concat([-.44999,.44999]).ToArray();
var staticRows=new Dictionary<string,string>();
var tests=new Dictionary<string,object>();
string Id(Player p)=>$"{p.Team[0]}{p.Slot+1}";
void Check(bool ok,string m){if(!ok)throw new InvalidDataException(m);}
double Heading(Player p,Player t,int index,bool wire=true){
    var d=double.Hypot(t.X-p.X,t.Z-p.Z);
    var raw=Math.Atan2(t.X-p.X,t.Z-p.Z)+(index<17?Math.Atan2(offsets[index],d):Math.Asin(offsets[index]/d));
    return wire?Wire(raw):raw;
}
static double Wire(double a)=>Math.Floor(Math.Atan2(Math.Sin(a),Math.Cos(a))*10000+.5)/10000;
object Pose(Player p)=>new{p.X,p.Y,p.Z,p.Yaw,p.Crouching,p.IsMoving,p.WallContactSequence,
    p.Loadout.Hp,p.Loadout.Armor,p.SpawnSequence};

foreach(var (pair,n) in pairs){
    var id=pair.Split('/');
    int tally=0;
    foreach(string model in new[]{"wayfinder","signal","fitter"})foreach(var posture in new[]{"SS","CS","SC","CC"}){
        var frozen=new StationaryDamageRoom(world,_=>model);
        var source=frozen[id[0]]; var target=frozen[id[1]];
        target.SetMovementInput(0,0,target.Yaw,posture[1]=='C',false);
        var hits=new char[offsets.Length];
        for(int i=0;i<hits.Length;i++){
            string? recipient=frozen.FireAt(source,Heading(source,target,i,false),posture[0]=='C');
            Check(recipient==null||recipient==id[1],"Substitution");
            hits[i]=recipient==null?'.':'*';
        }
        Check(hits[8]=='.',"Spawn centre");
        staticRows[$"{pair}/{model}/{posture}"]=new string(hits);
        tally+=hits.Count(x=>x=='*');
    }
    Check(tally==n,$"Static mismatch for {pair}");
    // Independent rooms at each requested delay. One branch keeps the initial
    // spawn headings, one aims at centre and the rest prefer a sampled edge.
    var samples=new Dictionary<string,object>();
    foreach(string mode in new[]{"untouched","centre","edge","both","target","left","right","mouse","handoff"})
    for(int tick=0;tick<=(mode is "untouched" or "centre" or "handoff"?0:12);tick++){
        if(tick==0 && mode is not ("untouched" or "centre" or "edge" or "mouse" or "handoff"))continue;
        if(mode=="handoff"&&id[1] is not ("c7" or "c8"))continue;
        var room=new GameRoom("opening",world,8);
        var clock=Clock(room);
        clock.Reset();
        var seats=new Dictionary<string,Player>();
        void Drain(){foreach(var p in seats.Values)while(p.Outbox.TryRead(out _)){}}
        ClientCommand fire=new("pulse",null,null,null);
        var guard=new FairPlayGuard(TimeProvider.System);
        for(int i=0;i<16;i++){
            var p=room.TryJoin("Guest"+i)!;
            seats.Add(Id(p),p);
            Check(p.Model==PlayerModels.Default && p.Loadout.ActiveSlot==19 &&
                p.Loadout.ActiveMagazine!.Loaded==12 && p.Loadout.Armor==50 && p.Loadout.Hp==100,"Loadout");
            if(i==14){
                room.Apply(p,fire,guard);
                Check(p.Loadout.PulseSequence==0 && p.Loadout.ActiveMagazine!.Loaded==12,"Waiting pulse");
            }
            Drain();
        }
        var s=seats[id[0]]; var t=seats[id[1]];
        var startS=Pose(s); var startT=Pose(t);
        void Time(int ms){Elapsed(clock)=Stopwatch.Frequency*ms/1000;room.Tick();Drain();}
        if(mode is "both" or "target" or "left" or "right" || (mode=="mouse"&&tick>0)){
            if(mode!="target")room.Apply(s,new("input",mode is "both" or "mouse"?1:0,mode=="left"?-1:mode=="right"?1:0,Wire(s.Yaw)),guard);
            room.Apply(t,new("input",1,0,Wire(t.Yaw)),new FairPlayGuard(TimeProvider.System));
        }
        for(int i=1;i<=tick;i++)Time(50*i);
        bool movingS=s.IsMoving,movingT=t.IsMoving;
        var original=s.Yaw;
        var aimable=new List<int>();
        // Read-only angle survey at one instant. Restore the previous heading
        // before delivering the actual input. No time passes during the scan.
        for(int i=0;i<offsets.Length;i++){
            s.SetInput(0,0,Heading(s,t,i));
            if(Find(room,s,false)==t)aimable.Add(i);
        }
        s.SetInput(0,0,original);
        int aim=mode=="untouched"?-1:mode=="centre"||aimable.Count==0?8:aimable.MinBy(i=>Math.Abs(offsets[i]));
        var yaw=aim<0?original:Heading(s,t,aim);
        List<int>? mouse=null;
        if(mode=="mouse"){
            mouse=[];
            var start=world.Spawn(s.Team,s.Slot).Yaw;
            for(int px=-180;px<=180;px++){
                s.SetInput(0,0,Wire(start+px*.0024));
                if(Find(room,s,false)==t)mouse.Add(px);
            }
            s.SetInput(0,0,original);
            if(mouse.Count>0)yaw=Wire(start+mouse[mouse.Count/2]*.0024);
            else yaw=Wire(start);
            aim=-2;
        }
        if(aim!=-1)room.Apply(s,new("input",0,0,yaw),guard);
        var expected=Find(room,s,false);
        var source=Pose(s);var target=Pose(t);
        room.Apply(s,fire,guard);
        Drain();
        var victim=seats.Values.SingleOrDefault(p=>p.Loadout.Armor!=50||p.Loadout.Hp!=100);
        Check(victim==expected && s.Loadout.ActiveMagazine!.Loaded==11 && s.Loadout.PulseSequence==1,"First pulse");
        if(victim!=null)Check(victim.Loadout.Armor==0&&victim.Loadout.Hp==100,"Unprotected HP");
        var result=Pose(t);
        var cadence=new List<object>();
        object? returned=null;
        if(tick==0&&mode is "edge" or "handoff"){
            foreach(int ms in new[]{1,50,100,150,200,250,299,300,350,400,450,500,550,599,600,650,700,750,800,850,899,900}){
                Time(ms);
                if(ms%300!=0&&ms%300!=299&&ms!=1)continue;
                int index=aim<0?8:aim;
                room.Apply(s,new("input",0,0,Heading(s,t,index)),guard);
                var prior=s.Loadout.PulseSequence;
                room.Apply(s,fire,guard);
                var accepted=s.Loadout.PulseSequence>prior;
                Check(accepted==(ms%300==0),"Cadence");
                cadence.Add(new{ms,accepted,source=Pose(s),target=Pose(t),s.Loadout.ActiveMagazine!.Loaded});
                if(ms==600&&mode=="handoff"){
                    var next=seats[id[0]=="a1"?"a8":"a1"];
                    var other=new FairPlayGuard(TimeProvider.System);
                    int index2=Enumerable.Range(0,109).First(i=>{
                        next.SetInput(0,0,Heading(next,t,i));
                        return Find(room,next,false)==t;
                    });
                    room.Apply(next,new("input",0,0,Heading(next,t,index2)),other);
                    room.Apply(next,fire,other);
                    Check(t.Loadout.Armor==0&&t.Loadout.Hp==100&&next.Loadout.PulseSequence==1,"Handoff");
                    returned=new{source=Id(next),target=Pose(t),aim=index2,next.Yaw,ms};
                    break;
                }
            }
        }
        samples[$"{mode}/{tick}"]=new {startS,startT,source,target,movingS,movingT,aim,yaw,aimable,mouse,recipient=victim==null?null:Id(victim),result,cadence,returned};
    }
    tests[pair]=samples;
    Console.WriteLine($"{pair} {n} archived, {samples.Count} first attempts");
}
// Independent diagnostic fixtures on the two sides of the counter. The
// south position is legal to occupy but may lack a path from any team start.
var nav=BotNavigationMesh.Load(world).GetAwaiter().GetResult();
var plans=new List<object>();
var press=new List<object>();
foreach(var team in new[]{"cyan","amber"}){
    for(int i=0;i<8;i++){
        var actor=new Player("courier",team,slot:i);
        actor.Respawn(world);
        foreach(var z in new[]{-5.05,-8.09}){
            actor.Respawn(world);
            var destination=new BotPoint(48.75,z);
            var route=new BotRoute();
            int steps=0,attempts=0,walls=actor.WallContactSequence;
            for(;steps<3000;steps++){
                var now=TimeSpan.FromSeconds(steps/60d);
                if(steps%24==0 && route.NeedsPlan(now,destination)){
                    route.Plan(nav,BotPoint.At(actor),destination,new HashSet<int>(),now);
                    attempts++;
                }
                route.Steer(actor,nav,now,null);
                actor.Move(1d/60,world);
                if(route.Arrived)break;
            }
            plans.Add(new{team,slot=i+1,z,count=route.Cells.Count,attempts,steps,
                route.Arrived,feet=BotPoint.At(actor),error=BotPoint.At(actor).Distance(destination),
                contacts=actor.WallContactSequence-walls});
        }
    }
    foreach(bool crouch in new[]{false,true})
    foreach(bool south in new[]{false,true})
    foreach(bool jump in new[]{false,true}){
        double z=south?-8.09:-5.05;
        var a=new Player("counter",team);
        a.Respawn(world);
        X(a)=48.75;Z(a)=z;
        Motion(a).ResetOnSpawn(world,a.X,a.Z);
        Check(world.CanOccupy(a.X,a.Z),"counter fixture");
        a.SetMovementInput(1,0,south?0:Math.PI,crouch,false);
        var hit=world.TracePulse(a.X,a.TorsoY,a.Z,0,south?1:-1,0,3.04);
        var gap=Arena.PulseBlockEntry(a.X,a.Z,0,south?1:-1,3.04,world.Blocks[90]);
        Check(hit.HasValue&&gap.HasValue&&Math.Abs(hit.Value.Distance-gap.Value)<1e-8,"counter ray");
        if(jump)Check(a.TryJump(),"jump");
        double high=0;
        for(int t=0;t<60;t++){
            a.Move(1d/60,world);
            high=Math.Max(high,a.Y);
        }
        press.Add(new{team,crouch,south,jump,z,hit=hit!.Value.Distance,high,end=Pose(a)});
    }
}
var cross=new List<int>();
foreach(double z in new[]{-8.275,-8.09,-7.9601,-7,-6.04}) {
    int clear=0;
    for(int i=0;i<6750;i++)if(world.CanOccupy(45.375+(i+.5)*.001,z))clear++;
    cross.Add(clear);
}
File.WriteAllText(args[2],JsonSerializer.Serialize(new{server,world.MapRevision,offsets,staticRows,tests,plans,press,cross},opts));
[UnsafeAccessor(UnsafeAccessorKind.Field,Name="<X>k__BackingField")]static extern ref double X(Player p);
[UnsafeAccessor(UnsafeAccessorKind.Field,Name="<Z>k__BackingField")]static extern ref double Z(Player p);
[UnsafeAccessor(UnsafeAccessorKind.Field,Name="movement")]static extern ref MovementPhysics Motion(Player p);
[UnsafeAccessor(UnsafeAccessorKind.Field,Name="clock")]static extern ref Stopwatch Clock(GameRoom room);
[UnsafeAccessor(UnsafeAccessorKind.Field,Name="_elapsed")]static extern ref long Elapsed(Stopwatch clock);
[UnsafeAccessor(UnsafeAccessorKind.Method,Name="FindDeviceTarget")]static extern Player? Find(GameRoom room,Player source,bool ally);

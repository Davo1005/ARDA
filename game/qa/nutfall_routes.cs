// Each variant is an in-memory world. No file in either game is patched.
using System.Diagnostics;
using System.Runtime.CompilerServices;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

var server=RoomDamageReplay.ServerHash(args[0]);
var web=Path.Combine(args[0],"wwwroot");
var original=new WorldCatalog(web).Get("tokyo");
var options=new JsonSerializerOptions(JsonSerializerDefaults.Web);
using var prior=JsonDocument.Parse(File.ReadAllBytes(args[1]));
var tests=prior.RootElement.GetProperty("tests");
var offsets=prior.RootElement.GetProperty("offsets").EnumerateArray().Select(x=>x.GetDouble()).ToArray();
var front=original.Frontline!;
var first=original.Blocks.Count-front.Cover.Length;
var variants=new Dictionary<string,object>();
WorldSpawn[] Team(string name)=>Enumerable.Range(0,8).Select(i=>original.Spawn(name,i))
    .Select(p=>new WorldSpawn(p.X,p.Z,p.Yaw)).ToArray();
WorldDefinition Trial(ArenaBlock[] plates,bool raises)=>new(web,original.Key,original.Name,original.MapId,original.HalfSize,
    original.Blocks.Take(first).ToArray(),Team("cyan"),Team("amber"),null,
    original.WalkSurfaces.Take(original.WalkSurfaces.Count-front.WalkSurfaces.Length).ToArray(),original.Rooms,
    new FrontlineLayout([..front.Cover.Select((b,i)=>raises&&i+first>=112?b with {H=1.55}:b),..plates],front.WalkSurfaces));
static void Check(bool ok,string label){if(!ok)throw new InvalidDataException(label);}
static double Wire(double a)=>Math.Floor(Math.Atan2(Math.Sin(a),Math.Cos(a))*10000+.5)/10000;
static double[] At(Player p)=>[p.X,p.TorsoY,p.Z];
static string Id(Player p)=>$"{p.Team[0]}{p.Slot+1}";
double Heading(Player a,Player b,int i){
    var d=double.Hypot(b.X-a.X,b.Z-a.Z);
    return Wire(Math.Atan2(b.X-a.X,b.Z-a.Z)+(i<17?Math.Atan2(offsets[i],d):Math.Asin(offsets[i]/d)));
}
object Ray(WorldDefinition w,Player a,Player b,double yaw){
    var (dx,dz)=Math.SinCos(yaw);
    Check(Arena.TryTargetDistance(a,b,dx,dz,out double entry,out double along),"outside target");
    double slope=(b.TorsoY-a.TorsoY)/along;
    var stop=w.TracePulse(a.X,a.TorsoY,a.Z,dx,dz,slope,60);
    var wall=w.TracePulse(a.X,a.TorsoY,a.Z,dx,dz,slope,entry);
    int? blocker=null;
    for(int i=0;stop.HasValue&&i<w.Blocks.Count;i++){
        var box=w.Blocks[i];
        if(Arena.PulseBlockEntry(a.X,a.Z,dx,dz,60,box) is {} d &&
            Math.Abs(d-stop.Value.Distance)<1e-8 && (i<first||box.H>=stop.Value.Y-1e-9)){blocker=i;break;}
    }
    var x=a.X+dx*entry;
    var z=a.Z+dz*entry;
    return new{source=At(a),target=At(b),yaw,radius=Arena.PlayerRadius,entry,along,x,z,
        side=(b.X-a.X)*dz-(b.Z-a.Z)*dx,firstSolid=stop,blocker,clear=wall==null};
}
var plates=new ArenaBlock[]{
    new(-5.93,-14.35,.36,.10,1.65), // 105 west
    new(-.385,-21.225,.12,.10,1.55), // 111 west
    new(-2.085,-15.65,.33,.10,1.65), // 105 east
    new(2.06,-16.325,.08,.10,1.55), // 107 west
    new(-3.47,12.175,.26,.10,1.65), // 108 east
    new(4.445,6.825,.24,.10,1.65), // 110 east
};
foreach(var variant in new[]{"base","height","pocket","all","wide"}){
    var add=variant switch{
        "base" or "height"=>Array.Empty<ArenaBlock>(),"pocket"=>plates[..2],
        "wide"=>plates.Select((p,i)=>i switch{0=>p with {X=-6.13,W=.76},4=>p with {X=-3.3,W=.6},_=>p}).ToArray(),
        _=>plates};
    var w=variant=="base"?original:Trial(add,variant=="height");
    var rows=new Dictionary<string,object>();
    foreach(var test in tests.EnumerateObject()){
        var pair=test.Name.Split('/');
        var start=test.Value.GetProperty("edge/0");
        var yaw=start.GetProperty("yaw").GetDouble();
        var room=new GameRoom("control",w,8);
        var clock=Clock(room);clock.Reset();
        var roster=new Dictionary<string,Player>();
        void Drain(){foreach(var p in roster.Values)while(p.Outbox.TryRead(out _)){}}
        var fire=new ClientCommand("pulse",null,null,null);
        var guard=new FairPlayGuard(TimeProvider.System);
        for(int i=0;i<16;i++){
            var p=room.TryJoin("Seat"+i)!;
            roster[Id(p)]=p;
            if(i==14){room.Apply(p,fire,guard);Check(p.Loadout.PulseSequence==0,"waiting");}
            Drain();
        }
        var p1=roster[pair[0]];var p2=roster[pair[1]];
        Check(p1.Loadout.ActiveSlot==19&&p2.Loadout.Armor==50&&p2.Loadout.Hp==100,"loadout");
        var centre=Ray(w,p1,p2,Heading(p1,p2,8));
        var edge=Ray(w,p1,p2,yaw);
        var sequence=new List<object>();
        void Fire(Player shooter,double a,int ms){
            room.Apply(shooter,new("input",0,0,a),guard);
            var before=shooter.Loadout.PulseSequence;
            room.Apply(shooter,fire,guard);
            Drain();
            sequence.Add(new{ms,shooter=Id(shooter),accepted=shooter.Loadout.PulseSequence>before,
                hp=p2.Loadout.Hp,armor=p2.Loadout.Armor,spawn=p2.SpawnSequence});
        }
        var initial=p2.SpawnSequence;
        Fire(p1,yaw,0);
        foreach(int ms in new[]{50,100,150,200,250,299,300,350,400,450,500,550,599,600}){
            Elapsed(clock)=Stopwatch.Frequency*ms/1000;room.Tick();Drain();
            if(ms is 299 or 300 or 599 or 600)Fire(p1,yaw,ms);
        }
        bool? insertedRespawn=null;
        if(test.Value.TryGetProperty("handoff/0",out var branch)){
            var h=branch.GetProperty("returned");
            // When cover prevents the defeat, issue a controlled respawn at
            // the same time and seat. Report it apart from earned respawns.
            insertedRespawn=p2.SpawnSequence==initial;
            if(insertedRespawn==true)p2.Respawn(w);
            Fire(roster[h.GetProperty("source").GetString()!],h.GetProperty("yaw").GetDouble(),600);
        }
        var angular=new Dictionary<string,int>();
        foreach(var model in new[]{"wayfinder","fitter","signal"})
        foreach(var s in new[]{"SS","SC","CS","CC"}){
            var probe=new StationaryDamageRoom(w,_=>model);
            var a=probe[pair[0]];var b=probe[pair[1]];
            b.SetMovementInput(0,0,b.Yaw,s[1]=='C',false);
            double d=double.Hypot(b.X-a.X,b.Z-a.Z);
            int hits=0;
            for(int i=0;i<offsets.Length;i++){
                var aim=Math.Atan2(b.X-a.X,b.Z-a.Z)+(i<17?Math.Atan2(offsets[i],d):Math.Asin(offsets[i]/d));
                if(probe.FireAt(a,aim,s[0]=='C')==pair[1])hits++;
            }
            angular[model+"/"+s]=hits;
        }
        var sweep=new List<object>();
        for(int step=0;step<=12;step++){
            // A fresh 8v8 per timestamp prevents earlier damage, cooldown or
            // aim choices from perturbing either approach.
            var live=new GameRoom("market",w,8);
            var when=Clock(live);when.Reset();
            var slots=new Dictionary<string,Player>();
            for(int n=0;n<16;n++){
                var guest=live.TryJoin("Guest"+n)!;
                slots.Add(Id(guest),guest);
            }
            var s1=slots[pair[0]];var s2=slots[pair[1]];
            var guard1=new FairPlayGuard(TimeProvider.System);
            double home=s1.Yaw;
            if(step>0){
                live.Apply(s1,new("input",1,0,Wire(home)),guard1);
                live.Apply(s2,new("input",1,0,Wire(s2.Yaw)),new FairPlayGuard(TimeProvider.System));
                for(int n=1;n<=step;n++){
                    Elapsed(when)=Stopwatch.Frequency*n/20;
                    live.Tick();
                }
            }
            var headings=Enumerable.Range(0,offsets.Length).Select(i=>Heading(s1,s2,i))
                .Concat(Enumerable.Range(-180,361).Select(i=>Wire(home+i*.0024))).Distinct();
            int clear=0,selectable=0;
            double? witness=null;
            foreach(var a in headings){
                s1.SetInput(0,0,a);
                if(!w.PulseReaches(s1,s2))continue;
                clear++;
                if(Find(live,s1,false)!=s2)continue;
                selectable++;
                witness??=a;
            }
            s1.SetInput(0,0,home);
            var chosen=witness??Heading(s1,s2,8);
            live.Apply(s1,new("input",0,0,chosen),guard1);
            live.Apply(s1,fire,guard1);
            var recipient=slots.Values.SingleOrDefault(p=>p.Loadout.Armor!=50||p.Loadout.Hp!=100);
            Check(s1.Loadout.PulseSequence==1&&(recipient==s2)==witness.HasValue,"predicted first pulse");
            sweep.Add(new{ms=step*50,source=At(s1),target=At(s2),clear,selectable,chosen,
                damaged=recipient==null?null:Id(recipient),contacts=s2.WallContactSequence});
        }
        rows[test.Name]=new{centre,edge,initial,sequence,insertedRespawn,angular,sweep};
        Console.WriteLine($"{variant} {test.Name} {angular.Values.Sum()}");
    }
    var paths=await Tracks(w);
    variants[variant]=new{add,rows,paths};
}
File.WriteAllText(args[2],JsonSerializer.Serialize(new{server,original.MapRevision,variants},options));

async Task<object> Tracks(WorldDefinition w){
    var nav=await BotNavigationMesh.Load(w);
    var paths=new Dictionary<string,object>();
    foreach(string side in new[]{"cyan","amber"})for(int i=0;i<8;i++)
    foreach(var goal in new[]{new BotPoint(-3.5,-.625),new BotPoint(-3.5,.625),new BotPoint(48.75,-5.05)}){
        var p=new Player("Rider",side,slot:i);p.Respawn(w);
        var route=new BotRoute();
        var stream=new MemoryStream();
        using var writer=new BinaryWriter(stream);
        int entered=0,plans=0,tick=0;
        for(;tick<2400;tick++){
            var now=TimeSpan.FromSeconds(tick/60d);
            if(route.NeedsPlan(now,goal)){route.Plan(nav,BotPoint.At(p),goal,new HashSet<int>(),now);plans++;}
            route.Steer(p,nav,now,null);p.Move(1d/60,w);
            writer.Write(p.X);writer.Write(p.Y);writer.Write(p.Z);writer.Write(p.Yaw);
            if(entered==0&&Math.Abs(p.Y-1.1)<1e-7)entered=tick+1;
            if(route.Arrived)break;
        }
        var label=goal.X>0?"door":goal.Z<0?"a":"b";
        paths[Id(p)+"/"+label]=new{ticks=tick+1,plans,entered,p.WallContactSequence,route.Arrived,
            error=BotPoint.At(p).Distance(goal),sha256=Convert.ToHexStringLower(SHA256.HashData(stream.ToArray()))};
    }
    return paths;
}
[UnsafeAccessor(UnsafeAccessorKind.Field,Name="clock")]static extern ref Stopwatch Clock(GameRoom room);
[UnsafeAccessor(UnsafeAccessorKind.Field,Name="_elapsed")]static extern ref long Elapsed(Stopwatch clock);
[UnsafeAccessor(UnsafeAccessorKind.Method,Name="FindDeviceTarget")]static extern Player? Find(GameRoom room,Player source,bool ally);

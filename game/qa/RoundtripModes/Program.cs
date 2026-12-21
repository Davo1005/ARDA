using System.Diagnostics;
using System.Runtime.CompilerServices;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

var sha = Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(typeof(GameRoom).Assembly.Location)));
if(sha != Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(Path.Combine(args[0],"PrismYard.Server.dll"))))) throw new InvalidDataException("assembly");
var worlds = new WorldCatalog(Path.Combine(args[0],"wwwroot")).Worlds;
var checks = new List<object>();
foreach(var (key, mode) in new[]{("opal-viaduct","zone-control"),("cinder-library","zone-control"),("opal-viaduct","relay-run")})
{
    var w=worlds.Single(w=>w.Key==key);
    var mesh=await BotNavigationMesh.Load(w);
    var room = new GameRoom("Mode check", w, 1, mode:mode);
    var clock=Timer.Clock(room);
    clock.Reset();
    int done=0, ms=0, moves=0, contested=0;
    room.MatchCompleted=(_,_,_)=>done++;
    var c=room.TryJoin("One")!;
    var a=room.TryJoin("Two")!;
    JsonElement state=default;
    int Score(Player p)=>state.GetProperty("scores").GetProperty(p.Team).GetInt32();
    bool Playing()=>state.GetProperty("phase").GetString()=="playing";
    string? Status(string field)=>state.GetProperty(field).GetProperty("status").GetString();
    void Need(bool b,string msg)
    {
        if(!b)throw new InvalidDataException($"{key} {mode} @{ms} ms {msg} C {c.X:F2},{c.Z:F2} A {a.X:F2},{a.Z:F2}");
    }
    void Collect()
    {
        byte[]? Last(Player p)
        {
            byte[]? result=null;
            while(p.Outbox.TryRead(out var bytes))
            {
                using var json=JsonDocument.Parse(bytes);
                if(json.RootElement.GetProperty("type").GetString()=="state") result=bytes;
            }
            return result;
        }
        var one=Last(c);
        var two=Last(a);
        Need(!c.OutboxWasFull && !a.OutboxWasFull && one.AsSpan().SequenceEqual(two), "state divergence");
        if(one!=null) state=JsonSerializer.Deserialize<JsonElement>(one);
    }
    void Step(int delta=50)
    {
        ms+=delta;
        Timer.Elapsed(clock)=ms*Stopwatch.Frequency/1000;
        room.Tick();
        Collect();
    }
    void Send(Player p,string cmd)
    {
        room.Apply(p,new(cmd,null,null,null));
        Collect();
    }
    void Walk(Player p,BotPoint target,Func<bool> arrived,Player? fireNear=null)
    {
        var route=new BotRoute();
        var busy=new HashSet<int>();
        for(int i=0;i<900&&Playing()&&!arrived();i++)
        {
            var now=clock.Elapsed;
            if(route.NeedsPlan(now,target)) route.Plan(mesh,BotPoint.At(p),target,busy,now);
            route.Steer(p,mesh,now,null);
            if(fireNear!=null && BotPoint.At(p).Distance(target)<1.8 && fireNear.Loadout.WeaponCadence.IsReady(now)) Send(fireNear,"pulse");
            Step();
            moves++;
            Need(w.CanOccupy(p.X,p.Z),"blocked");
        }
        p.SetInput(0,0,p.Yaw);
        Need(arrived(),"missed objective");
    }
    Collect();
    var logs=new List<object>();
    int cw=0,aw=0;
    for(int round=1;round<=4;round++)
    {
        var id=state.GetProperty("matchId").GetString();
        var rid=state.GetProperty("roundId").GetString();
        var start=ms;
        Need(Playing() && Score(c)==0&&Score(a)==0 && state.GetProperty("series").GetProperty("round").GetInt32()==round,"initial scores");
        Need(mode=="relay-run"?Status("relay")=="free":Status("zone")=="empty","initial objective");
        var winner=round==1?null:round==3?a:c;
        var other=winner==c?a:c;
        if(winner==null)
        {
            Step(89999);
            Need(Playing() && Score(a)+Score(c)==0,"expired early");
            Send(c,"pulse");
            Step(1);
        }
        else if(mode=="zone-control")
        {
            var zone=ZoneCatalog.ForWorld(w.Key)!;
            var goal=new BotPoint(zone.X,zone.Z);
            bool Inside(Player p)=>zone.Contains(p.X,p.Z);
            Walk(winner,goal,()=>Inside(winner));
            Need(Status("zone")=="controlled"&& Score(winner)==0,"ownership");
            Step(999);
            Need(Score(winner)==0,"premature credit");
            Step(1);
            Need(Score(winner)==1,"missing full second");
            if(round==2)
            {
                Walk(other,goal,()=>Inside(other));
                Need(Status("zone")=="contested","contest");
                int before=Score(winner);
                Step(2000);
                Need(Status("zone")=="contested" && Score(winner)==before,"contested scoring");
                contested=2000;
                var spawn=w.Spawn(other.Team,other.Slot);
                Walk(other,new BotPoint(spawn.X,spawn.Z),()=>!Inside(other));
            }
            while(Playing()&&Score(winner)<9)Step();
            Need(Playing()&&Score(winner)==9,"9th point");
            Step(950);
            Send(other,"pulse");
            Step(50);
            Need(Score(winner)==10&&Score(other)==0,"zone completion");
        }
        else
        {
            var relay=RelayCatalog.ForWorld(w.Key)!;
            for(int point=1;point<=3;point++)
            {
                var target=relay.Targets.ForTeam(winner.Team);
                Walk(winner,new(relay.Beacon.X,relay.Beacon.Z),()=>Status("relay")=="carried");
                Need(state.GetProperty("relay").GetProperty("carrierId").GetString()==winner.Id && Score(winner)==point-1,"pickup");
                Walk(winner,new(target.X,target.Z),()=>Score(winner)==point,point==3?other:null);
                Need(Status("relay")=="free" && Score(other)==0 && Playing()==(point<3),"delivery");
            }
        }
        if(winner==c)cw++;
        if(winner==a)aw++;
        Need(!Playing() && state.GetProperty("winner").GetString()==winner?.Team,"end");
        var series=state.GetProperty("series");
        var last = series.GetProperty("history")[round-1];
        Need(last.GetProperty("round").GetInt32()==round && last.GetProperty("winner").GetString()==winner?.Team &&
            last.GetProperty("scores").GetProperty("cyan").GetInt32()==Score(c) &&
            last.GetProperty("scores").GetProperty("amber").GetInt32()==Score(a),"round summary");
        Need(series.GetProperty("history").GetArrayLength()==round &&
            series.GetProperty("wins").GetProperty("cyan").GetInt32()==cw &&
            series.GetProperty("wins").GetProperty("amber").GetInt32()==aw,"history");
        Need(state.GetProperty("matchCompleted").GetBoolean()==(round==4) && done==(round==4?1:0) &&
            state.GetProperty("matchWinner").GetString()==(round==4?"cyan":null),"series end");
        bool cooling=!other.Loadout.WeaponCadence.IsReady(clock.Elapsed);
        Need(cooling && !state.GetProperty("players").EnumerateArray().Single(p=>p.GetProperty("id").GetString()==other.Id)
            .GetProperty("weaponReady").GetBoolean(),"missing carryover probe");
        var seq=other.Loadout.PulseSequence;
        Send(other,"pulse");
        Need(other.Loadout.PulseSequence==seq,"fired after end");
        logs.Add(new{round,ms=ms-start,cyan=Score(c),amber=Score(a),winner=winner?.Team,cooling});
        Send(c,"restart");
        Need(Playing() && state.GetProperty("roundId").GetString()!=rid &&
            (state.GetProperty("matchId").GetString()==id)==(round!=4),"restart ids");
        Need(state.GetProperty("series").GetProperty("history").GetArrayLength()==(round==4?0:round),"history restart");
        Need(new[]{c,a}.All(p=>p.Loadout.WeaponCadence.IsReady(clock.Elapsed)&&p.Loadout.ActiveMagazine!.Loaded==12),"restart ready");
        Need(state.GetProperty("players").EnumerateArray().All(p=>p.GetProperty("weaponReady").GetBoolean() &&
            p.GetProperty("longAmmo").GetProperty("loaded").GetInt32()==12),"snapshot ready");
        Need(!state.GetProperty("matchCompleted").GetBoolean() && state.GetProperty("winner").ValueKind==JsonValueKind.Null &&
            state.GetProperty("matchWinner").ValueKind==JsonValueKind.Null && Score(c)+Score(a)==0, "fresh score");
        if(round==4)
        {
            Need(state.GetProperty("series").GetProperty("round").GetInt32()==1, "new match");
            Send(other,"pulse");
            Need(other.Loadout.PulseSequence==seq+1 && other.Loadout.ActiveMagazine!.Loaded==11,"carryover blocked first pulse");
        }
    }
    checks.Add(new{key,mode,moves,contested,logs,done});
    Console.WriteLine($"{key} {mode} OK");
}
File.WriteAllText(args[1],JsonSerializer.Serialize(new {sha,checks},new JsonSerializerOptions{WriteIndented=true})+"\n");

internal static class Timer
{
    [UnsafeAccessor(UnsafeAccessorKind.Field,Name="clock")] internal static extern ref Stopwatch Clock(GameRoom room);
    [UnsafeAccessor(UnsafeAccessorKind.Field,Name="_elapsed")] internal static extern ref long Elapsed(Stopwatch clock);
}

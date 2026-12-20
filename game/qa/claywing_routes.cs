using System.Text.Json;
using System.Security.Cryptography;
using PrismYard.Server;

// Load the same ground route used by SoloCamera, then use the real Player
// locomotion and steering. The art only contributes visit headings.
if(args is not [var game,var output,var camera,var shots])throw new ArgumentException("Game output camera shots");
static string Hash(string p)=>Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(p)));
var server=Hash(Path.Combine(game,"PrismYard.Server.dll"));
if(server!=Hash(typeof(Player).Assembly.Location))throw new Exception("Publication mismatch");
var world=new WorldCatalog(Path.Combine(game,"wwwroot")).Get("yerevan");
var nav=await BotNavigationMesh.Load(world);
using var guide=JsonDocument.Parse(File.ReadAllBytes(camera));
using var detail=JsonDocument.Parse(File.ReadAllBytes(shots));
var path=guide.RootElement.GetProperty("path").EnumerateArray()
    .Select(p=>new BotPoint(p[0].GetDouble(),p[1].GetDouble())).ToArray();
var views=detail.RootElement.EnumerateObject().Select(r=>(Name:r.Name,
    P:new BotPoint(r.Value[0].GetDouble(),r.Value[1].GetDouble()),Yaw:r.Value[2].GetDouble())).ToArray();
const double dt=1d/60;
var human=new List<object>();
var bots=new List<object>();
var checks=new List<object>();
var gates=new List<object>();
var releases=new List<object>();
static void Check(bool ok,string err){if(!ok)throw new InvalidDataException(err);}
(double gap,int index) Gap(BotPoint feet){
    double min=double.MaxValue;
    int nearest=-1;
    for(int i=0;i<world.Blocks.Count;i++){
        var b=world.Blocks[i];
        double x=Math.Max(0,Math.Abs(feet.X-b.X)-b.W/2-Arena.PlayerRadius);
        double z=Math.Max(0,Math.Abs(feet.Z-b.Z)-b.D/2-Arena.PlayerRadius);
        var gap=Math.Sqrt(x*x+z*z);
        if(gap<min){min=gap;nearest=i;}
    }
    return(min,nearest);
}
foreach(string team in new[]{"cyan","amber"}){
    foreach(bool crouch in new[]{false,true})Walk(team,crouch);
    for(int slot=0;slot<8;slot++)Travel(team,slot);
}
var info=new{server,world.MapRevision,path,human,bots,checks,gates,releases};
File.WriteAllText(output,JsonSerializer.Serialize(info,new JsonSerializerOptions(JsonSerializerDefaults.Web)));

void Walk(string team,bool crouch){
    var p=new Player("Clock",team);
    p.Respawn(world);
    var spawn=BotPoint.At(p);
    var controls=new PublishedRouteWalker(world,nav,p,crouch);
    controls.Walk(path[0],approach:true);
    var legs=new List<object>();
    foreach(bool reverse in new[]{false,true}){
        var route=reverse?path.Reverse().ToArray():path;
        int contacts=p.WallContactSequence;
        double min=double.MaxValue;
        int block=-1,t=0;
        double minLoop=double.MaxValue;
        int loopBlock=-1,loopTicks=0;
        var frames=new List<object>();
        for(int i=1;i<route.Length;i++){
            var g=route[i];
            var before=t;
            while(BotPoint.At(p).Distance(g)>.002){
                var here=BotPoint.At(p);
                Check(t-before<900,$"Blocked at {here} en route to {g}");
                p.SetMovementInput(Math.Min(1,here.Distance(g)),0,Math.Atan2(g.X-p.X,g.Z-p.Z),crouch,false);
                p.Move(dt,world);
                Check(world.CanOccupy(p.X,p.Z)&&p.Grounded&&p.Y==0&&p.Crouching==crouch,"Footing");
                var (gap,idx)=Gap(BotPoint.At(p));
                if(gap<min){min=gap;block=idx;}
                if(reverse?i<=10:i>=15){
                    loopTicks++;
                    if(gap<minLoop){minLoop=gap;loopBlock=idx;}
                }
                t++;
                frames.Add(new{tick=t,leg=i,p.X,p.Y,p.Z,p.Yaw});
            }
        }
        Check(min>0&&contacts==p.WallContactSequence,"Contact on published route");
        legs.Add(new{reverse,t,min,block,loopTicks,minLoop,loopBlock,frames});
    }
    var stops=new List<object>();
    foreach(var v in views){
        controls.Walk(v.P,approach:true);
        var feet=BotPoint.At(p);
        var (gap,nearest)=Gap(feet);
        var (exact,source)=Gap(v.P);
        Check(feet.Distance(v.P)<.003&&gap>0&&exact>0&&world.CanOccupy(v.P.X,v.P.Z)&&p.Y==0,"Inspection "+v.Name);
        var hit=world.TracePulse(v.P.X,p.TorsoHeight,v.P.Z,Math.Sin(v.Yaw),Math.Cos(v.Yaw),0,30);
        stops.Add(new{v.Name,target=v.P,v.Yaw,feet,gap,nearest,exact,source,p.TorsoHeight,
            hitDistance=hit?.Distance,hitHeight=hit?.Y});
    }
    controls.Walk(spawn,approach:true);
    var error=BotPoint.At(p).Distance(spawn);
    Check(error<.003,"Missed return");
    human.Add(new {team,crouch,spawn,legs,stops,error,controls.Replans});
    void Ray(string label,BotPoint a,BotPoint b,int? front,int? back=null){
        foreach(bool reverse in new[]{false,true}){
            var expected=reverse?back??front:front;
            var from=reverse?b:a;
            var to=reverse?a:b;
            Check(world.CanOccupy(from.X,from.Z)&&world.CanOccupy(to.X,to.Z),"Bad endpoints "+label);
            double range=from.Distance(to),x=(to.X-from.X)/range,z=(to.Z-from.Z)/range;
            var hit=world.TracePulse(from.X,p.TorsoHeight,from.Z,x,z,0,range);
            if(expected is {} block){
                var entry=Arena.PulseBlockEntry(from.X,from.Z,x,z,range,world.Blocks[block]);
                Check(hit.HasValue&&entry.HasValue&&Math.Abs(hit.Value.Distance-entry.Value)<1e-7,
                    $"Bad blocker {label} {reverse} {crouch} torso {p.TorsoHeight} expected {expected} distance {entry} hit {hit}");
            } else Check(!hit.HasValue,"Blocked "+label);
            checks.Add(new {team,crouch,label,reverse,from,to,expected,p.TorsoHeight,range,distance=hit?.Distance,contactY=hit?.Y});
        }
    }
    Ray("Clockmaker entrance",new(-16.7,27),new(-16.7,30.65),null);
    Ray("Entrance jamb",new(-18.7,27),new(-18.7,30.65),76);
    Ray("Workshop side",new(-15.85,32.55),new(-21.75,32.55),null);
    Ray("Side jamb",new(-16.7,30.65),new(-21.75,30.65),80);
    Ray("North gate",new(-36.55,57.15),new(-36.55,61.25),null);
    Ray("West pier",new(-38.35,57.15),new(-38.35,61.25),71);
    Ray("East pier",new(-34.86,57.15),new(-34.86,61.25),72);
    Ray("Return pavement",new(-36.55,61.25),new(-42.60,61.25),null);
    Ray("Jar lane",new(-42.60,61.25),new(-42.60,53.6),null);
    Ray("Side gate",new(-42.60,53.6),new(-35.35,53.6),null);
    Ray("Lower jamb",new(-42.60,52.2),new(-35.35,52.2),69);
    Ray("Upper jamb",new(-42.60,55.6),new(-35.35,55.6),70);
    Ray("Unfinished and fired",new(-45.75,52.88),new(-45.75,59.6),73,74);
    Ray("Jar gap",new(-42.60,56.34),new(-45.75,56.34),null);
    foreach(bool reverse in new[]{false,true}){
        Passage("north",71,72,false,57.15,61.25,reverse,2100);
        Passage("side",69,70,true,-42.60,-35.35,reverse,2100);
        Passage("between jars",73,74,true,-42.60,-45.75,reverse,1020);
    }
    // Approach each gate 10 mm inside or outside its usable centre band.
    // Try the centre and shoulders of the jar gap up to the low back curb.
    foreach(bool reverse in new[]{false,true})
    foreach(int offset in new[]{-610,-590,0,590,610}){
        var x=-36.55+offset/1000d;
        var z=53.6+offset/1000d;
        Test("north",offset,reverse,new(x,58.85),new(x,61.15),Math.Abs(offset)>600);
        Test("side",offset,reverse,new(-40.8,z),new(-38.5,z),Math.Abs(offset)>600);
    }
    foreach(int offset in new[]{-70,0,70}){
        var z=56.34+offset/1000d;
        Test("jars",offset,false,new(-43.65,z),new(-46.7,z),true);
    }
    controls.Walk(spawn,approach:true);
    Check(BotPoint.At(p).Distance(spawn)<.003,"Post-probe station return");
    void Test(string name,int offset,bool reverse,BotPoint a,BotPoint b,bool expected){
        var approach=reverse?b:a;
        var goal=reverse?a:b;
        controls.Walk(approach,approach:true);
        p.SetMovementInput(0,0,p.Yaw,crouch,false);
        for(int i=0;i<10;i++)p.Move(dt,world);
        var initial=BotPoint.At(p);
        Check(initial.Distance(approach)<.003,"Gate staging");
        var first=0;
        var seq=p.WallContactSequence;
        var steps=0;
        for(;steps<200;steps++){
            var here=BotPoint.At(p);
            if(here.Distance(goal)<.002)break;
            p.SetMovementInput(Math.Min(1,here.Distance(goal)),0,Math.Atan2(goal.X-here.X,goal.Z-here.Z),crouch,false);
            p.Move(dt,world);
            Check(p.Crouching==crouch&&world.CanOccupy(p.X,p.Z)&&p.Grounded&&p.Y==0,"Gate footing");
            if(p.WallContactSequence>seq && first==0)first=steps+1;
            if(first>0&&steps+1-first>=12)break;
        }
        var end=BotPoint.At(p);
        Check(p.WallContactSequence-seq==(expected?1:0)&&(expected?first>0:end.Distance(goal)<.003),
            $"Gate {name} {offset} {team} {crouch} {reverse} {end} expected {expected} first {first}");
        if(name=="jars")Check(Math.Abs(p.X-(offset==0?-46.135:-44.45))<.0001,"Jar or curb stop");
        controls.Walk(approach);
        var restored=BotPoint.At(p);
        Check(restored.Distance(approach)<.003&&p.WallContactSequence-seq==(expected?1:0),"Release");
        releases.Add(new{team,crouch,name,offset,reverse,expected,initial,goal,first,end,restored,contacts=p.WallContactSequence-seq});
    }
    void Passage(string name,int lower,int upper,bool alongX,double a,double b,bool reverse,int expectedMm){
        var lo=world.Blocks[lower];
        var hi=world.Blocks[upper];
        var start=alongX?lo.Z+lo.D/2:lo.X+lo.W/2;
        var stop=alongX?hi.Z-hi.D/2:hi.X-hi.W/2;
        Check(Math.Abs((stop-start)*1000-expectedMm)<1e-6,"Width "+name);
        var origin=reverse?b:a;
        var target=reverse?a:b;
        BotPoint At(double v,double cross)=>alongX?new(v,cross):new(cross,v);
        int clear=0;
        for(int i=0;i<expectedMm;i++){
            double cross=start+(i+.5)/1000;
            var from=At(origin,cross);
            var to=At(target,cross);
            // An illegal position at the jar end counts as blocked in both directions.
            var legal=world.CanOccupy(from.X,from.Z)&&world.CanOccupy(to.X,to.Z);
            var final=legal?Arena.SweepPlayerAxis(origin,target,cross,alongX,world,0):origin;
            var passed=final==target;
            Check(passed==(i>=450&&i<expectedMm-450),"Gap changed "+name+" offset "+i);
            if(passed)clear++;
        }
        gates.Add(new{team,crouch,name,reverse,start,stop,expectedMm,clear});
    }
}

void Travel(string team,int slot){
    var bot=new Player("Painter",team,slot:slot);
    bot.Respawn(world);
    var spawn=BotPoint.At(bot);
    var legs=new List<object>();
    using var stream=new MemoryStream();
    using var writer=new BinaryWriter(stream);
    foreach(var goal in path.Concat(path.Reverse().Skip(1)).Append(spawn)){
        var route=new BotRoute();
        int at=0,plans=0,walls=bot.WallContactSequence;
        for(;at<7200;at++){
            var now=TimeSpan.FromSeconds(at*dt);
            if(at%24==0&&route.NeedsPlan(now,goal)){route.Plan(nav,BotPoint.At(bot),goal,new HashSet<int>(),now);plans++;}
            route.Steer(bot,nav,now,null);
            bot.Move(dt,world);
            Check(world.CanOccupy(bot.X,bot.Z)&&bot.Grounded,"Invalid bot pose");
            writer.Write(bot.X);writer.Write(bot.Y);writer.Write(bot.Z);writer.Write(bot.Yaw);
            writer.Write(route.Cursor);writer.Write(bot.WallContactSequence);
            if(route.Arrived)break;
        }
        var feet=BotPoint.At(bot);
        Check(route.Arrived&&feet.Distance(goal)<.5,$"Bot {team} {slot} at {feet} wanted {goal}");
        legs.Add(new{goal,feet,plans,ticks=at+1,contacts=bot.WallContactSequence-walls});
    }
    bots.Add(new{team,slot=slot+1,spawn,legs,trace=Convert.ToHexStringLower(SHA256.HashData(stream.ToArray()))});
}

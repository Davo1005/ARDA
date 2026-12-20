using System.Text.Json;
using System.Security.Cryptography;
using PrismYard.Server;

// Load the same ground route used by SoloCamera, then use the real Player
// locomotion and steering. The art only contributes visit headings.
if(args is not [var game,var output,var camera,var shots])throw new ArgumentException("Game output camera shots");
static string Hash(string p)=>Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(p)));
var server=Hash(Path.Combine(game,"PrismYard.Server.dll"));
if(server!=Hash(typeof(Player).Assembly.Location))throw new Exception("Publication mismatch");
var world=new WorldCatalog(Path.Combine(game,"wwwroot")).Get("stockholm");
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
var attempts=new List<object>();
var detours=new List<object>();
var apertures=new List<object>();
static void Check(bool ok,string err){if(!ok)throw new InvalidDataException(err);}
(double gap,int index) Gap(BotPoint feet){
    double min=double.MaxValue;
    int nearest=-1;
    for(int i=0;i<world.Blocks.Count;i++){
        var b=world.Blocks[i];
        // Distance to the solid rectangle expanded on both axes as in Arena.InsideSpan.
        double x=Math.Max(0,Math.Abs(feet.X-b.X)-b.W/2-Arena.PlayerRadius);
        double z=Math.Max(0,Math.Abs(feet.Z-b.Z)-b.D/2-Arena.PlayerRadius);
        var gap=Math.Sqrt(x*x+z*z);
        if(gap<min){min=gap;nearest=i;}
    }
    return(min,nearest);
}
foreach(string team in new[]{"cyan","amber"}){
    foreach(bool crouch in new[]{false,true})Walk(team,crouch);
    for(int slot=0;slot<8;slot++){
        Travel(team,slot,60,false);
        Travel(team,slot,60,true);
        Travel(team,slot,20,true);
    }
}
var info=new{server,world.MapRevision,path,human,bots,checks,attempts,detours,apertures};
File.WriteAllText(output,JsonSerializer.Serialize(info,new JsonSerializerOptions(JsonSerializerDefaults.Web)));

void Walk(string team,bool crouch){
    var p=new Player("Station",team);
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
                t++;
                frames.Add(new{tick=t,leg=i,p.X,p.Y,p.Z,p.Yaw});
            }
        }
        Check(min>0&&contacts==p.WallContactSequence,"Contact on published route");
        legs.Add(new{reverse,t,min,block,frames});
    }
    // The gap is narrower than a body yet allows a level shot. Reset via real walking.
    foreach(bool reverse in new[]{false,true}){
        var start=new BotPoint(reverse?-10.45:-6.8,-6.59);
        controls.Walk(start,approach:true);
        p.SetMovementInput(0,0,(reverse?1:-1)*Math.PI/2,crouch,false);
        for(int i=0;i<10;i++)p.Move(dt,world);
        Check(BotPoint.At(p).Distance(start)<.003,"Resting origin");
        int touches=p.WallContactSequence, first=-1;
        var origin=BotPoint.At(p);
        for(int tick=1;tick<=120;tick++){
            p.SetMovementInput(1,0,(reverse?1:-1)*Math.PI/2,crouch,false);
            p.Move(dt,world);
            Check(p.Crouching==crouch&&p.Grounded&&p.Y==0&&world.CanOccupy(p.X,p.Z),"Gap footing");
            if(first==-1&&p.WallContactSequence>touches)first=tick;
        }
        var end=BotPoint.At(p);
        Check(origin.Distance(end)>.5 && Math.Abs(end.Z-origin.Z)<1e-6 &&
            Math.Sign(end.X+8.72)==Math.Sign(origin.X+8.72)&&first>0,$"Unexpected chest shortcut {team} {crouch} {reverse} {origin} {end} first {first}");
        attempts.Add(new{team,crouch,reverse,origin,end,first,contacts=p.WallContactSequence-touches});
        // Back away along the tested lane. No teleport or alternate passage.
        for(int tick=0;BotPoint.At(p).Distance(start)>.003;tick++){
            var here=BotPoint.At(p);
            Check(tick<600,"Retreat stuck");
            p.SetMovementInput(Math.Min(1,here.Distance(start)),0,Math.Atan2(start.X-p.X,start.Z-p.Z),crouch,false);
            p.Move(dt,world);
        }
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
                Check(hit.HasValue&&entry.HasValue&&Math.Abs(hit.Value.Distance-entry.Value)<1e-7,"Bad blocker "+label);
            } else Check(!hit.HasValue,"Blocked "+label);
            checks.Add(new {team,crouch,label,reverse,from,to,expected,p.TorsoHeight,range,distance=hit?.Distance});
        }
    }
    Ray("Ticket door",new(-10,-17.75),new(-14.85,-17.75),null);
    Ray("Ticket jamb",new(-10,-16.1),new(-14.85,-16.1),1);
    Ray("Porch",new(-14.78,-17.75),new(-14.78,-13.65),null);
    Ray("Wide opening",new(-6.8,-8.65),new(-10.45,-8.65),null);
    Ray("Narrow opening",new(-6.8,-6.59),new(-10.45,-6.59),null);
    Ray("Middle post",new(-6.8,-7.1),new(-10.45,-7.1),13);
    Ray("Paper chest",new(-6.8,-5.6),new(-10.45,-5.6),17);
    Ray("Quay lane",new(-10.45,-8.65),new(-10.45,-.52),null);
    Ray("Print door",new(-10.45,-.52),new(-6.91,-.52),null);
    Ray("Print jamb south",new(-10.45,-1.84),new(-6.91,-1.84),51);
    Ray("Print jamb north",new(-10.45,1.17),new(-6.91,1.17),52);
    Ray("Bridge door",new(-6.28,-.52),new(-6.28,2.86),null);
    Ray("Bridge jamb",new(-7.94,1.17),new(-7.94,2.86),54);
    // Probe the centre of every millimetre across the two openings, independently of steering.
    foreach(bool reverse in new[]{false,true}){
        Aperture(11,13,reverse,3070,2170);
        Aperture(13,17,reverse,740,0);
    }
    void Aperture(int first,int last,bool reverse,int width,int expected){
        var a=world.Blocks[first];
        var b=world.Blocks[last];
        double low=a.Z+a.D/2,high=b.Z-b.D/2;
        double x=reverse?-10.45:-6.8,end=reverse?-6.8:-10.45;
        int pass=0;
        int? firstMm=null,lastMm=null;
        Check(Math.Abs(high-low-width/1000d)<1e-8,"Changed width");
        using var log=new MemoryStream();
        using var trace=new BinaryWriter(log);
        for(int i=0;i<width;i++){
            var z=low+(i+.5)/1000;
            Check(world.CanOccupy(x,z)&&world.CanOccupy(end,z),"Invalid launch position");
            double finish=Arena.SweepPlayerAxis(x,end,z,true,world,0);
            Check(world.CanOccupy(finish,z),"Invalid swept feet");
            if(finish==end){firstMm??=i;lastMm=i;pass++;}
            var stop=world.TracePulse(x,p.TorsoHeight,z,Math.Sign(end-x),0,0,Math.Abs(end-x));
            Check(!stop.HasValue,"Obstructed line through aperture");
            trace.Write(z);trace.Write(finish);
        }
        Check(pass==expected && (pass==0 || lastMm-firstMm+1==pass),"Footprint differs");
        apertures.Add(new{team,crouch,reverse,first,last,low,high,widthMm=width,openShots=width,
            crossableMm=pass,firstMm,lastMm,p.TorsoHeight,trace=Convert.ToHexStringLower(SHA256.HashData(log.ToArray()))});
    }
}

void Travel(string team,int slot,int rate,bool detour){
    var bot=new Player("Printer",team,slot:slot);
    bot.Respawn(world);
    var spawn=BotPoint.At(bot);
    var legs=new List<object>();
    using var stream=new MemoryStream();
    using var writer=new BinaryWriter(stream);
    var inside=new BotPoint(-6.8,-6.59);
    var outside=new BotPoint(-10.45,-6.59);
    var goals=detour?new[]{inside,outside,inside,spawn}:path.Concat(path.Reverse().Skip(1)).Append(spawn).ToArray();
    foreach(var goal in goals){
        var route=new BotRoute();
        int at=0,plans=0,walls=bot.WallContactSequence;
        double? crossZ=null;
        var turn=new List<object>();
        var track=detour&&legs.Count is 1 or 2;
        for(;at<120*rate;at++){
            var now=TimeSpan.FromSeconds(at*(1d/rate));
            if(at%(rate*2/5)==0&&route.NeedsPlan(now,goal)){route.Plan(nav,BotPoint.At(bot),goal,new HashSet<int>(),now);plans++;}
            var prior=BotPoint.At(bot);
            route.Steer(bot,nav,now,null);
            bot.Move(1d/rate,world);
            Check(world.CanOccupy(bot.X,bot.Z)&&bot.Grounded,"Invalid bot pose");
            if(track){
                if((prior.X< -8.72)!=(bot.X< -8.72)){
                    Check(crossZ is null,"Turned back at threshold");
                    crossZ=prior.Z+(-8.72-prior.X)/(bot.X-prior.X)*(bot.Z-prior.Z);
                }
                if(slot==0)turn.Add(new{tick=at+1,bot.X,bot.Z,bot.Yaw,route.Cursor});
            }
            writer.Write(bot.X);writer.Write(bot.Y);writer.Write(bot.Z);writer.Write(bot.Yaw);
            writer.Write(route.Cursor);writer.Write(bot.WallContactSequence);
            if(route.Arrived)break;
        }
        var feet=BotPoint.At(bot);
        Check(route.Arrived&&feet.Distance(goal)<.5,$"Bot {team} {slot} at {feet} wanted {goal}");
        if(track)Check(crossZ is >=-9.86 and <=-7.69,$"Unexpected passage {crossZ}");
        legs.Add(new{goal,feet,plans,ticks=at+1,contacts=bot.WallContactSequence-walls,crossZ,turn});
    }
    (detour?detours:bots).Add(new{team,slot=slot+1,rate,spawn,legs,trace=Convert.ToHexStringLower(SHA256.HashData(stream.ToArray()))});
}

using System.Text.Json;
using System.Security.Cryptography;
using PrismYard.Server;

// Load the same ground route used by SoloCamera, then use the real Player
// locomotion and steering. The art only contributes visit headings.
if(args is not [var game,var output,var camera,var shots])throw new ArgumentException("Game output camera shots");
static string Hash(string p)=>Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(p)));
var server=Hash(Path.Combine(game,"PrismYard.Server.dll"));
if(server!=Hash(typeof(Player).Assembly.Location))throw new Exception("Publication mismatch");
var world=new WorldCatalog(Path.Combine(game,"wwwroot")).Get("tokyo");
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
var info=new{server,world.MapRevision,path,human,bots,checks};
File.WriteAllText(output,JsonSerializer.Serialize(info,new JsonSerializerOptions(JsonSerializerDefaults.Web)));

void Walk(string team,bool crouch){
    var p=new Player("Kitchen",team);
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
    Ray("Fish hall entrance",new(39,-12.05),new(39,-4.4),null);
    Ray("Fish hall exit",new(39,-4.4),new(39,2.6),null);
    Ray("Hall shoulder",new(41,-4.4),new(41,2.6),48);
    Ray("Indigo curtains",new(48.75,2.6),new(48.75,-5.05),null);
    Ray("Lantern exit",new(48.75,-3.66),new(53.075,-3.66),null);
    Ray("Lane south wall",new(48.75,-5.05),new(53.075,-5.05),88);
    Ray("Lane north wall",new(48.75,-1.95),new(53.075,-1.95),89);
    Ray("Loading lane",new(53.075,-3.66),new(53.075,-11.36),null);
    Ray("Near gate",new(53.075,-11.36),new(48.75,-11.36),null);
    Ray("Far gate",new(48.75,-11.36),new(44.71,-11.36),null);
    Ray("Through yard",new(53.075,-11.36),new(44.71,-11.36),null);
    Ray("Near gate post",new(53.075,-13.05),new(48.75,-13.05),101,104);
    Ray("Far gate post",new(44.71,-13.05),new(48.75,-13.05),99,103);
    Ray("Shelter and counter",new(48.75,-11.36),new(48.75,-5.05),86,90);
    Check(!world.CanOccupy(53.60,-3.66)&&world.CanOccupy(53.075,-3.66),"Rail clearance");
}

void Travel(string team,int slot){
    var bot=new Player("Courier",team,slot:slot);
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

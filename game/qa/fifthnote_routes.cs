using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

// Independent native walk at 60 Hz. No teleports between stations.
if(args is not [var game,var dest,var cameras])throw new ArgumentException("Game, results, route");
static string Hash(string p)=>Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(p)));
var server=Hash(Path.Combine(game,"PrismYard.Server.dll"));
if(server!=Hash(typeof(Player).Assembly.Location))throw new Exception("Assembly mismatch");
var world=new WorldCatalog(Path.Combine(game,"wwwroot")).Get("rio-de-janeiro");
var nav=await BotNavigationMesh.Load(world);
using var document=JsonDocument.Parse(File.ReadAllBytes(cameras));
var path=document.RootElement.GetProperty("path").EnumerateArray()
    .Select(p=>new BotPoint(p[0].GetDouble(),p[1].GetDouble())).ToArray();
var visits=new List<object>();
var seats=new List<object>();
var sight=new List<object>();
var doors=new List<object>();
var options=new JsonSerializerOptions(JsonSerializerDefaults.Web);
void Save(string name,object record)=>File.WriteAllText(Path.Combine(dest,name+".json"),JsonSerializer.Serialize(record,options));
void Check(bool ok,string message){if(!ok)throw new InvalidDataException(message);}
const double dt=1d/60;
foreach(var team in new[]{"cyan","amber"})
{
    foreach(bool crouch in new[]{false,true})Walk(team,crouch);
    for(int i=0;i<8;i++)Travel(team,i);
}
Gate("Score gate",true,-25.34,-.15,.90);
Gate("Maker's door",true,-25.3,5.2,1.20);
Gate("Yard door",false,7.53,-21.14,1.20);
Save("workshop",new{server,world.MapRevision,path,visits,seats,sight,doors});
if(path.Length==10)await ResonanceReturn.Write(game,Path.Combine(dest,"circuits.json"));

void Gate(string name,bool xNormal,double plane,double center,double width)
{
    // Sweep the jambs at 1 mm intervals. Exclude the exact tangencies
    // from the positive and negative gates and report both separately.
    bool Open(double a)=>xNormal?world.CanOccupy(plane,a):world.CanOccupy(a,plane);
    int radius=(int)Math.Round(width*500);
    for(int offset=-radius-100;offset<=radius+100;offset++)
    {
        if(Math.Abs(offset)==radius)continue;
        Check(Open(center+offset*.001)==(Math.Abs(offset)<radius),$"{name} mismatch at {offset}");
    }
    doors.Add(new{name,xNormal,plane,center,width,open=radius*2-1,blocked=200,
        lowTangent=Open(center-width/2),highTangent=Open(center+width/2)});
}

void Walk(string team,bool crouch)
{
    var p=new Player("Score reader",team);
    p.Respawn(world);
    var spawn=BotPoint.At(p);
    var walker=new PublishedRouteWalker(world,nav,p,crouch);
    walker.Walk(path[0],approach:true);
    int entryTicks=walker.Ticks;
    var legs=new List<object>();
    foreach(bool reverse in new[]{false,true})
    {
        int start=reverse?path.Length-1:0;
        int step=reverse?-1:1;
        double distance=0,min=double.MaxValue;
        int closest=-1,ticks=0;
        int walls=p.WallContactSequence;
        var frames=new List<object>();
        for(int i=start+step;i>=0&&i<path.Length;i+=step)
        {
            var to=path[i];
            int begin=ticks;
            while(BotPoint.At(p).Distance(to)>.002)
            {
                var pos=BotPoint.At(p);
                Check(ticks-begin<600,$"Stalled at {pos} before {to}");
                p.SetMovementInput(Math.Min(1,pos.Distance(to)),0,Math.Atan2(to.X-p.X,to.Z-p.Z),crouch,false);
                p.Move(dt,world);
                ticks++;
                distance+=pos.Distance(BotPoint.At(p));
                Check(p.Grounded && p.Y==0 && p.Crouching==crouch && world.CanOccupy(p.X,p.Z),"Unsafe pose");
                for(int b=0;b<world.Blocks.Count;b++)
                {
                    var box=world.Blocks[b];
                    double dx=Math.Max(0,Math.Abs(p.X-box.X)-box.W/2);
                    double dz=Math.Max(0,Math.Abs(p.Z-box.Z)-box.D/2);
                    double gap=Math.Sqrt(dx*dx+dz*dz)-Arena.PlayerRadius;
                    if(gap<min){min=gap;closest=b;}
                }
                frames.Add(new {ticks,leg=i,p.X,p.Y,p.Z,p.Yaw});
            }
        }
        Check(p.WallContactSequence==walls && min>0,"Touch on signed path");
        legs.Add(new {reverse,ticks,distance,min,closest,frames});
    }
    walker.Walk(spawn,approach:true);
    double error=BotPoint.At(p).Distance(spawn);
    Check(error<.003,"Missed spawn");
    visits.Add(new {team,crouch,spawn,entryTicks,exitTicks=walker.Ticks-entryTicks,error,walker.Replans,legs});

    // Signed torso-height segments. Every endpoint is a legal player centre.
    void Ray(string key,BotPoint a,BotPoint b,int? front,int? back=null)
    {
        foreach(bool reverse in new[]{false,true})
        {
            var start=reverse?b:a;
            var end=reverse?a:b;
            var expected=reverse?back??front:front;
            Check(world.CanOccupy(start.X,start.Z)&&world.CanOccupy(end.X,end.Z),"Invalid sight sample "+key);
            double range=start.Distance(end),vx=(end.X-start.X)/range,vz=(end.Z-start.Z)/range;
            var hit=world.TracePulse(start.X,p.TorsoHeight,start.Z,vx,vz,0,range);
            if(expected is {} index){
                var face=Arena.PulseBlockEntry(start.X,start.Z,vx,vz,range,world.Blocks[index]);
                Check(face.HasValue&&hit.HasValue&&Math.Abs(face.Value-hit.Value.Distance)<1e-7,
                    $"Wrong blocker {key} reverse={reverse} height={p.TorsoHeight} index={index} expected={face} actual={hit}");
            } else Check(!hit.HasValue,"Blocked "+key);
            sight.Add(new {team,crouch,key,start,end,reverse,p.TorsoHeight,expected,range,hit=hit?.Distance,hitY=hit?.Y});
        }
    }
    Check(p.Crouching==crouch,"Lost stance");
    Ray("past score",new(-23.54,-.15),new(-27.10,-.15),null);
    Ray("south wing",new(-24.3,-1.8),new(-27.1,-1.8),67);
    Ray("north wing",new(-24.72,1.05),new(-27.1,1.05),68);
    Ray("maker's entrance",new(-27.1,5.2),new(-21.14,5.2),null);
    Ray("upper return",new(-27.1,6.96),new(-23,6.96),76);
    Ray("yard entrance",new(-21.14,5.4),new(-21.14,8.68),null);
    Ray("yard left",new(-22.8,5.4),new(-22.8,8.68),78);
    Ray("bench cross",new(-22.55,5.65),new(-22.55,-.5),80,69);
}

void Travel(string team,int slot)
{
    var bot=new Player("Maker",team,slot:slot);
    bot.Respawn(world);
    var spawn=BotPoint.At(bot);
    var targets=path.Concat(path.Reverse().Skip(1)).Append(spawn);
    var legs=new List<object>();
    using var buffer=new MemoryStream();
    using var writer=new BinaryWriter(buffer);
    foreach(var target in targets)
    {
        int calls=0,t=0,start=bot.WallContactSequence;
        var route=new BotRoute();
        for(;t<7200;t++){
            var now=TimeSpan.FromSeconds(t*dt);
            if(t%24==0&&route.NeedsPlan(now,target)){
                route.Plan(nav,BotPoint.At(bot),target,new HashSet<int>(),now);
                calls++;
            }
            route.Steer(bot,nav,now,null);
            bot.Move(dt,world);
            if(!world.CanOccupy(bot.X,bot.Z)||!bot.Grounded)throw new Exception("Invalid bot position");
            writer.Write(bot.X);writer.Write(bot.Y);writer.Write(bot.Z);writer.Write(bot.Yaw);
            writer.Write(route.Cursor);writer.Write(bot.WallContactSequence);
            if(route.Arrived)break;
        }
        var pos=BotPoint.At(bot);
        Check(route.Arrived,$"Stalled bot {team}{slot} at {pos}, target {target}");
        var cell=nav.Point(route.Cells[^1]);
        double miss=pos.Distance(target);
        Check(miss<.5 && pos.Distance(cell)<.0751,$"Missed {target} from {pos}, cell {cell}");
        legs.Add(new {target,pos,cell,miss,calls,ticks=t+1,contacts=bot.WallContactSequence-start});
    }
    seats.Add(new {team,slot=slot+1,spawn,legs,trace=Convert.ToHexStringLower(SHA256.HashData(buffer.ToArray()))});
}

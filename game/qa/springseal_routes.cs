// Native approaches to Shelf 18. No staging of positions or changes to the map.
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

if (args is not [var game,var dir,var phase]) throw new ArgumentException("Publication ledgers phase");
var serverSha256=RoomDamageReplay.ServerHash(game);
var world=new WorldCatalog(Path.Combine(game,"wwwroot")).Get("salt-archive");
var shelf=world.Blocks[18];
var mesh=await BotNavigationMesh.Load(world);
var east=shelf.X+shelf.W/2;
var width=Arena.PlayerRadius;
const double dt=1d/60;
var points=new (string id,BotPoint feet,double yaw)[]{
    ("south-wide",new(30.5,-9.45),0),
    ("south",new(30.5,-7.35),0),
    ("south-turn",new(33.8,-7.35),0),
    ("east",new(33.8,-6.15),-Math.PI/2),
    ("east-wide",new(34.8,-6.15),-Math.PI/2),
    ("north-turn",new(33.8,-4.9),0),
    ("north",new(30.5,-4.9),Math.PI),
    ("north-wide",new(30.5,-2.85),Math.PI)
};
var people=new List<object>();
var bots=new List<object>();
var rays=new List<object>();
static void Check(bool ok,string context){if(!ok)throw new InvalidDataException(context);}
static string Hash(MemoryStream data)=>Convert.ToHexStringLower(SHA256.HashData(data.ToArray()));
Check(Math.Abs(east-32.287)<1e-7&&shelf.H==1.85&&width==.45,"Unexpected shelf geometry");
foreach(string team in new[]{"cyan","amber"}){
    foreach(bool low in new[]{false,true})Traverse(team,low);
    for(int seat=0;seat<8;seat++)Travel(team,seat);
}
var report=new{world.MapRevision,serverSha256,tickRate=60,shelf,width,east,people,bots,rays};
File.WriteAllText(Path.Combine(dir,phase+"-shelf.json"),JsonSerializer.Serialize(report,new JsonSerializerOptions(JsonSerializerDefaults.Web)));
Console.WriteLine($"Access verified: {people.Count} walks, {bots.Count} bots, {rays.Count} reciprocal and edge rays.");

void Traverse(string team,bool low){
    var p=new Player("Reader",team,slot:7);
    p.Respawn(world);
    var spawn=BotPoint.At(p);
    var chain=team=="cyan"?points:points.Reverse().ToArray();
    var visits=new List<object>();
    var legs=new List<object>();
    using var ms=new MemoryStream();
    using var writer=new BinaryWriter(ms);
    void Walk(BotPoint goal){
        int t=0;
        double min=double.MaxValue;
        while(BotPoint.At(p).Distance(goal)>.002){
            Check(++t<1300,$"Blocked {team} low={low} at {BotPoint.At(p)} to {goal}");
            p.SetMovementInput(Math.Min(1,BotPoint.At(p).Distance(goal)),0,Math.Atan2(goal.X-p.X,goal.Z-p.Z),low,false);
            p.Move(dt,world);
            Check(p.Grounded&&p.Y==0&&p.Crouching==low&&world.CanOccupy(p.X,p.Z)&&p.WallContactSequence==0,
                  $"Contact at {BotPoint.At(p)}");
            var x=Math.Max(0,Math.Abs(p.X-shelf.X)-shelf.W/2-width);
            var z=Math.Max(0,Math.Abs(p.Z-shelf.Z)-shelf.D/2-width);
            min=Math.Min(min,double.Hypot(x,z));
            writer.Write(p.X);writer.Write(p.Y);writer.Write(p.Z);writer.Write(p.Yaw);
        }
        legs.Add(new{goal,feet=BotPoint.At(p),ticks=t,minGap=min});
    }
    var side=new BotPoint(34.8,spawn.Z);
    var join=new BotPoint(34.8,chain[0].feet.Z);
    Walk(side); Walk(join);
    foreach(var (id,target,yaw) in chain.Concat(chain.Reverse().Skip(1))){
        Walk(target);
        if(id.EndsWith("turn"))continue;
        Check(world.CanOccupy(target.X,target.Z),"Invalid camera");
        var (dx,dz)=Math.SinCos(yaw);
        var at=world.TracePulse(p.X,p.TorsoHeight,p.Z,dx,dz,0,12);
        var expected=Arena.PulseBlockEntry(p.X,p.Z,dx,dz,12,shelf);
        Check(expected.HasValue&&at.HasValue&&Math.Abs(at.Value.Distance-expected.Value)<1e-8,"Wrong first solid");
        visits.Add(new{id,target,feet=BotPoint.At(p),yaw,p.TorsoHeight,contact=at});
    }
    Walk(join); Walk(side); Walk(spawn);
    foreach(bool reverse in new[]{false,true})
    foreach(double x in new[]{30.5,east-.001,east+.001,east+width-.001,east+width+.001,33.8}){
        double z=reverse?-2.85:-9.45;
        var hit=world.TracePulse(x,p.TorsoHeight,z,0,reverse?-1:1,0,6.60);
        bool canPass=world.CanOccupy(x,shelf.Z);
        Check(hit.HasValue==(x<east)&&canPass==(x>east+width),"Incorrect eastern boundary");
        rays.Add(new{team,low,x,z,p.TorsoHeight,hit,canPass});
    }
    people.Add(new{team,low,seat=8,spawn,legs,visits,p.WallContactSequence,trace=Hash(ms)});
}

void Travel(string team,int seat){
    var p=new Player("Archivist",team,slot:seat);
    p.Respawn(world);
    var spawn=BotPoint.At(p);
    var chain=(team=="cyan"?points:points.Reverse()).Select(q=>q.feet).ToArray();
    var legs=new List<object>();
    var redirects=new List<object>();
    using var ms=new MemoryStream();
    using var writer=new BinaryWriter(ms);
    foreach(var target in chain.Concat(chain.Reverse().Skip(1)).Append(spawn)){
        var route=new BotRoute();
        int t=0,plans=0,contacts=p.WallContactSequence;
        for(;t<3600;t++){
            var now=TimeSpan.FromSeconds(t*dt);
            if(t%24==0&&route.NeedsPlan(now,target)){
                route.Plan(mesh,BotPoint.At(p),target,new HashSet<int>(),now);
                plans++;
                if(plans>1)redirects.Add(new {kind="replan",tick=t+1,feet=BotPoint.At(p),target});
            }
            var start=BotPoint.At(p);
            var before=p.WallContactSequence;
            route.Steer(p,mesh,now,null);
            p.Move(dt,world);
            if(p.WallContactSequence!=before){
                var closest=world.Blocks.Select((b,i)=>new{
                    index=i,block=b,
                    gap=double.Hypot(Math.Max(0,Math.Abs(p.X-b.X)-b.W/2-width),
                                     Math.Max(0,Math.Abs(p.Z-b.Z)-b.D/2-width))
                }).OrderBy(e=>e.gap).First();
                redirects.Add(new {kind="touch",tick=t+1,start,feet=BotPoint.At(p),p.Yaw,route.Cursor,
                    next=mesh.Point(route.Cells[route.Cursor]),target,closest});
            }
            Check(p.Grounded&&world.CanOccupy(p.X,p.Z),"Bot footing");
            writer.Write(p.X);writer.Write(p.Y);writer.Write(p.Z);writer.Write(p.Yaw);
            writer.Write(route.Cursor); writer.Write(p.WallContactSequence);
            if(route.Arrived)break;
        }
        var feet=BotPoint.At(p);
        Check(route.Arrived&&feet.Distance(target)<.5,$"Missed order {team} {seat} {target} at {feet}");
        legs.Add(new{target,feet,ticks=t+1,plans,contacts=p.WallContactSequence-contacts});
    }
    bots.Add(new{team,seat=seat+1,spawn,legs,redirects,trace=Hash(ms)});
}

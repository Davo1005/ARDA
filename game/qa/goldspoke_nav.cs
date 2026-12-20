using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

if(args is not [var game,var output,var mode] || mode is not ("normal" or "parallel"))
    throw new ArgumentException("Expected publication, report and normal/parallel test");
static string Hash(string file) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(file)));
var server=Hash(Path.Combine(game,"PrismYard.Server.dll"));
if(server!=Hash(typeof(Player).Assembly.Location)) throw new InvalidDataException("Different server");
var world=new WorldCatalog(Path.Combine(game,"wwwroot")).Get("montreal");
var mesh=await BotNavigationMesh.Load(world);
var trials=new List<object>();
const double dt=1.0/60;
var busy=new HashSet<int>();
foreach(var team in new[]{"cyan","amber"})
for(int seat=0;seat<8;seat++)
{
    var bot=new Player("East lane",team,slot:seat);
    bot.Respawn(world);
    var approach=new BotRoute();
    approach.Plan(mesh,BotPoint.At(bot),new(17.47,-14.05),busy,TimeSpan.Zero);
    for(int tick=0;tick<7200&&!approach.Arrived;tick++)
    {
        approach.Steer(bot,mesh,TimeSpan.FromSeconds(tick/60d),null);
        bot.Move(dt,world);
    }
    if(!approach.Arrived) throw new InvalidDataException("East stop");
    var from=BotPoint.At(bot);
    var exit=new BotRoute();
    exit.Plan(mesh,from,new(17.475,-8),busy,TimeSpan.Zero);
    var points=exit.Cells.Select(mesh.Point).ToArray();
    int last=1;
    while(last+1<points.Length && exit.Cells[last+1]-exit.Cells[last]==exit.Cells[1]-exit.Cells[0])last++;
    var end=points[last];
    var direct=mesh.CanWalk(from,end);
    var first=mesh.CanWalk(from,points[1]);
    // A diagnostic for the east deck, never used by the ordinary replays.
    // Hold lateral position along a verified line, staying within arrival
    // tolerance of the planned cell. The final target is unchanged.
    var parallel=end with { X=from.X };
    var parallelClear=parallel.Distance(end)<.075 && mesh.CanWalk(from,parallel)
                      && mesh.CanWalk(parallel,end) && mesh.CanWalk(parallel,points[last+1]);
    var offset=from.Distance(points[0]);
    var steps=Math.Max(1,(int)Math.Ceiling(from.Distance(end)/.23));
    double wantX=double.Lerp(from.X,end.X,1d/steps);
    double wantZ=double.Lerp(from.Z,end.Z,1d/steps);
    double wx=Arena.SweepPlayerAxis(from.X,wantX,from.Z,true,world,bot.Y);
    double sx=world.SweepGround(from.X,wx,from.Z,true,bot.Y,out bool drop);
    var trace=new List<object>();
    int contacts=bot.WallContactSequence,at=0;
    for(;at<7200;at++)
    {
        exit.Steer(bot,mesh,TimeSpan.FromSeconds(at/60d),null);
        if(mode=="parallel" && !direct && parallelClear && exit.Cursor<=last)
        {
            var speed=Math.Clamp(BotPoint.At(bot).Distance(parallel)/.95,.15,1);
            bot.SetInput(speed,0,Math.Atan2(parallel.X-bot.X,parallel.Z-bot.Z));
        }
        bot.Move(dt,world);
        if(!world.CanOccupy(bot.X,bot.Z)||!bot.Grounded)throw new InvalidDataException("Invalid exit step");
        trace.Add(new{tick=at,exit.Cursor,bot.X,bot.Z,bot.Y,bot.Yaw,contacts=bot.WallContactSequence-contacts});
        if(exit.Arrived)break;
    }
    if(!exit.Arrived)throw new InvalidDataException("East exit");
    trials.Add(new{team,slot=seat+1,from,offset,anchor=points[0],next=points[1],last,end,direct,first,parallelClear,
        steps,wantX,wantZ,wx,sx,drop,at,contacts=bot.WallContactSequence-contacts,trace});
}
File.WriteAllText(output,JsonSerializer.Serialize(new{server,world.MapRevision,mode,trials},new JsonSerializerOptions(JsonSerializerDefaults.Web)));

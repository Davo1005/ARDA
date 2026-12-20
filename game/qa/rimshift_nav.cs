using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

if(args is not [var game, var file])throw new ArgumentException("Publication and output");
static string Hash(string p)=>Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(p)));
var server=Hash(Path.Combine(game,"PrismYard.Server.dll"));
if(server!=Hash(typeof(Player).Assembly.Location))throw new Exception("Different assembly");
var root=Path.Combine(game,"wwwroot");
var live=new WorldCatalog(root).Get("montreal");
var trials=new List<object>();
foreach(bool swap in new[]{false,true})
{
    BotPoint Point(double x,double z)=>swap?new(z,x):new(x,z);
    var blocks=live.Blocks.Select(b=>swap?new ArenaBlock(b.Z,b.X,b.D,b.W,b.H):b).ToArray();
    var deck=live.WalkSurfaces.Select(s=>swap
        ?new WalkSurface(s.Z,s.X,s.Depth,s.Width,s.Axis=="x"?"z":"x",s.StartY,s.EndY):s).ToArray();
    var origins=new[]{Point(17.263,-14),Point(17.274,-14),Point(17.263,-12.8),Point(17.274,-12.8)};
    var starts=origins.Select(p=>new WorldSpawn(p.X,p.Z,0)).ToArray();
    var world=new WorldDefinition(root,live.Key,live.Name,live.MapId,live.HalfSize,blocks,starts,starts,null,deck);
    var mesh=await BotNavigationMesh.Load(world);
    foreach(int hz in new[]{20,60})
    foreach(int mm in new[]{63,74})
    foreach(string mode in new[]{"forward","reverse","moving","pivot",
        "busyFirst","busyMid","busyEnd","busyBoth","otherSide","released","pillar","short",
        "south","southHeld","southRelease","busyRoot","busyTurn","southTurn"})
    {
        bool south=mode.StartsWith("south",StringComparison.Ordinal);
        var bot=new Player("Retarget","cyan",slot:(mm==63?0:1)+(south?2:0));
        bot.Respawn(world);
        bot.SetInput(1,0,swap?0:Math.PI/2);
        bot.Move(.005,world);
        var from=BotPoint.At(bot);
        var route=new BotRoute();
        var busy=new HashSet<int>();
        var oldGoal=south?Point(16.4,-18):Point(17.475,-8);
        route.Plan(mesh,from,oldGoal,busy,TimeSpan.Zero);
        var lane=route.Cells.ToArray();
        int Cell(double z)
        {
            double origin=swap?mesh.Point(lane[0]).X:mesh.Point(lane[0]).Z;
            int cell=lane[0]+(int)Math.Round((z-origin)/.4)*
                (south?-1:1)*(lane[1]-lane[0]);
            if(mesh.Point(cell).Distance(Point(17.2,z))>=1e-8)throw new Exception("Fixture cell");
            return cell;
        }
        // The room uses future cells of teammates, not solid actors.
        switch(mode)
        {
            case "busyRoot":busy.Add(Cell(-11.6));break;
            case "busyTurn":busy.Add(Cell(-9.6));break;
            case "southTurn":busy.Add(Cell(-17.2));break;
            case "busyFirst":busy.Add(Cell(-11.2));break;
            case "busyMid":case "released":busy.Add(Cell(-10.8));break;
            case "busyEnd":busy.Add(Cell(-10));break;
            case "busyBoth":busy.Add(Cell(-10.8));busy.Add(Cell(-12.4));break;
            case "otherSide":busy.Add(Cell(-13.2));break;
            case "southHeld":case "southRelease":busy.Add(Cell(-16));break;
        }
        BotPoint Desired(int tick)
        {
            if(mode=="pillar")return Point(19,-2);
            if(mode=="short")return Point(17.2,-10.8);
            if(south)return Point(17.2,-20);
            if(mode=="reverse"||mode=="pivot"&&tick>=.75*hz)return Point(17.2,-18);
            if(mode=="moving"){
                if(tick>=1.1*hz)return Point(17.2,-4);
                if(tick>=.75*hz)return Point(17.6,-5.6);
            }
            return Point(17.6,-6.8);
        }
        int t=0,wall=bot.WallContactSequence,attempt=-1,early=0;
        double worst=0,transverse=0;
        var calls=new List<object>();
        var start=from;
        var contacts=new List<object>();
        var last=Desired(30*hz);
        var lastCall=oldGoal;
        bool onTime=true;
        using var bytes=new MemoryStream();
        using var writer=new BinaryWriter(bytes);
        for(;t<15*hz;t++)
        {
            var now=TimeSpan.FromSeconds((double)t/hz);
            var wish=Desired(t);
            var feet=BotPoint.At(bot);
            if(t==hz/2)start=feet;
            if(t>=hz/2&&route.NeedsPlan(now,wish))
            {
                if(calls.Count>=5)break;
                if(mode is ("released" or "southRelease")&&calls.Count>0)busy.Clear();
                if(attempt!=-1 && t-attempt < hz*.4)onTime=false;
                attempt=t;
                lastCall=wish;
                route.Plan(mesh,feet,wish,busy,now);
                var cells=route.Cells.ToArray();
                var points=cells.Select(mesh.Point).ToArray();
                calls.Add(new{tick=t,feet,wish,busy=busy.Select(mesh.Point).ToArray(),
                    planned=points,count=cells.Length,busyInPlan=cells.Count(busy.Contains),
                    lastCell=points.Length>0?(BotPoint?)points[^1]:null});
            }
            var yaw=Math.Sin((double)t/hz*6)*Math.PI;
            route.Steer(bot,mesh,now,yaw);
            bot.Move(1d/hz,world);
            if(bot.Yaw!=yaw||!bot.Grounded||!world.CanOccupy(bot.X,bot.Z))throw new Exception("Unsafe pose");
            var next=BotPoint.At(bot);
            if(next.Distance(feet)*hz>6.000001)throw new Exception("Speed");
            worst=Math.Max(worst,next.Distance(feet)*hz);
            var depth=swap?bot.X:bot.Z;
            if(depth > -17 && depth < -10)
                transverse=Math.Max(transverse,Math.Abs((swap?bot.Z:bot.X)-17.2));
            while(bot.WallContactSequence>wall){
                contacts.Add(new{tick=t,before=feet,after=next});
                wall++;
            }
            writer.Write(bot.X);writer.Write(bot.Y);writer.Write(bot.Z);writer.Write(bot.Yaw);
            writer.Write(route.Cursor);writer.Write(bot.WallContactSequence);
            if(route.Arrived){
                if(lastCall==last)break;
                early++;
            }
            if(calls.Count==5&&route.Cells.Count==0)break;
        }
        var final=BotPoint.At(bot);
        var anchor=route.Cells.Count>0?(BotPoint?)mesh.Point(route.Cells[^1]):null;
        trials.Add(new {axis=swap?"x":"z",hz,mm,mode,start,oldGoal,t,calls,onTime,contacts,early,worst,transverse,
            final,goal=last,goalLegal=world.CanOccupy(last.X,last.Z),anchor,route.Arrived,
            anchorDistance=anchor?.Distance(final),distance=last.Distance(final),
            atRequested=route.Arrived&&last.Distance(final)<BotRoute.ArrivalRadius,
            trace=Convert.ToHexStringLower(SHA256.HashData(bytes.ToArray()))});
    }
}
File.WriteAllText(file,JsonSerializer.Serialize(new{server,trials},new JsonSerializerOptions(JsonSerializerDefaults.Web)));
Console.WriteLine($"{trials.Count} requests on both exposed deck edges");

using System.Reflection;
using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

// Extra east-deck perturbations. The other runner retains the original
// Spokeguard grid, real seats and controls without these overrides.
if(args is not [var game,var file])throw new ArgumentException("publication, output");
static string Hash(string path)=>Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
string server=Hash(Path.Combine(game,"PrismYard.Server.dll"));
if(server!=Hash(typeof(Player).Assembly.Location))throw new Exception("Incorrect assembly");
var root=Path.Combine(game,"wwwroot");
var live=new WorldCatalog(root).Get("montreal");
var trials=new List<object>();
var free=new HashSet<int>();
var flags=BindingFlags.Instance|BindingFlags.NonPublic;
var front=typeof(Player).GetField("forward",flags)!;
var strafe=typeof(Player).GetField("strafe",flags)!;
foreach(bool swap in new[]{false,true})
{
    BotPoint Point(double x,double z)=>swap?new(z,x):new(x,z);
    var blocks=live.Blocks.Select(b=>swap?new ArenaBlock(b.Z,b.X,b.D,b.W,b.H):b).ToArray();
    var floor=live.WalkSurfaces.Select(s=>swap
        ?new WalkSurface(s.Z,s.X,s.Depth,s.Width,s.Axis=="x"?"z":"x",s.StartY,s.EndY):s).ToArray();
    int[] offsets=[-54,0,5,47,63,74];
    var starts=offsets.Select(mm=>Point(17.2+mm/1000d,-14)).Select(p=>new WorldSpawn(p.X,p.Z,0)).ToArray();
    var world=new WorldDefinition(root,live.Key,live.Name,live.MapId,live.HalfSize,blocks,starts,starts,null,floor);
    var mesh=await BotNavigationMesh.Load(world);
    foreach(int hz in new[]{20,60})
    foreach(int mm in offsets)
    foreach(int impulse in new[]{0,1})
    foreach(string mode in new[]{"crouched","outward","backward","retarget","fresh","twoTurns","hold","lateral"})
    {
        // A separate diagnostic for the two outermost outward starts. Try
        // a new route without discarding the current one on an empty plan.
        bool follow=mode is "hold" or "lateral";
        if(follow && (impulse!=1 || mm<63))continue;
        var bot=new Player("Offset","cyan",slot:Array.IndexOf(offsets,mm));
        bot.Respawn(world);
        if(impulse!=0){
            bot.SetInput(1,0,swap?0:Math.PI/2);
            bot.Move(.005,world);
        }
        var start=BotPoint.At(bot);
        var route=new BotRoute();
        route.Plan(mesh,start,Point(17.475,-8),free,TimeSpan.Zero);
        int contact=bot.WallContactSequence,t=0,turn=-1,first=-1;
        int[] plan=route.Cells.ToArray(),second=[];
        double worst=0,displaced=0;
        var target=Point(17.6,-6.8);
        int retries=0;
        var attempts=new List<object>();
        void RecordAttempt(int tick,BotRoute tested)
        {
            var feet=BotPoint.At(bot);
            var nearest=plan.Select(mesh.Point).MinBy(p=>p.Distance(feet));
            attempts.Add(new {tick,feet,nearest,distance=feet.Distance(nearest),
                reached=feet.Distance(nearest)<BotRoute.ArrivalRadius,
                forward=mesh.CanWalk(feet,nearest),reverse=mesh.CanWalk(nearest,feet),
                lateral=mesh.CanWalk(feet,swap?feet with {Z=nearest.Z}:feet with {X=nearest.X}),
                count=tested.Cells.Count});
        }
        var correction=BotPoint.At(bot);
        using var stream=new MemoryStream();
        using var writer=new BinaryWriter(stream);
        for(;t<15*hz;t++)
        {
            var now=TimeSpan.FromSeconds((double)t/hz);
            if(t==hz/2)
            {
                correction=BotPoint.At(bot);
                if(mode=="outward")bot.MoveByDevice(swap?0:Math.PI/2,.035,world);
                if(mode=="backward")bot.MoveByDevice(swap?-Math.PI/2:Math.PI,.2,world);
                displaced=correction.Distance(BotPoint.At(bot));
                if(mode is "retarget" or "fresh")
                {
                    if(!route.NeedsPlan(now,target))throw new Exception("Retarget too early");
                    if(mode=="fresh")route=new BotRoute();
                    route.Plan(mesh,correction,target,free,now);
                    RecordAttempt(t,route);
                    second=route.Cells.ToArray();
                }
            }
            if(t>hz/2 && mode is ("retarget" or "fresh") && retries<4 && route.NeedsPlan(now,target))
            {
                retries++;
                route.Plan(mesh,BotPoint.At(bot),target,free,now);
                RecordAttempt(t,route);
            }
            if(follow&&t>=hz/2&&second.Length==0)
            {
                var alternate=new BotRoute();
                alternate.Plan(mesh,BotPoint.At(bot),target,free,now);
                RecordAttempt(t,alternate);
                var feet=BotPoint.At(bot);
                var nearest=plan.Select(mesh.Point).MinBy(p=>p.Distance(feet));
                var lateral=swap?feet with {Z=nearest.Z}:feet with {X=nearest.X};
                if(alternate.Cells.Count>0&&(mode=="hold"||mesh.CanWalk(feet,lateral)))
                {
                    route=alternate;
                    second=route.Cells.ToArray();
                }
            }
            var before=BotPoint.At(bot);
            double yaw=Math.Sin((double)t/hz*6)*Math.PI;
            route.Steer(bot,mesh,now,yaw);
            // Reapply exactly the chosen movement input with player crouch.
            // Real bots use SetInput, so only this extra stress case slows.
            if(mode=="crouched")bot.SetMovementInput((double)front.GetValue(bot)!,
                (double)strafe.GetValue(bot)!,bot.Yaw,true,false);
            if(bot.Yaw!=yaw)throw new Exception("Changed facing");
            if(turn<0&&route.Cursor==route.Cells.Count-1)turn=t;
            bot.Move(1d/hz,world);
            worst=Math.Max(worst,before.Distance(BotPoint.At(bot))*hz/bot.StanceSpeedScale);
            if(!bot.Grounded||!world.CanOccupy(bot.X,bot.Z))throw new Exception("Invalid feet");
            writer.Write(bot.X);writer.Write(bot.Y);writer.Write(bot.Z);writer.Write(bot.Yaw);
            writer.Write(route.Cursor);writer.Write(bot.WallContactSequence);
            if(route.Cells.Count==0 && (mode is not ("retarget" or "fresh")||retries>=4))break;
            if(!route.Arrived)continue;
            if(mode!="twoTurns"||first!=-1)break;
            first=t;
            route.Plan(mesh,BotPoint.At(bot),Point(17.2,-2),free,now);
            second=route.Cells.ToArray();
        }
        trials.Add(new{axis=swap?"x":"z",hz,mm,impulse,mode,start,plan,second,turn,t,first,
            correction,displaced,worst,retries,attempts,arrived=route.Arrived,contacts=bot.WallContactSequence-contact,
            trace=Convert.ToHexStringLower(SHA256.HashData(stream.ToArray()))});
    }
}
File.WriteAllText(file,JsonSerializer.Serialize(new{server,trials}));
Console.WriteLine($"{trials.Count} perturbation controls");

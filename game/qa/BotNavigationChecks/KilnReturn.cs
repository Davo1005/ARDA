using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class KilnReturn
{
    private static readonly BotPoint Furnaces = new(-7.737,-21.591), Queue = new(.077,7.155), Trolley = new(8,26.9);
    private static BotPoint Point(JsonElement item) => new(item.GetProperty("x").GetDouble(),item.GetProperty("z").GetDouble());
    private static double Round(double value) => Math.Round(value,4);

    private static BotPoint[] Archived(JsonElement points) => points.EnumerateArray()
        .Select(p => new BotPoint(p[0].GetDouble(),p[1].GetDouble())).ToArray();

    private static string ArchiveRoot(string publication)
    {
        foreach (var start in new[]{Directory.GetCurrentDirectory(),Path.GetFullPath(publication)})
            for (var dir = new DirectoryInfo(start); dir != null; dir = dir.Parent)
                if (File.Exists(Path.Combine(dir.FullName,"game","work","full-game","checks","CityDistrictRoutes","place-routes.json")))
                    return dir.FullName;
        throw new DirectoryNotFoundException("Run from the ARDA checkout to load the signed route fixtures.");
    }

    internal static async Task Write(string publication, string output)
    {
        static string Hash(string path) => Convert.ToHexStringLower(SHA256.HashData(File.ReadAllBytes(path)));
        var server = Hash(Path.Combine(publication,"PrismYard.Server.dll"));
        if (server != Hash(typeof(Player).Assembly.Location)) throw new InvalidDataException("Load the selected publication's server DLL.");
        var web = Path.Combine(publication,"wwwroot");
        var file = Path.Combine(web,"assets","maps","kiln-arcade.json");
        using var map = JsonDocument.Parse(File.ReadAllBytes(file));
        var root = ArchiveRoot(publication);
        var fixtures = Path.Combine(root,"game","work","full-game","checks","CityDistrictRoutes");
        var placeFile = Path.Combine(fixtures,"place-routes.json");
        using var places = JsonDocument.Parse(File.ReadAllBytes(placeFile));
        var studyFile=Path.Combine(root,"game","verification","arda-worlds","kiln-mosaic-setters-workshop","route-study.json");
        using var study=JsonDocument.Parse(File.ReadAllBytes(studyFile));
        var continuations=study.RootElement.GetProperty("continuations");
        var world = new WorldCatalog(web).Get("kiln-arcade");
        var mesh = await BotNavigationMesh.Load(world);
        var trips = new List<object>();
        var protections = new List<object>();
        var doorReturns = new List<object>();
        foreach (var crouch in new[]{false,true})
            protections.Add(ProtectedSeats(world,mesh,crouch));
        var bots = new List<object>();
        foreach (var team in new[]{"cyan","amber"})
        {
            foreach (var crouch in new[]{false,true}) trips.Add(Trip(world,mesh,map.RootElement,places.RootElement,continuations,team,crouch));
            foreach (var crouch in new[]{false,true})
                for (int seat=0;seat<8;seat++)
                    doorReturns.Add(SeatDoors(world,mesh,map.RootElement,team,seat,crouch));
            bots.Add(BotTurns(world,mesh,team));
        }
        var report = new { world = world.Key, revision = world.MapRevision, serverSha256 = server, mapSha256 = Hash(file), archiveSha256 = new { places=Hash(placeFile),workshop=Hash(studyFile) }, tickRate = 60, protections, doorReturns, trips, bots };
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
        File.WriteAllText(output,JsonSerializer.Serialize(report,new JsonSerializerOptions(JsonSerializerDefaults.Web){WriteIndented=true})+"\n");
        Console.WriteLine("Kiln Arcade: four native team/stance circuits and two released bot turn circuits passed.");
    }

    private static object ProtectedSeats(WorldDefinition world,BotNavigationMesh mesh,bool crouch)
    {
        var directed=new List<object>();
        var lines=new HashSet<(int cyan,int amber)>();
        var hits=new HashSet<(int cyan,int amber)>();
        foreach (var team in new[]{"cyan","amber"})
        for(int i=0;i<8;i++)
        for(int j=0;j<8;j++)
        {
            var other=team=="cyan" ? "amber" : "cyan";
            var shooter=new Player("Seat observer",team,slot:i);
            var target=new Player("Opposing seat",other,slot:j);
            shooter.Respawn(world); target.Respawn(world);
            var yaw=Math.Atan2(target.X-shooter.X,target.Z-shooter.Z);
            shooter.SetMovementInput(0,0,yaw,crouch,false);
            target.SetMovementInput(0,0,yaw+Math.PI,crouch,false);
            shooter.Move(1d/60,world); target.Move(1d/60,world);
            var visible=mesh.Visible(BotPoint.At(shooter),BotPoint.At(target),shooter.TorsoY,target.TorsoY);
            var pulse=world.PulseReaches(shooter,target);
            (int cyan,int amber) pair=team=="cyan" ? (i,j) : (j,i);
            if ((visible || pulse) && !(pair.cyan==0 && pair.amber is 0 or 7))
                throw new InvalidDataException($"New exposure between cyan {pair.cyan} and amber {pair.amber}.");
            if(pair.cyan==0 && pair.amber is 0 or 7)
            {
                var origin=team=="cyan"?shooter.X:target.X;
                if(origin is 0 or 2.25 && (visible!=(origin==0) || pulse!=(origin==0)))
                    throw new InvalidDataException($"Changed benchmark line for cyan 0 at x={origin} versus amber {pair.amber}.");
            }
            if(visible)lines.Add(pair);
            if(pulse)hits.Add(pair);
            directed.Add(new {team,slot=i,other,opponentSlot=j,spawn=BotPoint.At(shooter),visible,pulse});
        }
        return new {crouch,zeroBasedSeats=true,directPairs=lines.Count,pulsePairs=hits.Count,directed};
    }

    private static object SeatDoors(WorldDefinition world,BotNavigationMesh mesh,JsonElement map,string team,int slot,bool crouch)
    {
        var visitor=new Player("Door return",team,slot:slot);
        visitor.Respawn(world);
        var spawn=BotPoint.At(visitor);
        var walker=new PublishedRouteWalker(world,mesh,visitor,crouch);
        var spineEntry=new BotPoint(0,team=="cyan"?-16:16);
        // The first seat needs a direct approach to its original hall mouth even
        // if its spawn moves sideways. Other seats can route around their cover.
        walker.Walk(spineEntry,approach:slot!=0);
        var reachedSpine=BotPoint.At(visitor);
        walker.Walk(spawn,approach:slot!=0);
        var spineReturn=new {spineEntry,reachedSpine,joinMetres=Round(spawn.Distance(spineEntry)),
            returnError=Round(BotPoint.At(visitor).Distance(spawn)),direct=slot==0};
        var doors=new List<object>();
        foreach (var door in map.GetProperty("doors").EnumerateArray())
        {
            var centre=Point(door);
            var alongX=door.GetProperty("axis").GetString()=="z";
            var direction=team=="cyan" ? 1d : -1d;
            var dx=alongX ? direction*.75 : 0;
            var dz=alongX ? 0 : direction*.75;
            var entry=new BotPoint(centre.X-dx,centre.Z-dz);
            var exit=new BotPoint(centre.X+dx,centre.Z+dz);
            walker.Walk(entry,approach:true);
            walker.Walk(centre); walker.Walk(exit);
            var opposite=BotPoint.At(visitor);
            walker.Walk(centre); walker.Walk(entry);
            walker.Walk(spawn,approach:true);
            doors.Add(new {id=door.GetProperty("id").GetString(),entry,opposite,returnError=Round(BotPoint.At(visitor).Distance(spawn))});
        }
        return new {team,slot=slot+1,crouch,spawn,spineReturn,doors,walker.Ticks,walker.Replans};
    }

    private static object Trip(WorldDefinition world, BotNavigationMesh mesh, JsonElement map, JsonElement places, JsonElement continuations,
        string team, bool crouch)
    {
        var player = new Player("Kiln walk",team);
        player.Respawn(world);
        var spawn = BotPoint.At(player);
        var walker = new PublishedRouteWalker(world,mesh,player,crouch);
        var cover = world.Frontline!.Cover;
        var visits = new[] {
            walker.Inspect("Assembly arm",new(.167,11.384),cover[1]),
            walker.Inspect("Casting queue",Queue,cover[1]),
            walker.Inspect("Aid station",new(-6.204,-14.067),cover[0]),
            walker.Inspect("Night furnaces",Furnaces,cover[0]),
            walker.Inspect("Casting trolley",Trolley,cover[5]) };

        var routes = new List<object>();
        void BothWays(string name, params BotPoint[] points)
        {
            foreach (var reverse in new[]{false,true})
            {
                var path = reverse ? points.Reverse().ToArray() : points;
                walker.Walk(path[0],approach:true);
                var start = walker.Ticks;
                var distance = walker.Metres;
                foreach (var p in path.Skip(1)) walker.Walk(p);
                routes.Add(new { name, reverse, start = path[0], end = path[^1], stops = path.Length,
                    metres = Round(walker.Metres-distance), ticks = walker.Ticks-start });
            }
        }
        var spine=map.GetProperty("route").EnumerateArray().Select(Point).ToArray();
        if(!spine.SequenceEqual(new[]{-16,-12,-6,0,6,12,16}.Select(z=>new BotPoint(0,z))))
            throw new InvalidDataException("The seven authored centreline waypoints changed.");
        var spineChecks=new List<object>();
        foreach(var reverse in new[]{false,true})
        {
            var path=reverse ? spine.Reverse().ToArray() : spine;
            walker.Walk(path[0],approach:true);
            var ticks=0;
            double maxSideways=0,metres=0;
            var stops=new List<object>{new {at=BotPoint.At(player),ticks}};
            foreach(var point in path.Skip(1))
            {
                while(Math.Abs(player.Z-point.Z)>.002)
                {
                    if(++ticks>12000)throw new InvalidDataException($"Centreline stalled at {BotPoint.At(player)}.");
                    var before=BotPoint.At(player);
                    var dz=point.Z-player.Z;
                    player.SetMovementInput(Math.Min(1,Math.Abs(dz)),0,dz>0?0:Math.PI,crouch,false);
                    player.Move(1d/60,world);
                    metres+=before.Distance(BotPoint.At(player));
                    maxSideways=Math.Max(maxSideways,Math.Abs(player.X));
                    if(maxSideways>.0021 || Math.Abs(player.Y)>.001 || !player.Grounded || player.Crouching!=crouch)
                        throw new InvalidDataException("The fixed-heading centreline lost its level route.");
                }
                stops.Add(new {at=BotPoint.At(player),ticks});
            }
            spineChecks.Add(new {reverse,metres=Round(metres),maxSideways=Round(maxSideways),ticks,stops});
        }
        BothWays("Foundry signal to mould queue and casting trolley",Furnaces,new(-4,-22),new(0,-16),
            new(0,-12),new(0,0),Queue,new(0,12),new(0,16),new(2.7,20),new(2.7,26.9),Trolley);
        BothWays("Glaze walk through the mosaic door",new(12,18),new(13.9,18.72),new(14,19.35),
            new(16.32,20.13),new(18.45,21.12),new(18.65,22.31),new(19.46,22.28),new(21.30,22.18),
            new(22.45,22.10),new(23.75,21.73),new(25.46,20.48),new(25.61,21.72));
        foreach (var link in continuations.EnumerateObject())
            BothWays(link.Name,Archived(link.Value));
        foreach (var route in map.GetProperty("exteriorRoutes").EnumerateArray())
            BothWays("Exterior return",route.EnumerateArray().Select(Point).ToArray());
        foreach (var fixture in places.EnumerateObject().Where(p => p.Value.TryGetProperty("city",out var city) && city.GetString()=="kiln-arcade"))
        {
            var place = fixture.Value;
            var walk = Archived(place.GetProperty("walk"));
            BothWays(fixture.Name, [..Archived(place.GetProperty(team)), ..walk]);
            if (place.TryGetProperty("reverseApproaches",out var reverse))
                BothWays(fixture.Name+" other entrance",[..Archived(reverse.GetProperty(team)),..walk.Reverse()]);
        }
        foreach (var door in map.GetProperty("doors").EnumerateArray())
        {
            var p = Point(door);
            var alongX = door.GetProperty("axis").GetString() == "z";
            var dx = alongX ? .65 : 0;
            var dz = alongX ? 0 : .65;
            BothWays(door.GetProperty("id").GetString()!,new(p.X-dx,p.Z-dz),p,new(p.X+dx,p.Z+dz));
        }
        var rooms = new List<object>();
        foreach (var room in world.Rooms)
        {
            walker.Walk(new(room.X,room.Z),approach:true);
            rooms.Add(new { room.Id, reached = BotPoint.At(player) });
        }
        var crossings = new List<object>();
        void Crossing(string name, (BotPoint point,double height)[] profile)
        {
            foreach (var reverse in new[]{false,true})
            {
                var samples = reverse ? profile.Reverse().ToArray() : profile;
                walker.Walk(samples[0].point,approach:true);
                var trace = new List<object>();
                foreach (var (point,height) in samples)
                {
                    walker.Walk(point);
                    if (Math.Abs(player.Y-height)>.002) throw new InvalidDataException($"Height on {name} at {point} was {player.Y:F3}.");
                    trace.Add(new {point,height=Round(player.Y)});
                }
                crossings.Add(new {name,reverse,trace});
            }
        }
        foreach(var x in new[]{16d,13.75,18.25})
        {
            var deck=x==16;
            var profile=new[]{(-7.875,0d),(-4.625,0),(-3.375,.575),(-2.125,1.15),(0,1.15),(2.125,1.15),(3.375,.575),(4.625,0),(7.875,0)};
            Crossing(deck?"Raised crossing":$"Flat return x={x}",profile.Select(p=>(new BotPoint(x,p.Item1),deck?p.Item2:0)).ToArray());
        }
        var sight = new List<object>();
        void Sight(string name, BotPoint a, BotPoint b, ArenaBlock? expectedBlock)
        {
            foreach (var reverse in new[] { false, true })
            {
                var start = reverse ? b : a;
                var end = reverse ? a : b;
                walker.Walk(start, approach:true);
                var pose = BotPoint.At(player);
                var length = pose.Distance(end);
                var dx = (end.X-pose.X)/length;
                var dz = (end.Z-pose.Z)/length;
                var hit = world.TracePulse(player.X,player.TorsoY,player.Z,dx,dz,0,length);
                if (expectedBlock == null ? hit.HasValue :
                    hit == null || Arena.PulseBlockEntry(player.X,player.Z,dx,dz,length,expectedBlock) is not {} face ||
                    Math.Abs(hit.Value.Distance-face) > .002)
                    throw new InvalidDataException($"Sight changed on {name}, reversed: {reverse}.");
                sight.Add(new { name, start, end, metres = Round(length), torsoY = Round(player.TorsoY),
                    hitMetres = hit.HasValue ? Round(hit.Value.Distance) : (double?)null });
            }
        }
        Sight("Over or through the raised deck",new(13.75,0),new(18.25,0),crouch?new ArenaBlock(16,0,2.25,4.25,1.15):null);
        Sight("Through all three hall doors",new(0,-16),new(0,16),null);
        Sight("Across the repaired trolley",new(5.4,19),new(5.4,26),cover[5]);
        Sight("Across the medical post",new(-8,-22.5),new(-8,-15.2),cover[0]);

        object Spark(double eye)
        {
            var from=BotPoint.At(player);
            var target=new BotPoint(-3.72,-7.78);
            var length=from.Distance(target);
            var dx=(target.X-from.X)/length;
            var dz=(target.Z-from.Z)/length;
            var slope=(8.45-eye)/length;
            // Legacy pulse cover projects upwards. For the visual signal, also
            // measure the rising camera ray against the actual wall heights.
            var pulse=world.TracePulse(from.X,eye,from.Z,dx,dz,slope,length);
            var margin=world.Blocks.Select(b=>(block:b,entry:Arena.PulseBlockEntry(from.X,from.Z,dx,dz,length,b)))
                .Where(v=>v.entry.HasValue).Min(v=>eye+v.entry!.Value*slope-v.block.H);
            if(margin<=0)throw new InvalidDataException("A wall obscures the firing-stack signal.");
            return new {from,eye,target,signalHeight=8.45,metres=Round(length),minWallClearance=Round(margin),
                pulseContactMetres=pulse is {} p ? Round(p.Distance) : (double?)null};
        }
        walker.Walk(new(-15.5,-34.5),approach:true);
        var signalSight=new[]{Spark(player.Y+1.33-player.StanceLowering),Spark(7.9)};

        object View(string name,BotPoint start,BotPoint pose,double yaw,double floor=0)
        {
            walker.Walk(start,approach:true);
            var ticks = walker.Ticks;
            walker.Walk(pose,approach:true);
            var at = BotPoint.At(player);
            var startHeight = player.Y;
            walker.Walk(new(at.X+Math.Sin(yaw),at.Z+Math.Cos(yaw)));
            var forward = at.Distance(BotPoint.At(player));
            var stepHeight = player.Y;
            if (Math.Abs(forward-1)>.003 || Math.Abs(Math.IEEERemainder(player.Yaw-yaw,2*Math.PI))>.003 ||
                Math.Abs(startHeight-floor)>.002 || Math.Abs(stepHeight-floor)>.002)
                throw new InvalidDataException($"View {name} step {forward:F4} at height {stepHeight:F4}; expected floor {floor:F3}.");
            walker.Walk(at);
            walker.Walk(start,approach:true);
            return new {name,start,pose,yaw,startHeight,stepHeight=Round(stepHeight),forwardMetres=Round(forward),
                returnError=Round(BotPoint.At(player).Distance(start)),ticks=walker.Ticks-ticks};
        }
        var views = new[]{
            View("Casting hall",Furnaces,new(2,-38),Math.Atan2(-2,28)),
            View("Firing cone rack",Furnaces,new(-3.3,-16.15),-.32098),
            View("Shift signal",Furnaces,new(-15.5,-34.5),.39),
            View("Trolley splint",Queue,new(3.55,18.7),.425),
            View("Deck lookout",Queue,new(16,0),0,1.15) };
        walker.Walk(spawn,approach:true);
        return new {team,crouch,spawn,visits,routes,rooms,crossings,spineChecks,sight,signalSight,views,walker.Replans,
            totalTicks=walker.Ticks,totalMetres=Round(walker.Metres),spawnError=Round(BotPoint.At(player).Distance(spawn))};
    }

    private static object BotTurns(WorldDefinition world,BotNavigationMesh mesh,string team)
    {
        var body=new Player("Foundry bot",team);
        body.Respawn(world);
        var turns=new List<object>();
        BotPoint[] path=[Furnaces,new(0,-16),new(0,-12),new(0,-6),new(0,0),new(0,6),Queue,new(0,12),new(0,16),
            Trolley,new(16.4,23.25),new(22.45,22.1),new(26.35,20.25),new(25.05,16.82),
            new(18.25,7.875),new(18.25,-7.875),new(16,0),new(13.75,7.875),new(13.75,-7.875),new(-12,-16),new(-12,16)];
        foreach(var goal in path.Concat(path.Reverse().Skip(1)))
        {
            var route=new BotRoute();
            var origin=BotPoint.At(body);
            int plans=0;
            for(int tick=0;;tick++)
            {
                if(tick>=7200)throw new InvalidDataException($"Bot stalled at {BotPoint.At(body)} before {goal}.");
                var now=TimeSpan.FromSeconds(tick/60d);
                if(tick%24==0 && route.NeedsPlan(now,goal)) {route.Plan(mesh,BotPoint.At(body),goal,new HashSet<int>(),now);plans++;}
                route.Steer(body,mesh,now,null);
                body.Move(1d/60,world);
                if(!world.CanOccupy(body.X,body.Z) || !body.Grounded)throw new InvalidDataException("Bot left the ground.");
                if(!route.Arrived)continue;
                var error = BotPoint.At(body).Distance(goal);
                if(error>.81)throw new InvalidDataException($"Bot missed {goal} by {error}.");
                turns.Add(new {origin,goal,plans,ticks=tick+1,error=Round(error)});
                break;
            }
        }
        return new {team,turns};
    }
}

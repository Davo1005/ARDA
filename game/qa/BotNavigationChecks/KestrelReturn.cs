using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class KestrelReturn
{
    private static readonly BotPoint Gondola = new(-10.328,-17.177), Lens = new(15.322,9.202), Cases = new(8.943,-14.907);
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
        var file = Path.Combine(web,"assets","maps","kestrel-cableway.json");
        using var map = JsonDocument.Parse(File.ReadAllBytes(file));
        var root = ArchiveRoot(publication);
        var fixtures = Path.Combine(root,"game","work","full-game","checks","CityDistrictRoutes");
        var placeFile = Path.Combine(fixtures,"place-routes.json");
        using var places = JsonDocument.Parse(File.ReadAllBytes(placeFile));
        var world = new WorldCatalog(web).Get("kestrel-cableway");
        var mesh = await BotNavigationMesh.Load(world);
        var trips = new List<object>();
        var protections = new List<object>();
        var doorReturns = new List<object>();
        foreach (var crouch in new[]{false,true})
            protections.Add(ProtectedSeats(world,mesh,crouch));
        var bots = new List<object>();
        foreach (var team in new[]{"cyan","amber"})
        {
            foreach (var crouch in new[]{false,true}) trips.Add(Trip(world,mesh,map.RootElement,places.RootElement,team,crouch));
            foreach (var crouch in new[]{false,true})
                for (int seat=0;seat<8;seat++)
                    doorReturns.Add(SeatDoors(world,mesh,map.RootElement,team,seat,crouch));
            bots.Add(BotTurns(world,mesh,team));
        }
        var report = new { world = world.Key, revision = world.MapRevision, serverSha256 = server, mapSha256 = Hash(file), archiveSha256 = new { places=Hash(placeFile) }, tickRate = 60, protections, doorReturns, trips, bots };
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
        File.WriteAllText(output,JsonSerializer.Serialize(report,new JsonSerializerOptions(JsonSerializerDefaults.Web){WriteIndented=true})+"\n");
        Console.WriteLine("Kestrel Cableway: four native team/stance circuits and two released bot turn circuits passed.");
    }

    private static object ProtectedSeats(WorldDefinition world,BotNavigationMesh mesh,bool crouch)
    {
        var matrices = new List<object>();
        foreach (var team in new[]{"cyan","amber"})
        {
            var pulses = new int[8];
            var lines = new int[8];
            var incoming = team == "cyan" ? "amber" : "cyan";
            for (int i=0;i<8;i++)
            for (int j=0;j<8;j++)
            {
                var shooter=new Player("Seat observer",team,slot:i);
                var target=new Player("Opposing seat",incoming,slot:j);
                shooter.Respawn(world); target.Respawn(world);
                var yaw=Math.Atan2(target.X-shooter.X,target.Z-shooter.Z);
                shooter.SetMovementInput(0,0,yaw,crouch,false);
                target.SetMovementInput(0,0,yaw+Math.PI,crouch,false);
                shooter.Move(1d/60,world); target.Move(1d/60,world);
                if (mesh.Visible(BotPoint.At(shooter),BotPoint.At(target),shooter.TorsoY,target.TorsoY)) lines[i]++;
                if (world.PulseReaches(shooter,target)) pulses[i]++;
            }
            if (lines.Sum()!=0 || pulses.Sum()!=0) throw new InvalidDataException($"An opposing {team} seat can see or hit its target.");
            matrices.Add(new {team,opposingSeatsPerStart=8,lines,pulses});
        }
        return new {crouch,matrices};
    }

    private static object SeatDoors(WorldDefinition world,BotNavigationMesh mesh,JsonElement map,string team,int slot,bool crouch)
    {
        var visitor=new Player("Door return",team,slot:slot);
        visitor.Respawn(world);
        var spawn=BotPoint.At(visitor);
        var walker=new PublishedRouteWalker(world,mesh,visitor,crouch);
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
        return new {team,slot=slot+1,crouch,spawn,doors,walker.Ticks,walker.Replans};
    }

    private static object Trip(WorldDefinition world, BotNavigationMesh mesh, JsonElement map, JsonElement places,
        string team, bool crouch)
    {
        var player = new Player("Cableway walk",team);
        player.Respawn(world);
        var spawn = BotPoint.At(player);
        var walker = new PublishedRouteWalker(world,mesh,player,crouch);
        var cover = world.Frontline!.Cover;
        var visits = new[] {
            walker.Inspect("Survey lens",new(24.933,11.796),cover[1]),
            walker.Inspect("Stalled car",Lens,cover[1]),
            walker.Inspect("Field radio",new(-2.75,-18.139),cover[0]),
            walker.Inspect("Rescue gondola",Gondola,cover[0]),
            walker.Inspect("Rescue cases",Cases,cover[3]) };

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
        BothWays("Gondola mark to rescue cases, survey lens and station",Gondola,new(-10.4,-13.5),new(-3,-13.5),
            Cases,new(14,-13),new(14,3),Lens,new(21,7),new(25,7),new(28.1,10.7),new(28.1,14.2),
            new(28.1,17.7),new(28.1,22.5),new(27.1,24.55));
        BothWays("Under the haul rope towards the terminus",new(10.5,-9.5),new(16,-11.5),new(21.375,-13.45),
            new(31,-17),new(42,-21),new(46,-22.5));
        BothWays("Through winch hall",map.GetProperty("route").EnumerateArray().Select(Point).ToArray());
        foreach (var route in map.GetProperty("exteriorRoutes").EnumerateArray())
            BothWays("Exterior return",route.EnumerateArray().Select(Point).ToArray());
        foreach (var fixture in places.EnumerateObject().Where(p => p.Value.TryGetProperty("city",out var city) && city.GetString()=="kestrel-cableway"))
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
        foreach (var z in new[]{-19.5,-21.75,-17.25})
        {
            var deck = z == -19.5;
            var profile = new[]{(14.125,0d),(16,0),(17.25,.5),(18.5,1),(20.5,1),(22.5,1),(23.75,.5),(25,0),(28.25,0)};
            Crossing(deck ? "Raised crossing" : $"Flat approach z={z}",profile.Select(p=>(new BotPoint(p.Item1,z),deck?p.Item2:0)).ToArray());
        }
        var cabin = places.GetProperty("kestrel-inspection-carrier").GetProperty("heights");
        Crossing("Parked inspection carrier and both boarding plates",
            cabin.EnumerateArray().Select(h=>(Point(h),h.GetProperty("y").GetDouble())).ToArray());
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
        Sight("Across the raised crossing",new(20.5,-22),new(20.5,-17),crouch ? new ArenaBlock(20.5,-19.5,4,2.5,1) : null);
        Sight("Through the winch hall south portal",new(-3,-12),new(-3,3),null);
        Sight("Through the hall east door",new(-3,3),new(14,3),null);
        Sight("Across the survey lens",new(15,10),new(24,10),cover[1]);
        Sight("Across the marked rescue cases",new(11.5,-15),new(11.5,-21),cover[3]);
        var horizon = new List<object>();
        void Skyline(string name, BotPoint approach,BotPoint target,double height)
        {
            walker.Walk(approach,approach:true);
            var pose=BotPoint.At(player);
            var distance=pose.Distance(target);
            var eye=player.Y+1.33-player.StanceLowering;
            if (world.TracePulse(pose.X,eye,pose.Z,(target.X-pose.X)/distance,(target.Z-pose.Z)/distance,
                (height-eye)/distance,distance)!=null) throw new InvalidDataException($"Blocked skyline view to {name} from {approach}.");
            horizon.Add(new {name,approach,target,height,eye,metres=Round(distance)});
        }
        // The stalled car sits 18/48 of the way along the rescue cable. Its upper windows
        // and the terminus pulley can be seen from opposite sides of the marked lane.
        Skyline("Stalled car above the rescue cases",new(1,-29),new(21.375,-13.45),7.67);
        Skyline("South cabin window from Rescue watch",new(7,-30.5),new(21.375,-14.60),7.67);
        Skyline("North cabin window from Return flash",new(29.5,6.75),new(21.375,-12.30),7.67);
        Skyline("Brass sleeve at the haul-rope splice",new(1,-12.2),new(2.7,-8.40),1.42);
        Skyline("Summit pulley beyond the east boundary",new(20.5,-19.5),new(52,-24.7),15.6);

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
            View("Rescue line",Gondola,new(1,-29),Math.Atan2(20.38,15.55)),
            View("Haul-rope splice",Gondola,new(1,-12.2),.40642),
            View("Rescue watch",Gondola,new(7,-30.5),.708),
            View("Return flash",Lens,new(29.5,6.75),-2.791),
            View("Raised cable lookout",Cases,new(20.5,-19.5),0,1) };
        walker.Walk(spawn,approach:true);
        return new {team,crouch,spawn,visits,routes,rooms,crossings,sight,horizon,views,walker.Replans,
            totalTicks=walker.Ticks,totalMetres=Round(walker.Metres),spawnError=Round(BotPoint.At(player).Distance(spawn))};
    }

    private static object BotTurns(WorldDefinition world,BotNavigationMesh mesh,string team)
    {
        var body=new Player("Cableway bot",team);
        body.Respawn(world);
        var turns=new List<object>();
        BotPoint[] path=[Gondola,Cases,new(20.5,-19.5),Lens,new(28.1,10.7),new(28.1,14.2),new(28.1,17.7),new(27.1,24.55),new(23.9,24.5),new(13,19),new(13,3),new(-3,3),new(-3,-8)];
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

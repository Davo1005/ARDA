using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class SpindleReturn
{
    private static readonly BotPoint Sails = new(-4.839,-19.952), Receiver = new(8.917,2.471), Carrier = new(16.784,-1.392);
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
        var file = Path.Combine(web,"assets","maps","cape-town.json");
        using var map = JsonDocument.Parse(File.ReadAllBytes(file));
        var root = ArchiveRoot(publication);
        var fixtures = Path.Combine(root,"game","work","full-game","checks","CityDistrictRoutes");
        var placeFile = Path.Combine(fixtures,"place-routes.json");
        using var places = JsonDocument.Parse(File.ReadAllBytes(placeFile));
        var homeFile = Path.Combine(fixtures,"residential-routes.json");
        using var homes = JsonDocument.Parse(File.ReadAllBytes(homeFile));
        var home = homes.RootElement.GetProperty("cape-town");
        var world = new WorldCatalog(web).Get("cape-town");
        var mesh = await BotNavigationMesh.Load(world);
        var trips = new List<object>();
        var protections = new List<object>();
        var doorReturns = new List<object>();
        foreach (var crouch in new[]{false,true})
            protections.Add(ProtectedSeats(world,mesh,crouch));
        var bots = new List<object>();
        foreach (var team in new[]{"cyan","amber"})
        {
            foreach (var crouch in new[]{false,true}) trips.Add(Trip(world,mesh,map.RootElement,places.RootElement,home,team,crouch));
            foreach (var crouch in new[]{false,true})
                for (int seat=0;seat<8;seat++)
                    doorReturns.Add(SeatDoors(world,mesh,map.RootElement,team,seat,crouch));
            bots.Add(BotTurns(world,mesh,team));
        }
        var report = new { world = world.Key, revision = world.MapRevision, serverSha256 = server, mapSha256 = Hash(file), archiveSha256 = new { places=Hash(placeFile),homes=Hash(homeFile) }, tickRate = 60, protections, doorReturns, trips, bots };
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
        File.WriteAllText(output,JsonSerializer.Serialize(report,new JsonSerializerOptions(JsonSerializerDefaults.Web){WriteIndented=true})+"\n");
        Console.WriteLine("Spindle Quay: four native team/stance circuits and two released bot turn circuits passed.");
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

    private static object Trip(WorldDefinition world, BotNavigationMesh mesh, JsonElement map, JsonElement places, JsonElement home,
        string team, bool crouch)
    {
        var player = new Player("Quay walk",team);
        player.Respawn(world);
        var spawn = BotPoint.At(player);
        var walker = new PublishedRouteWalker(world,mesh,player,crouch);
        var cover = world.Frontline!.Cover;
        var visits = new[] {
            walker.Inspect("Signal relay",new(7.746,2.65),cover[1]),
            walker.Inspect("Dock carrier",Carrier,cover[1]),
            walker.Inspect("Harbour receiver",Receiver,cover[1]),
            walker.Inspect("Twin sails",Sails,cover[0]),
            walker.Inspect("Water point",new(-3.204,-12.067),cover[0]) };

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
        BothWays("Twin sails by the cutter to the receiver and locked carrier",Sails,new(-1,-22),new(17,-17),
            new(19.75,-11),new(25.8,-11),new(26.5,-1.8),Carrier,new(14,2.6),Receiver);
        BothWays("Produce hall to the roof terrace and quay",map.GetProperty("route").EnumerateArray().Select(Point).ToArray());
        BothWays("SailmakersÃ¢â‚¬â„¢ kitchen and upper workbench",[..Archived(home.GetProperty("approach")),..Archived(home.GetProperty("throughHouse"))]);
        foreach (var route in map.GetProperty("exteriorRoutes").EnumerateArray())
            BothWays("Exterior return",route.EnumerateArray().Select(Point).ToArray());
        foreach (var fixture in places.EnumerateObject().Where(p => p.Name=="cape-town" || (p.Value.TryGetProperty("city",out var city) && city.GetString()=="cape-town")))
        {
            var place = fixture.Value;
            var walk = Archived(place.GetProperty("walk"));
            BothWays(fixture.Name, [..Archived(place.GetProperty(team)), ..walk]);
            if (place.TryGetProperty("signApproaches",out var signs))
                BothWays(fixture.Name+" workshop sign",Archived(signs.GetProperty(team)));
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
        foreach (var z in new[]{-4.75,-7.25,-2.25})
        {
            var deck = z == -4.75;
            var profile = new[]{(13d,0d),(14.5,0),(16,.625),(17.5,1.25),(19.75,1.25),(22,1.25),(23.5,.625),(25,0),(28.25,0)};
            Crossing(deck ? "Raised crossing" : $"Flat approach z={z}",profile.Select(p=>(new BotPoint(p.Item1,z),deck?p.Item2:0)).ToArray());
        }
        Crossing("Boardwalk and quay ramps",new[]{(3d,0d),(4,0),(10,1.6),(16,3.2),(20,3.2),(24,3.2),(29,1.6),(34,0),(35,0)}
            .Select(p=>(new BotPoint(14,p.Item1),p.Item2)).ToArray());
        Crossing("Workshop floor and both ramps",places.GetProperty("cape-town").GetProperty("heights")
            .EnumerateArray().Select(h=>(Point(h),h.GetProperty("y").GetDouble())).ToArray());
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
        Sight("Across the raised crossing",new(19.75,-7.25),new(19.75,-2.25),new ArenaBlock(19.75,-4.75,4.5,2.75,1.25));
        Sight("Through the produce hall south portal",new(0,-12),new(0,3),null);
        Sight("Through the market street exit",new(0,3),new(10,3),null);
        Sight("Across the harbour receiver",new(8.8,-.5),new(15,-.5),cover[1]);
        Sight("Across the marked water sacks",new(-5,-21.5),new(-5,-12.7),cover[0]);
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
        Skyline("Patrol cutter mast from its signed quay stop",new(17,-17),new(10.25,-46),11.26);
        Skyline("Locked cargo at the southeast gantry",new(31,-23),new(49.91,-48),9.58);
        Skyline("Patrol cutter bridge from the south quay",new(17,-25),new(17.38,-46),4.22);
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
            View("Patrol cutter",Sails,new(17,-17),Math.Atan2(-3,-29)),
            View("Sail patches",Sails,new(-2.65,-13.8),-2.666),
            View("Crane sling",Carrier,new(31,-23),2.495),
            View("Raised quay lookout",Carrier,new(19.75,-4.75),0,1.25) };
        walker.Walk(spawn,approach:true);
        return new {team,crouch,spawn,visits,routes,rooms,crossings,sight,horizon,views,walker.Replans,
            totalTicks=walker.Ticks,totalMetres=Round(walker.Metres),spawnError=Round(BotPoint.At(player).Distance(spawn))};
    }

    private static object BotTurns(WorldDefinition world,BotNavigationMesh mesh,string team)
    {
        var body=new Player("Quay bot",team);
        body.Respawn(world);
        var turns=new List<object>();
        BotPoint[] path=[Sails,new(-19,-24),new(-19,-18),new(-17.9,-14),new(-20.15,-8.9),new(-14.2,-8.9),
            new(17,-17),new(13,-7.25),new(28,-7.25),new(19.75,-4.75),new(13,-2.25),new(28,-2.25),Carrier,Receiver,new(14,4),new(14,20),new(14,34),new(-12.8,12)];
        BotPoint? previousGoal=null;
        foreach(var goal in path.Concat(path.Reverse().Skip(1)))
        {
            var route=new BotRoute();
            var origin=BotPoint.At(body);
            int plans=0;
            var peakHeight=body.Y;
            var bypass=previousGoal is {} last && last.Z==goal.Z && Math.Abs(last.X-goal.X)==15 && goal.Z is -7.25 or -2.25;
            for(int tick=0;;tick++)
            {
                if(tick>=7200)throw new InvalidDataException($"Bot stalled at {BotPoint.At(body)} before {goal}.");
                var now=TimeSpan.FromSeconds(tick/60d);
                if(tick%24==0 && route.NeedsPlan(now,goal)) {route.Plan(mesh,BotPoint.At(body),goal,new HashSet<int>(),now);plans++;}
                route.Steer(body,mesh,now,null);
                body.Move(1d/60,world);
                peakHeight=Math.Max(peakHeight,body.Y);
                if(!world.CanOccupy(body.X,body.Z) || !body.Grounded)throw new InvalidDataException("Bot left the ground.");
                if(!route.Arrived)continue;
                var error = BotPoint.At(body).Distance(goal);
                if(error>.81)throw new InvalidDataException($"Bot missed {goal} by {error}.");
                if(bypass && peakHeight>.002)throw new InvalidDataException("Bot left its level quay approach.");
                turns.Add(new {origin,goal,plans,ticks=tick+1,error=Round(error),bypass,peakHeight=Round(peakHeight)});
                previousGoal=goal;
                break;
            }
        }
        return new {team,turns};
    }
}

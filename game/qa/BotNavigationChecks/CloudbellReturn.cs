using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class CloudbellReturn
{
    private static readonly BotPoint Dome = new(-22.114,-6.763), Spike = new(22.446,-1.845), Cabinet = new(18.928,6.783);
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
        var file = Path.Combine(web,"assets","maps","cloudbell-conservatory.json");
        using var map = JsonDocument.Parse(File.ReadAllBytes(file));
        var root = ArchiveRoot(publication);
        var fixtures = Path.Combine(root,"game","work","full-game","checks","CityDistrictRoutes");
        var placeFile = Path.Combine(fixtures,"place-routes.json");
        using var places = JsonDocument.Parse(File.ReadAllBytes(placeFile));
        var studyFile=Path.Combine(root,"game","verification","arda-worlds","cloudbell-fern-nursery","route-study.json");
        using var study=JsonDocument.Parse(File.ReadAllBytes(studyFile));
        var world = new WorldCatalog(web).Get("cloudbell-conservatory");
        var mesh = await BotNavigationMesh.Load(world);
        var trips = new List<object>();
        var protections = new List<object>();
        var doorReturns = new List<object>();
        foreach (var crouch in new[]{false,true})
            protections.Add(ProtectedSeats(world,mesh,crouch));
        var bots = new List<object>();
        foreach (var team in new[]{"cyan","amber"})
        {
            foreach (var crouch in new[]{false,true}) trips.Add(Trip(world,mesh,map.RootElement,places.RootElement,study.RootElement,team,crouch));
            foreach (var crouch in new[]{false,true})
                for (int seat=0;seat<8;seat++)
                    doorReturns.Add(SeatDoors(world,mesh,map.RootElement,team,seat,crouch));
            bots.Add(BotTurns(world,mesh,team));
        }
        var report = new { world = world.Key, revision = world.MapRevision, serverSha256 = server, mapSha256 = Hash(file), archiveSha256 = new { places=Hash(placeFile),fernStudy=Hash(studyFile) }, tickRate = 60, protections, doorReturns, trips, bots };
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
        File.WriteAllText(output,JsonSerializer.Serialize(report,new JsonSerializerOptions(JsonSerializerDefaults.Web){WriteIndented=true})+"\n");
        Console.WriteLine("Cloudbell Conservatory: four native team/stance circuits and two released bot turn circuits passed.");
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
        var shelterReturns=new List<object>();
        foreach(var (name,stop,index) in new[]{("Glass dome",Dome,0),("Pressure spike",Spike,1),("Pressure cabinet",Cabinet,2)})
        {
            var observation=walker.Inspect(name,stop,world.Frontline!.Cover[index]);
            walker.Walk(stop);
            walker.Walk(spawn,approach:true);
            shelterReturns.Add(new {observation,returnError=Round(BotPoint.At(visitor).Distance(spawn))});
        }
        return new {team,slot=slot+1,crouch,spawn,doors,shelterReturns,walker.Ticks,walker.Replans};
    }

    private static object Trip(WorldDefinition world, BotNavigationMesh mesh, JsonElement map, JsonElement places, JsonElement study,
        string team, bool crouch)
    {
        var player = new Player("Cloudbell walk",team);
        player.Respawn(world);
        var spawn = BotPoint.At(player);
        var walker = new PublishedRouteWalker(world,mesh,player,crouch);
        var cover = world.Frontline!.Cover;
        var visits = new[] {
            walker.Inspect("Water point",new(-14.567,-4.704),cover[0]),
            walker.Inspect("Glass dome",Dome,cover[0]),
            walker.Inspect("Signal relay",new(22.48,1.875),cover[1]),
            walker.Inspect("Pressure spike",Spike,cover[1]),
            walker.Inspect("Pressure cabinet",Cabinet,cover[2]),
            walker.Inspect("Propagation bench",new(10.89,25.75),world.Blocks.Single(b=>b.X==10 && b.Z==27.97)),
            walker.Inspect("Copper bowl",new(19.65,19.1),world.Blocks.Single(b=>b.X==16.6 && b.Z==19.1)),
            walker.Inspect("Stone cistern",new(18,23.3),world.Blocks.Single(b=>b.X==21.3 && b.Z==23.3)),
            walker.Inspect("Overflow trough",new(17.8,29.75),world.Blocks.Single(b=>b.X==17.8 && b.Z==27)) };

        var routes = new List<object>();
        var fernBends=new List<object>();
        int guideTicks=0;
        double guideMetres=0;
        var signedTurn=new BotPoint(12.08,27.12);
        var bench=world.Blocks.Single(b=>b.X==10 && b.Z==27.97);
        double BenchClearance(BotPoint p)
        {
            // Signed distance to the bench footprint expanded by the server player radius.
            var sx=Math.Abs(p.X-bench.X)-bench.W/2-Arena.PlayerRadius;
            var sz=Math.Abs(p.Z-bench.Z)-bench.D/2-Arena.PlayerRadius;
            return double.Hypot(Math.Max(0,sx),Math.Max(0,sz))+Math.Min(0,Math.Max(sx,sz));
        }
        void BothWays(string name, params BotPoint[] points)
        {
            foreach (var reverse in new[]{false,true})
            {
                var path=reverse?points.Reverse().ToArray():points;
                walker.Walk(path[0],approach:true);
                var start=walker.Ticks;
                var distance=walker.Metres;
                int bendTicks=0;
                double bendMetres=0, minimumClearance=double.PositiveInfinity;
                BotPoint? walkedTurn=null,closestToBench=null;
                for(int i=1;i<path.Length;i++)
                {
                    var goal=path[i];
                    if(goal!=signedTurn && path[i-1]!=signedTurn) {walker.Walk(goal);continue;}
                    var radius=goal==signedTurn?.55:.002;
                    // Follow the signed heading until the same arrival radius as city-walk-guide.js.
                    // Observe both adjacent legs at 60 Hz, including the departure from the turn.
                    while (BotPoint.At(player).Distance(goal)>radius)
                    {
                        var before=BotPoint.At(player);
                        var yaw=Math.Atan2(goal.X-before.X,goal.Z-before.Z);
                        player.SetMovementInput(Math.Min(1,before.Distance(goal)),0,yaw,crouch,false);
                        player.Move(1d/60,world);
                        var after=BotPoint.At(player);
                        var clearance=BenchClearance(after);
                        if(clearance<minimumClearance){minimumClearance=clearance;closestToBench=after;}
                        if(++bendTicks>3000 || !player.Grounded || Math.Abs(player.Y)>.001 || player.Crouching!=crouch ||
                            !world.CanOccupy(after.X,after.Z))throw new InvalidDataException("Blocked at the propagation bench turn.");
                        bendMetres+=before.Distance(after);
                    }
                    if(goal==signedTurn)walkedTurn=BotPoint.At(player);
                }
                guideTicks+=bendTicks;
                guideMetres+=bendMetres;
                if(walkedTurn is {} at)
                    fernBends.Add(new {reverse,signedTurn,walkedTurn=at,offsetMetres=Round(at.Distance(signedTurn)),
                        guideRadius=.55,obstacle="fern-propagation-bench",playerRadius=Arena.PlayerRadius,
                        authoredClearance=Round(BenchClearance(signedTurn)),minimumWalkedClearance=Round(minimumClearance),
                        closestToBench,bendTicks,bendMetres=Round(bendMetres)});
                routes.Add(new {name,reverse,start=path[0],end=path[^1],stops=path.Length,
                    metres=Round(walker.Metres-distance+bendMetres),ticks=walker.Ticks-start+bendTicks});
            }
        }
        BothWays("Glass dome to both outposts via the seed hall",Dome,new(-17,-3),new(-12,-3),new(-3,-3),
            new(0,0),new(3,3),new(12,3),new(18.8,3),Cabinet,new(21.8,6),Spike);
        BothWays("Original glasshouse journey",map.GetProperty("route").EnumerateArray().Select(Point).ToArray());
        BothWays("Copper cups to propagation bench",new(21.8,13.5),new(18.65,19.05),new(18.65,23.65),
            new(20.94,25.67),new(21.5,28.9),new(16.12,28.65),new(14.56,28.62),new(14.38,27.12),
            signedTurn,new(10.89,25.75));
        foreach (var link in study.GetProperty("continuations").EnumerateObject())
            BothWays(link.Name,Archived(link.Value));
        foreach (var route in map.GetProperty("exteriorRoutes").EnumerateArray())
            BothWays("Exterior return",route.EnumerateArray().Select(Point).ToArray());
        foreach (var fixture in places.EnumerateObject().Where(p => p.Value.TryGetProperty("city",out var city) && city.GetString()=="cloudbell-conservatory"))
        {
            var place = fixture.Value;
            var archiveWalk = Archived(place.GetProperty("walk"));
            BothWays(fixture.Name, [..Archived(place.GetProperty(team)), ..archiveWalk]);
            if (place.TryGetProperty("reverseApproaches",out var reverse))
                BothWays(fixture.Name+" other entrance",[..Archived(reverse.GetProperty(team)),..archiveWalk.Reverse()]);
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
        foreach(var z in new[]{19.875,17.625,22.125})
        {
            var deck=z==19.875;
            var profile=new[]{(-13.125,0d),(-9.875,0),(-8.5,.575),(-7.125,1.15),(-5,1.15),(-2.875,1.15),(-1.5,.575),(-.125,0),(3.125,0)};
            Crossing(deck?"Raised crossing":$"Ground return z={z}",profile.Select(p=>(new BotPoint(p.Item1,z),deck?p.Item2:0)).ToArray());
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
        Sight("Across the raised crossing",new(-5,17.625),new(-5,22.125),crouch?new ArenaBlock(-5,19.875,4.25,2.25,1.15):null);
        Sight("Through the west glasshouse entrance",new(-17,-3),new(-3,-3),null);
        Sight("Through the east glasshouse entrance",new(3,3),new(17,3),null);
        Sight("Through the fern overflow gate",new(12.5,27.12),new(14.6,27.12),null);
        Sight("Through the fern conservatory gate",new(9.48,20.8),new(9.48,24.4),null);
        for(int i=0;i<cover.Length;i++)
        {
            var block=cover[i];
            var side=block.W>=block.D;
            foreach(var offset in new[]{0,-1,1})
            {
                var x=block.X+(side?offset*(block.W/2+.65):0);
                var z=block.Z+(side?0:offset*(block.D/2+.65));
                var dx=side?0:block.W/2+1;
                var dz=side?block.D/2+1:0;
                Sight($"Shelter {i+1}, edge {offset}",new(x-dx,z-dz),new(x+dx,z+dz),offset==0?block:null);
            }
        }

        var panel=cover[2];
        var gaugeFace=new BotPoint(panel.X+panel.W/2+.001,panel.Z);
        var detailSight=new List<object>();
        void Landmark(string name,BotPoint from,BotPoint target,double height,double detailEye)
        {
            walker.Walk(from,approach:true);
            var at=BotPoint.At(player);
            var length=at.Distance(target);
            var dx=(target.X-at.X)/length;
            var dz=(target.Z-at.Z)/length;
            foreach(var eye in new[]{player.Y+1.33-player.StanceLowering,detailEye})
            {
                var slope=(height-eye)/length;
                // Intersect camera rays with finite wall heights. Older pulse
                // collision projects legacy wall footprints above their roofs.
                var clearance=world.Blocks.Select(b=>(block:b,entry:Arena.PulseBlockEntry(at.X,at.Z,dx,dz,length,b)))
                    .Where(p=>p.entry.HasValue).Select(p=>(double?)(eye+slope*p.entry!.Value-p.block.H)).Min();
                if(clearance<=0)throw new InvalidDataException($"A wall hides {name}.");
                detailSight.Add(new {name,from,target,height,eye,metres=Round(length),minWallClearance=clearance is {} c?Round(c):(double?)null});
            }
        }
        Landmark("Pressure gauge face",new(20.05,4.875),gaugeFace,1.167,.95);
        Landmark("Roof vent support upper joint",new(33,32),new(7.05,3.354),11.178,9.8);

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
            View("Glass crown",Dome,new(40,-20),Math.Atan2(-37.6,20)),
            View("Fog chimes",Dome,new(-16.25,-.7),1.05947),
            View("Twin gauges",Dome,new(20.05,4.875),-1.5),
            View("Roof vent",Spike,new(33,32),-2.37314201999875),
            View("Raised court lookout",Cabinet,new(-5,19.875),Math.PI/2,1.15) };
        walker.Walk(spawn,approach:true);
        return new {team,crouch,spawn,visits,routes,rooms,crossings,sight,detailSight,fernBends,views,walker.Replans,
            totalTicks=walker.Ticks+guideTicks,totalMetres=Round(walker.Metres+guideMetres),spawnError=Round(BotPoint.At(player).Distance(spawn))};
    }

    private static object BotTurns(WorldDefinition world,BotNavigationMesh mesh,string team)
    {
        var body=new Player("Cloudbell bot",team);
        body.Respawn(world);
        var turns=new List<object>();
        BotPoint[] path=[Dome,new(-12,-3),new(-3,-3),new(0,0),new(3,3),new(12,3),Cabinet,Spike,
            new(21.8,13.5),new(18.65,19.05),new(18.65,23.65),new(21.5,28.9),new(16.12,28.65),
            new(13.4,27.12),new(10.89,25.75),new(9.48,22.4),new(3.125,22.125),new(-13.125,22.125),
            new(-5,19.875),new(3.125,17.625),new(-13.125,17.625)];
        BotPoint? previousGoal=null;
        foreach(var goal in path.Concat(path.Reverse().Skip(1)))
        {
            var route=new BotRoute();
            var origin=BotPoint.At(body);
            int plans=0;
            var peakHeight=body.Y;
            var flatReturn=previousGoal is {} last && last.Z==goal.Z && (goal.Z is 17.625 or 22.125) && Math.Abs(last.X-goal.X)==16.25;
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
                if(flatReturn && peakHeight>.002)throw new InvalidDataException("A bot climbed the deck while walking the ground return.");
                turns.Add(new {origin,goal,plans,ticks=tick+1,error=Round(error),flatReturn,peakHeight=Round(peakHeight)});
                previousGoal=goal;
                break;
            }
        }
        return new {team,turns};
    }
}

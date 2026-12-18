using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class ParallaxReturn
{
    private static readonly BotPoint Dish = new(8.018,-9.245), Interval = new(-.392,12.077), Mirrors = new(.862,-5.311);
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
        var file = Path.Combine(web,"assets","maps","observatory.json");
        var root = ArchiveRoot(publication);
        var fixtures = Path.Combine(root,"game","work","full-game","checks","CityDistrictRoutes");
        var placeFile = Path.Combine(fixtures,"place-routes.json");
        using var places = JsonDocument.Parse(File.ReadAllBytes(placeFile));
        var world = new WorldCatalog(web).Get("observatory");
        var mesh = await BotNavigationMesh.Load(world);
        var trips = new List<object>();
        var protections = new List<object>();
        var doorReturns = new List<object>();
        foreach (var crouch in new[]{false,true})
            protections.Add(ProtectedSeats(world,mesh,crouch));
        var bots = new List<object>();
        foreach (var team in new[]{"cyan","amber"})
        {
            foreach (var crouch in new[]{false,true}) trips.Add(Trip(world,mesh,places.RootElement,team,crouch));
            foreach (var crouch in new[]{false,true})
                for (int seat=0;seat<8;seat++)
                    doorReturns.Add(SeatDoors(world,mesh,team,seat,crouch));
            bots.Add(BotTurns(world,mesh,team));
        }
        var report = new { world = world.Key, revision = world.MapRevision, serverSha256 = server, mapSha256 = Hash(file), archiveSha256 = new { places=Hash(placeFile) }, tickRate = 60, protections, doorReturns, trips, bots };
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
        File.WriteAllText(output,JsonSerializer.Serialize(report,new JsonSerializerOptions(JsonSerializerDefaults.Web){WriteIndented=true})+"\n");
        Console.WriteLine("Parallax: four native team/stance circuits and two released bot turn circuits passed.");
    }

    private static object ProtectedSeats(WorldDefinition world,BotNavigationMesh mesh,bool crouch)
    {
        var matrices = new List<object>();
        var domeViews = new List<object>();
        foreach (var team in new[]{"cyan","amber"})
        {
            // Bits are the left, centre and right painted door panels visible from each
            // Selvedge seat, using the original Dispatch offsets at the dome face.
            int[] domeMasks=team=="cyan" ? [7,7,7,7,0,7,4,7] : [7,0,7,1,7,0,7,7];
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
            for(int slot=0;slot<8;slot++)
            {
                var observer=new Player("Dome observer",team,slot:slot);
                observer.Respawn(world);
                observer.SetMovementInput(0,0,observer.Yaw,crouch,false);
                observer.Move(1d/60,world);
                var sign=team=="cyan" ? -1d : 1d;
                int sample=0;
                foreach(var offset in new[]{-.43,0,.43})
                {
                    var target=new BotPoint(7.56+offset,sign*3.48);
                    var distance=BotPoint.At(observer).Distance(target);
                    var dx=(target.X-observer.X)/distance;
                    var dz=(target.Z-observer.Z)/distance;
                    var length=(sign*3.5-observer.Z)/dz-.000001;
                    var visible=world.TracePulse(observer.X,1.25-observer.StanceLowering,observer.Z,dx,dz,0,length)==null;
                    domeViews.Add(new {team,seat=slot+1,offset,visible});
                    if(visible!=((domeMasks[slot] & (1<<sample))!=0))
                        throw new InvalidDataException($"Changed {team} seat {slot+1} sight of dome panel {offset}.");
                    sample++;
                }
            }
            if (lines.Sum()!=0 || pulses.Sum()!=0) throw new InvalidDataException($"An opposing {team} seat can see or hit its target.");
            matrices.Add(new {team,opposingSeatsPerStart=8,lines,pulses});
        }
        return new {crouch,matrices,domeViews};
    }

    private static object SeatDoors(WorldDefinition world,BotNavigationMesh mesh,string team,int slot,bool crouch)
    {
        var visitor=new Player("Door return",team,slot:slot);
        visitor.Respawn(world);
        var spawn=BotPoint.At(visitor);
        var walker=new PublishedRouteWalker(world,mesh,visitor,crouch);
        var doors=new List<object>();
        // Both painted dome doors are on one solid. Walk up to each face and check its
        // collision, then cross both open ends of the photographic plate cabinet aisle.
        foreach (var sign in new[]{-1,1})
        {
            var approach=new BotPoint(7.56,sign*4.67);
            walker.Walk(approach,approach:true);
            walker.Walk(new(7.56,sign*4.00));
            var distance=Math.Abs(visitor.Z)-3.5;
            var hit=world.TracePulse(visitor.X,visitor.TorsoY,visitor.Z,0,-sign,0,1);
            if(hit==null || Math.Abs(hit.Value.Distance-distance)>.002)
                throw new InvalidDataException("The dome door face changed.");
            walker.Walk(approach);
            walker.Walk(spawn,approach:true);
            doors.Add(new {name=sign<0 ? "South dome door" : "North dome door", approach, hitMetres=Round(distance),
                returnError=Round(BotPoint.At(visitor).Distance(spawn))});
        }
        foreach (var x in new[]{-9.45,-3.05})
        {
            var approach=new BotPoint(x,6.28);
            walker.Walk(approach,approach:true);
            walker.Walk(new(x,3.9)); walker.Walk(new(-6.25,3.9)); walker.Walk(new(x,3.9)); walker.Walk(approach);
            walker.Walk(spawn,approach:true);
            doors.Add(new {name=x<-6 ? "West cabinet aisle" : "East cabinet aisle",approach,
                returnError=Round(BotPoint.At(visitor).Distance(spawn))});
        }
        return new {team,slot=slot+1,crouch,spawn,doors,walker.Ticks,walker.Replans};
    }

    private static object Trip(WorldDefinition world, BotNavigationMesh mesh, JsonElement places,
        string team, bool crouch)
    {
        var player = new Player("Observatory walk",team);
        player.Respawn(world);
        var spawn = BotPoint.At(player);
        var walker = new PublishedRouteWalker(world,mesh,player,crouch);
        var cover = world.Frontline!.Cover;
        var visits = new[] {
            walker.Inspect("Survey array",new(1.768,11.733),cover[1]),
            walker.Inspect("Blind interval",Interval,cover[1]),
            walker.Inspect("Field radio",new(5.375,-11.047),cover[0]),
            walker.Inspect("Listening dish",Dish,cover[0]),
            walker.Inspect("Mirror crates",Mirrors,cover[4]),
            walker.Inspect("Photographic plate cabinet",new(-6.25,3.9),world.Blocks.Single(b=>b.X==-6.25 && b.Z==6.28)) };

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
        BothWays("Listening dish to mirror crates and blind interval",Dish,new(4.5,-9),Mirrors,new(0,-4),new(0,3.9),
            new(3.45,4.5),new(3.45,10),Interval);
        BothWays("West outer snow lane",new(-13.3,-10),new(-13.3,-7.625),new(-12,0),new(-12,10));
        BothWays("East outer snow lane",new(13.3,-10),new(13.3,-2.875),new(12,4.5),new(12,10));
        BothWays("Service lane to both dome doors",new(7.56,-4.67),new(1,-4.67),new(0,-4),new(0,3.9),new(3.8,4.67),new(7.56,4.67));
        foreach (var fixture in places.EnumerateObject().Where(p => p.Value.TryGetProperty("city",out var city) && city.GetString()=="observatory"))
        {
            var place = fixture.Value;
            var walk = Archived(place.GetProperty("walk"));
            BothWays(fixture.Name, [..Archived(place.GetProperty(team)), ..walk]);
            if (place.TryGetProperty("reverseApproaches",out var reverse))
                BothWays(fixture.Name+" other entrance",[..Archived(reverse.GetProperty(team)),..walk.Reverse()]);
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
        foreach (var x in new[]{-10.5,-12.25,-9.2})
        {
            var deck=x==-10.5;
            var profile=new[]{(-6.5,0d),(-4.75,0),(-3.75,.4),(-2.75,.8),(-1.5,.8),(-.25,.8),(.75,.4),(1.75,0),(5,0)};
            Crossing(deck ? "Raised crossing" : $"Ground bypass x={x}",profile.Select(p=>(new BotPoint(x,p.Item1),deck?p.Item2:0)).ToArray());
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
        Sight("Over the 0.8 m deck",new(-12.25,-1.5),new(-9.2,-1.5),null);
        Sight("South to north along the service lane",new(0,-5),new(0,4),null);
        Sight("Across the cabinet aisle",new(-9.45,3.9),new(-3.05,3.9),null);
        Sight("Through the hill receiver",new(8,-9.32),new(8,-4.61),cover[0]);
        Sight("Across the survey scanner",new(.5,4.6),new(.5,9.3),cover[1]);

        var details = new List<object>();
        void CheckDetail(string name,BotPoint from,BotPoint target,double targetHeight,double? lens=null)
        {
            walker.Walk(from,approach:true);
            var pose=BotPoint.At(player);
            var eye=lens ?? player.Y+1.33-player.StanceLowering;
            var length=pose.Distance(target);
            var hit=world.TracePulse(pose.X,eye,pose.Z,(target.X-pose.X)/length,(target.Z-pose.Z)/length,
                (targetHeight-eye)/length,length);
            if(hit!=null)throw new InvalidDataException($"Lost the {name} sightline from {from}.");
            details.Add(new {name,from,target,eye,targetHeight,metres=Round(length)});
        }
        // The optical faces sit just inside the crate collider. Trace to the
        // corresponding points on its visible west face, a millimetre outside.
        var crate=cover[4];
        foreach(var offset in new[]{-1,0,1})
            CheckDetail($"Mirror {offset+2}",new(-4.4,-7.1),
                new(crate.X-crate.W/2-.001,crate.Z+offset*.91*crate.D/3),.516*crate.H);
        CheckDetail("Meridian star dial",new(4.15,-10.25),new(5.5,-3.83),1.77);
        CheckDetail("Meridian star dial at 2x",new(4.15,-10.25),new(5.5,-3.83),1.77,.56);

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
            View("Meridian dial",Dish,new(4.1,-7.3),.36626),
            View("Optical array",Dish,new(5.8,-13.7),Math.Atan2(-18.8,12.2)),
            View("Mirror lane",Dish,new(-4.4,-7.1),.42),
            View("Star dial",Interval,new(4.15,-10.25),.375),
            View("Crossing overlook",Mirrors,new(-10.5,-1.5),0,.8) };
        walker.Walk(spawn,approach:true);
        return new {team,crouch,spawn,visits,routes,rooms,crossings,sight,details,views,walker.Replans,
            totalTicks=walker.Ticks,totalMetres=Round(walker.Metres),spawnError=Round(BotPoint.At(player).Distance(spawn))};
    }

    private static object BotTurns(WorldDefinition world,BotNavigationMesh mesh,string team)
    {
        var body=new Player("Array bot",team);
        body.Respawn(world);
        var turns=new List<object>();
        BotPoint[] path=[Dish,Mirrors,new(7.56,-4.67),new(0,-4.5),new(0,3.9),new(7.56,4.67),Interval,
            new(-3.05,6.28),new(-3.05,3.9),new(-9.45,3.9),new(-9.45,6.28),new(-12.25,5),new(-12.25,-6.5),
            new(-10.5,-1.5),new(-9.2,5),new(-9.2,-6.5)];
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

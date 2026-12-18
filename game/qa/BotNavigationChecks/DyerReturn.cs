using System.Security.Cryptography;
using System.Text.Json;
using PrismYard.Server;

internal static class DyerReturn
{
    private static readonly BotPoint Seal = new(-10.323,-22.443), Census = new(.202,20.793), Screens = new(9.755,-22.97);
    private static readonly BotPoint ScannerView=new(-8.64,-27.54);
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
        var file = Path.Combine(web,"assets","maps","marrakesh.json");
        using var map = JsonDocument.Parse(File.ReadAllBytes(file));
        var root = ArchiveRoot(publication);
        var fixtures = Path.Combine(root,"game","work","full-game","checks","CityDistrictRoutes");
        var placeFile = Path.Combine(fixtures,"place-routes.json");
        using var places = JsonDocument.Parse(File.ReadAllBytes(placeFile));
        var districtFile=Path.Combine(web,"assets","worlds","marrakesh","district-layout.json");
        using var district=JsonDocument.Parse(File.ReadAllBytes(districtFile));
        var homeFile=Path.Combine(fixtures,"residential-routes.json");
        using var homes=JsonDocument.Parse(File.ReadAllBytes(homeFile));
        var home=homes.RootElement.GetProperty("marrakesh");
        var world = new WorldCatalog(web).Get("marrakesh");
        var mesh = await BotNavigationMesh.Load(world);
        var trips = new List<object>();
        var protections = new List<object>();
        var doorReturns = new List<object>();
        foreach (var crouch in new[]{false,true})
            protections.Add(ProtectedSeats(world,mesh,crouch));
        var bots = new List<object>();
        foreach (var team in new[]{"cyan","amber"})
        {
            foreach (var crouch in new[]{false,true}) trips.Add(Trip(world,mesh,map.RootElement,places.RootElement,district.RootElement,home,team,crouch));
            foreach (var crouch in new[]{false,true})
                for (int seat=0;seat<8;seat++)
                    doorReturns.Add(SeatDoors(world,mesh,map.RootElement,team,seat,crouch));
            bots.Add(BotTurns(world,mesh,team));
        }
        var report = new { world = world.Key, revision = world.MapRevision, serverSha256 = server, mapSha256 = Hash(file), archiveSha256 = new { places=Hash(placeFile),district=Hash(districtFile),home=Hash(homeFile) }, tickRate = 60, protections, doorReturns, trips, bots };
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(output))!);
        File.WriteAllText(output,JsonSerializer.Serialize(report,new JsonSerializerOptions(JsonSerializerDefaults.Web){WriteIndented=true})+"\n");
        Console.WriteLine("Dyer's Cut: four native team/stance circuits and two released bot turn circuits passed.");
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
        foreach(var (name,stop,index) in new[]{("Heron seal",Seal,0),("Water census",Census,1),("Dyed screens",Screens,2)})
        {
            var observation=walker.Inspect(name,stop,world.Frontline!.Cover[index]);
            walker.Walk(stop);
            walker.Walk(spawn,approach:true);
            shelterReturns.Add(new {observation,returnError=Round(BotPoint.At(visitor).Distance(spawn))});
        }
        return new {team,slot=slot+1,crouch,spawn,doors,shelterReturns,walker.Ticks,walker.Replans};
    }

    private static object Trip(WorldDefinition world, BotNavigationMesh mesh, JsonElement map, JsonElement places, JsonElement district, JsonElement home,
        string team, bool crouch)
    {
        var player = new Player("Dyer walk",team);
        player.Respawn(world);
        var spawn = BotPoint.At(player);
        var walker = new PublishedRouteWalker(world,mesh,player,crouch);
        var cover = world.Frontline!.Cover;
        var visits = new[] {
            walker.Inspect("Water point",new(-7.976,-15.396),cover[0]),
            walker.Inspect("Heron seal",Seal,cover[0]),
            walker.Inspect("Survey array",new(2.796,11.067),cover[1]),
            walker.Inspect("Water census",Census,cover[1]),
            walker.Inspect("Dyed screens",Screens,cover[2]),
            walker.Inspect("Loom frame",new(-13.46,-.55),world.Blocks.Single(b=>b.X==-13.6 && b.Z==1.68)) };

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
        BothWays("Heron seal to the cloth screen and census shelter",Seal,new(-9,-23),new(4,-23),Screens,
            new(10,-21),new(10,-16),new(8,-16),new(8,-14),new(8,-2),new(8,6),new(8,16),new(7,20.8),Census);
        BothWays("Marrakesh main walk",map.GetProperty("route").EnumerateArray().Select(Point).ToArray());
        foreach(var street in district.GetProperty("routes").EnumerateObject())
            BothWays(street.Name,street.Value.EnumerateArray().Select(p=>new BotPoint(p[1].GetDouble(),p[3].GetDouble())).ToArray());
        BothWays("Family tea room, kitchen and balcony",[..Archived(home.GetProperty("approach")),..Archived(home.GetProperty("throughHouse"))]);
        BothWays("Market arch to the indigo vats and service lane",new(20.9,5.7),new(20.9,1.65),new(23.5,-.58),
            new(23.5,-2.4),new(23.5,-4.35),new(23.05,-6.48),new(22.5,-8.3),new(22.5,-12.2),new(22.5,-15.4));
        foreach (var route in map.GetProperty("exteriorRoutes").EnumerateArray())
            BothWays("Exterior return",route.EnumerateArray().Select(Point).ToArray());
        foreach (var fixture in places.EnumerateObject().Where(p => p.Name=="marrakesh" || (p.Value.TryGetProperty("city",out var city) && city.GetString()=="marrakesh")))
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
        foreach(var x in new[]{-20.125,-22.125,-18.125})
        {
            var deck=x==-20.125;
            var profile=new[]{(-8.125,0d),(-4.875,0),(-3.875,.5),(-2.875,1),(-1.75,1),(-.625,1),(.375,.5),(1.375,0),(2.125,0)};
            Crossing(deck?"Raised western crossing":$"Ground bypass x={x}",profile.Select(p=>(new BotPoint(x,p.Item1),deck?p.Item2:0)).ToArray());
        }
        Crossing("Eastern lantern terrace",new[]{(-16d,0d),(-14,0),(-8,1.5),(-2,3),(2,3),(6,3),(11,1.5),(16,0),(18,0)}
            .Select(p=>(new BotPoint(8,p.Item1),p.Item2)).ToArray());
        Crossing("Family balcony stair",new[]{(4.1,.36),(4.93,.36),(6.72,1.655),(8.51,2.95),(9.13,2.95)}
            .Select(p=>(new BotPoint(-15.88,p.Item1),p.Item2)).ToArray());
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
        Sight("Across the raised crossing",new(-22.125,-1.75),new(-18.125,-1.75),crouch?new ArenaBlock(-20.125,-1.75,2,2.25,1):null);
        Sight("Through the souk gate",new(-7,-16),new(-7,-5),null);
        Sight("Through the indigo service gate",new(22.5,-14),new(22.5,-10),null);
        Sight("Through the north dye court arch",new(23.5,-4.35),new(23.5,-.58),null);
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

        var originalScanner=new BotPoint(-9,-28);
        var boundaryProbe=new {originalScanner,canOccupy=world.CanOccupy(originalScanner.X,originalScanner.Z),
            minimumZ=-world.HalfSize+Arena.PlayerRadius};
        var cloth=cover[2];
        walker.Walk(new(7.4,-14.25),approach:true);
        var clothFrom=BotPoint.At(player);
        var clothSight=new List<object>();
        // The painted drops are recessed inside the north face. Project their
        // centres onto the first surface of that collider to check intervening cover.
        foreach(var (offset,scale) in new[]{(-.833,.94),(0,1.015),(.833,.871)})
        foreach(var eye in new[]{player.Y+1.33-player.StanceLowering,.95})
        {
            var target=new BotPoint(cloth.X+offset,cloth.Z+.289);
            var height=.278+.64*scale;
            var length=clothFrom.Distance(target);
            var dx=(target.X-clothFrom.X)/length;
            var dz=(target.Z-clothFrom.Z)/length;
            var face=Arena.PulseBlockEntry(player.X,player.Z,dx,dz,length,cloth) ??
                throw new InvalidDataException("The hidden jar ray misses its cloth-screen footprint.");
            if(world.TracePulse(clothFrom.X,eye,clothFrom.Z,dx,dz,(height-eye)/length,face-.001)!=null)
                throw new InvalidDataException("The north face of the dyed screen is occluded.");
            clothSight.Add(new {clothFrom,target,height,eye,faceMetres=Round(face),metres=Round(length)});
        }

        var scannerSight=new List<object>();
        void ScannerAnchor(string name,BotPoint target,double targetY)
        {
            walker.Walk(ScannerView,approach:true);
            var from=BotPoint.At(player);
            var distance=from.Distance(target);
            var dx=(target.X-from.X)/distance;
            var dz=(target.Z-from.Z)/distance;
            foreach(var eye in new[]{player.Y+1.33-player.StanceLowering,4.55})
            {
                var slope=(targetY-eye)/distance;
                // Use real wall heights for this rising camera ray; legacy pulse cover
                // projects closed building footprints above the roof.
                var margin=world.Blocks.Select(block=>(block,entry:Arena.PulseBlockEntry(from.X,from.Z,dx,dz,distance,block)))
                    .Where(v=>v.entry.HasValue).Select(v=>(double?)(eye+slope*v.entry!.Value-v.block.H)).Min();
                if(margin<=0)throw new InvalidDataException($"A wall hides {name}.");
                scannerSight.Add(new {name,from,target,targetY,eye,metres=Round(distance),
                    minWallClearance=margin is {} value?Round(value):(double?)null});
            }
        }
        ScannerAnchor("Suspended scanner lens",new(2.079036,-13.67366),6.22530);
        ScannerAnchor("First blue drop",new(2.079036+.621,-13.830660),5.135299);
        ScannerAnchor("Second blue drop",new(2.079036,-13.830660),5.135299);
        ScannerAnchor("Hollow amber drop",new(2.079036-.621,-13.830660),5.135299);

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
            return new {name,start,pose,arrived=at,yaw,startHeight,boundaryClearance=Round(world.HalfSize-Arena.PlayerRadius-Math.Max(Math.Abs(at.X),Math.Abs(at.Z))),stepHeight=Round(stepHeight),forwardMetres=Round(forward),
                returnError=Round(BotPoint.At(player).Distance(start)),ticks=walker.Ticks-ticks};
        }
        var views = new[]{
            View("Drying line",Seal,new(12,-27),Math.Atan2(-11,14)),
            View("Hidden jars",Seal,new(7.4,-14.25),Math.PI),
            View("Census lens",Census,ScannerView,.659),
            View("Western deck",Screens,new(-20.125,-1.75),0,1) };
        walker.Walk(spawn,approach:true);
        return new {team,crouch,spawn,visits,routes,rooms,crossings,sight,boundaryProbe,clothSight,scannerSight,views,walker.Replans,
            totalTicks=walker.Ticks,totalMetres=Round(walker.Metres),spawnError=Round(BotPoint.At(player).Distance(spawn))};
    }

    private static object BotTurns(WorldDefinition world,BotNavigationMesh mesh,string team)
    {
        var body=new Player("Dyer bot",team);
        body.Respawn(world);
        var turns=new List<object>();
        BotPoint[] path=[Seal,Screens,new(22.5,-15.4),new(22.5,-8.3),new(23.5,-2.8),new(20.9,5.7),new(8,2),
            new(8,18),Census,new(-9.2,13),new(-7,8),new(-14,11.33),new(-19.55,10.65),new(-19.64,6.65),
            new(-10.14,-1.75),new(-13.46,-.55),new(-16.86,.55),new(-18.125,2.125),new(-18.125,-8.125),
            new(-20.125,-1.75),new(-22.125,2.125),new(-22.125,-8.125)];
        BotPoint? previousGoal=null;
        foreach(var goal in path.Concat(path.Reverse().Skip(1)))
        {
            var route=new BotRoute();
            var origin=BotPoint.At(body);
            int plans=0;
            var peakHeight=body.Y;
            var flatReturn=previousGoal is {} last && last.X==goal.X && (goal.X is -18.125 or -22.125) && Math.Abs(last.Z-goal.Z)==10.25;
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
